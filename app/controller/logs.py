from fastapi import APIRouter, HTTPException, Query, Path
from typing import List, Optional
import uuid
from app.models.logs import Log, DeviceType
from app.services.log_service import log_service

router = APIRouter()

@router.get("/", response_model=List[Log])
async def read_logs(
    device_id: Optional[str] = Query(None, description="Lọc theo ID thiết bị"),
    device_type: Optional[DeviceType] = Query(None, description="Lọc theo loại thiết bị (camera, fire_alarm,...)"),
    unresolved_only: bool = Query(False, description="Chỉ lấy các cảnh báo chưa xử lý"),
    limit: int = Query(20, le=100),
    offset: int = 0
):
    """Lấy danh sách log với bộ lọc linh hoạt"""
    return log_service.get_logs(
        device_id=device_id,
        device_type=device_type,
        unresolved_only=unresolved_only,
        limit=limit,
        offset=offset
    )

@router.get("/{log_id}", response_model=Log)
async def read_log(log_id: uuid.UUID = Path(...)):
    """Chi tiết một log theo ID (UUID)"""
    log = log_service.get_log(log_id)
    if not log:
        raise HTTPException(status_code=404, detail="Log không tồn tại")
    return log

@router.patch("/{log_id}/resolve")
async def resolve_log(log_id: uuid.UUID = Path(...)):
    """Đánh dấu một cảnh báo đã được xử lý (Vd: Tắt còi báo cháy, xác nhận xâm nhập)"""
    success = log_service.resolve_log(log_id)
    if not success:
        raise HTTPException(status_code=404, detail="Log không tồn tại hoặc không thể cập nhật")
    return {"status": "success", "message": f"Log {log_id} đã được xử lý"}

@router.delete("/clear-all")
async def clear_all_system_logs():
    count = await log_service.delete_all_logs()
    return {"message": "All logs cleared", "deleted_count": count}

@router.delete("/{log_id}")
async def delete_log(log_id: uuid.UUID = Path(...)):
    """Xóa log khỏi hệ thống"""
    success = await log_service.delete_log(log_id)
    if not success:
        raise HTTPException(status_code=404, detail="Không tìm thấy log để xóa")
    return {"status": "success", "message": "Đã xóa log thành công"}

@router.get("/stats/count")
async def get_log_count(
    device_type: Optional[DeviceType] = None,
    unresolved_only: bool = False
):
    count = log_service.count_logs(device_type=device_type, unresolved_only=unresolved_only)
    return {"total": count}
