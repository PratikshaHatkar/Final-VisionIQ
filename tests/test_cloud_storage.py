import os
import sys
import tempfile
import cv2
import numpy as np
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.main import app
from src.api.storage import get_storage
from src.api.storage_services import (
    CloudinaryStorageService,
    StorageManager,
    get_storage_manager
)
from src.config import VIDEOS_DIR, EVIDENCE_DIR, EVIDENCE_CLIPS_DIR, TEMP_DIR, PROJECT_ROOT

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_test_auth():
    """
    Initializes database and configures authenticated test client.
    """
    storage = get_storage()
    storage.initialize()
    from src.api.auth import create_access_token
    user = storage.get_user_by_email("cloud.tester@visioniq.io")
    if not user:
        user = storage.create_user({
            "id": "cloud_tester_user_id",
            "name": "Cloud Tester",
            "email": "cloud.tester@visioniq.io",
            "password_hash": "hashed_pw"
        })
    token = create_access_token({"sub": user.get("id", "cloud_tester_user_id"), "email": "cloud.tester@visioniq.io"})
    client.headers.update({"Authorization": f"Bearer {token}"})
    yield

# -----------------------------------------------------------------
# 1. Cloudinary Service Unit Tests
# -----------------------------------------------------------------
def test_cloudinary_public_id_generation():
    service = CloudinaryStorageService()
    snap_id = service.get_screenshot_public_id(user_id="user_abc", event_id="ev_123")
    assert snap_id == "visioniq/users/user_abc/evidence/screenshots/ev_123"

    thumb_id = service.get_thumbnail_public_id(user_id="user_abc", video_id="vid_456")
    assert thumb_id == "visioniq/users/user_abc/thumbnails/vid_456"

@patch("cloudinary.uploader.upload")
@patch("cloudinary.uploader.destroy")
def test_cloudinary_mocked_operations(mock_destroy, mock_upload):
    mock_upload.return_value = {
        "public_id": "visioniq/users/u1/evidence/screenshots/ev1",
        "secure_url": "https://res.cloudinary.com/test/image/upload/v1/ev1.jpg",
        "url": "http://res.cloudinary.com/test/image/upload/v1/ev1.jpg",
        "format": "jpg",
        "width": 640,
        "height": 480,
        "bytes": 50000
    }
    mock_destroy.return_value = {"result": "ok"}

    service = CloudinaryStorageService(
        cloud_name="test_cloud",
        api_key="test_key",
        api_secret="test_secret"
    )

    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    res = service.upload_evidence_screenshot(frame, user_id="u1", event_id="ev1")
    assert res["public_id"] == "visioniq/users/u1/evidence/screenshots/ev1"
    assert "https://res.cloudinary.com" in res["secure_url"]
    mock_upload.assert_called_once()

    destroyed = service.delete_image("visioniq/users/u1/evidence/screenshots/ev1")
    assert destroyed is True
    mock_destroy.assert_called_once()

# -----------------------------------------------------------------
# 2. Local Video & Clip Storage Tests
# -----------------------------------------------------------------
def test_storage_manager_video_local_storage():
    """
    Verifies that StorageManager always stores videos locally.
    """
    mgr = StorageManager()

    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        tmp.write(b"local video content")
        tmp_path = tmp.name

    try:
        vid_res = mgr.save_uploaded_video(
            local_staging_path=tmp_path,
            filename="local_test.mp4",
            user_id="user_loc",
            video_id="vid_loc"
        )
        assert vid_res["storage_provider"] == "local"
        assert vid_res["r2_key"] is None
        assert os.path.exists(vid_res["file_path"])

        # Prepare for analysis
        read_path, is_temp = mgr.prepare_video_for_analysis(vid_res)
        assert read_path == vid_res["file_path"]
        assert is_temp is False

        # Video download info
        dl = mgr.get_video_download(vid_res)
        assert dl["type"] == "file"
        assert dl["file_path"] == vid_res["file_path"]

    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def test_storage_manager_evidence_clip_local_storage():
    """
    Verifies that evidence video clips are saved locally in EVIDENCE_CLIPS_DIR.
    """
    mgr = StorageManager()

    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        tmp.write(b"evidence clip data")
        tmp_clip_path = tmp.name

    try:
        clip_res = mgr.save_evidence_clip(
            clip_path=tmp_clip_path,
            user_id="user_loc",
            event_id="ev_clip_test"
        )
        assert clip_res["storage_provider"] == "local"
        assert clip_res["clip_path"] is not None
        assert os.path.exists(clip_res["clip_path"])
        assert clip_res["evidence_clip"] == "/api/evidence/clips/ev_clip_test.mp4"
        assert "clips" in clip_res["clip_path"]
    finally:
        if os.path.exists(tmp_clip_path):
            os.remove(tmp_clip_path)

# -----------------------------------------------------------------
# 3. StorageManager Cloudinary Image Upload & Fallback Tests
# -----------------------------------------------------------------
def test_storage_manager_screenshot_cloudinary_active():
    """
    Verifies that when Cloudinary is operational, screenshots are uploaded to Cloudinary.
    """
    mock_cld = MagicMock(spec=CloudinaryStorageService)
    mock_cld.is_configured.return_value = True
    mock_cld.upload_evidence_screenshot.return_value = {
        "public_id": "visioniq/users/u_cld/evidence/screenshots/ev_cld",
        "secure_url": "https://res.cloudinary.com/test/ev_cld.jpg"
    }

    mgr = StorageManager(cloudinary_service=mock_cld)
    frame = np.zeros((64, 64, 3), dtype=np.uint8)

    snap_res = mgr.save_evidence_screenshot(frame, user_id="u_cld", event_id="ev_cld")
    assert snap_res["storage_provider"] == "cloudinary"
    assert snap_res["cloudinary_public_id"] == "visioniq/users/u_cld/evidence/screenshots/ev_cld"
    assert snap_res["evidence_snapshot"] == "https://res.cloudinary.com/test/ev_cld.jpg"

def test_storage_manager_screenshot_local_fallback():
    """
    Verifies that when Cloudinary is not configured or fails,
    screenshot saving transparently falls back to local storage.
    """
    mock_cld = MagicMock(spec=CloudinaryStorageService)
    mock_cld.is_configured.return_value = False

    mgr = StorageManager(cloudinary_service=mock_cld)
    frame = np.zeros((64, 64, 3), dtype=np.uint8)

    snap_res = mgr.save_evidence_screenshot(frame, user_id="u_fb", event_id="ev_fb_test")
    assert snap_res["storage_provider"] == "local"
    assert snap_res["cloudinary_public_id"] is None
    assert snap_res["evidence_snapshot"] == "/api/evidence/ev_fb_test.jpg"
    assert os.path.exists(snap_res["local_path"])

    if os.path.exists(snap_res["local_path"]):
        os.remove(snap_res["local_path"])

# -----------------------------------------------------------------
# 4. Integration Test: Health Check Reports Cloud Storage
# -----------------------------------------------------------------
def test_health_endpoint_storage_status():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert "cloud_storage" in data
    assert "cloudinary" in data["cloud_storage"]
    assert "local" in data["cloud_storage"]

# -----------------------------------------------------------------
# 5. Integration Test: Migration Script Dry Run
# -----------------------------------------------------------------
def test_migration_script_dry_run():
    import subprocess
    cmd = [sys.executable, os.path.join(PROJECT_ROOT, "scripts", "migrate_to_cloud.py"), "--dry-run"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0
    assert "DRY RUN COMPLETE" in result.stdout
