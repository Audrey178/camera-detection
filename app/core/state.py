import asyncio
from collections import defaultdict

class AppState:
    def __init__(self):
        self.camera_locks = defaultdict(asyncio.Lock)
        self.latest_raw_frames = {}
        self.latest_processed_frames = {}
        self.last_infer_time = {}

state = AppState()