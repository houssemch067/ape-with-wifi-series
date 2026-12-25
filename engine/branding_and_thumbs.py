"""
Ape With WiFi — YouTube Channel Branding Kit & High-CTR 16:9 Thumbnail Generator
"""

import os
import math
import cairo
from engine.character_and_props import (
    PALETTES,
    rounded_rect,
    draw_outlined_text,
    draw_character,
    fit_and_wrap_text,
)


def generate_channel_branding(out_dir: str):
    os.makedirs(out_dir, exist_ok=True)

    # 1. Channel Avatar (800x800)
    av_w, av_h = 800, 800
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, av_w, av_h)
    ctx = cairo.Context(surf)
    grad = cairo.LinearGradient(0, 0, av_w, av_h)
    grad.add_color_stop_rgb(0.0, 0.07, 0.13, 0.18)
    grad.add_color_stop_rgb(1.0, 0.03, 0.06, 0.09)
    ctx.rectangle(0, 0, av_w, av_h)
    ctx.set_source(grad)
    ctx.fill()

    # Glowing teal ring
    ctx.arc(400, 400, 366, 0, 2 * math.pi)
    ctx.set_source_rgb(0.18, 0.88, 0.78)
    ctx.set_line_width(18.0)
    ctx.stroke()

    # WiFi signal arcs radiating above Milo's head!
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for idx, rad in enumerate((75, 120, 165)):
        ctx.arc(400, 215, rad, -math.pi * 0.76, -math.pi * 0.24)
        ctx.set_source_rgb(*( (1.0, 0.82, 0.24) if idx == 2 else (0.18, 0.88, 0.78) ))
        ctx.set_line_width(14.0)
        ctx.stroke()

    draw_character(
        ctx,
        cx=400,
        cy=535,
        scale=2.25,
        speaker="milo",
        pose="smug_glasses",
        expression="smirk",
        viseme=2,
        energy=0.4,
        frame_idx=4,
        beat_local_frame=12,
    )
    av_path = os.path.join(out_dir, "channel_avatar_800x800.png")
    surf.write_to_png(av_path)

    # 2. YouTube Channel Banner (2560x1440, safe zone centered 1546x423)
    bw, bh = 2560, 1440
    bsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    bctx = cairo.Context(bsurf)
    bgrad = cairo.LinearGradient(0, 0, bw, bh)
    bgrad.add_color_stop_rgb(0.0, 0.05, 0.09, 0.14)
    bgrad.add_color_stop_rgb(0.5, 0.09, 0.06, 0.15)
    bgrad.add_color_stop_rgb(1.0, 0.04, 0.08, 0.11)
    bctx.rectangle(0, 0, bw, bh)
    bctx.set_source(bgrad)
    bctx.fill()

    # Safe zone subtle glowing frame (y: 508..931, x: 507..2053)
    rounded_rect(bctx, 490, 495, 1580, 450, 36)
    bctx.set_source_rgba(0.08, 0.12, 0.18, 0.85)
    bctx.fill_preserve()
    bctx.set_source_rgba(0.18, 0.88, 0.78, 0.65)
    bctx.set_line_width(6.0)
    bctx.stroke()

    # Characters flanking the banner safe zone with generous center breathing room!
    draw_character(bctx, 615, 765, 1.02, "milo", "pointer", "smirk", 2, 0.2, 6, 12)
    draw_character(bctx, 805, 780, 0.86, "grug", "caveman_buttons", "manic", 1, 0.4, 8, 12)
    draw_character(bctx, 1765, 780, 0.86, "chloe", "skeptic_arms", "deadpan", 0, 0.1, 10, 12)
    draw_character(bctx, 1950, 765, 1.00, "chadwick", "smug_glasses", "smirk", 4, 0.2, 12, 12)

    draw_outlined_text(bctx, "APE WITH WIFI", 1285, 650, 78, fill_rgb=(1.0, 0.84, 0.24), stroke_w=13.0)
    draw_outlined_text(
        bctx,
        "300,000-YEAR-OLD CAVE BRAIN • 5G PROBLEMS",
        1285,
        742,
        24,
        fill_rgb=(0.22, 0.92, 0.82),
        stroke_w=5.5,
    )
    draw_outlined_text(
        bctx,
        "NEW ANIMATED COMEDY DAILY • SUBSCRIBE FOR SURVIVAL",
        1285,
        804,
        20,
        fill_rgb=(0.94, 0.96, 1.0),
        stroke_w=4.5,
    )
    ban_path = os.path.join(out_dir, "channel_banner_2560x1440.png")
    bsurf.write_to_png(ban_path)
    return av_path, ban_path


def generate_episode_thumbnail(ep_meta: dict, chapter_id: int, out_path: str):
    """Generates a punchy high-CTR 1280x720 YouTube thumbnail."""
    w, h = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)

    pal_keys = ["crimson_alert", "violet_brain", "amber_gold", "emerald_money", "cobalt_tech"]
    pal = PALETTES[pal_keys[(chapter_id - 1) % len(pal_keys)]]

    grad = cairo.LinearGradient(0, 0, w, h)
    grad.add_color_stop_rgb(0.0, pal["bg_top"][0] * 1.4, pal["bg_top"][1] * 1.4, pal["bg_top"][2] * 1.4)
    grad.add_color_stop_rgb(1.0, *pal["bg_bot"])
    ctx.rectangle(0, 0, w, h)
    ctx.set_source(grad)
    ctx.fill()

    # Comic sunburst rays behind character on right
    cx_ray, cy_ray = 955, 395
    for i in range(16):
        a1 = (i / 16.0) * 2 * math.pi
        a2 = a1 + (2 * math.pi / 32.0)
        ctx.new_path()
        ctx.move_to(cx_ray, cy_ray)
        ctx.line_to(cx_ray + math.cos(a1) * 900, cy_ray + math.sin(a1) * 900)
        ctx.line_to(cx_ray + math.cos(a2) * 900, cy_ray + math.sin(a2) * 900)
        ctx.close_path()
        ctx.set_source_rgba(pal["accent"][0], pal["accent"][1], pal["accent"][2], 0.08)
        ctx.fill()

    # Episode Pill Badge top-left
    rounded_rect(ctx, 54, 46, 310, 62, 31)
    ctx.set_source_rgb(*pal["accent"])
    ctx.fill_preserve()
    ctx.set_source_rgb(0.04, 0.05, 0.07)
    ctx.set_line_width(6.0)
    ctx.stroke()
    draw_outlined_text(ctx, f"FULL EPISODE #{chapter_id:02d}", 209, 77, 29, fill_rgb=(1, 1, 1), stroke_w=5.5)

    # Big Impact Headline on Left
    headline = str(ep_meta.get("thumbnail_headline", "BRAIN GLITCH?!")).upper()
    sub = str(ep_meta.get("thumbnail_sub", "9 THINGS RUINING YOUR LIFE")).upper()
    h_lines = fit_and_wrap_text(ctx, headline, 670, 88, max_lines=3)
    for li, ln in enumerate(h_lines):
        draw_outlined_text(
            ctx,
            ln,
            62,
            235 + li * 98,
            88,
            fill_rgb=(1.0, 0.88, 0.20),
            stroke_w=16.0,
            align="left",
        )

    # High-contrast red/accent sub-banner
    sub_y = 245 + len(h_lines) * 98 + 26
    rounded_rect(ctx, 56, sub_y - 42, 650, 84, 20)
    ctx.set_source_rgb(0.94, 0.18, 0.24)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.04, 0.05, 0.07)
    ctx.set_line_width(6.0)
    ctx.stroke()
    draw_outlined_text(ctx, sub[:28], 381, sub_y, 36, fill_rgb=(1, 1, 1), stroke_w=6.5)

    # Giant Expressive Character on Right
    pose = ep_meta.get("thumbnail_pose", "panic")
    draw_character(
        ctx,
        cx=975,
        cy=465,
        scale=2.25,
        speaker="milo",
        pose=pose,
        expression="wide_shock" if pose in ("panic", "mind_blown") else "smirk",
        viseme=2,
        energy=0.8,
        frame_idx=2,
        beat_local_frame=14,
    )

    # Thick bright border around whole thumbnail for mobile feed pop
    ctx.rectangle(8, 8, w - 16, h - 16)
    ctx.set_source_rgb(*pal["accent2"])
    ctx.set_line_width(16.0)
    ctx.stroke()

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    surf.write_to_png(out_path)
    return out_path
