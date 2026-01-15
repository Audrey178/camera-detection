import time
import logging
from app.constants.behavior import TTL, ALERT_THRESHOLD, TIMEOUT

logger = logging.getLogger(__name__)


class TrackService:
    @staticmethod
    async def update_behavior(redis, camera_id: str, track_id: int):
        """
        Update tracking duration of an object.
        Return: (should_alert: bool, duration: int)
        """
        if redis is None:
            raise RuntimeError("Redis not initialized")

        key = f"track:{camera_id}:{track_id}"
        now = int(time.time())

        exists = await redis.exists(key)

        if not exists:
            await redis.set(key, now, ex=TTL)
            return False, 0

        raw_data = await redis.get(key)
        if raw_data is None:
            first_seen = now
        elif isinstance(raw_data, bytes):
            first_seen = int(raw_data.decode('utf-8'))
        else:
            first_seen = int(raw_data)
        

        duration = now - first_seen

        if duration >= ALERT_THRESHOLD:
            print(f"[DETECTION]: {track_id} - {duration}")
            return True, duration

        return False, duration

    @staticmethod
    async def should_alert(redis, camera_id: str, track_id: int):
        """
        Prevent duplicate alerts for same track
        """
        if redis is None:
            raise RuntimeError("Redis not initialized")

        key = f"alerted:{camera_id}:{track_id}"

        if await redis.exists(key):
            return False

        await redis.set(key, 1, ex=TIMEOUT)
        return True

    @staticmethod
    async def safe_update_behavior(redis, camera_id: str, track_id: int):
        """
        Wrapper để chạy trong background task, không crash event loop
        """
        try:
            return await TrackService.update_behavior(
                redis, camera_id, track_id
            )
        except Exception:
            logger.exception(
                f"update_behavior failed "
                f"(camera={camera_id}, track={track_id})"
            )
            return False, 0


track_service = TrackService()
