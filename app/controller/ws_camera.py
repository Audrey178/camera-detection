from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
import cv2
import asyncio
import numpy as np
import json
from datetime import datetime
from app.configs.settings import settings
from app.core.yolo import detect_and_track
from app.services.tracker import track_service
from app.services.fcm_alert import fcm_service
from app.core.state import state
import traceback
from app.configs.redis import get_redis
from datetime import datetime


router = APIRouter()

@router.websocket("/camera/{camera_id}")
async def websocket_camera(websocket: WebSocket, camera_id: str):
    await websocket.accept()
    print(f"Camera {camera_id} connected via WebSocket")
    
    try:
        redis = await get_redis()
        while True:
            try:
                # Timeout ngắn để frame được push nhanh vào Redis
                data = await asyncio.wait_for(
                    websocket.receive_bytes(),
                    timeout=0.05
                )
            except asyncio.TimeoutError:
                continue
            except Exception:
                break
            state.latest_raw_frames[camera_id] = data
        
            nparr = np.frombuffer(data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if frame is None:
                continue
            
            now = datetime.utcnow().timestamp()
            last = state.last_infer_time.get(camera_id, 0)
            
            # Inference ở background, không block stream
            if now - last >= 0.33:  
                state.last_infer_time[camera_id] = now
                asyncio.create_task(_run_inference(camera_id, frame, redis))

    except WebSocketDisconnect:
        print(f"Camera {camera_id} disconnected")
    except Exception as e:
        print("-" * 30)
        print(f"LỖI WEBSOCKET TẠI CAMERA: {camera_id}")
        print(f"Loại lỗi: {type(e).__name__}")
        print(f"Thông báo: {e}")
        print("Chi tiết vị trí lỗi:")
        traceback.print_exc()
        print("-" * 30)


async def _run_inference(camera_id: str, frame, redis):
    """Chạy YOLO inference ở background task"""
    try:
        lock = state.camera_locks[camera_id]
        
        async with lock: 
            results = await asyncio.to_thread(detect_and_track, frame)
        
        res = results[0]
        
        if res.boxes is not None and hasattr(res.boxes, 'id') and res.boxes.id is not None:
            track_ids = res.boxes.id.int().cpu().tolist()
            for tid in track_ids:
                should_alert, duration = await track_service.safe_update_behavior(redis, camera_id, tid)
                # Send FCM alert if suspicious behavior detected
                if should_alert:
                    can_alert = await track_service.should_alert(redis, camera_id, tid)
                    if can_alert:
                        plotted_frame = res.plot()
        
                        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        
                        font = cv2.FONT_HERSHEY_SIMPLEX
                        org = (20, 40) 
                        fontScale = 1
                        color = (0, 255, 255)
                        thickness = 2
                        date_now = datetime.now(settings.VIETNAM_TZ)
                        cv2.putText(plotted_frame, timestamp, org, font, fontScale, color, thickness, cv2.LINE_AA)
                        fcm_service.send_intrusion_alert(
                            camera_id=camera_id,
                            track_id=tid,
                            frame=plotted_frame,
                            date=date_now,
                            elapsed=duration
                        )
    except Exception as e:
        print(f"Error in inference for camera {camera_id}: {e}")
        
        
        
        