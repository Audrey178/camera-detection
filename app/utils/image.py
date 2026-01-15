"""Image utilities for optimization and processing"""
import cv2
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def save_image_optimized(image, filename, quality=85):
    """Save image with optimized quality
    
    Args:
        image: OpenCV image matrix
        filename: Path to save the image
        quality: JPEG quality (1-100), default 85
    
    Returns:
        bool: True if save successful, False otherwise
    """
    try:
        # Ensure directory exists
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        
        # Save with specified quality
        ret = cv2.imwrite(filename, image, [cv2.IMWRITE_JPEG_QUALITY, quality])
        
        if ret:
            logger.info(f"Image saved: {filename}")
            return True
        else:
            logger.error(f"Failed to save image: {filename}")
            return False
    except Exception as e:
        logger.error(f"Error saving image {filename}: {e}")
        return False


def resize_image(image, width=None, height=None, keep_aspect=True):
    """Resize image with optional aspect ratio preservation
    
    Args:
        image: OpenCV image matrix
        width: Target width
        height: Target height
        keep_aspect: Whether to preserve aspect ratio
    
    Returns:
        Resized image
    """
    try:
        h, w = image.shape[:2]
        
        if width and not height and keep_aspect:
            ratio = width / w
            height = int(h * ratio)
        elif height and not width and keep_aspect:
            ratio = height / h
            width = int(w * ratio)
        
        if width and height:
            return cv2.resize(image, (width, height))
        return image
    except Exception as e:
        logger.error(f"Error resizing image: {e}")
        return image


def compress_image(image, quality=85):
    """Compress image using JPEG encoding
    
    Args:
        image: OpenCV image matrix
        quality: JPEG quality (1-100)
    
    Returns:
        Compressed image as bytes, or None if error
    """
    try:
        _, buffer = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, quality])
        return buffer.tobytes()
    except Exception as e:
        logger.error(f"Error compressing image: {e}")
        return None
