"""
Cloudflare R2 Storage Service (Disabled)
----------------------------------------
Cloudflare R2 storage has been removed.
All video assets (original CCTV videos and evidence clips) are stored in local storage.
"""

class R2StorageService:
    def __init__(self, *args, **kwargs):
        pass

    def is_configured(self) -> bool:
        return False

    def test_connection(self):
        return {
            "status": "disabled",
            "configured": False,
            "message": "Cloudflare R2 storage has been disabled. Videos are stored in local storage."
        }

_disabled_r2 = R2StorageService()

def get_r2_storage():
    return _disabled_r2
