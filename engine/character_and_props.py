"""
Ape With WiFi — PyCairo 2D Hand-Drawn Line-Boil Character Rig, 14 Animated Gag Props & Kinetic Captions
Supports both 9:16 Vertical Shorts (1080x1920) and 16:9 Widescreen Full Episodes (1920x1080),
plus High-CTR 16:9 YouTube Thumbnails (1280x720).
"""

import math
import cairo

PALETTES = {
    "slate_teal": {
        "bg_top": (0.07, 0.10, 0.14),
        "bg_bot": (0.04, 0.06, 0.09),
        "accent": (0.18, 0.88, 0.78),
        "accent2": (1.00, 0.82, 0.24),
        "card": (0.11, 0.15, 0.21),
    },
    "crimson_alert": {
        "bg_top": (0.15, 0.06, 0.08),
        "bg_bot": (0.07, 0.03, 0.05),
        "accent": (1.00, 0.34, 0.36),
        "accent2": (1.00, 0.86, 0.25),
        "card": (0.20, 0.09, 0.12),
    },
    "amber_gold": {
        "bg_top": (0.14, 0.10, 0.05),
        "bg_bot": (0.07, 0.05, 0.03),
        "accent": (1.00, 0.75, 0.18),
        "accent2": (0.30, 0.92, 0.75),
        "card": (0.19, 0.14, 0.08),
    },
    "emerald_money": {
        "bg_top": (0.05, 0.14, 0.10),
        "bg_bot": (0.03, 0.07, 0.05),
        "accent": (0.24, 0.94, 0.56),
        "accent2": (1.00, 0.84, 0.22),
        "card": (0.09, 0.19, 0.14),
    },
    "violet_brain": {
        "bg_top": (0.12, 0.07, 0.18),
        "bg_bot": (0.05, 0.03, 0.09),
        "accent": (0.76, 0.48, 1.00),
        "accent2": (0.25, 0.95, 0.85),
        "card": (0.17, 0.11, 0.25),
    },
    "cobalt_tech": {
        "bg_top": (0.06, 0.10, 0.19),
        "bg_bot": (0.03, 0.05, 0.10),
        "accent": (0.32, 0.68, 1.00),
        "accent2": (1.00, 0.56, 0.24),
        "card": (0.10, 0.15, 0.27),
    },
}

SPEAKER_META = {
    "milo": {"label": "MILO", "outfit": (0.20, 0.68, 0.62), "badge": (0.18, 0.88, 0.78)},
    "grug": {"label": "CAVEMAN BRAIN", "outfit": (0.85, 0.46, 0.24), "badge": (1.00, 0.55, 0.30)},
    "chadwick": {"label": "CHADWICK (GURU)", "outfit": (0.18, 0.20, 0.26), "badge": (1.00, 0.80, 0.20)},
    "chloe": {"label": "CHLOE", "outfit": (0.58, 0.34, 0.82), "badge": (0.80, 0.56, 1.00)},
}


def _hash_jitter(seed: int, idx: int, amp: float = 2.2) -> float:
    """Fast deterministic pseudo-random 12fps hand-drawn line boil offset."""
    n = (seed * 73856093) ^ (idx * 19349663)
    n = ((n >> 13) ^ n) * 1274126177
    val = ((n & 0xFFFF) / 32767.5) - 1.0
    return val * amp


def ease_out_back(x: float) -> float:
    x = max(0.0, min(1.0, x))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def wobble_line(ctx: cairo.Context, x1, y1, x2, y2, boil: int, salt: int = 1, amp: float = 1.8):
    mx = (x1 + x2) * 0.5 + _hash_jitter(boil, salt + 3, amp)
    my = (y1 + y2) * 0.5 + _hash_jitter(boil, salt + 7, amp)
    ctx.move_to(x1 + _hash_jitter(boil, salt, amp * 0.5), y1 + _hash_jitter(boil, salt + 1, amp * 0.5))
    ctx.curve_to(mx, my, mx, my, x2 + _hash_jitter(boil, salt + 2, amp * 0.5), y2 + _hash_jitter(boil, salt + 5, amp * 0.5))


def rounded_rect(ctx: cairo.Context, x, y, w, h, r, boil: int = 0, amp: float = 0.0):
    r = min(r, w * 0.5, h * 0.5)
    jx = _hash_jitter(boil, int(x + y) & 255, amp) if amp > 0 else 0.0
    jy = _hash_jitter(boil, int(w + h) & 255, amp) if amp > 0 else 0.0
    x, y = x + jx, y + jy
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def draw_outlined_text(
    ctx: cairo.Context,
    text: str,
    cx: float,
    cy: float,
    size: float,
    fill_rgb=(1, 1, 1),
    stroke_rgb=(0.04, 0.05, 0.07),
    stroke_w: float = 7.0,
    align: str = "center",
    font: str = "Liberation Sans",
    bold: bool = True,
):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    if align == "center":
        tx = cx - (ext.width * 0.5 + ext.x_bearing)
    elif align == "right":
        tx = cx - (ext.width + ext.x_bearing)
    else:
        tx = cx
    ty = cy - (ext.height * 0.5 + ext.y_bearing)
    ctx.move_to(tx, ty)
    ctx.text_path(text)
    if stroke_w > 0:
        ctx.set_source_rgb(*stroke_rgb)
        ctx.set_line_width(stroke_w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgb(*fill_rgb)
    ctx.fill()
    return ext.width


def fit_and_wrap_text(ctx: cairo.Context, text: str, max_width: float, font_size: float, max_lines: int = 3):
    ctx.select_font_face("Liberation Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        test = (cur + " " + w).strip()
        if ctx.text_extents(test).width <= max_width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    return lines


_BG_SURFACE_CACHE = {}


def draw_background(ctx: cairo.Context, w: int, h: int, palette_name: str, hook_badge: str, frame_idx: int):
    badge_txt = (hook_badge or "APE WITH WIFI").upper()
    cache_key = (w, h, palette_name, badge_txt)
    cached = _BG_SURFACE_CACHE.get(cache_key)
    if cached is None:
        if len(_BG_SURFACE_CACHE) > 24:
            _BG_SURFACE_CACHE.clear()
        cached = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        bctx = cairo.Context(cached)
        pal = PALETTES.get(palette_name, PALETTES["slate_teal"])
        grad = cairo.LinearGradient(0, 0, 0, h)
        grad.add_color_stop_rgb(0.0, *pal["bg_top"])
        grad.add_color_stop_rgb(1.0, *pal["bg_bot"])
        bctx.rectangle(0, 0, w, h)
        bctx.set_source(grad)
        bctx.fill()

        # Subtle studio dot-grid texture
        bctx.set_source_rgba(1.0, 1.0, 1.0, 0.048)
        step = 64
        for gx in range(32, w, step):
            for gy in range(32, h, step):
                bctx.arc(gx, gy, 2.2, 0, 2 * math.pi)
                bctx.fill()

        # Soft radial spotlight behind stage
        rad = cairo.RadialGradient(w * 0.5, h * 0.42, 40, w * 0.5, h * 0.42, max(w, h) * 0.55)
        ac = pal["accent"]
        rad.add_color_stop_rgba(0.0, ac[0], ac[1], ac[2], 0.12)
        rad.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
        bctx.rectangle(0, 0, w, h)
        bctx.set_source(rad)
        bctx.fill()

        # Top Brand + Hook Sticker Pill
        is_vertical = h > w
        top_y = 88 if is_vertical else 52
        pill_h = 56 if is_vertical else 46
        bctx.select_font_face("Liberation Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        bctx.set_font_size(27 if is_vertical else 22)
        tw = bctx.text_extents(badge_txt).width + 58
        px = (w - tw) * 0.5 if is_vertical else 54
        rounded_rect(bctx, px, top_y - pill_h * 0.5, tw, pill_h, pill_h * 0.5)
        bctx.set_source_rgba(0.06, 0.08, 0.11, 0.90)
        bctx.fill_preserve()
        bctx.set_source_rgb(*pal["accent"])
        bctx.set_line_width(3.5)
        bctx.stroke()
        draw_outlined_text(
            bctx,
            badge_txt,
            px + tw * 0.5,
            top_y,
            26 if is_vertical else 21,
            fill_rgb=pal["accent"],
            stroke_w=0,
        )

        wm_x = w * 0.5 if is_vertical else w - 165
        wm_y = top_y + 48 if is_vertical else top_y
        draw_outlined_text(
            bctx,
            "@ApeWithWiFi",
            wm_x,
            wm_y,
            21 if is_vertical else 20,
            fill_rgb=(0.74, 0.80, 0.88),
            stroke_w=3.5,
        )
        _BG_SURFACE_CACHE[cache_key] = cached

    ctx.set_source_surface(cached, 0, 0)
    ctx.paint()


def draw_character(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    scale: float,
    speaker: str,
    pose: str,
    expression: str,
    viseme: int,
    energy: float,
    frame_idx: int,
    beat_local_frame: int,
    accent_rgb=(0.18, 0.88, 0.78),
):
    """
    Draws our iconic hand-drawn 2D character rig (Milo, Grug, Chadwick, or Chloe)
    with 12fps ink boil, speech-driven head bob, natural eye blinks, 7 expressions,
    9 full-body poses, and 5 waveform-synced mouth visemes!
    """
    boil = frame_idx
    meta = SPEAKER_META.get(speaker, SPEAKER_META["milo"])
    pop_scale = ease_out_back(min(1.0, (beat_local_frame + 1) / 4.0))
    bob_y = -energy * 9.0 * abs(math.sin(frame_idx * 0.85))

    ctx.save()
    ctx.translate(cx, cy + bob_y)
    ctx.scale(scale * pop_scale, scale * (0.94 + 0.06 * pop_scale))

    ink = (0.05, 0.06, 0.08)
    skin = (0.97, 0.97, 0.95) if speaker != "grug" else (0.95, 0.74, 0.68)
    outfit = meta["outfit"]

    # Torso / Hoodie
    ctx.new_path()
    ctx.move_to(-82 + _hash_jitter(boil, 1, 1.5), 165)
    ctx.curve_to(-78, 38, -52, 16, 0, 16)
    ctx.curve_to(52, 16, 78, 38, 82 + _hash_jitter(boil, 2, 1.5), 165)
    ctx.close_path()
    ctx.set_source_rgb(*outfit)
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(7.5)
    ctx.stroke()

    # Character outfit details
    if speaker == "milo":
        # Hoodie drawstrings
        ctx.set_source_rgb(0.95, 0.97, 0.98)
        ctx.set_line_width(5.0)
        wobble_line(ctx, -18, 34, -22, 92, boil, 11, 1.2)
        wobble_line(ctx, 18, 34, 21, 88, boil, 12, 1.2)
        ctx.stroke()
    elif speaker == "chadwick":
        # Red power tie!
        ctx.new_path()
        ctx.move_to(0, 28)
        ctx.line_to(16, 105)
        ctx.line_to(0, 128)
        ctx.line_to(-16, 105)
        ctx.close_path()
        ctx.set_source_rgb(0.95, 0.20, 0.24)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(4.5)
        ctx.stroke()
    elif speaker == "grug":
        # Leopard spots on caveman sash
        ctx.set_source_rgb(0.32, 0.18, 0.09)
        for sx, sy, sr in [(-36, 56, 9), (12, 62, 10), (38, 52, 8)]:
            ctx.arc(sx, sy, sr, 0, 2 * math.pi)
            ctx.fill()

    # Head shape (classic expressive Sam O'Nella / Nutshell wobbly oval)
    head_tilt = -0.05 if expression in ("smirk", "squint") else (0.04 if pose == "shrug" else 0.0)
    ctx.save()
    ctx.translate(0, -68)
    ctx.rotate(head_tilt + _hash_jitter(boil, 9, 0.012))

    # Grug lumpy brain ridges on top of skull
    if speaker == "grug":
        ctx.set_source_rgb(0.96, 0.56, 0.68)
        for bx, by, br in [(-42, -74, 34), (0, -86, 38), (42, -74, 34)]:
            ctx.arc(bx, by, br, 0, 2 * math.pi)
            ctx.fill_preserve()
            ctx.set_source_rgb(*ink)
            ctx.set_line_width(6.5)
            ctx.stroke()
            ctx.set_source_rgb(0.96, 0.56, 0.68)

    # Main head circle/oval
    ctx.save()
    ctx.scale(1.06, 0.96)
    ctx.arc(0, 0, 82 + _hash_jitter(boil, 15, 0.9), 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(*skin)
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(7.5)
    ctx.stroke()

    # Character Hair / Distinct Silhouette!
    if speaker == "milo":
        # Iconic 3 messy ink tufts on top with crisp light rim so it pops on dark stages
        ctx.new_path()
        ctx.move_to(-28, -74)
        ctx.curve_to(-45, -118, -12, -112, -6, -80)
        ctx.curve_to(4, -126, 32, -115, 18, -78)
        ctx.curve_to(42, -108, 56, -90, 34, -68)
        ctx.set_source_rgba(0.92, 0.96, 1.0, 0.32)
        ctx.set_line_width(11.0)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(6.5)
        ctx.stroke()
    elif speaker == "chadwick":
        # Slicked golden pompadour swoop
        ctx.new_path()
        ctx.move_to(-72, -48)
        ctx.curve_to(-65, -125, 55, -135, 86, -68)
        ctx.curve_to(52, -52, -20, -60, -72, -48)
        ctx.close_path()
        ctx.set_source_rgb(0.98, 0.78, 0.22)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(6.5)
        ctx.stroke()
    elif speaker == "chloe":
        # Top messy bun + dark side bangs
        ctx.arc(0, -102, 32, 0, 2 * math.pi)
        ctx.set_source_rgb(0.16, 0.12, 0.24)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(6.5)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(-82, -22)
        ctx.curve_to(-75, -95, 75, -95, 82, -22)
        ctx.curve_to(45, -62, -45, -62, -82, -22)
        ctx.set_source_rgb(0.16, 0.12, 0.24)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.stroke()

    # Eyes & Natural Blinks (blink for 2 frames every ~78 frames)
    is_blinking = (frame_idx % 79) in (0, 1) and expression not in ("wide_shock", "manic")
    eye_y = -14
    for side in (-1, 1):
        ex = side * 31
        if speaker == "chadwick" or pose == "smug_glasses":
            # Indoor aviator sunglasses!
            rounded_rect(ctx, ex - 27, eye_y - 18, 54, 36, 10, boil=boil, amp=0.6)
            ctx.set_source_rgb(0.08, 0.10, 0.14)
            ctx.fill_preserve()
            ctx.set_source_rgb(*ink)
            ctx.set_line_width(5.5)
            ctx.stroke()
            # White shine slash
            ctx.set_source_rgba(1, 1, 1, 0.75)
            ctx.set_line_width(4.0)
            ctx.move_to(ex - 14, eye_y + 10)
            ctx.line_to(ex + 8, eye_y - 10)
            ctx.stroke()
        elif is_blinking:
            ctx.set_source_rgb(*ink)
            ctx.set_line_width(6.5)
            wobble_line(ctx, ex - 18, eye_y, ex + 18, eye_y, boil, 20 + side, 1.0)
            ctx.stroke()
        else:
            er = 21 if expression in ("wide_shock", "manic") else 17
            ctx.arc(ex, eye_y, er, 0, 2 * math.pi)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill_preserve()
            ctx.set_source_rgb(*ink)
            ctx.set_line_width(5.5)
            ctx.stroke()

            # Pupil
            pr = 4.2 if expression in ("wide_shock", "manic") else 6.8
            px_off = 4.0 if pose in ("pointer", "smug_glasses") else 0.0
            ctx.arc(ex + px_off, eye_y + (2 if expression == "exhausted" else 0), pr, 0, 2 * math.pi)
            ctx.set_source_rgb(*ink)
            ctx.fill()

            # Eyelid overlays for deadpan / squint / exhausted
            if expression in ("deadpan", "exhausted", "squint", "smirk"):
                lid_h = 14 if expression in ("squint", "exhausted") else 10
                ctx.new_path()
                ctx.arc(ex, eye_y, er, math.pi, 2 * math.pi)
                ctx.close_path()
                ctx.set_source_rgb(*skin)
                ctx.fill()
                ctx.set_source_rgb(*ink)
                ctx.set_line_width(5.5)
                wobble_line(ctx, ex - er, eye_y - er + lid_h, ex + er, eye_y - er + lid_h, boil, 31 + side, 0.8)
                ctx.stroke()

            # Chloe's oversized round glasses frames
            if speaker == "chloe":
                ctx.arc(ex, eye_y, 24, 0, 2 * math.pi)
                ctx.set_source_rgb(0.22, 0.14, 0.32)
                ctx.set_line_width(4.2)
                ctx.stroke()

    if speaker in ("chadwick", "chloe") or pose == "smug_glasses":
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(4.5)
        ctx.move_to(-7, eye_y - 2)
        ctx.line_to(7, eye_y - 2)
        ctx.stroke()

    # Eyebrows
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(6.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for side in (-1, 1):
        bx = side * 31
        by = -42
        if expression == "angry":
            wobble_line(ctx, bx - 18 * side, by - 9, bx + 16 * side, by + 6, boil, 40 + side)
        elif expression in ("wide_shock", "manic"):
            wobble_line(ctx, bx - 16, by - 11, bx + 16, by - 11, boil, 42 + side)
        elif expression == "smirk":
            off = -8 if side == 1 else 3
            wobble_line(ctx, bx - 16, by + off, bx + 16, by + off * 0.5, boil, 44 + side)
        else:
            wobble_line(ctx, bx - 16, by - 2, bx + 16, by - 2, boil, 46 + side)
        ctx.stroke()

    # Waveform Lip-Sync Mouth Visemes (0..4)
    my = 34
    ctx.set_line_width(6.0)
    if viseme == 0:
        if expression in ("smirk", "smug_glasses") or speaker == "chadwick":
            ctx.new_path()
            ctx.move_to(-20, my)
            ctx.curve_to(-4, my + 12, 16, my + 6, 26, my - 9)
            ctx.set_source_rgb(*ink)
            ctx.stroke()
        elif expression in ("wide_shock", "panic", "angry"):
            ctx.new_path()
            ctx.move_to(-20, my + 6)
            ctx.curve_to(-8, my - 7, 8, my - 7, 20, my + 6)
            ctx.set_source_rgb(*ink)
            ctx.stroke()
        else:
            wobble_line(ctx, -18, my, 18, my - 2, boil, 55, 1.0)
            ctx.set_source_rgb(*ink)
            ctx.stroke()
    elif viseme == 1:  # small_open
        rounded_rect(ctx, -18, my - 8, 36, 18, 8, boil=boil, amp=0.7)
        ctx.set_source_rgb(0.22, 0.06, 0.09)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.0)
        ctx.stroke()
    elif viseme == 2:  # wide_ah (with tongue!)
        rounded_rect(ctx, -26, my - 13, 52, 32, 14, boil=boil, amp=0.9)
        ctx.set_source_rgb(0.24, 0.05, 0.08)
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        ctx.arc(0, my + 19, 18, 0, 2 * math.pi)
        ctx.set_source_rgb(0.92, 0.36, 0.42)
        ctx.fill()
        # Top teeth strip
        ctx.rectangle(-26, my - 14, 52, 9)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill()
        ctx.restore()
        rounded_rect(ctx, -26, my - 13, 52, 32, 14, boil=boil, amp=0.9)
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.5)
        ctx.stroke()
    elif viseme == 3:  # round_oh
        ctx.arc(0, my + 1, 14, 0, 2 * math.pi)
        ctx.set_source_rgb(0.22, 0.05, 0.08)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.5)
        ctx.stroke()
    else:  # viseme == 4: teeth_grit consonant
        rounded_rect(ctx, -24, my - 9, 48, 18, 7, boil=boil, amp=0.6)
        ctx.set_source_rgb(1, 1, 1)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.0)
        ctx.stroke()
        ctx.move_to(-22, my)
        ctx.line_to(22, my)
        ctx.set_line_width(3.0)
        ctx.stroke()

    # Sweat drop / sparks FX on head
    if pose == "panic" or expression in ("wide_shock", "manic"):
        drop_y = -32 + ((frame_idx * 3) % 24)
        ctx.new_path()
        ctx.move_to(96, drop_y - 14)
        ctx.curve_to(108, drop_y + 4, 84, drop_y + 4, 96, drop_y - 14)
        ctx.set_source_rgb(0.35, 0.82, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(3.5)
        ctx.stroke()

    if pose == "mind_blown":
        ctx.set_source_rgb(1.0, 0.84, 0.22)
        ctx.set_line_width(5.5)
        for ang in (-2.3, -1.9, -1.2, -0.8):
            r1 = 104 + (frame_idx % 4) * 4
            r2 = r1 + 26
            wobble_line(ctx, math.cos(ang) * r1, math.sin(ang) * r1, math.cos(ang) * r2, math.sin(ang) * r2, boil, int(ang * 10))
            ctx.stroke()

    ctx.restore()  # end head transform

    # Front-mounted Grug Caveman Brain Arcade Desk (unobstructed!)
    if speaker == "grug" or pose == "caveman_buttons":
        rounded_rect(ctx, -162, 80, 324, 78, 18, boil=boil, amp=1.2)
        ctx.set_source_rgb(0.16, 0.19, 0.25)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(6.0)
        ctx.stroke()
        for bx, col, lbl in [(-78, (0.20, 0.90, 0.45), "SUGAR"), (78, (1.0, 0.26, 0.30), "PANIC")]:
            press = 4.5 if (frame_idx // 2 + (0 if bx < 0 else 1)) % 2 == 0 else 0.0
            rounded_rect(ctx, bx - 58, 92 + press, 116, 42 - press * 0.4, 13, boil=boil, amp=0.8)
            ctx.set_source_rgb(*col)
            ctx.fill_preserve()
            ctx.set_source_rgb(*ink)
            ctx.set_line_width(4.8)
            ctx.stroke()
            draw_outlined_text(ctx, lbl, bx, 113 + press * 0.5, 20, fill_rgb=(1, 1, 1), stroke_w=4.5)

    # Articulated Arms & Props by Pose (with colored hoodie sleeves so arms pop on dark backgrounds!)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def draw_arm(x0, y0, cx1, cy1, x1, y1):
        ctx.new_path()
        ctx.move_to(x0, y0)
        ctx.curve_to(cx1, cy1, cx1, cy1, x1, y1)
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(19.0)
        ctx.stroke_preserve()
        ctx.set_source_rgb(*outfit)
        ctx.set_line_width(9.5)
        ctx.stroke()
        ctx.arc(x1, y1, 14, 0, 2 * math.pi)
        ctx.set_source_rgb(*skin)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.5)
        ctx.stroke()

    if pose == "pointer":
        draw_arm(-64, 58, -98, 105, -78, 145)
        hand_x, hand_y = 112, 22 + math.sin(frame_idx * 0.45) * 8
        draw_arm(64, 58, 92, 48, hand_x, hand_y)
        # Wooden teacher pointer stick aiming toward the gag board!
        ctx.set_source_rgb(0.86, 0.62, 0.30)
        ctx.set_line_width(8.5)
        wobble_line(ctx, hand_x + 4, hand_y - 4, hand_x + 95, hand_y - 98, boil, 77, 1.0)
        ctx.stroke()
    elif pose == "facepalm":
        draw_arm(64, 58, 95, 108, 76, 146)
        draw_arm(-64, 58, -95, -20, -8, -68)
    elif pose == "shrug":
        lift = math.sin(frame_idx * 0.5) * 6
        draw_arm(-64, 58, -110, 75, -132, 12 + lift)
        draw_arm(64, 58, 110, 75, 132, 12 + lift)
    elif pose == "panic":
        wave = math.sin(frame_idx * 1.1) * 22
        draw_arm(-64, 52, -118, -10, -124, -85 + wave)
        draw_arm(64, 52, 118, -10, 124, -85 - wave)
    elif pose == "coffee_stare":
        draw_arm(-64, 58, -95, 108, -76, 146)
        draw_arm(64, 58, 86, 86, 48, 72)
        rounded_rect(ctx, 26, 46, 52, 58, 10, boil=boil, amp=0.8)
        ctx.set_source_rgb(0.96, 0.94, 0.88)
        ctx.fill_preserve()
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(5.0)
        ctx.stroke()
        draw_outlined_text(ctx, "RIP", 52, 75, 17, fill_rgb=(0.85, 0.2, 0.2), stroke_w=0)
        ctx.set_source_rgba(1, 1, 1, 0.55)
        ctx.set_line_width(3.5)
        for sx in (40, 58):
            sy_off = (frame_idx * 2.5) % 18
            wobble_line(ctx, sx, 38 - sy_off, sx + 5, 16 - sy_off, boil, sx)
            ctx.stroke()
    elif pose == "mind_blown":
        draw_arm(-64, 54, -116, -8, -88, -72)
        draw_arm(64, 54, 116, -8, 88, -72)
    elif pose == "smug_glasses":
        draw_arm(-64, 58, -105, 68, -116, 42)
        draw_arm(64, 58, 105, 68, 122, 34)
    elif pose == "caveman_buttons":
        smash = abs(math.sin(frame_idx * 0.95)) * 16
        draw_arm(-64, 52, -105, 42, -78, 84 + smash)
        draw_arm(64, 52, 105, 42, 78, 96 - smash)
    else:  # skeptic_arms
        draw_arm(-64, 58, -30, 88, 38, 84)
        draw_arm(64, 58, 30, 96, -38, 90)

    # Speaker Nameplate Tag under character
    rounded_rect(ctx, -98, 152, 196, 36, 18, boil=boil, amp=0.8)
    ctx.set_source_rgb(0.06, 0.08, 0.11)
    ctx.fill_preserve()
    ctx.set_source_rgb(*meta["badge"])
    ctx.set_line_width(3.5)
    ctx.stroke()
    draw_outlined_text(ctx, meta["label"], 0, 170, 18, fill_rgb=meta["badge"], stroke_w=0)

    ctx.restore()


_GAG_BOIL_CACHE = {}


def draw_visual_gag(
    ctx: cairo.Context,
    bx: float,
    by: float,
    bw: float,
    bh: float,
    visual_type: str,
    vdata: dict,
    palette_name: str,
    frame_idx: int,
    beat_local_frame: int,
):
    """
    Renders one of the 14 hand-drawn animated chalkboard/card gag diagrams!
    Uses a 3-drawing boil cache once the intro bounce settles (beat_local_frame >= 6).
    """
    if beat_local_frame >= 6 and visual_type not in ("ipad_tip", "red_flag", "radar"):
        boil_slot = frame_idx % 3
        ckey = (int(bw), int(bh), visual_type, repr(vdata), palette_name, boil_slot)
        gsurf = _GAG_BOIL_CACHE.get(ckey)
        if gsurf is None:
            if len(_GAG_BOIL_CACHE) > 18:
                _GAG_BOIL_CACHE.clear()
            margin = 20
            gsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(bw) + margin * 2, int(bh) + margin * 2)
            gctx = cairo.Context(gsurf)
            _draw_visual_gag_impl(gctx, margin, margin, bw, bh, visual_type, vdata, palette_name, boil_slot, 6)
            _GAG_BOIL_CACHE[ckey] = gsurf
        ctx.set_source_surface(gsurf, bx - 20, by - 20)
        ctx.paint()
        return

    _draw_visual_gag_impl(ctx, bx, by, bw, bh, visual_type, vdata, palette_name, frame_idx, beat_local_frame)


def _draw_visual_gag_impl(
    ctx: cairo.Context,
    bx: float,
    by: float,
    bw: float,
    bh: float,
    visual_type: str,
    vdata: dict,
    palette_name: str,
    frame_idx: int,
    beat_local_frame: int,
):
    boil = frame_idx
    pal = PALETTES.get(palette_name, PALETTES["slate_teal"])
    ac = pal["accent"]
    ac2 = pal["accent2"]
    prog = ease_out_cubic(min(1.0, (beat_local_frame + 1) / 6.0))
    pop = ease_out_back(min(1.0, (beat_local_frame + 1) / 5.0))

    ctx.save()
    cx_card = bx + bw * 0.5
    cy_card = by + bh * 0.5
    ctx.translate(cx_card, cy_card)
    ctx.scale(0.90 + 0.10 * pop, 0.90 + 0.10 * pop)
    ctx.translate(-cx_card, -cy_card)

    # Wobbly Chalkboard Card Container
    rounded_rect(ctx, bx, by, bw, bh, 30, boil=boil, amp=1.6)
    ctx.set_source_rgba(pal["card"][0], pal["card"][1], pal["card"][2], 0.94)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.set_line_width(6.0)
    ctx.stroke()

    vdata = vdata or {}
    pad = 36

    if visual_type == "bar_chart":
        title = str(vdata.get("title", "REALITY CHECK")).upper()
        draw_outlined_text(ctx, title, cx_card, by + 48, 30, fill_rgb=ac2, stroke_w=5.0)
        bars = vdata.get("bars", [["EXPECTATION", 20], ["REALITY", 95]])[:3]
        n = max(1, len(bars))
        slot_w = (bw - pad * 2) / n
        base_y = by + bh - 68
        max_bar_h = bh - 175
        cols = [ac, (1.0, 0.36, 0.40), ac2]
        for i, item in enumerate(bars):
            lbl = str(item[0])[:16].upper()
            val = max(4.0, min(100.0, float(item[1])))
            bar_h = max_bar_h * (val / 100.0) * prog
            x0 = bx + pad + i * slot_w + slot_w * 0.18
            w_bar = slot_w * 0.64
            rounded_rect(ctx, x0, base_y - bar_h, w_bar, bar_h, 12, boil=boil, amp=1.2)
            ctx.set_source_rgb(*cols[i % len(cols)])
            ctx.fill_preserve()
            ctx.set_source_rgb(0.05, 0.06, 0.08)
            ctx.set_line_width(5.0)
            ctx.stroke()
            draw_outlined_text(ctx, f"{int(round(val * prog))}%", x0 + w_bar * 0.5, base_y - bar_h - 24, 26, fill_rgb=(1, 1, 1), stroke_w=5.0)
            draw_outlined_text(ctx, lbl, x0 + w_bar * 0.5, base_y + 28, 21, fill_rgb=(0.9, 0.93, 0.98), stroke_w=4.0)

    elif visual_type == "pie_chart":
        title = str(vdata.get("title", "BRAIN BUDGET")).upper()
        draw_outlined_text(ctx, title, cx_card, by + 48, 30, fill_rgb=ac2, stroke_w=5.0)
        slices = vdata.get("slices", [["PANIC", 85], ["LOGIC", 15]])[:3]
        total = max(1.0, sum(float(s[1]) for s in slices))
        cols = [(1.0, 0.36, 0.40), ac, ac2]
        pr = min(bw * 0.25, bh * 0.28)
        px, py = bx + bw * 0.34, by + bh * 0.56
        ang = -math.pi * 0.5
        for i, s in enumerate(slices):
            span = (float(s[1]) / total) * 2 * math.pi * prog
            ctx.new_path()
            ctx.move_to(px, py)
            ctx.arc(px, py, pr, ang, ang + span)
            ctx.close_path()
            ctx.set_source_rgb(*cols[i % len(cols)])
            ctx.fill_preserve()
            ctx.set_source_rgb(0.05, 0.06, 0.08)
            ctx.set_line_width(5.0)
            ctx.stroke()
            ang += span
        # Legend on right
        for i, s in enumerate(slices):
            ly = by + 135 + i * 74
            lx = bx + bw * 0.62
            rounded_rect(ctx, lx, ly - 16, 30, 30, 7, boil=boil, amp=0.6)
            ctx.set_source_rgb(*cols[i % len(cols)])
            ctx.fill()
            draw_outlined_text(ctx, f"{str(s[0])[:13].upper()} ({s[1]}%)", lx + 42, ly, 23, fill_rgb=(1, 1, 1), stroke_w=4.5, align="left")

    elif visual_type == "receipt":
        rw = min(bw - 90, 520)
        rx = cx_card - rw * 0.5
        ry = by + 32
        rh = (bh - 64) * max(0.35, prog)
        rounded_rect(ctx, rx, ry, rw, rh, 12, boil=boil, amp=1.2)
        ctx.set_source_rgb(0.97, 0.96, 0.91)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.06, 0.07, 0.09)
        ctx.set_line_width(5.0)
        ctx.stroke()
        draw_outlined_text(ctx, str(vdata.get("title", "YOUR RECEIPT")).upper(), cx_card, ry + 38, 27, fill_rgb=(0.1, 0.1, 0.12), stroke_w=0)
        items = vdata.get("items", [["Item", "$5"], ["Scam Fee", "$14"]])[:3]
        for i, it in enumerate(items):
            iy = ry + 95 + i * 56
            if iy < ry + rh - 55:
                draw_outlined_text(ctx, str(it[0])[:18], rx + 28, iy, 24, fill_rgb=(0.15, 0.15, 0.2), stroke_w=0, align="left")
                draw_outlined_text(ctx, str(it[1])[:10], rx + rw - 28, iy, 25, fill_rgb=(0.82, 0.15, 0.18), stroke_w=0, align="right")
        if prog > 0.75:
            tot = str(vdata.get("total", "$99.99"))
            draw_outlined_text(ctx, f"TOTAL: {tot}", cx_card, ry + rh - 34, 30, fill_rgb=(0.88, 0.12, 0.16), stroke_w=0)

    elif visual_type == "ipad_tip":
        rounded_rect(ctx, bx + 48, by + 34, bw - 96, bh - 68, 24, boil=boil, amp=1.0)
        ctx.set_source_rgb(0.96, 0.98, 1.0)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.08, 0.1, 0.14)
        ctx.set_line_width(6.0)
        ctx.stroke()
        draw_outlined_text(ctx, str(vdata.get("title", "LEAVE A TIP?")).upper(), cx_card, by + 88, 32, fill_rgb=(0.08, 0.1, 0.15), stroke_w=0)
        opts = [str(vdata.get("opt1", "25%")), str(vdata.get("opt2", "45%")), str(vdata.get("opt3", "75%"))]
        btn_w = (bw - 170) / 3.0
        for i, op in enumerate(opts):
            ox = bx + 68 + i * (btn_w + 17)
            pulse = 5.0 * math.sin(frame_idx * 0.4) if i == 2 else 0.0
            rounded_rect(ctx, ox, by + 148 - pulse, btn_w, 125 + pulse * 2, 18, boil=boil, amp=1.0)
            ctx.set_source_rgb(*( (0.95, 0.22, 0.26) if i == 2 else (0.16, 0.56, 0.96) ))
            ctx.fill_preserve()
            ctx.set_source_rgb(0.06, 0.08, 0.11)
            ctx.set_line_width(4.5)
            ctx.stroke()
            draw_outlined_text(ctx, op[:11], ox + btn_w * 0.5, by + 210, 28, fill_rgb=(1, 1, 1), stroke_w=4.5)
        draw_outlined_text(ctx, "[tiny invisible 'No Tip' button]", cx_card, by + bh - 68, 20, fill_rgb=(0.55, 0.58, 0.64), stroke_w=0)

    elif visual_type == "brain_meter":
        draw_outlined_text(ctx, str(vdata.get("title", "BRAIN PANIC LEVEL")).upper(), cx_card, by + 54, 30, fill_rgb=ac2, stroke_w=5.0)
        gx, gy = cx_card, by + bh * 0.62
        gr = min(bw * 0.30, bh * 0.36)
        ctx.set_line_width(26.0)
        ctx.set_source_rgba(1, 1, 1, 0.15)
        ctx.arc(gx, gy, gr, math.pi, 2 * math.pi)
        ctx.stroke()
        ctx.set_source_rgb(*ac)
        ctx.arc(gx, gy, gr, math.pi, math.pi + math.pi * 0.88 * prog)
        ctx.stroke()
        draw_outlined_text(ctx, str(vdata.get("value", "99%")), gx, gy - 34, 52, fill_rgb=(1, 1, 1), stroke_w=7.0)
        draw_outlined_text(ctx, str(vdata.get("label", "CRITICAL GLITCH")).upper(), gx, gy + 32, 26, fill_rgb=ac2, stroke_w=4.5)

    elif visual_type == "vs_card":
        left = str(vdata.get("left", "LOGIC")).upper()
        right = str(vdata.get("right", "DOPAMINE")).upper()
        winner = vdata.get("winner", "right")
        box_w = (bw - 130) * 0.5
        for side_idx, (txt, is_win) in enumerate([(left, winner == "left"), (right, winner == "right")]):
            sx = bx + 44 + side_idx * (box_w + 42)
            rounded_rect(ctx, sx, by + 64, box_w, bh - 128, 22, boil=boil, amp=1.2)
            ctx.set_source_rgb(*(ac if is_win else (0.22, 0.25, 0.32)))
            ctx.fill_preserve()
            ctx.set_source_rgb(0.05, 0.06, 0.08)
            ctx.set_line_width(5.5)
            ctx.stroke()
            lines = fit_and_wrap_text(ctx, txt, box_w - 28, 27, max_lines=3)
            for li, ln in enumerate(lines):
                draw_outlined_text(ctx, ln, sx + box_w * 0.5, by + bh * 0.5 + (li - (len(lines)-1)*0.5) * 34, 27, fill_rgb=(1, 1, 1), stroke_w=5.0)
            if is_win and prog > 0.6:
                draw_outlined_text(ctx, "WINNER!", sx + box_w * 0.5, by + 40, 24, fill_rgb=ac2, stroke_w=4.5)
        draw_outlined_text(ctx, "VS", cx_card, cy_card, 38, fill_rgb=ac2, stroke_w=7.0)

    elif visual_type == "funnel":
        draw_outlined_text(ctx, str(vdata.get("title", "THE TRAP")).upper(), cx_card, by + 48, 30, fill_rgb=ac2, stroke_w=5.0)
        steps = vdata.get("steps", ["FREE TRIAL", "FORGET", "BROKE"])[:3]
        cols = [ac, ac2, (1.0, 0.32, 0.36)]
        for i, st in enumerate(steps):
            fw = (bw - 100) * (1.0 - i * 0.22) * prog
            fh = (bh - 130) / 3.3
            fy = by + 84 + i * (fh + 12)
            rounded_rect(ctx, cx_card - fw * 0.5, fy, fw, fh, 16, boil=boil, amp=1.0)
            ctx.set_source_rgb(*cols[i % 3])
            ctx.fill_preserve()
            ctx.set_source_rgb(0.05, 0.06, 0.08)
            ctx.set_line_width(5.0)
            ctx.stroke()
            draw_outlined_text(ctx, str(st)[:24].upper(), cx_card, fy + fh * 0.5, 25, fill_rgb=(1, 1, 1), stroke_w=5.0)

    elif visual_type == "timeline":
        draw_outlined_text(ctx, str(vdata.get("title", "TIMELINE")).upper(), cx_card, by + 50, 30, fill_rgb=ac2, stroke_w=5.0)
        pts = vdata.get("points", [["0m", "Confidence"], ["5m", "Confusion"], ["1h", "Regret"]])[:3]
        y_line = by + bh * 0.55
        x_start = bx + 95
        x_end = bx + bw - 95
        ctx.set_source_rgb(*ac)
        ctx.set_line_width(8.0)
        wobble_line(ctx, x_start, y_line, x_start + (x_end - x_start) * prog, y_line, boil, 88)
        ctx.stroke()
        for i, pt in enumerate(pts):
            px = x_start + (x_end - x_start) * (i / max(1, len(pts) - 1))
            ctx.arc(px, y_line, 18, 0, 2 * math.pi)
            ctx.set_source_rgb(*(ac2 if i < len(pts) - 1 else (1.0, 0.34, 0.36)))
            ctx.fill_preserve()
            ctx.set_source_rgb(0.05, 0.06, 0.08)
            ctx.set_line_width(5.0)
            ctx.stroke()
            draw_outlined_text(ctx, str(pt[0])[:10], px, y_line - 42, 24, fill_rgb=ac2, stroke_w=4.5)
            draw_outlined_text(ctx, str(pt[1])[:16], px, y_line + 46, 23, fill_rgb=(1, 1, 1), stroke_w=4.5)

    elif visual_type == "phone_alert":
        pw = min(bw - 100, 560)
        rounded_rect(ctx, cx_card - pw * 0.5, by + 54, pw, bh - 108, 28, boil=boil, amp=1.2)
        ctx.set_source_rgb(0.96, 0.97, 0.99)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.06, 0.08, 0.12)
        ctx.set_line_width(6.0)
        ctx.stroke()
        draw_outlined_text(ctx, str(vdata.get("app", "NOTIFICATION")).upper(), cx_card, by + 98, 22, fill_rgb=(0.45, 0.48, 0.55), stroke_w=0)
        draw_outlined_text(ctx, str(vdata.get("header", "ALERT!")).upper(), cx_card, by + 154, 34, fill_rgb=(0.90, 0.16, 0.22), stroke_w=0)
        lines = fit_and_wrap_text(ctx, str(vdata.get("body", "Your wallet is crying.")), pw - 56, 26, max_lines=3)
        for li, ln in enumerate(lines):
            draw_outlined_text(ctx, ln, cx_card, by + 216 + li * 36, 25, fill_rgb=(0.12, 0.14, 0.18), stroke_w=0)

    elif visual_type == "price_tag":
        old_p = str(vdata.get("old", "$20.00"))
        new_p = str(vdata.get("new", "$19.99"))
        cap = str(vdata.get("caption", "BRAIN: BASICALLY FREE!")).upper()
        draw_outlined_text(ctx, old_p, cx_card - 135, by + bh * 0.42, 42, fill_rgb=(0.68, 0.72, 0.78), stroke_w=5.0)
        # Red strike-through slash
        ctx.set_source_rgb(1.0, 0.25, 0.28)
        ctx.set_line_width(7.0)
        wobble_line(ctx, cx_card - 205, by + bh * 0.46, cx_card - 65, by + bh * 0.36, boil, 91)
        ctx.stroke()
        draw_outlined_text(ctx, new_p, cx_card + 95, by + bh * 0.42, 58, fill_rgb=ac2, stroke_w=7.5)
        draw_outlined_text(ctx, cap[:30], cx_card, by + bh * 0.74, 28, fill_rgb=ac, stroke_w=5.0)

    elif visual_type == "equation":
        left = str(vdata.get("left", "ME")).upper()
        op = str(vdata.get("op", "+"))
        right = str(vdata.get("right", "WIFI")).upper()
        res = str(vdata.get("result", "DISASTER")).upper()
        draw_outlined_text(ctx, f"{left}  {op}  {right}", cx_card, by + bh * 0.35, 34, fill_rgb=(1, 1, 1), stroke_w=6.0)
        draw_outlined_text(ctx, "=", cx_card, by + bh * 0.54, 42, fill_rgb=ac2, stroke_w=6.0)
        rounded_rect(ctx, bx + 70, by + bh * 0.64, bw - 140, 74, 18, boil=boil, amp=1.2)
        ctx.set_source_rgb(*ac)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.05, 0.06, 0.08)
        ctx.set_line_width(5.0)
        ctx.stroke()
        draw_outlined_text(ctx, res[:26], cx_card, by + bh * 0.64 + 37, 31, fill_rgb=(1, 1, 1), stroke_w=5.5)

    elif visual_type == "red_flag":
        # Waving crimson warning flag + quote
        pole_x = bx + 110
        ctx.set_source_rgb(0.85, 0.88, 0.92)
        ctx.set_line_width(8.0)
        wobble_line(ctx, pole_x, by + 60, pole_x, by + bh - 55, boil, 61)
        ctx.stroke()
        wave = math.sin(frame_idx * 0.35) * 10
        ctx.new_path()
        ctx.move_to(pole_x + 4, by + 68)
        ctx.curve_to(pole_x + 95, by + 54 + wave, pole_x + 145, by + 94 - wave, pole_x + 220, by + 76)
        ctx.line_to(pole_x + 205, by + 165)
        ctx.curve_to(pole_x + 130, by + 180 - wave, pole_x + 85, by + 145 + wave, pole_x + 4, by + 160)
        ctx.close_path()
        ctx.set_source_rgb(0.96, 0.20, 0.26)
        ctx.fill_preserve()
        ctx.set_source_rgb(0.05, 0.06, 0.08)
        ctx.set_line_width(5.5)
        ctx.stroke()
        draw_outlined_text(ctx, str(vdata.get("title", "RED FLAG")).upper(), cx_card + 75, by + 115, 31, fill_rgb=ac2, stroke_w=5.5)
        lines = fit_and_wrap_text(ctx, str(vdata.get("quote", "\"Trust me bro\"")), bw - 110, 29, max_lines=2)
        for li, ln in enumerate(lines):
            draw_outlined_text(ctx, ln, cx_card, by + bh * 0.68 + li * 40, 29, fill_rgb=(1, 1, 1), stroke_w=5.5)

    elif visual_type == "radar":
        draw_outlined_text(ctx, str(vdata.get("title", "BS RADAR")).upper(), cx_card, by + 46, 30, fill_rgb=ac2, stroke_w=5.0)
        rx, ry = cx_card - 95, by + bh * 0.57
        rr = min(bw * 0.22, bh * 0.30)
        for ring in (1.0, 0.65, 0.32):
            ctx.arc(rx, ry, rr * ring, 0, 2 * math.pi)
            ctx.set_source_rgba(ac[0], ac[1], ac[2], 0.35)
            ctx.set_line_width(3.5)
            ctx.stroke()
        sweep = (frame_idx * 0.14) % (2 * math.pi)
        ctx.set_source_rgb(*ac)
        ctx.set_line_width(5.0)
        ctx.move_to(rx, ry)
        ctx.line_to(rx + math.cos(sweep) * rr, ry + math.sin(sweep) * rr)
        ctx.stroke()
        # Blinking red danger blip
        if (frame_idx // 4) % 2 == 0:
            ctx.arc(rx + rr * 0.48, ry - rr * 0.42, 12, 0, 2 * math.pi)
            ctx.set_source_rgb(1.0, 0.24, 0.28)
            ctx.fill()
        draw_outlined_text(ctx, str(vdata.get("blip", "100% DETECTED")).upper(), cx_card + 135, ry, 28, fill_rgb=(1.0, 0.36, 0.38), stroke_w=5.5)

    else:  # "title_card" or fallback
        hl = str(vdata.get("headline", "APE WITH WIFI")).upper()
        sub = str(vdata.get("sub", "Modern Survival Guide"))
        lines = fit_and_wrap_text(ctx, hl, bw - 80, 44, max_lines=2)
        for li, ln in enumerate(lines):
            draw_outlined_text(ctx, ln, cx_card, by + bh * 0.40 + li * 54, 44, fill_rgb=ac2, stroke_w=7.5)
        sub_lines = fit_and_wrap_text(ctx, sub, bw - 90, 27, max_lines=2)
        for li, ln in enumerate(sub_lines):
            draw_outlined_text(ctx, ln, cx_card, by + bh * 0.72 + li * 36, 27, fill_rgb=(0.92, 0.96, 1.0), stroke_w=4.5)

    ctx.restore()


_CAPTION_SURFACE_CACHE = {}


def draw_kinetic_captions(ctx: cairo.Context, w: int, h: int, words: list, cur_time: float, accent_rgb, accent2_rgb):
    """
    Renders high-retention word-by-word highlighted 3-4 word caption chunks
    inside the YouTube Shorts & Long-Form UI safe zone!
    """
    if not words:
        return
    chunk_size = 4
    chunks = [words[i : i + chunk_size] for i in range(0, len(words), chunk_size)]
    active_chunk = chunks[-1]
    for ch in chunks:
        if cur_time <= ch[-1]["end"] + 0.04:
            active_chunk = ch
            break

    is_vertical = h > w
    cap_y = h - 300 if is_vertical else h - 108
    base_size = 54 if is_vertical else 42
    strip_h = 140
    strip_top = int(cap_y - strip_h * 0.5)

    active_flags = tuple(wd["start"] - 0.03 <= cur_time <= wd["end"] + 0.05 for wd in active_chunk)
    word_texts = tuple(wd["word"].upper() for wd in active_chunk)
    ckey = (w, is_vertical, word_texts, active_flags, accent2_rgb)

    csurf = _CAPTION_SURFACE_CACHE.get(ckey)
    if csurf is None:
        if len(_CAPTION_SURFACE_CACHE) > 24:
            _CAPTION_SURFACE_CACHE.clear()
        csurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, strip_h)
        cctx = cairo.Context(csurf)
        local_cy = strip_h * 0.5

        cctx.select_font_face("Liberation Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cctx.set_font_size(base_size)
        space_w = 26 if is_vertical else 22

        measured = []
        total_w = 0.0
        for txt, is_now in zip(word_texts, active_flags):
            ww = cctx.text_extents(txt).width * (1.14 if is_now else 1.0)
            measured.append((txt, ww, is_now))
            total_w += ww
        total_w += space_w * max(0, len(measured) - 1)

        max_cap_w = w - 110
        scale_f = min(1.0, max_cap_w / max(1.0, total_w))

        pill_w = total_w * scale_f + 72
        pill_h = (base_size * scale_f) + 42
        rounded_rect(cctx, (w - pill_w) * 0.5, local_cy - pill_h * 0.5, pill_w, pill_h, 24)
        cctx.set_source_rgba(0.03, 0.04, 0.06, 0.82)
        cctx.fill()

        cursor_x = (w - total_w * scale_f) * 0.5
        for txt, ww, is_now in measured:
            fsize = base_size * scale_f * (1.13 if is_now else 1.0)
            col = accent2_rgb if is_now else (1.0, 1.0, 1.0)
            word_cx = cursor_x + (ww * scale_f) * 0.5
            draw_outlined_text(
                cctx,
                txt,
                word_cx,
                local_cy - (5 if is_now else 0),
                fsize,
                fill_rgb=col,
                stroke_w=8.5 * scale_f,
            )
            cursor_x += (ww + space_w) * scale_f
        _CAPTION_SURFACE_CACHE[ckey] = csurf

    ctx.set_source_surface(csurf, 0, strip_top)
    ctx.paint()


def render_scene_frame(
    surface: cairo.ImageSurface,
    w: int,
    h: int,
    beat: dict,
    frame_idx: int,
    cur_time: float,
    hook_badge: str,
    palette_name: str,
):
    ctx = cairo.Context(surface)
    pal_key = beat.get("palette", palette_name) or "slate_teal"
    pal = PALETTES.get(pal_key, PALETTES["slate_teal"])

    draw_background(ctx, w, h, pal_key, hook_badge, frame_idx)

    beat_local = max(0, frame_idx - beat["start_frame"])
    visemes = beat["visemes"]
    energies = beat["energies"]
    v_idx = min(len(visemes) - 1, beat_local)
    viseme = visemes[v_idx]
    energy = energies[v_idx]

    is_vertical = h > w
    if is_vertical:
        # 9:16 Vertical Shorts Layout (1080x1920):
        # Upper stage: Animated Chalkboard Gag Card
        draw_visual_gag(
            ctx,
            bx=76,
            by=210,
            bw=w - 152,
            bh=530,
            visual_type=beat.get("visual", "title_card"),
            vdata=beat.get("visual_data", {}),
            palette_name=pal_key,
            frame_idx=frame_idx,
            beat_local_frame=beat_local,
        )
        # Center-lower stage: Large Expressive 2D Character Rig
        draw_character(
            ctx,
            cx=w * 0.50,
            cy=1175,
            scale=1.95,
            speaker=beat.get("speaker", "milo"),
            pose=beat.get("pose", "pointer"),
            expression=beat.get("expression", "deadpan"),
            viseme=viseme,
            energy=energy,
            frame_idx=frame_idx,
            beat_local_frame=beat_local,
            accent_rgb=pal["accent"],
        )
    else:
        # 16:9 Widescreen Full Episode Layout (1920x1080):
        # Left stage: Expressive 2D Character pointing right at the Widescreen Chalkboard!
        draw_character(
            ctx,
            cx=435,
            cy=585,
            scale=1.78,
            speaker=beat.get("speaker", "milo"),
            pose=beat.get("pose", "pointer"),
            expression=beat.get("expression", "deadpan"),
            viseme=viseme,
            energy=energy,
            frame_idx=frame_idx,
            beat_local_frame=beat_local,
            accent_rgb=pal["accent"],
        )
        draw_visual_gag(
            ctx,
            bx=800,
            by=150,
            bw=1030,
            bh=670,
            visual_type=beat.get("visual", "title_card"),
            vdata=beat.get("visual_data", {}),
            palette_name=pal_key,
            frame_idx=frame_idx,
            beat_local_frame=beat_local,
        )

    draw_kinetic_captions(ctx, w, h, beat.get("words", []), cur_time, pal["accent"], pal["accent2"])
