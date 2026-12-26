#!/usr/bin/env python3
"""
Ape With WiFi — Idempotent Multi-Threaded Google Drive / Google One 300-Video Library Sync
"""

import os
import re
import glob
import json
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_DIR = "/home/antigravity/ape-with-wifi"
OUT_DIR = os.path.join(BASE_DIR, "output")
STATE_PATH = os.path.join(OUT_DIR, "metadata", "gdrive_sync_state.json")
ROOT_FOLDER_ID = "1a4zzCP4CXPQ7o_rCM5UXnIfzXCgOB8Vd"


def load_state() -> dict:
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"root_id": ROOT_FOLDER_ID, "folders": {}, "files": {}}


def save_state(state: dict):
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATE_PATH)


def gdrive_mkdir(name: str, parent_id: str) -> str:
    cmd = ["gdrive", "mutate", "mkdir", name, "--parent", parent_id]
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()
    m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", out)
    if not m:
        raise RuntimeError(f"Could not parse folder ID from: {out}")
    return m.group(1)


def ensure_folders(state: dict):
    folders = state["folders"]
    root = state["root_id"]

    top_specs = {
        "branding_meta": "00_Channel_Branding_&_Upload_Schedule",
        "all_full_videos": "00_ALL_FULL_VIDEOS_(16x9_Long_Form_HD)",
        "all_full_thumbs": "00_ALL_FULL_VIDEO_THUMBNAILS_(1280x720)",
        "s1": "01_Season_1_Days_01-30_(Videos_001-100)",
        "s2": "02_Season_2_Days_31-60_(Videos_101-200)",
        "s3": "03_Season_3_Days_61-90_(Videos_201-300)",
    }
    for key, title in top_specs.items():
        if key not in folders:
            folders[key] = gdrive_mkdir(title, root)
            save_state(state)

    sub_specs = {
        "s1_shorts": ("s1", "Shorts_S001-S090_(9x16_Full_HD)"),
        "s1_eps": ("s1", "Full_Episodes_EP01-EP10_(16x9_HD)"),
        "s1_thumbs": ("s1", "Thumbnails_EP01-EP10"),
        "s2_shorts": ("s2", "Shorts_S091-S180_(9x16_Full_HD)"),
        "s2_eps": ("s2", "Full_Episodes_EP11-EP20_(16x9_HD)"),
        "s2_thumbs": ("s2", "Thumbnails_EP11-EP20"),
        "s3_shorts": ("s3", "Shorts_S181-S270_(9x16_Full_HD)"),
        "s3_eps": ("s3", "Full_Episodes_EP21-EP30_(16x9_HD)"),
        "s3_thumbs": ("s3", "Thumbnails_EP21-EP30"),
    }
    for key, (parent_key, title) in sub_specs.items():
        if key not in folders:
            folders[key] = gdrive_mkdir(title, folders[parent_key])
            save_state(state)


def upload_one(local_path: str, parent_id: str, existing_id: str = None, force_update: bool = False) -> tuple:
    time.sleep(0.30)
    for attempt in range(6):
        try:
            if existing_id and force_update:
                cmd = ["gdrive", "mutate", "update", existing_id, local_path]
                subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)
                return (local_path, existing_id)
            cmd = ["gdrive", "mutate", "upload", local_path, "--parent", parent_id]
            out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()
            m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", out)
            fid = m.group(1) if m else "uploaded"
            return (local_path, fid)
        except subprocess.CalledProcessError as exc:
            msg = exc.output or str(exc)
            if attempt == 5:
                raise RuntimeError(f"Failed uploading {local_path}: {msg}") from exc
            wait_s = 12.0 * (attempt + 1) if "rateLimitExceeded" in msg or "403" in msg else 2.5 * (attempt + 1)
            time.sleep(wait_s)


def collect_upload_jobs(state: dict, update_metadata: bool = False):
    folders = state["folders"]
    uploaded = state["files"]
    jobs = []

    # Branding & Metadata
    meta_candidates = (
        glob.glob(os.path.join(OUT_DIR, "branding", "*.png"))
        + glob.glob(os.path.join(OUT_DIR, "metadata", "*.csv"))
        + [
            os.path.join(OUT_DIR, "metadata", "catalog.json"),
            os.path.join(BASE_DIR, "README.md"),
            os.path.join(BASE_DIR, "SERIES_BIBLE.md"),
        ]
    )
    for p in sorted(meta_candidates):
        if not os.path.exists(p):
            continue
        rel = os.path.relpath(p, BASE_DIR)
        is_meta = p.endswith((".csv", ".json", ".md"))
        if rel not in uploaded:
            jobs.append((rel, p, folders["branding_meta"], None, False))
        elif is_meta and update_metadata and uploaded[rel] != "uploaded":
            jobs.append((rel, p, folders["branding_meta"], uploaded[rel], True))

    # Shorts S001..S270
    for p in sorted(glob.glob(os.path.join(OUT_DIR, "shorts", "S*.mp4"))):
        rel = os.path.relpath(p, BASE_DIR)
        if rel in uploaded:
            continue
        stem = os.path.splitext(os.path.basename(p))[0]
        num = int(re.sub(r"\D", "", stem))
        if num <= 90:
            dest = folders["s1_shorts"]
        elif num <= 180:
            dest = folders["s2_shorts"]
        else:
            dest = folders["s3_shorts"]
        jobs.append((rel, p, dest, None, False))

    # Full Episodes EP01..EP210 -> placed directly into top-level ALL_FULL_VIDEOS folder!
    for p in sorted(glob.glob(os.path.join(OUT_DIR, "episodes", "*.mp4"))):
        rel = os.path.relpath(p, BASE_DIR)
        if rel in uploaded:
            continue
        dest = folders["all_full_videos"]
        jobs.append((rel, p, dest, None, False))

    # Thumbnails -> placed into ALL_FULL_VIDEO_THUMBNAILS folder!
    for p in sorted(glob.glob(os.path.join(OUT_DIR, "thumbnails", "*_thumb.png"))):
        rel = os.path.relpath(p, BASE_DIR)
        if rel in uploaded:
            continue
        dest = folders["all_full_thumbs"]
        jobs.append((rel, p, dest, None, False))

    return jobs


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--update-meta", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    state = load_state()
    print("Ensuring Google Drive 300-Video folder hierarchy...", flush=True)
    ensure_folders(state)
    jobs = collect_upload_jobs(state, update_metadata=args.update_meta)
    print(f"Found {len(jobs)} files to sync to Google Drive (already synced: {len(state['files'])})...", flush=True)

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(upload_one, local_p, parent_id, ex_id, force_upd): rel
            for (rel, local_p, parent_id, ex_id, force_upd) in jobs
        }
        for fut in as_completed(futs):
            rel = futs[fut]
            _, fid = fut.result()
            state["files"][rel] = fid
            done += 1
            if done % 15 == 0 or done == len(jobs):
                save_state(state)
                print(f"  -> Google Drive upload: {done}/{len(jobs)} complete ({round(time.time()-t0, 1)}s)", flush=True)

    save_state(state)
    print(f"Google Drive sync complete! Total files in Drive folder {ROOT_FOLDER_ID}: {len(state['files'])}", flush=True)


if __name__ == "__main__":
    main()
