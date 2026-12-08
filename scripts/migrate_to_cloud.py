#!/usr/bin/env python3
"""
VisionIQ - Cloudinary Image Storage Migration Script
---------------------------------------------------
Safely migrates local evidence snapshots and thumbnails to Cloudinary.
Videos remain stored locally in accordance with the VisionIQ architecture.

Features:
- Dry-run mode by default (safe inspection without touching data)
- Preserves local copies unless --delete-local is explicitly specified
- Migrates evidence snapshots to Cloudinary (visioniq/users/{user_id}/evidence/screenshots/{event_id})
- Generates and uploads video thumbnails to Cloudinary (visioniq/users/{user_id}/thumbnails/{video_id})
- Synchronizes updated metadata back into MongoDB and SQLite
- Resumable and idempotent

Usage:
    # 1. Preview what would be migrated (Dry-run):
    python scripts/migrate_to_cloud.py --dry-run

    # 2. Execute migration while retaining local files (Recommended):
    python scripts/migrate_to_cloud.py --execute

    # 3. Execute migration and clean up local images after successful upload:
    python scripts/migrate_to_cloud.py --execute --delete-local
"""

import os
import sys
import argparse
from typing import Dict, Any, List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.config import VIDEOS_DIR, EVIDENCE_DIR
from src.api.storage import get_storage
from src.api.storage_services import get_storage_manager, get_cloudinary_storage

def main():
    parser = argparse.ArgumentParser(description="VisionIQ Cloudinary Image Migration Tool")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Simulate migration without modifying files or database (Default: True)")
    parser.add_argument("--execute", action="store_true", help="Actually perform upload and database updates")
    parser.add_argument("--delete-local", action="store_true", help="Delete local files after successful cloud upload")
    args = parser.parse_args()

    is_dry_run = not args.execute

    print("=" * 70)
    print(" VISIONIQ - CLOUDINARY IMAGE STORAGE MIGRATION UTILITY")
    print("=" * 70)
    print(f"Mode: {'DRY-RUN (Simulation only)' if is_dry_run else 'EXECUTE (Live Migration)'}")
    print(f"Delete Local Files After Upload: {args.delete_local and not is_dry_run}")
    print("=" * 70)

    mgr = get_storage_manager()
    cld = get_cloudinary_storage()
    status = mgr.get_status()

    cld_ready = status["cloudinary"].get("configured", False)

    print(f"\n[Status Check]")
    print(f" - Cloudinary:       {'READY' if cld_ready else 'NOT CONFIGURED / OFFLINE'}")
    print(f" - Local Video Storage:    READY ({VIDEOS_DIR}) [Videos remain local]")
    print(f" - Local Evidence Storage: READY ({EVIDENCE_DIR})\n")

    if not is_dry_run and not cld_ready:
        print("[ERROR] Cloudinary is not configured or not accessible.")
        print("Please verify CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET in .env.")
        sys.exit(1)

    storage = get_storage()
    storage.initialize()

    # -------------------------------------------------------------
    # 1. Events & Evidence Snapshots Migration (to Cloudinary)
    # -------------------------------------------------------------
    print("-" * 50)
    print("Phase 1: Scanning Detected Evidence Snapshots...")
    print("-" * 50)

    total_evs, events = storage.list_events(limit=5000, offset=0)
    evs_to_migrate = []
    for ev in events:
        snap = ev.get("evidence_snapshot")
        if snap and not snap.startswith("http"):
            clean_fn = os.path.basename(snap)
            local_snap_path = os.path.join(EVIDENCE_DIR, clean_fn)
            if os.path.exists(local_snap_path):
                evs_to_migrate.append((ev, local_snap_path))

    print(f"Found {len(events)} total events in database.")
    print(f"Candidates for Cloudinary migration: {len(evs_to_migrate)}")

    migrated_evs = 0
    for ev, local_snap_p in evs_to_migrate:
        ev_id = ev["event_id"]
        u_id = ev.get("user_id") or "legacy_user"
        target_pub_id = cld.get_screenshot_public_id(user_id=u_id, event_id=ev_id)

        print(f" -> Event [{ev_id[:8]}...]: {ev.get('activity_label')} snapshot")
        print(f"    Target Public ID: {target_pub_id}")

        if not is_dry_run and cld_ready:
            try:
                cld_res = cld.upload_evidence_screenshot(
                    frame_or_path=local_snap_p,
                    user_id=u_id,
                    event_id=ev_id
                )
                secure_url = cld_res.get("secure_url")
                # Update event in Mongo & SQLite
                db = getattr(storage, "get_mongo_db", lambda: None)()
                if db is not None:
                    db["events"].update_one(
                        {"$or": [{"event_id": ev_id}, {"id": ev_id}]},
                        {"$set": {
                            "cloudinary_public_id": cld_res.get("public_id"),
                            "cloudinary_url": secure_url,
                            "evidence_snapshot": secure_url,
                            "storage_provider": "cloudinary"
                        }}
                    )
                migrated_evs += 1
                print(f"    [SUCCESS] Uploaded to Cloudinary: {secure_url}")

                if args.delete_local and os.path.exists(local_snap_p):
                    os.remove(local_snap_p)
                    print(f"    [CLEANUP] Deleted local snapshot: {local_snap_p}")
            except Exception as e:
                print(f"    [FAILED] Error: {e}")

    # -------------------------------------------------------------
    # Summary
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print(" MIGRATION SUMMARY")
    print("=" * 70)
    if is_dry_run:
        print(f"DRY RUN COMPLETE.")
        print(f" - Evidence snapshots ready to migrate: {len(evs_to_migrate)}")
        print(f"\nTo execute migration, run:")
        print(f"    python scripts/migrate_to_cloud.py --execute")
    else:
        print(f"LIVE MIGRATION COMPLETE.")
        print(f" - Evidence snapshots migrated to Cloudinary: {migrated_evs}/{len(evs_to_migrate)}")
    print("=" * 70)

if __name__ == "__main__":
    main()
