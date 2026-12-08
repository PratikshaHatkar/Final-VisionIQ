import os
import shutil
import cv2
import numpy as np
from typing import Optional, Dict, Any, Tuple

from src.config import (
    VIDEOS_DIR,
    EVIDENCE_DIR,
    EVIDENCE_CLIPS_DIR,
    TEMP_DIR
)
from src.api.storage_services.cloudinary_storage import get_cloudinary_storage, CloudinaryStorageService

class StorageManager:
    """
    Unified Storage Manager orchestrating Cloudinary for images and local storage for all videos.
    - Cloudinary: Evidence screenshots, extracted frames, video thumbnails.
    - Local storage: Original CCTV videos, evidence video clips.
    """

    def __init__(self, cloudinary_service: Optional[CloudinaryStorageService] = None):
        self.cloudinary = cloudinary_service or get_cloudinary_storage()

    def get_status(self) -> Dict[str, Any]:
        """
        Returns operational status of Cloudinary and local storage.
        """
        return {
            "cloudinary": self.cloudinary.test_connection(),
            "local": {
                "status": "ready",
                "videos_dir": VIDEOS_DIR,
                "evidence_dir": EVIDENCE_DIR,
                "evidence_clips_dir": EVIDENCE_CLIPS_DIR,
                "temp_dir": TEMP_DIR
            }
        }

    # -------------------------------------------------------------
    # 1. Video Upload & Storage Handling (Local Only)
    # -------------------------------------------------------------
    def save_uploaded_video(
        self,
        local_staging_path: str,
        filename: str,
        user_id: str,
        video_id: str
    ) -> Dict[str, Any]:
        """
        Saves original CCTV video into the local VIDEOS_DIR storage directory.
        All videos are stored locally.
        """
        safe_name = f"{video_id}_{os.path.basename(filename)}"
        permanent_local_path = os.path.join(VIDEOS_DIR, safe_name)

        if os.path.abspath(local_staging_path) != os.path.abspath(permanent_local_path):
            if os.path.exists(local_staging_path):
                shutil.copy2(local_staging_path, permanent_local_path)
            local_staging_path = permanent_local_path

        file_size = os.path.getsize(permanent_local_path) if os.path.exists(permanent_local_path) else 0

        return {
            "storage_provider": "local",
            "file_path": permanent_local_path,
            "file_size": file_size,
            "filename": filename,
            "r2_key": None
        }

    # -------------------------------------------------------------
    # 2. Preparing Video for Analysis Pipeline (Local)
    # -------------------------------------------------------------
    def prepare_video_for_analysis(self, video: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Returns the local readable video file path for OpenCV/YOLO inference.
        Returns: (readable_file_path, is_temporary)
        """
        local_path = video.get("file_path")
        if local_path and os.path.exists(local_path):
            return (local_path, False)

        raise FileNotFoundError(
            f"Video file for video_id '{video.get('video_id')}' not found at path: {local_path}"
        )

    # -------------------------------------------------------------
    # 3. Video Retrieval & Download Handling (Local)
    # -------------------------------------------------------------
    def get_video_download(self, video: Dict[str, Any], expires_in: int = 3600) -> Dict[str, Any]:
        """
        Retrieves the local video file for streaming/download via FileResponse.
        """
        local_path = video.get("file_path")
        if local_path and os.path.exists(local_path):
            return {
                "type": "file",
                "file_path": local_path,
                "filename": video.get("filename", f"{video.get('video_id')}.mp4")
            }

        return {"type": "missing"}

    # -------------------------------------------------------------
    # 4. Evidence Screenshots & Thumbnails (Cloudinary Images)
    # -------------------------------------------------------------
    def save_evidence_screenshot(
        self,
        frame: np.ndarray,
        user_id: str,
        event_id: str
    ) -> Dict[str, Any]:
        """
        Saves evidence snapshot image.
        Uploads to Cloudinary (visioniq/users/{user_id}/evidence/screenshots/{event_id}),
        and always caches locally in EVIDENCE_DIR for offline fallback.
        """
        local_filename = f"{event_id}.jpg"
        local_path = os.path.join(EVIDENCE_DIR, local_filename)
        cv2.imwrite(local_path, frame, [int(cv2.IMWRITE_JPEG_QUALITY), 90])

        cloudinary_public_id = None
        cloudinary_url = None

        if self.cloudinary.is_configured():
            try:
                res = self.cloudinary.upload_evidence_screenshot(
                    frame_or_path=frame,
                    user_id=user_id,
                    event_id=event_id
                )
                cloudinary_public_id = res.get("public_id")
                cloudinary_url = res.get("secure_url")
                print(f"[StorageManager] Evidence screenshot for event {event_id} uploaded to Cloudinary: {cloudinary_url}")
            except Exception as e:
                print(f"[StorageManager Warning] Failed to upload screenshot to Cloudinary ({e}), falling back to local image.")

        return {
            "cloudinary_public_id": cloudinary_public_id,
            "cloudinary_url": cloudinary_url,
            "local_path": local_path,
            "evidence_snapshot": cloudinary_url or f"/api/evidence/{local_filename}",
            "storage_provider": "cloudinary" if cloudinary_url else "local"
        }

    def generate_and_save_thumbnail(
        self,
        frame: np.ndarray,
        user_id: str,
        video_id: str
    ) -> Dict[str, Any]:
        """
        Generates and uploads a video preview thumbnail to Cloudinary.
        Falls back to local thumbnail in EVIDENCE_DIR if Cloudinary fails.
        """
        thumbnail_url = None
        thumbnail_public_id = None

        if self.cloudinary.is_configured():
            try:
                res = self.cloudinary.upload_thumbnail(
                    frame_or_path=frame,
                    user_id=user_id,
                    video_id=video_id
                )
                thumbnail_public_id = res.get("public_id")
                thumbnail_url = res.get("secure_url")
                print(f"[StorageManager] Thumbnail for video {video_id} uploaded to Cloudinary: {thumbnail_url}")
            except Exception as e:
                print(f"[StorageManager Warning] Thumbnail Cloudinary upload failed ({e}), saving locally.")

        if not thumbnail_url:
            local_thumb_name = f"thumb_{video_id}.jpg"
            local_thumb_path = os.path.join(EVIDENCE_DIR, local_thumb_name)
            h, w = frame.shape[:2]
            new_w = 480
            new_h = int(h * (new_w / w))
            resized = cv2.resize(frame, (new_w, new_h))
            cv2.imwrite(local_thumb_path, resized, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
            thumbnail_url = f"/api/evidence/{local_thumb_name}"

        return {
            "thumbnail_url": thumbnail_url,
            "thumbnail_public_id": thumbnail_public_id
        }

    # -------------------------------------------------------------
    # 5. Evidence Clips (Local Storage Only)
    # -------------------------------------------------------------
    def save_evidence_clip(
        self,
        clip_path: str,
        user_id: str,
        event_id: str
    ) -> Dict[str, Any]:
        """
        Saves an extracted evidence video clip into local EVIDENCE_CLIPS_DIR.
        All video clips are stored locally.
        Format: storage/evidence/clips/{event_id}.mp4
        """
        if not os.path.exists(clip_path):
            return {"clip_path": None, "evidence_clip": None, "storage_provider": "local"}

        dest_clip_name = f"{event_id}.mp4"
        dest_clip_path = os.path.join(EVIDENCE_CLIPS_DIR, dest_clip_name)

        if os.path.abspath(clip_path) != os.path.abspath(dest_clip_path):
            shutil.copy2(clip_path, dest_clip_path)

        return {
            "clip_path": dest_clip_path,
            "evidence_clip": f"/api/evidence/clips/{dest_clip_name}",
            "storage_provider": "local"
        }

    # -------------------------------------------------------------
    # 6. Deletion of Remote Images and Local Assets
    # -------------------------------------------------------------
    def delete_video_assets(self, video: Dict[str, Any]) -> None:
        """
        Deletes video assets: thumbnail from Cloudinary, video file from local disk.
        """
        thumb_id = video.get("thumbnail_public_id")
        if thumb_id and self.cloudinary.is_configured():
            self.cloudinary.delete_image(thumb_id)

        file_path = video.get("file_path")
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"[StorageManager Warning] Could not remove local video file: {e}")

    def delete_event_assets(self, event: Dict[str, Any]) -> None:
        """
        Deletes event screenshot from Cloudinary, and local cached screenshot and clip from disk.
        """
        c_id = event.get("cloudinary_public_id")
        if c_id and self.cloudinary.is_configured():
            self.cloudinary.delete_image(c_id)

        # Remove local evidence snapshot image if present
        ev_snap = event.get("evidence_snapshot")
        if ev_snap and not ev_snap.startswith("http"):
            local_fn = os.path.basename(ev_snap)
            local_p = os.path.join(EVIDENCE_DIR, local_fn)
            if os.path.exists(local_p):
                try:
                    os.remove(local_p)
                except Exception:
                    pass

        # Remove local evidence clip if present
        ev_clip = event.get("evidence_clip")
        if ev_clip and not ev_clip.startswith("http"):
            clip_fn = os.path.basename(ev_clip)
            clip_p = os.path.join(EVIDENCE_CLIPS_DIR, clip_fn)
            if os.path.exists(clip_p):
                try:
                    os.remove(clip_p)
                except Exception:
                    pass

# Singleton instance
_storage_manager_instance = None

def get_storage_manager() -> StorageManager:
    global _storage_manager_instance
    if _storage_manager_instance is None:
        _storage_manager_instance = StorageManager()
    return _storage_manager_instance
