import os
import io
from typing import Optional, Dict, Any, Union, List
import cv2
import numpy as np

import cloudinary
import cloudinary.uploader
import cloudinary.api
from cloudinary.utils import cloudinary_url

from src.config import (
    CLOUDINARY_CLOUD_NAME,
    CLOUDINARY_API_KEY,
    CLOUDINARY_API_SECRET,
    CLOUDINARY_URL
)

class CloudinaryStorageService:
    """
    Cloudinary Storage Service using the official Cloudinary Python SDK.
    Stores evidence screenshots, important extracted frames, and video thumbnails.
    Saves public IDs and secure HTTPS URLs to MongoDB.
    """

    def __init__(
        self,
        cloud_name: Optional[str] = None,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        url: Optional[str] = None
    ):
        self.cloud_name = (cloud_name or CLOUDINARY_CLOUD_NAME or "").strip()
        self.api_key = (api_key or CLOUDINARY_API_KEY or "").strip()
        self.api_secret = (api_secret or CLOUDINARY_API_SECRET or "").strip()
        self.cloudinary_url = (url or CLOUDINARY_URL or "").strip()
        
        self._configured = False
        self._ensure_configured()

    def _ensure_configured(self):
        """
        Configures the Cloudinary SDK if credentials are present.
        """
        if self.is_configured():
            if self.cloud_name and self.api_key and self.api_secret:
                cloudinary.config(
                    cloud_name=self.cloud_name,
                    api_key=self.api_key,
                    api_secret=self.api_secret,
                    secure=True
                )
            elif self.cloudinary_url:
                os.environ["CLOUDINARY_URL"] = self.cloudinary_url
                cloudinary.config()
            self._configured = True

    def is_configured(self) -> bool:
        """
        Returns True if Cloudinary credentials are fully specified.
        """
        if self.cloudinary_url:
            return True
        return bool(self.cloud_name and self.api_key and self.api_secret)

    @staticmethod
    def get_screenshot_public_id(user_id: str, event_id: str) -> str:
        """
        Format: visioniq/users/{user_id}/evidence/screenshots/{event_id}
        """
        return f"visioniq/users/{user_id}/evidence/screenshots/{event_id}"

    @staticmethod
    def get_thumbnail_public_id(user_id: str, video_id: str) -> str:
        """
        Format: visioniq/users/{user_id}/thumbnails/{video_id}
        """
        return f"visioniq/users/{user_id}/thumbnails/{video_id}"

    def upload_image(
        self,
        file_source: Union[str, bytes, np.ndarray],
        public_id: Optional[str] = None,
        folder: Optional[str] = None,
        tags: Optional[List[str]] = None,
        transformation: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Uploads an image to Cloudinary.
        file_source can be a local file path, raw bytes, or an OpenCV np.ndarray frame.
        """
        if not self.is_configured():
            raise ValueError(
                "Cloudinary is not configured. Please set CLOUDINARY_CLOUD_NAME, "
                "CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET in environment."
            )
        self._ensure_configured()

        # Handle OpenCV np.ndarray frame
        if isinstance(file_source, np.ndarray):
            success, buffer = cv2.imencode(".jpg", file_source, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
            if not success:
                raise ValueError("Failed to encode OpenCV numpy frame to JPEG.")
            upload_target = io.BytesIO(buffer.tobytes())
        elif isinstance(file_source, bytes):
            upload_target = io.BytesIO(file_source)
        elif isinstance(file_source, str):
            if not os.path.exists(file_source):
                raise FileNotFoundError(f"Image file to upload not found: {file_source}")
            upload_target = file_source
        else:
            upload_target = file_source

        upload_options = {
            "resource_type": "image",
            "overwrite": True,
            "unique_filename": False,
            "use_filename": False
        }
        if public_id:
            upload_options["public_id"] = public_id
        if folder:
            upload_options["folder"] = folder
        if tags:
            upload_options["tags"] = tags
        if transformation:
            upload_options["transformation"] = transformation

        result = cloudinary.uploader.upload(upload_target, **upload_options)

        return {
            "public_id": result.get("public_id"),
            "secure_url": result.get("secure_url"),
            "url": result.get("url"),
            "format": result.get("format"),
            "width": result.get("width"),
            "height": result.get("height"),
            "bytes": result.get("bytes"),
            "storage_provider": "cloudinary"
        }

    def upload_evidence_screenshot(
        self,
        frame_or_path: Union[str, np.ndarray, bytes],
        user_id: str,
        event_id: str
    ) -> Dict[str, Any]:
        """
        Uploads an evidence screenshot for a detected event.
        Saved to visioniq/users/{user_id}/evidence/screenshots/
        """
        public_id = self.get_screenshot_public_id(user_id=user_id, event_id=event_id)
        return self.upload_image(
            file_source=frame_or_path,
            public_id=public_id,
            tags=["visioniq", "evidence", f"user_{user_id}", f"event_{event_id}"]
        )

    def upload_thumbnail(
        self,
        frame_or_path: Union[str, np.ndarray, bytes],
        user_id: str,
        video_id: str
    ) -> Dict[str, Any]:
        """
        Uploads a preview thumbnail for a CCTV video.
        Saved to visioniq/users/{user_id}/thumbnails/
        """
        public_id = self.get_thumbnail_public_id(user_id=user_id, video_id=video_id)
        return self.upload_image(
            file_source=frame_or_path,
            public_id=public_id,
            tags=["visioniq", "thumbnail", f"user_{user_id}", f"video_{video_id}"],
            transformation={"width": 480, "crop": "scale", "quality": "auto"}
        )

    def delete_image(self, public_id: str) -> bool:
        """
        Deletes an image from Cloudinary by its public ID.
        """
        if not self.is_configured() or not public_id:
            return False
        self._ensure_configured()
        try:
            res = cloudinary.uploader.destroy(public_id, resource_type="image")
            return res.get("result") in ("ok", "not found")
        except Exception as e:
            print(f"[Cloudinary Error] Failed to delete '{public_id}': {e}")
            return False

    def get_transformed_url(
        self,
        public_id: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
        crop: str = "scale"
    ) -> str:
        """
        Generates an on-the-fly Cloudinary URL with specified width/height transformations.
        """
        if not self.is_configured() or not public_id:
            return ""
        self._ensure_configured()
        transform_options = {"secure": True}
        if width:
            transform_options["width"] = width
        if height:
            transform_options["height"] = height
        if width or height:
            transform_options["crop"] = crop
        url, _ = cloudinary_url(public_id, **transform_options)
        return url

    def test_connection(self) -> Dict[str, Any]:
        """
        Validates Cloudinary credentials and connectivity.
        """
        if not self.is_configured():
            return {
                "status": "unconfigured",
                "configured": False,
                "message": "Cloudinary environment variables are not set."
            }
        try:
            self._ensure_configured()
            res = cloudinary.api.ping()
            return {
                "status": "connected",
                "configured": True,
                "cloud_name": self.cloud_name,
                "ping": res.get("status", "ok"),
                "message": f"Successfully connected to Cloudinary (cloud: {self.cloud_name})."
            }
        except Exception as e:
            return {
                "status": "error",
                "configured": True,
                "cloud_name": self.cloud_name,
                "error": str(e),
                "message": f"Cloudinary connection test failed: {e}"
            }

# Singleton instance
_cloudinary_storage_instance = None

def get_cloudinary_storage() -> CloudinaryStorageService:
    global _cloudinary_storage_instance
    if _cloudinary_storage_instance is None:
        _cloudinary_storage_instance = CloudinaryStorageService()
    return _cloudinary_storage_instance
