import logging
import uuid
from datetime import datetime
from typing import List, Optional
from sqlmodel import Session, select, func, delete
from app.models.logs import Log, DeviceType
from app.configs.database import engine
from app.services.image_service import cloudinary_service

logger = logging.getLogger(__name__)

class LogService:
    """Service quản lý log tập trung cho mọi loại thiết bị"""

    @staticmethod
    def create_log(
        device_id: str, 
        device_type: DeviceType, 
        message: str, 
        image_url: Optional[str] = None,
        extra_data: Optional[dict] = None,
        detected_at: datetime = None
    ) -> Optional[Log]:
        """Tạo log mới (Dùng chung cho Camera, Fire Alarm...)"""
        try:
            with Session(engine) as session:
                log = Log(
                    device_id=device_id,
                    device_type=device_type,
                    message=message,
                    image_url=image_url,
                    extra_data=extra_data or {},
                    detected_at=datetime.utcnow() if detected_at is None else detected_at
                )
                session.add(log)
                session.commit()
                session.refresh(log)
                return log
        except Exception as e:
            logger.error(f"Error creating log: {e}")
            return None

    @staticmethod
    def get_log(log_id: uuid.UUID) -> Optional[Log]:
        with Session(engine) as session:
            return session.get(Log, log_id)

    @staticmethod
    def get_logs(
        device_id: Optional[str] = None, 
        device_type: Optional[DeviceType] = None,
        unresolved_only: bool = False,
        limit: int = 100, 
        offset: int = 0
    ) -> List[Log]:
        """Lấy danh sách log có bộ lọc linh hoạt"""
        with Session(engine) as session:
            statement = select(Log)
            
            if device_id:
                statement = statement.where(Log.device_id == device_id)
            if device_type:
                statement = statement.where(Log.device_type == device_type)
            if unresolved_only:
                statement = statement.where(Log.is_resolved == False)
                
            statement = statement.order_by(Log.detected_at.desc()).offset(offset).limit(limit)
            return session.exec(statement).all()

    @staticmethod
    def resolve_log(log_id: uuid.UUID) -> bool:
        """Đánh dấu log đã được xử lý"""
        with Session(engine) as session:
            log = session.get(Log, log_id)
            if not log:
                return False
            log.is_resolved = True
            session.add(log)
            session.commit()
            logger.info(f"Resolved log {log_id}")
            return True

    @staticmethod
    async def delete_log(log_id: uuid.UUID) -> bool:
        with Session(engine) as session:
            statement = select(Log.image_url).where(Log.id == id) 
            url = session.exec(statement).all()
            
            parts = url.split('/')
            filename_with_ext = parts[-1].split('.')[0]
            folder = parts[-2]
            public_ids = f"{folder}/{filename_with_ext}"
            
            if public_ids:
                await cloudinary_service.delete_images(public_ids)
            
            log = session.get(Log, log_id)
            if not log:
                return False
            session.delete(log)
            session.commit()
            logger.info(f"Deleted log {log_id}")
            return True

    @staticmethod
    def count_logs(device_type: Optional[DeviceType] = None, unresolved_only: bool = False) -> int:
        with Session(engine) as session:
            statement = select(func.count()).select_from(Log)
            if device_type:
                statement = statement.where(Log.device_type == device_type)
            if unresolved_only:
                statement = statement.where(Log.is_resolved == False)
            return session.exec(statement).one()
    @staticmethod
    async def delete_all_logs() -> int:
        """
        Xóa toàn bộ log trong bảng system_logs
        Returns: int - Số lượng bản ghi đã xóa
        """
        try:
            with Session(engine) as session:
                # Tạo câu lệnh delete toàn bộ
                statement = select(Log.image_url).where(Log.image_url != None)
                urls = session.exec(statement).all()
                
                public_ids = []
                for url in urls:
                    try:
                        parts = url.split('/')
                        filename_with_ext = parts[-1].split('.')[0]
                        folder = parts[-2]
                        public_ids.append(f"{folder}/{filename_with_ext}")
                    except:
                        continue
                    
                if public_ids:
                    await cloudinary_service.delete_images(public_ids)
                delete_statement = delete(Log)
                results = session.exec(delete_statement)
                session.commit()
                row_count = results.rowcount
                return row_count
        except Exception as e:
            logger.error(f"Error deleting all logs: {e}")
            return 0
    
    @staticmethod
    def delete_logs_by_device(device_id: str) -> int:
        """
        Xóa tất cả log của một thiết bị cụ thể
        """
        try:
            with Session(engine) as session:
                statement = delete(Log).where(Log.device_id == device_id)
                results = session.exec(statement)
                session.commit()
                
                row_count = results.rowcount
                logger.info(f"Deleted {row_count} logs for device {device_id}")
                return row_count
        except Exception as e:
            logger.error(f"Error deleting logs for device {device_id}: {e}")
            return 0 
log_service = LogService()