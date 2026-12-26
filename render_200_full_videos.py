#!/usr/bin/env python3
"""
Ape With WiFi — 200 Widescreen (16:9, 1280x720) Full Long-Form Video Producer
Produces 200 brand-new 16:9 Widescreen Full Videos (NEVER vertical Shorts!) + 200 Custom 1280x720 Thumbnails:
  - EP11.mp4 .. EP30.mp4   : 20 Mega ~6-Minute Widescreen Anthology Full Episodes (Chapters 11–30)
  - FV031.mp4 .. FV210.mp4 : 180 Standalone ~45-55s 16:9 Widescreen Full Episodes (each with Widescreen End-Screen + Custom Thumbnail)
Total Full Widescreen 16:9 Videos in library (with EP01..EP10) = 210 Full Widescreen Videos!
"""

import os
import sys
import json
import glob
import time
import argparse
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
import cairo

from engine.audio_studio import FPS, build_episode_audio
from engine.branding_and_thumbs import generate_episode_thumbnail
from engine.render_pipeline import _blit_native_scaled_bg, _render_scaled

BASE_DIR = "/home/antigravity/ape-with-wifi"
CHAPTERS_DIR = os.path.join(BASE_DIR, "data", "chapters")
OUT_DIR = os.path.join(BASE_DIR, "output")
SEG_CACHE_DIR = os.path.join(OUT_DIR, ".wide_segments_cache")
EPS_DIR = os.path.join(OUT_DIR, "episodes")
THUMBS_DIR = os.path.join(OUT_DIR, "thumbnails")

WIDTH, HEIGHT = 1280, 720
LW, LH = 1920, 1080


def render_widescreen_segment(beats: list, out_mp4: str, hook_badge: str, palette_name: str, seed: int = 1) -> str:
    """Renders a 1280x720 16:9 widescreen segment with strict concat-compatible H.264/AAC parameters."""
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 35_000:
        return out_mp4

    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    tmp_mp4 = f"{out_mp4}.{os.getpid()}.tmp.mp4"
    tmp_wav = f"{out_mp4}.{os.getpid()}.tmp.wav"

    total_frames, timeline_beats = build_episode_audio(beats, tmp_wav, seed=seed)

    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        f"{WIDTH}x{HEIGHT}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        tmp_wav,
        "-r",
        "24",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "superfast",
        "-crf",
        "24",
        "-profile:v",
        "high",
        "-level",
        "4.0",
        "-video_track_timescale",
        "24000",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-ar",
        "22050",
        "-ac",
        "1",
        "-b:a",
        "128k",
        "-shortest",
        "-movflags",
        "+faststart",
        tmp_mp4,
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, WIDTH, HEIGHT)
    beat_ptr = 0
    n_beats = len(timeline_beats)

    try:
        for f in range(total_frames):
            while beat_ptr < n_beats - 1 and f >= timeline_beats[beat_ptr]["end_frame"]:
                beat_ptr += 1
            active_beat = timeline_beats[beat_ptr]
            cur_time = f / float(FPS)

            ctx = cairo.Context(surface)
            pal_key = active_beat.get("palette", palette_name) or "slate_teal"
            b_badge = active_beat.get("hook_badge", hook_badge)
            _blit_native_scaled_bg(ctx, WIDTH, HEIGHT, LW, LH, pal_key, b_badge)
            ctx.save()
            ctx.scale(WIDTH / float(LW), HEIGHT / float(LH))
            _render_scaled(ctx, LW, LH, active_beat, f, cur_time, b_badge, palette_name, width=WIDTH, height=HEIGHT)
            ctx.restore()

            surface.flush()
            proc.stdin.write(surface.get_data())
        proc.stdin.close()
        stderr_bytes = proc.stderr.read()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg failed ({ret}): {stderr_bytes.decode('utf-8', errors='replace')}")
        os.replace(tmp_mp4, out_mp4)
    finally:
        for tp in (tmp_wav, tmp_mp4):
            if os.path.exists(tp):
                os.remove(tp)
    return out_mp4


def _worker_render_job(job: tuple) -> str:
    job_id, beats, out_mp4, badge, pal, seed = job
    render_widescreen_segment(beats, out_mp4, badge, pal, seed)
    return job_id


def concat_mp4s(segment_paths: list, out_mp4: str):
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 50_000:
        return out_mp4
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    list_file = f"{out_mp4}.{os.getpid()}.concat.txt"
    tmp_out = f"{out_mp4}.{os.getpid()}.tmp.mp4"
    try:
        with open(list_file, "w", encoding="utf-8") as lf:
            for sp in segment_paths:
                lf.write(f"file '{sp}'\n")
        subprocess.check_call(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                list_file,
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                tmp_out,
            ]
        )
        os.replace(tmp_out, out_mp4)
    finally:
        for tp in (list_file, tmp_out):
            if os.path.exists(tp):
                os.remove(tp)
    return out_mp4


def clean_story_beats_for_widescreen(sh: dict, badge: str) -> list:
    pal = sh.get("palette", "slate_teal")
    beats = []
    for idx, b in enumerate(sh["beats"]):
        bc = dict(b)
        bc["hook_badge"] = badge
        bc["palette"] = pal
        if idx == len(sh["beats"]) - 1:
            # Close infinite-loop dangling sentence cleanly for 16:9 Long-Form Widescreen viewing!
            ln = bc["line"].strip()
            for tail in (" while...", " before...", " when...", " against...", " and start...", " would end up...", " which proves...", " you end up...", "..."):
                if ln.endswith(tail):
                    ln = ln[: -len(tail)].strip()
                    break
            if not ln.endswith((".", "!", "?")):
                ln = ln.rstrip(",;:- ") + "."
            bc["line"] = ln
        beats.append(bc)
    return beats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start-chapter", type=int, default=11)
    ap.add_argument("--end-chapter", type=int, default=30)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--assemble-all", action="store_true")
    args = ap.parse_args()

    os.makedirs(SEG_CACHE_DIR, exist_ok=True)
    os.makedirs(EPS_DIR, exist_ok=True)
    os.makedirs(THUMBS_DIR, exist_ok=True)

    t0 = time.time()

    # 1. Ensure shared widescreen end-screen outro card exists
    shared_outro_mp4 = os.path.join(SEG_CACHE_DIR, "shared_standalone_outro.mp4")
    if not os.path.exists(shared_outro_mp4):
        outro_beat = [
            {
                "speaker": "milo",
                "pose": "pointer",
                "expression": "smirk",
                "sfx": "ding",
                "visual": "vs_card",
                "visual_data": {"left": "BRAIN GLITCHES", "right": "SUBSCRIBE FREE", "winner": "right"},
                "hook_badge": "APE WITH WIFI • SUBSCRIBE FOR DAILY EPISODES",
                "palette": "emerald_money",
                "line": "If your caveman brain felt personally attacked, hit subscribe below—zero convenience fees, new animated episodes daily.",
            }
        ]
        render_widescreen_segment(outro_beat, shared_outro_mp4, "APE WITH WIFI", "emerald_money", seed=999)

    # 2. Build render jobs for requested chapter range [start_chapter..end_chapter]
    jobs = []
    for cid in range(args.start_chapter, args.end_chapter + 1):
        ch = json.load(open(os.path.join(CHAPTERS_DIR, f"chapter_{cid:02d}.json")))
        ep = ch["full_episode"]
        ch_title = ch["chapter_title"]

        # Intro segment for Mega Anthology EP{cid:02d}
        intro_mp4 = os.path.join(SEG_CACHE_DIR, f"ch{cid:02d}_intro.mp4")
        intro_beats = []
        for b in ep.get("intro_beats", []):
            bc = dict(b)
            bc["hook_badge"] = f"EPISODE {cid:02d} • {ch_title.upper()}"
            bc["palette"] = "slate_teal"
            intro_beats.append(bc)
        jobs.append((f"ch{cid:02d}_intro", intro_beats, intro_mp4, f"EPISODE {cid:02d}", "slate_teal", cid * 100 + 1))

        # Outro segment for Mega Anthology EP{cid:02d}
        outro_mp4 = os.path.join(SEG_CACHE_DIR, f"ch{cid:02d}_outro.mp4")
        outro_beats = []
        for b in ep.get("outro_beats", []):
            bc = dict(b)
            bc["hook_badge"] = f"EPISODE {cid:02d} FINALE • SUBSCRIBE!"
            bc["palette"] = "emerald_money"
            outro_beats.append(bc)
        jobs.append((f"ch{cid:02d}_outro", outro_beats, outro_mp4, f"EPISODE {cid:02d}", "emerald_money", cid * 100 + 2))

        # 9 Widescreen Story Segments per chapter
        for idx, sh in enumerate(ch["shorts"], start=1):
            sid = sh["id"]
            seg_mp4 = os.path.join(SEG_CACHE_DIR, f"seg_{sid}_16x9.mp4")
            badge = f"APE WITH WIFI • {sh.get('hook_badge', ch_title.upper())}"
            s_beats = clean_story_beats_for_widescreen(sh, badge)
            seed = int("".join(c for c in sid if c.isdigit()) or "1")
            jobs.append((sid, s_beats, seg_mp4, badge, sh.get("palette", "slate_teal"), seed))

    pending = [j for j in jobs if not (os.path.exists(j[2]) and os.path.getsize(j[2]) > 35_000)]
    print(f"Chapters {args.start_chapter}..{args.end_chapter}: {len(pending)}/{len(jobs)} widescreen segments to render across {args.workers} cores...", flush=True)

    done = 0
    if pending:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            futs = {pool.submit(_worker_render_job, j): j[0] for j in pending}
            for fut in as_completed(futs):
                jid = fut.result()
                done += 1
                if done % 8 == 0 or done == len(pending):
                    print(f"  -> Widescreen segments: {done}/{len(pending)} done (latest: {jid}, {round(time.time()-t0, 1)}s)", flush=True)

    c_start = 11 if args.assemble_all else args.start_chapter
    c_end = 30 if args.assemble_all else args.end_chapter
    print(f"Assembling 16:9 Widescreen Full Videos for Chapters {c_start}..{c_end}...", flush=True)
    assembled = 0
    for cid in range(c_start, c_end + 1):
        fv_base = 31 + (cid - 11) * 9
        ch = json.load(open(os.path.join(CHAPTERS_DIR, f"chapter_{cid:02d}.json")))
        ep = ch["full_episode"]
        ep_id = f"EP{cid:02d}"

        seg_list = [os.path.join(SEG_CACHE_DIR, f"ch{cid:02d}_intro.mp4")]
        for sh in ch["shorts"]:
            seg_list.append(os.path.join(SEG_CACHE_DIR, f"seg_{sh['id']}_16x9.mp4"))
        seg_list.append(os.path.join(SEG_CACHE_DIR, f"ch{cid:02d}_outro.mp4"))

        if all(os.path.exists(sp) for sp in seg_list):
            ep_out = os.path.join(EPS_DIR, f"{ep_id}.mp4")
            ep_thumb = os.path.join(THUMBS_DIR, f"{ep_id}_thumb.png")
            concat_mp4s(seg_list, ep_out)
            if not os.path.exists(ep_thumb):
                generate_episode_thumbnail(ep, cid, ep_thumb)
            assembled += 1

        for idx_s, sh in enumerate(ch["shorts"]):
            fv_num = fv_base + idx_s
            fv_id = f"FV{fv_num:03d}"
            fv_out = os.path.join(EPS_DIR, f"{fv_id}.mp4")
            fv_thumb = os.path.join(THUMBS_DIR, f"{fv_id}_thumb.png")
            seg_mp4 = os.path.join(SEG_CACHE_DIR, f"seg_{sh['id']}_16x9.mp4")
            if os.path.exists(seg_mp4):
                concat_mp4s([seg_mp4, shared_outro_mp4], fv_out)
                if not os.path.exists(fv_thumb):
                    clean_title = sh["title"].replace("#shorts", "").replace("#Shorts", "").strip()
                    first_pose = sh["beats"][0].get("pose", "panic")
                    th_meta = {
                        "thumbnail_headline": sh.get("hook_badge", f"EPISODE #{fv_num}"),
                        "thumbnail_sub": clean_title[:28].upper(),
                        "thumbnail_pose": first_pose,
                    }
                    generate_episode_thumbnail(th_meta, fv_num, fv_thumb)
                assembled += 1

    print(f"SUCCESS! Assembled {assembled} 16:9 Widescreen Full Videos + Thumbnails for Chapters {c_start}..{c_end} ({round(time.time()-t0, 1)}s)!", flush=True)


if __name__ == "__main__":
    main()
