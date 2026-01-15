import asyncio
import cv2
import numpy as np
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.core.state import state
from app.configs.redis import get_redis

router = APIRouter()

@router.get("/{camera_id}")
async def video_feed(camera_id: str):
    async def frame_generator():
        redis = await get_redis()
        last_frame = None
        consecutive_empty = 0

        try:
            while True:
                try:
                    # Get frame từ Redis với timeout ngắn
                    frame = state.latest_raw_frames.get(camera_id)
                    # frame = await asyncio.wait_for(
                    #     redis.get(f"camera:{camera_id}:frame"),
                    #     timeout=0.05
                    # )
                except asyncio.TimeoutError:
                    frame = None

                if frame:
                    last_frame = frame
                    consecutive_empty = 0
                elif last_frame is None:
                    # Chưa có frame nào, chờ ngắn hơn
                    await asyncio.sleep(0.01)
                    consecutive_empty += 1
                    if consecutive_empty > 50:  # Nếu chờ >0.5s vẫn không có frame
                        continue
                    continue
                else:
                    # Có frame cũ, dùng nó và chờ ngắn hơn
                    consecutive_empty += 1

                if last_frame:
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n"
                        b"Cache-Control: no-cache\r\n"
                        b"Content-Length: " + str(len(last_frame)).encode() + b"\r\n\r\n"
                        + last_frame +
                        b"\r\n"
                    )

                # Sleep adaptive - giảm khi có frame, tăng khi không có
                await asyncio.sleep(0.01 if consecutive_empty < 3 else 0.02)
        except asyncio.CancelledError:
            print(f"Stream closed for camera {camera_id}")
        except Exception as e:
            print(f"Error in stream {camera_id}: {e}")

    return StreamingResponse(
        frame_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "Connection": "keep-alive",
        }
    )