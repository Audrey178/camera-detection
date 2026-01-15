import uuid
import enum
from typing import Optional, Any, Dict
from datetime import datetime
from sqlmodel import Field, SQLModel, JSON, Column

class DeviceType(str, enum.Enum):
    CAMERA = "camera"
    FIRE_ALARM = "fire_alarm"
    DOOR_SENSOR = "door_sensor"
    MOTION_SENSOR = "motion_sensor"

class LogLevel(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class Log(SQLModel, table=True):
    __tablename__ = "system_logs"
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    device_id: str = Field(index=True)
    device_type: DeviceType = Field(index=True)
    level: LogLevel = Field(default=LogLevel.INFO)
    
    message: str 
    
    extra_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    
    image_url: Optional[str] = None 
    is_resolved: bool = Field(default=False)
    detected_at: datetime = Field(default_factory=datetime.utcnow)