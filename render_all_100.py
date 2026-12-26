#!/usr/bin/env python3
"""
Ape With WiFi — Master 100-Video Batch Producer & 30-Day YouTube Monetization Packager
Renders:
  - Channel Avatar (800x800) & YouTube Banner (2560x1440)
  - 90 Vertical Animated Shorts (9:16 HD MP4s: S001.mp4 .. S090.mp4)
  - 10 Widescreen Full Anthology Episodes (16:9 HD MP4s: EP01.mp4 .. EP10.mp4)
  - 10 High-CTR Custom YouTube Thumbnails (1280x720 PNGs: EP01_thumb.png .. EP10_thumb.png)
  - Complete 30-Day Upload Schedule CSV & Interactive Studio Catalog JSON
"""

import os
import sys
import csv
import glob
import json
import time
import argparse
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

from engine.branding_and_thumbs import generate_channel_branding
from engine.render_pipeline import render_single_short_task, render_full_episode_task

BASE_DIR = "/home/antigravity/ape-with-wifi"
CHAPTERS_DIR = os.path.join(BASE_DIR, "data", "chapters")
OUT_DIR = os.path.join(BASE_DIR, "output")


def probe_mp4(path: str) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration,size:stream=codec_name,width,height",
        "-of",
        "json",
        path,
    ]
    out = subprocess.check_output(cmd, text=True)
    info = json.loads(out)
    dur = round(float(info["format"]["duration"]), 2)
    size_mb = round(int(info["format"]["size"]) / (1024 * 1024), 2)
    vstream = next(s for s in info["streams"] if "width" in s)
    astream = next((s for s in info["streams"] if s.get("codec_name") == "aac"), None)
    return {
        "duration_sec": dur,
        "size_mb": size_mb,
        "width": vstream["width"],
        "height": vstream["height"],
        "has_audio": astream is not None,
    }


def load_all_chapters(expected_count: int = None):
    paths = sorted(glob.glob(os.path.join(CHAPTERS_DIR, "chapter_*.json")))
    if expected_count and len(paths) != expected_count:
        raise RuntimeError(f"Expected {expected_count} chapter JSON files, found {len(paths)}: {paths}")
    chapters = []
    for p in paths:
        with open(p, "r", encoding="utf-8") as f:
            chapters.append(json.load(f))
    chapters.sort(key=lambda c: c["chapter_id"])
    return chapters


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--short-width", type=int, default=1080)
    parser.add_argument("--short-height", type=int, default=1920)
    parser.add_argument("--ep-width", type=int, default=1280)
    parser.add_argument("--ep-height", type=int, default=720)
    args = parser.parse_args()

    t_start = time.time()
    chapters = load_all_chapters()
    all_shorts = [sh for ch in chapters for sh in ch["shorts"]]
    print(f"[1/5] Loaded {len(chapters)} chapters ({len(all_shorts)} Shorts + {len(chapters)} Full Episodes = {len(all_shorts) + len(chapters)} total videos).")

    branding_dir = os.path.join(OUT_DIR, "branding")
    shorts_dir = os.path.join(OUT_DIR, "shorts")
    eps_dir = os.path.join(OUT_DIR, "episodes")
    thumbs_dir = os.path.join(OUT_DIR, "thumbnails")
    meta_dir = os.path.join(OUT_DIR, "metadata")
    for d in (branding_dir, shorts_dir, eps_dir, thumbs_dir, meta_dir):
        os.makedirs(d, exist_ok=True)

    av_path, ban_path = generate_channel_branding(branding_dir)
    print(f"[2/5] Generated Channel Branding: {av_path}, {ban_path}")

    print(f"[3/5] Rendering 90 Vertical Shorts ({args.short_width}x{args.short_height}) across {args.workers} workers...")
    done_shorts = 0
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(render_single_short_task, sh, shorts_dir, args.short_width, args.short_height): sh["id"]
            for sh in all_shorts
        }
        for fut in as_completed(futs):
            sid = futs[fut]
            res = fut.result()
            done_shorts += 1
            if done_shorts % 5 == 0 or done_shorts == len(all_shorts):
                elapsed = round(time.time() - t_start, 1)
                print(f"   -> Shorts progress: {done_shorts}/{len(all_shorts)} complete (latest: {sid}, {elapsed}s elapsed)", flush=True)

    print(f"[4/5] Rendering 10 Widescreen Full Episodes ({args.ep_width}x{args.ep_height}) + 10 Thumbnails across {args.workers} workers...")
    done_eps = 0
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = {
            pool.submit(render_full_episode_task, ch, eps_dir, thumbs_dir, args.ep_width, args.ep_height): ch["chapter_id"]
            for ch in chapters
        }
        for fut in as_completed(futs):
            cid = futs[fut]
            res = fut.result()
            done_eps += 1
            elapsed = round(time.time() - t_start, 1)
            print(f"   -> Full Episodes progress: {done_eps}/{len(chapters)} complete (EP{cid:02d}, {elapsed}s elapsed)", flush=True)

    print("[5/5] Verifying all 100 MP4 files via ffprobe and exporting 30-Day Monetization Schedule...")
    schedule_rows = []
    catalog = {
        "channel": {
            "name": "Ape With WiFi",
            "handle": "@ApeWithWiFi",
            "tagline": "300,000-year-old cave brain. 5G problems.",
            "avatar": "output/branding/channel_avatar_800x800.png",
            "banner": "output/branding/channel_banner_2560x1440.png",
        },
        "stats": {},
        "episodes": [],
        "shorts": [],
    }

    total_duration_sec = 0.0
    total_size_mb = 0.0

    for ch in chapters:
        cid = ch["chapter_id"]
        ep = ch["full_episode"]
        ep_id = ep.get("ep_id", f"EP{cid:02d}")
        ep_mp4 = os.path.join(eps_dir, f"{ep_id}.mp4")
        ep_thumb = f"output/thumbnails/{ep_id}_thumb.png"
        pinfo = probe_mp4(ep_mp4)
        assert pinfo["has_audio"] and pinfo["duration_sec"] > 60.0, f"Invalid Full Episode {ep_id}: {pinfo}"
        total_duration_sec += pinfo["duration_sec"]
        total_size_mb += pinfo["size_mb"]

        ep_day = cid * 3  # Day 3, 6, 9, ..., 30
        ep_record = {
            "id": ep_id,
            "chapter_id": cid,
            "chapter_title": ch["chapter_title"],
            "day": ep_day,
            "slot": "17:00 EST",
            "type": "FULL_EPISODE",
            "title": ep["youtube_title"],
            "description": ep.get("description", ""),
            "tags": ep.get("tags", []),
            "video_rel_path": f"output/episodes/{ep_id}.mp4",
            "thumbnail_rel_path": ep_thumb,
            **pinfo,
        }
        catalog["episodes"].append(ep_record)

        for sh in ch["shorts"]:
            sid = sh["id"]
            sh_mp4 = os.path.join(shorts_dir, f"{sid}.mp4")
            sinfo = probe_mp4(sh_mp4)
            assert sinfo["has_audio"] and sinfo["duration_sec"] > 15.0, f"Invalid Short {sid}: {sinfo}"
            total_duration_sec += sinfo["duration_sec"]
            total_size_mb += sinfo["size_mb"]

            sh_record = {
                "id": sid,
                "chapter_id": cid,
                "chapter_title": ch["chapter_title"],
                "related_episode": ep_id,
                "day": sh["day"],
                "slot": sh["slot"],
                "type": "SHORT",
                "hook_badge": sh.get("hook_badge", ""),
                "palette": sh.get("palette", "slate_teal"),
                "title": sh["title"],
                "description": sh.get("description", ""),
                "pinned_comment": sh.get("pinned_comment", ""),
                "tags": sh.get("tags", []),
                "beats_count": len(sh["beats"]),
                "script_preview": " ".join(b["line"] for b in sh["beats"]),
                "video_rel_path": f"output/shorts/{sid}.mp4",
                **sinfo,
            }
            catalog["shorts"].append(sh_record)
            schedule_rows.append(
                {
                    "Day": sh["day"],
                    "Upload_Time_EST": sh["slot"],
                    "Format": "SHORT (9:16)",
                    "Video_ID": sid,
                    "File": f"output/shorts/{sid}.mp4",
                    "Thumbnail": "(Auto Shorts Frame)",
                    "Link_Related_Video_To": ep_id,
                    "YouTube_Title": sh["title"],
                    "Pinned_Comment": sh.get("pinned_comment", ""),
                    "Description": sh.get("description", ""),
                    "Tags": ", ".join(sh.get("tags", [])),
                    "Duration_Sec": sinfo["duration_sec"],
                }
            )

        season_num = ((cid - 1) // 10) + 1
        schedule_rows.append(
            {
                "Day": ep_day,
                "Upload_Time_EST": "17:00 EST",
                "Format": "FULL EPISODE (16:9)",
                "Video_ID": ep_id,
                "File": f"output/episodes/{ep_id}.mp4",
                "Thumbnail": ep_thumb,
                "Link_Related_Video_To": f"Playlist: Ape With WiFi Season {season_num}",
                "YouTube_Title": ep["youtube_title"],
                "Pinned_Comment": f"Which of the 9 {ch['chapter_title'].lower()} got you the worst? Drop your story below!",
                "Description": ep.get("description", ""),
                "Tags": ", ".join(ep.get("tags", [])),
                "Duration_Sec": pinfo["duration_sec"],
            }
        )

    schedule_rows.sort(key=lambda r: (int(r["Day"]), r["Upload_Time_EST"]))

    for csv_name in ("90_day_upload_schedule.csv", "30_day_upload_schedule.csv"):
        csv_path = os.path.join(meta_dir, csv_name)
        with open(csv_path, "w", newline="", encoding="utf-8") as cf:
            writer = csv.DictWriter(cf, fieldnames=list(schedule_rows[0].keys()))
            writer.writeheader()
            writer.writerows(schedule_rows)

    total_vids = len(catalog["shorts"]) + len(catalog["episodes"])
    catalog["stats"] = {
        "total_videos": total_vids,
        "shorts_count": len(catalog["shorts"]),
        "episodes_count": len(catalog["episodes"]),
        "total_days": len(chapters) * 3,
        "seasons_count": max(1, len(chapters) // 10),
        "total_runtime_minutes": round(total_duration_sec / 60.0, 1),
        "total_size_mb": round(total_size_mb, 1),
        "render_wall_time_sec": round(time.time() - t_start, 1),
    }

    json_path = os.path.join(meta_dir, "catalog.json")
    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump(catalog, jf, indent=2)

    print("====================================================")
    print(f"ALL {total_vids} VIDEOS RENDERED & VERIFIED SUCCESSFULLY!")
    print(json.dumps(catalog["stats"], indent=2))
    print("====================================================")


if __name__ == "__main__":
    main()
