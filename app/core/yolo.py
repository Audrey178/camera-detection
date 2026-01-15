from ultralytics import YOLO
from app.configs.settings import settings

# Load YOLO model
model = YOLO(settings.YOLO_MODEL_PATH)
model.fuse()

def detect_and_track(frame):
    return model.track(frame, persist=True, tracker="bytetrack.yaml")
