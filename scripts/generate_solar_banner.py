"""
Generate an animated, seamlessly looping 3D-perspective Solar System GIF banner
for virahitvin8's GitHub Profile README.

Features:
- Evolving cosmic nebula & twinkling starfield
- Smooth Gaussian radial Sun corona with subtle pulse
- All 8 planets + Earth's Moon + Asteroid Belt revolving at integer harmonic
  speeds with true 3D depth sorting and smooth orbital trails
- Earth highlighted with a Remote Sensing orbital ring
- Crisp left-aligned typography and KPI pills over a smooth dark scrim

Author: N. Akshit Vinay
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_GIF = ROOT / "assets" / "solar-system-banner.gif"
PREVIEW_PNG = Path("/home/akshit/.gemini/antigravity/brain/3471d540-7c16-41dd-92c3-3b72528c0175/scratch/solar_preview.png")

W, H = 1000, 250
N_FRAMES = 72
FRAME_MS = 45  # ~22 fps -> 3.24s seamless loop

FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def make_static_backdrop() -> Image.Image:
    """Create cosmic gradient + subtle teal/indigo nebula glow."""
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]

    r = 4 + 9 * x * (1 - y) + 3 * np.sin(x * 3.1)
    g = 8 + 16 * x + 9 * (1 - y)
    b = 20 + 28 * x + 10 * np.sin(y * 2.5)

    dx = (x - 0.77) * 2.0
    dy = (y - 0.51) * 1.0
    dist2 = dx * dx + dy * dy
    nebula1 = np.exp(-dist2 * 3.4)
    nebula2 = np.exp(-(((x - 0.88) * 2.5) ** 2 + ((y - 0.24) * 1.9) ** 2) * 3.5)

    r += 14 * nebula2 + 6 * nebula1
    g += 36 * nebula1 + 14 * nebula2
    b += 56 * nebula1 + 40 * nebula2

    arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def orbit_point(cx: float, cy: float, rx: float, ry: float, tilt_rad: float, theta: float) -> tuple[float, float, float]:
    """Return (x, y, depth_sin) for tilted elliptical orbit."""
    lx = rx * math.cos(theta)
    ly = ry * math.sin(theta)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    px = cx + lx * ct - ly * st
    py = cy + lx * st + ly * ct
    return px, py, math.sin(theta)


def make_sun_sprite(pulse: float) -> Image.Image:
    """Create a smooth Gaussian radial glow sprite for the Sun."""
    size = 96
    half = size / 2.0
    yy, xx = np.mgrid[0:size, 0:size]
    dist = np.sqrt((xx - half) ** 2 + (yy - half) ** 2)

    # Smooth multi-band falloff (core + corona)
    corona = np.exp(-((dist / (18.0 + 1.8 * pulse)) ** 2))
    core = np.exp(-((dist / 10.5) ** 3))

    r = np.clip(255 * (0.98 * corona + 0.3 * core), 0, 255)
    g = np.clip(255 * (0.58 * corona + 0.45 * core), 0, 255)
    b = np.clip(255 * (0.12 * corona + 0.65 * core), 0, 255)
    a = np.clip(255 * np.minimum(1.0, corona * 1.15 + core), 0, 255)

    arr = np.stack([r, g, b, a], axis=-1).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def make_text_overlay() -> Image.Image:
    """Pre-render crisp left-side dark scrim, typography, and KPI pills."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    x = np.linspace(0, 1, W)[None, :]
    alpha = np.clip((0.55 - x) / 0.22, 0.0, 1.0)
    alpha = (alpha ** 1.3) * 225.0
    scrim_arr = np.zeros((H, W, 4), dtype=np.uint8)
    scrim_arr[:, :, 0] = 4
    scrim_arr[:, :, 1] = 9
    scrim_arr[:, :, 2] = 20
    scrim_arr[:, :, 3] = np.broadcast_to(alpha.astype(np.uint8), (H, W))
    layer = Image.alpha_composite(layer, Image.fromarray(scrim_arr, mode="RGBA"))

    draw = ImageDraw.Draw(layer)
    f_eyebrow = ImageFont.truetype(FONT_BOLD, 11)
    f_name = ImageFont.truetype(FONT_BOLD, 37)
    f_sub = ImageFont.truetype(FONT_REG, 15)
    f_pill = ImageFont.truetype(FONT_BOLD, 12)
    f_coord = ImageFont.truetype(FONT_REG, 10)

    for i in range(174):
        t = i / 174.0
        col = (int(20 + 36 * t), int(184 + 5 * t), int(166 + 82 * t), 255)
        draw.line([(36, 38 + i), (40, 38 + i)], fill=col)

    draw.text(
        (54, 42),
        "GEOSPATIAL DATA ANALYTICS  ·  REMOTE SENSING & GIS  ·  PRECISION AGRI",
        font=f_eyebrow,
        fill=(94, 234, 212, 245),
    )
    draw.text((54, 66), "N. Akshit Vinay", font=f_name, fill=(255, 255, 255, 255))
    draw.text(
        (54, 116),
        "Earth Observation · SQL & Python Analytics · Precision Agronomy",
        font=f_sub,
        fill=(203, 213, 225, 245),
    )

    pills = [
        ("M.Sc GIS · 10.0 CGPA", (20, 184, 166), (94, 234, 212)),
        ("B.Sc Agri · 8.78 GPA", (56, 189, 248), (125, 211, 252)),
        ("CSIR–NGRI Trained", (34, 197, 94), (134, 239, 172)),
        ("Agri Express Author", (245, 158, 11), (253, 230, 138)),
    ]
    px = 54
    py = 156
    for text, border_rgb, txt_rgb in pills:
        bbox = draw.textbbox((0, 0), text, font=f_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 20
        ph = 28
        draw.rounded_rectangle(
            [px, py, px + pw, py + ph],
            radius=7,
            fill=(10, 18, 34, 230),
            outline=(*border_rgb, 210),
            width=1,
        )
        draw.text((px + 10, py + 6), text, font=f_pill, fill=(*txt_rgb, 255))
        px += pw + 8

    draw.text(
        (54, 198),
        "EVOLVING SOLAR ORRERY · EARTH OBSERVATION PORTFOLIO",
        font=f_coord,
        fill=(100, 116, 139, 220),
    )
    return layer


def draw_planet(
    draw: ImageDraw.ImageDraw,
    name: str,
    px: float,
    py: float,
    r: float,
    color: tuple[int, int, int],
    phase: float,
) -> None:
    if name == "Saturn":
        rw, rh = r * 2.35, r * 0.72
        draw.arc([px - rw, py - rh, px + rw, py + rh], start=180, end=360, fill=(253, 230, 138, 190), width=3)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(*color, 255), outline=(254, 243, 199, 140), width=1)
        draw.arc([px - rw, py - rh, px + rw, py + rh], start=0, end=180, fill=(254, 240, 138, 240), width=3)
        return

    if name == "Earth":
        hr = r + 4.0
        draw.ellipse([px - hr, py - hr, px + hr, py + hr], outline=(56, 189, 248, 160), width=1)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(14, 165, 233, 255))
        draw.ellipse([px - r * 0.55, py - r * 0.45, px + r * 0.2, py + r * 0.3], fill=(34, 197, 94, 245))
        draw.ellipse([px + r * 0.1, py - r * 0.1, px + r * 0.65, py + r * 0.45], fill=(74, 222, 128, 220))
        mx = px + 11.5 * math.cos(phase * 6.0)
        my = py + 4.8 * math.sin(phase * 6.0)
        draw.ellipse([mx - 1.7, my - 1.7, mx + 1.7, my + 1.7], fill=(226, 232, 240, 245))
        return

    if name == "Jupiter":
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(245, 194, 122, 255))
        draw.line([px - r * 0.85, py - r * 0.25, px + r * 0.85, py - r * 0.25], fill=(180, 83, 9, 200), width=2)
        draw.line([px - r * 0.9, py + r * 0.2, px + r * 0.9, py + r * 0.2], fill=(217, 119, 6, 190), width=2)
        return

    draw.ellipse([px - r, py - r, px + r, py + r], fill=(*color, 255))


def main() -> None:
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW_PNG.parent.mkdir(parents=True, exist_ok=True)
    backdrop = make_static_backdrop()
    text_overlay = make_text_overlay()

    rng = np.random.default_rng(42)
    stars = [
        (
            float(rng.uniform(10, W - 10)),
            float(rng.uniform(8, H - 8)),
            float(rng.uniform(0.6, 1.6)),
            float(rng.uniform(0, 2 * math.pi)),
            int(rng.integers(1, 3)),
        )
        for _ in range(95)
    ]

    cx, cy = 772.0, 126.0
    tilt_rad = math.radians(-10.0)
    ellipticity = 0.36

    # Compact, zero-clipping 8-planet system cleanly inside right half (x=545..995)
    planets = [
        ("Mercury", 34, 2.8, 4, 0.3, (148, 163, 184)),
        ("Venus", 52, 4.2, 3, 1.8, (253, 186, 116)),
        ("Earth", 74, 5.8, 2, 0.9, (56, 189, 248)),
        ("Mars", 96, 4.0, 2, 3.6, (239, 68, 68)),
        ("Jupiter", 136, 9.6, 1, 2.2, (245, 194, 122)),
        ("Saturn", 172, 7.8, 1, 5.1, (250, 204, 21)),
        ("Uranus", 198, 5.0, 1, 0.5, (103, 232, 249)),
        ("Neptune", 220, 4.8, 1, 3.9, (59, 130, 246)),
    ]

    asteroids = [
        (float(rng.uniform(108, 120)), float(rng.uniform(0, 2 * math.pi)), float(rng.uniform(0.7, 1.3)))
        for _ in range(52)
    ]

    frames: list[Image.Image] = []
    for f in range(N_FRAMES):
        t = (2.0 * math.pi * f) / N_FRAMES
        frame = backdrop.copy()
        draw = ImageDraw.Draw(frame, "RGBA")

        for sx, sy, sr, sp, sm in stars:
            bright = int(125 + 115 * math.sin(t * sm + sp))
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(226, 232, 240, bright))

        for name, rx, _, _, _, _ in planets:
            ry = rx * ellipticity
            pts = [orbit_point(cx, cy, rx, ry, tilt_rad, (2 * math.pi * k) / 96)[:2] for k in range(97)]
            orbit_alpha = 78 if name == "Earth" else 38
            orbit_col = (56, 189, 248, orbit_alpha) if name == "Earth" else (148, 163, 184, orbit_alpha)
            draw.line(pts, fill=orbit_col, width=1)

        for arx, ap0, asize in asteroids:
            ax, ay, _ = orbit_point(cx, cy, arx, arx * ellipticity, tilt_rad, ap0 + t)
            draw.ellipse([ax - asize, ay - asize, ax + asize, ay + asize], fill=(148, 163, 184, 115))

        render_queue = []
        for name, rx, prad, spd, p0, col in planets:
            ry = rx * ellipticity
            theta = p0 + spd * t
            px, py, depth = orbit_point(cx, cy, rx, ry, tilt_rad, theta)

            # Smooth continuous fading arc trail
            prev_pt = (px, py)
            for step in range(1, 16):
                tr_theta = theta - step * 0.036 * spd
                tx, ty, _ = orbit_point(cx, cy, rx, ry, tilt_rad, tr_theta)
                ta = max(10, int(170 * (1 - step / 16.0)))
                tw = max(1, int(round(prad * 0.7 * (1 - step / 18.0))))
                draw.line([prev_pt, (tx, ty)], fill=(*col, ta), width=tw)
                prev_pt = (tx, ty)

            render_queue.append((depth, name, px, py, prad, col))

        for depth, name, px, py, prad, col in sorted(render_queue, key=lambda x: x[0]):
            if depth < 0:
                draw_planet(draw, name, px, py, prad, col, t)

        sun_sprite = make_sun_sprite(math.sin(t * 2))
        frame.alpha_composite(sun_sprite, (int(cx - 48), int(cy - 48)))
        draw = ImageDraw.Draw(frame, "RGBA")

        for depth, name, px, py, prad, col in sorted(render_queue, key=lambda x: x[0]):
            if depth >= 0:
                draw_planet(draw, name, px, py, prad, col, t)

        frame = Image.alpha_composite(frame, text_overlay)
        frames.append(frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=256))

        if f == 14:
            frame.convert("RGB").save(PREVIEW_PNG)

    frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=FRAME_MS,
        loop=0,
        optimize=True,
    )
    print(f"Saved animated solar system banner: {OUT_GIF} ({OUT_GIF.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
