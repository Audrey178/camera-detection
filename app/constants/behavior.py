# Tracking thresholds (in seconds)
ALERT_THRESHOLD = 30  
TIMEOUT = 15  
TTL = ALERT_THRESHOLD + TIMEOUT
  

# AI/YOLO settings
AI_FPS = 2  
SLEEP = 1.0 / AI_FPS  

# YOLO detection parameters
YOLO_CONFIDENCE = 0.3  
YOLO_IOU = 0.5  
YOLO_MAX_DET = 1000  
YOLO_TRACKER = "bytetrack.yaml"  

# Object classes to detect (customize based on your YOLO model)
DETECTION_CLASSES = {
    0: "person",
   
}

# Alert configuration
ALERT_NOTIFICATION_TITLE = "CẢNH BÁO XÂM NHẬP"  
SNAPSHOT_DIR = "app/snapshots"  
