"""
Ape With WiFi — Multiprocess Zero-Disk-Overhead Cairo -> FFmpeg H.264/AAC MP4 Render Pipeline
"""

import os
import time
import json
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
import cairo

from engine.audio_studio import FPS, build_episode_audio
from engine.character_and_props import render_scene_frame
from engine.branding_and_thumbs import generate_channel_branding, generate_episode_thumbnail


def render_beats_to_mp4(
    beats: list,
    mp4_out_path: str,
    width: int,
    height: int,
    hook_badge: str,
    palette_name: str,
    seed: int = 1,
    logical_w: int = None,
    logical_h: int = None,
) -> dict:
    """
    Synthesizes multi-character voiceover + lip-sync + foley SFX + backing groove,
    then pipes 24fps PyCairo BGRA frames straight into FFmpeg libx264 + AAC.
    """
    t0 = time.time()
    os.makedirs(os.path.dirname(mp4_out_path), exist_ok=True)
    tmp_wav = mp4_out_path.replace(".mp4", "_temp.wav")

    total_frames, timeline_beats = build_episode_audio(beats, tmp_wav, seed=seed)

    lw = logical_w or width
    lh = logical_h or height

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
        f"{width}x{height}",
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
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-shortest",
        "-movflags",
        "+faststart",
        mp4_out_path,
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)

    beat_ptr = 0
    n_beats = len(timeline_beats)

    try:
        for f in range(total_frames):
            while beat_ptr < n_beats - 1 and f >= timeline_beats[beat_ptr]["end_frame"]:
                beat_ptr += 1
            active_beat = timeline_beats[beat_ptr]
            cur_time = f / float(FPS)

            if lw != width or lh != height:
                ctx = cairo.Context(surface)
                pal_key = active_beat.get("palette", palette_name) or "slate_teal"
                b_badge = active_beat.get("hook_badge", hook_badge)
                _blit_native_scaled_bg(ctx, width, height, lw, lh, pal_key, b_badge)
                ctx.save()
                ctx.scale(width / float(lw), height / float(lh))
                _render_scaled(ctx, lw, lh, active_beat, f, cur_time, b_badge, palette_name, width=width, height=height)
                ctx.restore()
            else:
                render_scene_frame(
                    surface,
                    width,
                    height,
                    active_beat,
                    f,
                    cur_time,
                    active_beat.get("hook_badge", hook_badge),
                    palette_name,
                )
            surface.flush()
            proc.stdin.write(surface.get_data())
        proc.stdin.close()
        stderr_bytes = proc.stderr.read()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg failed ({ret}): {stderr_bytes.decode('utf-8', errors='replace')}")
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

    elapsed = round(time.time() - t0, 2)
    dur_sec = round(total_frames / float(FPS), 2)
    size_mb = round(os.path.getsize(mp4_out_path) / (1024 * 1024), 2)
    return {
        "path": mp4_out_path,
        "duration_sec": dur_sec,
        "frames": total_frames,
        "size_mb": size_mb,
        "render_sec": elapsed,
    }


_SCALED_BG_CACHE = {}


def _blit_native_scaled_bg(ctx, width, height, lw, lh, pal_key, hook_badge):
    from engine.character_and_props import draw_background
    badge_txt = (hook_badge or "APE WITH WIFI").upper()
    key = (width, height, lw, lh, pal_key, badge_txt)
    nsurf = _SCALED_BG_CACHE.get(key)
    if nsurf is None:
        if len(_SCALED_BG_CACHE) > 20:
            _SCALED_BG_CACHE.clear()
        nsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        nctx = cairo.Context(nsurf)
        nctx.scale(width / float(lw), height / float(lh))
        draw_background(nctx, lw, lh, pal_key, badge_txt, 0)
        _SCALED_BG_CACHE[key] = nsurf
    ctx.set_source_surface(nsurf, 0, 0)
    ctx.paint()


def _render_scaled(ctx, lw, lh, active_beat, f, cur_time, hook_badge, palette_name, width=None, height=None):
    from engine.character_and_props import (
        PALETTES,
        draw_background,
        draw_visual_gag,
        draw_character,
        draw_kinetic_captions,
    )

    pal_key = active_beat.get("palette", palette_name) or "slate_teal"
    pal = PALETTES.get(pal_key, PALETTES["slate_teal"])
    if width is None:
        draw_background(ctx, lw, lh, pal_key, hook_badge, f)

    beat_local = max(0, f - active_beat["start_frame"])
    visemes = active_beat["visemes"]
    energies = active_beat["energies"]
    v_idx = min(len(visemes) - 1, beat_local)
    viseme = visemes[v_idx]
    energy = energies[v_idx]

    if lh > lw:
        draw_visual_gag(
            ctx, 76, 210, lw - 152, 530,
            active_beat.get("visual", "title_card"),
            active_beat.get("visual_data", {}),
            pal_key, f, beat_local,
        )
        draw_character(
            ctx, lw * 0.50, 1175, 1.95,
            active_beat.get("speaker", "milo"),
            active_beat.get("pose", "pointer"),
            active_beat.get("expression", "deadpan"),
            viseme, energy, f, beat_local, pal["accent"],
        )
    else:
        draw_character(
            ctx, 435, 585, 1.78,
            active_beat.get("speaker", "milo"),
            active_beat.get("pose", "pointer"),
            active_beat.get("expression", "deadpan"),
            viseme, energy, f, beat_local, pal["accent"],
        )
        draw_visual_gag(
            ctx, 800, 150, 1030, 670,
            active_beat.get("visual", "title_card"),
            active_beat.get("visual_data", {}),
            pal_key, f, beat_local,
        )
    draw_kinetic_captions(ctx, lw, lh, active_beat.get("words", []), cur_time, pal["accent"], pal["accent2"])


def render_single_short_task(short_obj: dict, out_dir: str, width: int = 1080, height: int = 1920) -> dict:
    sid = short_obj["id"]
    out_mp4 = os.path.join(out_dir, f"{sid}.mp4")
    seed = int("".join(ch for ch in sid if ch.isdigit()) or "1")
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 50_000:
        # Already rendered cleanly — probe duration quickly
        return {"id": sid, "path": out_mp4, "cached": True}
    res = render_beats_to_mp4(
        beats=short_obj["beats"],
        mp4_out_path=out_mp4,
        width=width,
        height=height,
        hook_badge=short_obj.get("hook_badge", f"APE WITH WIFI • {sid}"),
        palette_name=short_obj.get("palette", "slate_teal"),
        seed=seed,
        logical_w=1080,
        logical_h=1920,
    )
    res["id"] = sid
    res["title"] = short_obj["title"]
    return res


def build_full_episode_beats(chapter_obj: dict) -> list:
    """
    Assembles a full ~5.5-6.5 minute 16:9 Widescreen Anthology Episode:
      Host Intro + All 9 Chapter Segments (with dynamic chapter badge updates!) + Host Outro!
    """
    ep = chapter_obj["full_episode"]
    ch_id = chapter_obj["chapter_id"]
    ch_title = chapter_obj["chapter_title"]
    combined = []

    for b in ep.get("intro_beats", []):
        bc = dict(b)
        bc["hook_badge"] = f"EPISODE {ch_id:02d} • {ch_title.upper()}"
        bc["palette"] = "slate_teal"
        combined.append(bc)

    for idx, sh in enumerate(chapter_obj["shorts"], start=1):
        pal = sh.get("palette", "slate_teal")
        badge = f"PART {idx}/9 • {sh.get('hook_badge', ch_title)}"
        for b_i, b in enumerate(sh["beats"]):
            bc = dict(b)
            bc["hook_badge"] = badge
            bc["palette"] = pal
            # Trim infinite-loop dangling tail on the final beat of each chapter segment inside long-form compilation!
            if b_i == len(sh["beats"]) - 1:
                ln = bc["line"].strip()
                # Make sure sentence lands cleanly with punctuation in compilation mode
                if not ln.endswith((".", "!", "?")):
                    bc["line"] = ln.rstrip(",;:- ") + "."
            combined.append(bc)

    for b in ep.get("outro_beats", []):
        bc = dict(b)
        bc["hook_badge"] = f"EPISODE {ch_id:02d} FINALE • SUBSCRIBE!"
        bc["palette"] = "emerald_money"
        combined.append(bc)

    return combined


def render_full_episode_task(chapter_obj: dict, ep_dir: str, thumb_dir: str, width: int = 1280, height: int = 720) -> dict:
    ch_id = chapter_obj["chapter_id"]
    ep = chapter_obj["full_episode"]
    ep_id = ep.get("ep_id", f"EP{ch_id:02d}")
    out_mp4 = os.path.join(ep_dir, f"{ep_id}.mp4")
    thumb_png = os.path.join(thumb_dir, f"{ep_id}_thumb.png")

    generate_episode_thumbnail(ep, ch_id, thumb_png)

    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 250_000:
        return {"id": ep_id, "path": out_mp4, "thumb": thumb_png, "cached": True}

    beats = build_full_episode_beats(chapter_obj)
    res = render_beats_to_mp4(
        beats=beats,
        mp4_out_path=out_mp4,
        width=width,
        height=height,
        hook_badge=f"EPISODE {ch_id:02d}",
        palette_name="slate_teal",
        seed=ch_id * 100,
        logical_w=1920,
        logical_h=1080,
    )
    res["id"] = ep_id
    res["title"] = ep["youtube_title"]
    res["thumb"] = thumb_png
    return res
