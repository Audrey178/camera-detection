import cloudinary
import cloudinary.uploader
import asyncio
from app.configs.settings import settings
import logging

logger = logging.getLogger(__name__)

cloudinary.config( 
  cloud_name = settings.CLOUD_NAME, 
  api_key = settings.API_KEY, 
  api_secret = settings.API_SECRET,
  secure = True
)

class CloudinaryService:
    @staticmethod
    async def upload_image(byte_data):
        """Upload ảnh lên Cloudinary và trả về URL"""
        try:
            result = await asyncio.to_thread(
                cloudinary.uploader.upload,
                byte_data,
                folder="camera_alerts",
                resource_type="image"
            )
            return result.get("secure_url")
        except Exception as e:
            print(f"Cloudinary Error: {e}")
            return None

    @staticmethod
    async def delete_images(public_ids: list):
        """Xóa danh sách ảnh trên Cloudinary"""
        if not public_ids:
            return 
        try:
            import cloudinary.api
            await asyncio.to_thread(cloudinary.api.delete_resources, public_ids)
        except Exception as e:
            logger.error(f"Error deleting images from Cloudinary: {e}")    
cloudinary_service = CloudinaryService()