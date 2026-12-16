"""
Cosmic Aurora x Icy Crystal 3D Particle Christmas Tree — Python HDR Bloom Renderer
Fuses Video 1 (Cosmic Singularity, Galactic Rings, Iridescent Crystal Orb, Diamond Flares)
and Video 2 (Icy Comet, 3D Glowing Spiral Ribbon, 6-Point Snowflake, Holographic Particle Tree).

Dependencies: numpy, pillow (PIL)
Usage:
    python3 python/render_christmas.py
    python3 python/render_christmas.py --width 600 --height 740 --frames 96 --fps 20
"""

import argparse
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def project_3d(x, y, z, w, h, scale, fov=720.0, cam_z=340.0):
    s = fov / (fov + z + cam_z)
    sx = w * 0.5 + x * s * scale
    sy = h * 0.5 + y * s * scale
    return sx, sy, s * scale


def rot_y(x, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return x * c - z * s, x * s + z * c


def add_points_hdr(buf, sx, sy, colors, weights):
    """Vectorized additive splatting of glowing points into float32 HDR buffer (H, W, 3)."""
    h, w, _ = buf.shape
    ix = np.rint(sx).astype(np.int32)
    iy = np.rint(sy).astype(np.int32)
    mask = (ix >= 1) & (ix < w - 1) & (iy >= 1) & (iy < h - 1) & (weights > 0.01)
    ix, iy = ix[mask], iy[mask]
    cw = colors[mask] * weights[mask, None]

    # Soft 3x3 cross kernel for crisp luminous sub-pixel particles
    np.add.at(buf, (iy, ix), cw)
    np.add.at(buf, (iy - 1, ix), cw * 0.35)
    np.add.at(buf, (iy + 1, ix), cw * 0.35)
    np.add.at(buf, (iy, ix - 1), cw * 0.35)
    np.add.at(buf, (iy, ix + 1), cw * 0.35)


def render_animation(width=420, height=520, n_frames=84, fps=18, out_path="python/christmas_tree_preview.gif"):
    rng = np.random.default_rng(20261225)
    scale = min(width / 540.0, height / 640.0) * 1.05

    TREE_TOP = -215.0
    TREE_BOT = 175.0
    TREE_H = TREE_BOT - TREE_TOP
    BASE_Y = 212.0

    # Palette (RGB in 0..1)
    PALETTE = np.array([
        [1.00, 1.00, 1.00],  # pure white
        [0.88, 0.95, 1.00],  # ice white
        [0.73, 0.90, 0.99],  # icy blue
        [0.49, 0.83, 0.99],  # sky cyan
        [0.22, 0.74, 0.97],  # electric cyan
        [0.99, 0.90, 0.54],  # champagne gold (Video 1)
        [0.77, 0.71, 0.99],  # aurora violet (Video 1)
        [0.98, 0.66, 0.83],  # rose starlight (Video 1)
    ], dtype=np.float32)

    # 1. Background Snow
    N_SNOW = 160
    snow_x = rng.uniform(-340, 340, N_SNOW)
    snow_y = rng.uniform(-340, 340, N_SNOW)
    snow_z = rng.uniform(-160, 260, N_SNOW)
    snow_vy = rng.uniform(22, 55, N_SNOW)
    snow_ph = rng.uniform(0, math.tau, N_SNOW)

    # 2. Galactic Concentric Base Rings (Video 1 + Video 2)
    N_RINGS = 700
    ring_band = np.arange(N_RINGS) % 3
    r_mins = np.where(ring_band == 0, 40.0, np.where(ring_band == 1, 95.0, 165.0))
    r_maxs = np.where(ring_band == 0, 88.0, np.where(ring_band == 1, 158.0, 235.0))
    ring_r = rng.uniform(r_mins, r_maxs)
    ring_ang = rng.uniform(0, math.tau, N_RINGS)
    ring_spd = np.where(ring_band == 0, 1.5, np.where(ring_band == 1, 1.0, 0.65))
    ring_col = PALETTE[rng.integers(0, len(PALETTE), N_RINGS)]

    # 3. 3D Holographic Tree Particles (4,200 + trunk)
    N_TREE = 4200
    u = rng.random(N_TREE)
    t = u ** 0.62
    ty = TREE_TOP + t * TREE_H
    tier_wave = 0.82 + 0.18 * (np.sin(t * 7.5 * math.tau) ** 2)
    max_r = (8.0 + 185.0 * (t ** 1.04)) * tier_wave
    is_core = rng.random(N_TREE) < 0.34
    r = np.where(is_core, max_r * (rng.random(N_TREE) ** 1.35) * 0.52,
                 max_r * (0.32 + 0.68 * (rng.random(N_TREE) ** 0.55)))
    ang = rng.uniform(0, math.tau, N_TREE)
    tx = r * np.cos(ang)
    tz = r * np.sin(ang)
    ty = ty + rng.uniform(-5, 5, N_TREE)

    # Burst origins at apex
    b_ang = rng.uniform(0, math.tau, N_TREE)
    b_r = rng.uniform(30, 145, N_TREE)
    bx = np.cos(b_ang) * b_r
    by = TREE_TOP - 15 + rng.uniform(-65, 65, N_TREE)
    bz = np.sin(b_ang) * b_r
    t_delay = (1.0 - t) * 0.35 + rng.uniform(0, 0.28, N_TREE)
    t_phase = rng.uniform(0, math.tau, N_TREE)
    c_idx = np.where(r / np.maximum(max_r, 1.0) < 0.34, 0, rng.integers(0, len(PALETTE), N_TREE))
    t_col = PALETTE[c_idx]

    # Trunk particles
    N_TRUNK = 280
    tt = rng.random(N_TRUNK)
    tr_y = TREE_BOT - 6 + tt * (BASE_Y - TREE_BOT + 10)
    tr_r = (12 + 38 * (tt ** 1.6)) * rng.uniform(0.18, 1.0, N_TRUNK)
    tr_ang = rng.uniform(0, math.tau, N_TRUNK)
    tx = np.concatenate([tx, tr_r * np.cos(tr_ang)])
    ty = np.concatenate([ty, tr_y])
    tz = np.concatenate([tz, tr_r * np.sin(tr_ang)])
    bx = np.concatenate([bx, rng.uniform(-30, 30, N_TRUNK)])
    by = np.concatenate([by, np.full(N_TRUNK, TREE_TOP)])
    bz = np.concatenate([bz, rng.uniform(-30, 30, N_TRUNK)])
    t_delay = np.concatenate([t_delay, rng.uniform(0.3, 0.6, N_TRUNK)])
    t_phase = np.concatenate([t_phase, rng.uniform(0, math.tau, N_TRUNK)])
    t_col = np.vstack([t_col, PALETTE[rng.integers(0, 5, N_TRUNK)]])

    # 4. Dual 3D Spiral Ribbons
    S_STEPS = 420
    su = np.linspace(0.0, 1.0, S_STEPS)
    st = 1.0 - su
    s1_th = su * 5.4 * math.tau
    s1_r = 7.0 + 198.0 * (st ** 1.06)
    s1_x, s1_y, s1_z = s1_r * np.cos(s1_th), TREE_TOP + 5 + st * (TREE_H - 5), s1_r * np.sin(s1_th)

    s2_th = su * 4.8 * math.tau + math.pi
    s2_r = 6.0 + 185.0 * (st ** 1.06)
    s2_x, s2_y, s2_z = s2_r * np.cos(s2_th), TREE_TOP + 7 + st * (TREE_H - 7), s2_r * np.sin(s2_th)

    # Pre-build subtle radial background
    yy, xx = np.mgrid[0:height, 0:width]
    nx = (xx - width * 0.5) / (width * 0.5)
    ny = (yy - height * 0.45) / (height * 0.5)
    bg_falloff = np.exp(-(nx * nx + ny * ny) * 1.9)
    bg_base = np.zeros((height, width, 3), dtype=np.float32)
    bg_base[:, :, 0] = 0.008 + 0.032 * bg_falloff
    bg_base[:, :, 1] = 0.014 + 0.068 * bg_falloff
    bg_base[:, :, 2] = 0.035 + 0.145 * bg_falloff

    # Load a nice script/serif font if available on macOS/Linux
    font = None
    for fpath in [
        "/System/Library/Fonts/Supplemental/SnellRoundhand.ttc",
        "/System/Library/Fonts/Supplemental/Brush Script.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
    ]:
        if os.path.exists(fpath):
            try:
                font = ImageFont.truetype(fpath, int(height * 0.072))
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    frames = []
    total_sec = n_frames / float(fps)

    for f_idx in range(n_frames):
        sec = (f_idx / float(n_frames)) * 7.2  # Map full 5-act 7.2s story cleanly into n_frames
        yaw = sec * 0.55

        buf = bg_base.copy()

        # 1. Snowfall
        sy_cur = ((snow_y + sec * snow_vy + 340) % 680) - 340
        sx_cur = snow_x + np.sin(sec * 1.1 + snow_ph) * 14
        psx, psy, pss = project_3d(sx_cur, sy_cur, snow_z, width, height, scale)
        tw_snow = 0.35 + 0.55 * (0.5 + 0.5 * np.sin(sec * 2.5 + snow_ph))
        add_points_hdr(buf, psx, psy, np.tile(np.array([0.85, 0.94, 1.0], np.float32), (N_SNOW, 1)), tw_snow * 0.85)

        # 2. Act 1 (0.0 - 1.3s): Cosmic Singularity & Horizontal Anamorphic Flare (Video 1)
        if sec < 1.35:
            p = sec / 1.35
            f_str = (p / 0.45) if p < 0.45 else max(0.0, 1.0 - (p - 0.45) / 0.55)
            cy_i = int(height * 0.52)
            # Horizontal lens flare line
            flare_w = max(8, int(width * 0.48 * f_str))
            x_idx = np.arange(max(0, width // 2 - flare_w), min(width, width // 2 + flare_w))
            dist_x = np.abs(x_idx - width * 0.5) / max(flare_w, 1)
            fall = np.exp(-dist_x * 2.6) * f_str * 1.8
            for dy in (-1, 0, 1):
                w_dy = 1.0 if dy == 0 else 0.45
                buf[cy_i + dy, x_idx, 0] += fall * 0.82 * w_dy
                buf[cy_i + dy, x_idx, 1] += fall * 0.88 * w_dy
                buf[cy_i + dy, x_idx, 2] += fall * 1.00 * w_dy

        # 3. Act 2+ (0.9s+): Concentric Galactic Base Rings
        if sec >= 0.85:
            rfade = min(1.0, (sec - 0.85) / 0.7)
            rscale = 0.35 + 0.65 * min(1.0, (sec - 0.85) / 0.9)
            ra = ring_ang + sec * ring_spd
            rx, rz = rot_y(np.cos(ra) * ring_r * rscale, np.sin(ra) * ring_r * rscale, yaw * 0.35)
            prx, pry, prs = project_3d(rx, np.full_like(rx, BASE_Y), rz, width, height, scale)
            add_points_hdr(buf, prx, pry, ring_col, np.full(N_RINGS, rfade * 0.78, dtype=np.float32))

        # 4. Act 3+ (1.5s+): Dual 3D Helical Spiral Ribbons
        if sec >= 1.5:
            prog = min(1.0, (sec - 1.5) / 1.75)
            k = max(2, int(prog * S_STEPS))
            # Main icy-white helix
            rx1, rz1 = rot_y(s1_x[:k], s1_z[:k], yaw)
            px1, py1, _ = project_3d(rx1, s1_y[:k], rz1, width, height, scale)
            depth1 = np.where(rz1 >= 0, 1.45, 0.52).astype(np.float32)
            add_points_hdr(buf, px1, py1, np.tile(np.array([0.86, 0.97, 1.0], np.float32), (k, 1)), depth1)

            # Secondary aurora lavender-gold helix
            rx2, rz2 = rot_y(s2_x[:k], s2_z[:k], yaw)
            px2, py2, _ = project_3d(rx2, s2_y[:k], rz2, width, height, scale)
            depth2 = np.where(rz2 >= 0, 0.95, 0.32).astype(np.float32)
            add_points_hdr(buf, px2, py2, np.tile(np.array([0.82, 0.68, 0.99], np.float32), (k, 1)), depth2)

        # 5. Act 4+ (3.0s+): 3D Holographic Particle Tree Materialization & Rotation
        if sec >= 3.0:
            ft = sec - 3.0
            local_t = np.clip((ft - t_delay) / 0.85, 0.0, 1.0)
            ease = 1.0 - (1.0 - local_t) ** 3
            wx = bx + (tx - bx) * ease
            wy = by + (ty - by) * ease
            wz = bz + (tz - bz) * ease
            rx, rz = rot_y(wx, wz, yaw)
            px, py, _ = project_3d(rx, wy, rz, width, height, scale)
            depth_w = np.clip((rz + 220.0) / 420.0, 0.28, 1.15)
            tw = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(sec * 3.4 + t_phase))
            add_points_hdr(buf, px, py, t_col, (ease * depth_w * tw * 1.15).astype(np.float32))

        # Filmic Tone Mapping + Real Gaussian Bloom!
        ldr = np.clip((buf / (buf + 0.65)) * 255.0, 0, 255).astype(np.uint8)
        base_img = Image.fromarray(ldr, mode="RGB")

        # Multi-pass Bloom (extract brights -> blur -> additive screen blend)
        bloom_src = np.clip((buf - 0.35) * 210.0, 0, 255).astype(np.uint8)
        bloom_img = Image.fromarray(bloom_src, mode="RGB").filter(ImageFilter.GaussianBlur(radius=4.5))
        comp = np.clip(np.asarray(base_img, dtype=np.float32) + np.asarray(bloom_img, dtype=np.float32) * 0.95, 0, 255).astype(np.uint8)
        frame = Image.fromarray(comp, mode="RGB")

        # 6. Vector Overlay: Fused Iridescent Crystal Orb + 6-Point Snowflake Topper + "Merry Christmas"
        draw = ImageDraw.Draw(frame, "RGBA")
        if sec >= 3.15:
            bloom_t = min(1.0, (sec - 3.15) / 0.65)
            ease_t = 1.0 - (1.0 - bloom_t) ** 3
            top_x, top_y, top_s = project_3d(0.0, TREE_TOP - 30.0, 0.0, width, height, scale)
            rad = 26.0 * top_s * ease_t
            # Iridescent Crystal Orb rim
            draw.ellipse([top_x - rad * 1.15, top_y - rad * 1.15, top_x + rad * 1.15, top_y + rad * 1.15],
                         fill=(160, 215, 255, int(48 * ease_t)),
                         outline=(196, 181, 253, int(210 * ease_t)), width=2)
            # 6-Point Crystalline Snowflake arms
            for k in range(6):
                a = k * (math.pi / 3.0) + sec * 0.35
                ca, sa = math.cos(a), math.sin(a)
                draw.line([(top_x, top_y), (top_x + ca * rad, top_y + sa * rad)],
                          fill=(255, 255, 255, int(245 * ease_t)), width=2)
                for frac, blen in [(0.45, 0.32), (0.72, 0.25)]:
                    bx0, by0 = top_x + ca * rad * frac, top_y + sa * rad * frac
                    for sgn in (-1, 1):
                        ba = a + sgn * 0.84
                        draw.line([(bx0, by0), (bx0 + math.cos(ba) * rad * blen, by0 + math.sin(ba) * rad * blen)],
                                  fill=(224, 242, 254, int(220 * ease_t)), width=1)
            # Bright diamond core
            draw.ellipse([top_x - 4, top_y - 4, top_x + 4, top_y + 4], fill=(255, 255, 255, 255))

        # Cursive "Merry Christmas" fade-in (sec >= 4.2)
        if sec >= 4.2:
            t_alpha = int(min(1.0, (sec - 4.2) / 1.1) * 245)
            txt = "Merry Christmas"
            bbox = draw.textbbox((0, 0), txt, font=font)
            tw_px = bbox[2] - bbox[0]
            tx_pos = (width - tw_px) * 0.5
            ty_pos = height * 0.875
            draw.text((tx_pos, ty_pos), txt, font=font, fill=(125, 211, 252, int(t_alpha * 0.55)))
            draw.text((tx_pos, ty_pos - 1), txt, font=font, fill=(248, 250, 252, t_alpha))

        frames.append(frame.convert("P", palette=Image.ADAPTIVE, colors=192))

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=int(1000 / fps),
        loop=0,
        optimize=True,
    )
    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"Rendered {n_frames} frames ({width}x{height} @ {fps}fps) -> {out_path} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Cosmic x Icy 3D Particle Christmas Tree animation")
    parser.add_argument("--width", type=int, default=420)
    parser.add_argument("--height", type=int, default=520)
    parser.add_argument("--frames", type=int, default=84)
    parser.add_argument("--fps", type=int, default=18)
    parser.add_argument("--out", type=str, default="python/christmas_tree_preview.gif")
    args = parser.parse_args()
    render_animation(args.width, args.height, args.frames, args.fps, args.out)
