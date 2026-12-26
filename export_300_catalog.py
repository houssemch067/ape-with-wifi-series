#!/usr/bin/env python3
"""
Exports full 300-Video catalog.json and 90_day_upload_schedule.csv covering:
  - 210 Full 16:9 Widescreen Long-Form Videos (EP01..EP30 ~6-min Mega Anthologies + FV031..FV210 Standalone 16:9 Widescreen Episodes)
  - 90 Full HD 9:16 Vertical Shorts (S001..S090)
"""

import os
import csv
import glob
import json
import subprocess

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
    info = json.loads(subprocess.check_output(cmd, text=True))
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


def main():
    chapters = [
        json.load(open(os.path.join(CHAPTERS_DIR, f"chapter_{i:02d}.json")))
        for i in range(1, 31)
    ]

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
    schedule_rows = []
    total_dur = 0.0
    total_mb = 0.0

    # 1. All 30 Mega ~6-Minute 16:9 Widescreen Anthology Full Episodes (EP01..EP30)
    for ch in chapters:
        cid = ch["chapter_id"]
        ep = ch["full_episode"]
        ep_id = f"EP{cid:02d}"
        ep_mp4 = os.path.join(OUT_DIR, "episodes", f"{ep_id}.mp4")
        pinfo = probe_mp4(ep_mp4)
        assert pinfo["has_audio"] and pinfo["width"] == 1280, f"Bad episode {ep_id}: {pinfo}"
        total_dur += pinfo["duration_sec"]
        total_mb += pinfo["size_mb"]

        ep_day = cid * 3
        ep_thumb = f"output/thumbnails/{ep_id}_thumb.png"
        rec = {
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
        catalog["episodes"].append(rec)
        schedule_rows.append(
            {
                "Day": ep_day,
                "Upload_Time_EST": "17:00 EST",
                "Format": "FULL EPISODE 16:9 (~6m Compilation)",
                "Video_ID": ep_id,
                "File": f"output/episodes/{ep_id}.mp4",
                "Thumbnail": ep_thumb,
                "YouTube_Title": ep["youtube_title"],
                "Pinned_Comment": f"Which of the 9 {ch['chapter_title'].lower()} got you the worst? Drop your story below!",
                "Description": ep.get("description", ""),
                "Tags": ", ".join(ep.get("tags", [])),
                "Duration_Sec": pinfo["duration_sec"],
            }
        )

    # 2. 180 Standalone 16:9 Widescreen Full Videos (FV031..FV210, Days 31..90)
    fv_num = 31
    for cid in range(11, 31):
        ch = chapters[cid - 1]
        for sh in ch["shorts"]:
            fv_id = f"FV{fv_num:03d}"
            fv_mp4 = os.path.join(OUT_DIR, "episodes", f"{fv_id}.mp4")
            pinfo = probe_mp4(fv_mp4)
            assert pinfo["has_audio"] and pinfo["width"] == 1280, f"Bad full video {fv_id}: {pinfo}"
            total_dur += pinfo["duration_sec"]
            total_mb += pinfo["size_mb"]

            clean_title = sh["title"].replace("#shorts", "").replace("#Shorts", "").strip()
            clean_desc = sh.get("description", "").replace("#shorts", "").replace("#Shorts", "").strip()
            fv_thumb = f"output/thumbnails/{fv_id}_thumb.png"
            rec = {
                "id": fv_id,
                "chapter_id": cid,
                "chapter_title": ch["chapter_title"],
                "day": sh["day"],
                "slot": sh["slot"],
                "type": "FULL_EPISODE",
                "title": f"{clean_title} (Animated)",
                "description": clean_desc,
                "pinned_comment": sh.get("pinned_comment", ""),
                "tags": [t for t in sh.get("tags", []) if t.lower() != "shorts"] + ["ape with wifi", "animated comedy"],
                "script_preview": " ".join(b["line"] for b in sh["beats"]),
                "video_rel_path": f"output/episodes/{fv_id}.mp4",
                "thumbnail_rel_path": fv_thumb,
                **pinfo,
            }
            catalog["episodes"].append(rec)
            schedule_rows.append(
                {
                    "Day": sh["day"],
                    "Upload_Time_EST": sh["slot"],
                    "Format": "FULL VIDEO 16:9 (Standalone Episode)",
                    "Video_ID": fv_id,
                    "File": f"output/episodes/{fv_id}.mp4",
                    "Thumbnail": fv_thumb,
                    "YouTube_Title": rec["title"],
                    "Pinned_Comment": rec["pinned_comment"],
                    "Description": rec["description"],
                    "Tags": ", ".join(rec["tags"]),
                    "Duration_Sec": pinfo["duration_sec"],
                }
            )
            fv_num += 1

    # 3. 90 Season 1 Vertical Full HD Shorts (S001..S090, Days 1..30)
    for cid in range(1, 11):
        ch = chapters[cid - 1]
        for sh in ch["shorts"]:
            sid = sh["id"]
            sh_mp4 = os.path.join(OUT_DIR, "shorts", f"{sid}.mp4")
            pinfo = probe_mp4(sh_mp4)
            total_dur += pinfo["duration_sec"]
            total_mb += pinfo["size_mb"]
            rec = {
                "id": sid,
                "chapter_id": cid,
                "chapter_title": ch["chapter_title"],
                "related_episode": f"EP{cid:02d}",
                "day": sh["day"],
                "slot": sh["slot"],
                "type": "SHORT",
                "hook_badge": sh.get("hook_badge", ""),
                "palette": sh.get("palette", "slate_teal"),
                "title": sh["title"],
                "description": sh.get("description", ""),
                "pinned_comment": sh.get("pinned_comment", ""),
                "tags": sh.get("tags", []),
                "script_preview": " ".join(b["line"] for b in sh["beats"]),
                "video_rel_path": f"output/shorts/{sid}.mp4",
                **pinfo,
            }
            catalog["shorts"].append(rec)
            schedule_rows.append(
                {
                    "Day": sh["day"],
                    "Upload_Time_EST": sh["slot"],
                    "Format": "SHORT 9:16",
                    "Video_ID": sid,
                    "File": f"output/shorts/{sid}.mp4",
                    "Thumbnail": "(Auto Shorts Frame)",
                    "YouTube_Title": sh["title"],
                    "Pinned_Comment": sh.get("pinned_comment", ""),
                    "Description": sh.get("description", ""),
                    "Tags": ", ".join(sh.get("tags", [])),
                    "Duration_Sec": pinfo["duration_sec"],
                }
            )

    schedule_rows.sort(key=lambda r: (int(r["Day"]), r["Upload_Time_EST"]))
    meta_dir = os.path.join(OUT_DIR, "metadata")
    for csv_name in ("90_day_upload_schedule.csv", "30_day_upload_schedule.csv"):
        with open(os.path.join(meta_dir, csv_name), "w", newline="", encoding="utf-8") as cf:
            writer = csv.DictWriter(cf, fieldnames=list(schedule_rows[0].keys()))
            writer.writeheader()
            writer.writerows(schedule_rows)

    catalog["stats"] = {
        "total_videos": len(catalog["episodes"]) + len(catalog["shorts"]),
        "full_widescreen_videos_count": len(catalog["episodes"]),
        "episodes_count": len(catalog["episodes"]),
        "shorts_count": len(catalog["shorts"]),
        "total_days": 90,
        "seasons_count": 3,
        "total_runtime_minutes": round(total_dur / 60.0, 1),
        "total_size_mb": round(total_mb, 1),
    }
    with open(os.path.join(meta_dir, "catalog.json"), "w", encoding="utf-8") as jf:
        json.dump(catalog, jf, indent=2)

    print("EXPORTED 300-VIDEO CATALOG & 90-DAY SCHEDULE:")
    print(json.dumps(catalog["stats"], indent=2))


if __name__ == "__main__":
    main()
