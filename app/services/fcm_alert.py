from firebase_admin import messaging
from sqlmodel import Session
from sqlalchemy import text
import logging
from app.configs.database import engine
import asyncio
from app.configs.fcm import firebase_app 
import cv2
from app.models.logs import DeviceType
from app.services.log_service import log_service
from app.services.image_service import cloudinary_service
from app.configs.settings import settings


logger = logging.getLogger(__name__)


class FCMAlertService:
    """Service for sending Firebase Cloud Messaging alerts"""
    
    def __init__(self):
        """
        Initialize FCM Alert Service
        """
        self.logger = logger
    
    def send_fcm(self, tokens, title, body):
        """
        Send FCM notification to multiple tokens
        
        """
        if not tokens:
            self.logger.warning("No tokens provided for FCM notification")
            return {"total": 0, "success": 0, "failed": 0}
        
        notification=messaging.Notification(
                        title=title,
                        body=body
                    )
        
        message = messaging.MulticastMessage(tokens=tokens,
                                             notification=notification)
        
        response = messaging.send_each_for_multicast(message)
        
        if response.failure_count > 0:
            responses = response.responses
            failed_tokens = []
            for idx, res in enumerate(responses):
                if not res.success:
                    failed_tokens.append(tokens[idx])
            self.logger.error(f'List of tokens that caused failures: {failed_tokens}')
    
    def get_device_users_tokens(self, camera_id):
        try:
            with Session(engine) as session:
                sql_query = """
                    SELECT u.fcm_token
                    FROM users u
                    JOIN controllers c ON u.id = c.owner_id
                    JOIN devices d ON c.controller_key = d.controller_key
                    WHERE d.id = :camera_id
                      AND u.fcm_token IS NOT NULL 
                      AND u.is_active = TRUE

                    UNION

                    SELECT u.fcm_token
                    FROM users u
                    JOIN device_members dm ON u.id = dm.user_id
                    WHERE dm.device_id = :camera_id
                      AND u.fcm_token IS NOT NULL 
                      AND u.is_active = TRUE 
                """
                results = session.execute(text(sql_query), {"camera_id": camera_id})
                tokens = [row[0] for row in results]
                
                self.logger.info(f"Retrieved {len(tokens)} tokens for camera {camera_id}")
                return tokens

        except Exception as e:
            self.logger.error(f"Error retrieving FCM tokens: {str(e)}")
            return []
    
    def send_intrusion_alert(self, camera_id: str, track_id: str, frame, date, elapsed=None):
        """
        Send intrusion detection alert to device users
        
        Args:
            camera_id: Device/Camera ID
            track_id: Tracked object ID
            date: Detection timestamp
            elapsed: Optional elapsed time since detection
        """
        async def _send_alert():
            try:
                tokens = self.get_device_users_tokens(camera_id)
                
                if not tokens:
                    self.logger.warning(f"No FCM tokens found for camera {camera_id}")
                    return
                
                await asyncio.to_thread(
                        self.send_fcm,
                        tokens,
                        f"CẢNH BÁO XÂM NHẬP {camera_id}",
                        "Phát hiện hành vi khả nghi"
                )
                
                # Always create log, with or without image
                image_url = None
                try:
                    success, buffer = cv2.imencode(".jpg",  frame)
                    if success:
                        image_url = await cloudinary_service.upload_image(buffer.tobytes())
                except Exception as img_err:
                    self.logger.warning(f"Failed to upload image: {str(img_err)}")
                
                new_log = log_service.create_log(device_id=camera_id,
                                      device_type=DeviceType.CAMERA,
                                      message=f"Phát hiện xâm nhập tại {camera_id}",
                                      image_url=image_url,
                                      extra_data={
                                        "track_id": track_id,
                                        "elapsed_seconds": elapsed
                                      },
                                    detected_at=date)
                if not new_log:
                    print("DEBUG: log_service.create_log trả về None")
                
            except Exception as e:
                logger.error(f"Error in background task: {e}", exc_info=True)
        
        # Send in background thread
        asyncio.create_task(_send_alert())
    
# Singleton instance for module-level access
fcm_service = FCMAlertService()

    
        