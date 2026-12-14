"""
Modular 2D Horror Silhouette Engine for yax_ceritahoror.
Supports 5 selectable shot presets + 'auto_variasi', 2D joint rigging,
contour rim lighting, foreground parallax, and 'charcoal_boil' vs 'smooth' textures.
"""

import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PRESETS = (
    "doorway_threshold",
    "closeup_eyes_mist",
    "cast_shadow",
    "flashlight_window",
    "hand_prop_detail",
)

TEXTURES = ("charcoal_boil", "smooth")


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def smooth_curve(pts, passes: int = 3):
    """Chaikin corner-cutting for organic silhouette curves."""
    pts = list(pts)
    for _ in range(passes):
        new_pts = []
        n = len(pts)
        for i in range(n):
            p0, p1 = pts[i], pts[(i + 1) % n]
            new_pts.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
            new_pts.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
        pts = new_pts
    return pts


def act_palette(act: int):
    """Color script per story act: 1=damp night blue, 2=cold monochrome, 3=crimson-black."""
    if act <= 1:
        return {"bg": (10, 14, 22), "glow": (95, 130, 165), "rim": (165, 195, 225)}
    if act == 2:
        return {"bg": (12, 12, 14), "glow": (125, 120, 124), "rim": (215, 215, 220)}
    return {"bg": (16, 4, 5), "glow": (185, 34, 20), "rim": (235, 68, 42)}


def select_preset_for_scene(scene_idx: int, preset: str = "auto_variasi", act: int = 2) -> str:
    """Returns a locked preset if user specified one, else cycles thoughtfully by act."""
    if preset in PRESETS:
        return preset
    act_order = {
        1: ("flashlight_window", "cast_shadow", "doorway_threshold"),
        2: ("closeup_eyes_mist", "cast_shadow", "hand_prop_detail", "flashlight_window"),
        3: ("doorway_threshold", "hand_prop_detail", "closeup_eyes_mist", "cast_shadow"),
    }
    pool = act_order.get(act, PRESETS)
    return pool[scene_idx % len(pool)]


class SilhouetteContext:
    """Precomputed grids and static textures for fast deterministic 30fps rendering."""

    def __init__(self, width: int = 1920, height: int = 1080, fps: int = 30, texture: str = "charcoal_boil"):
        if texture not in TEXTURES:
            raise ValueError(f"Unknown texture '{texture}', expected one of {TEXTURES}")
        self.w = width
        self.h = height
        self.fps = fps
        self.texture = texture

        yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
        self.xx = xx
        self.yy = yy

        # Seamless periodic radial halo
        halo_r = np.sqrt(((xx - width * 0.5) / (width * 0.30)) ** 2 + ((yy - height * 0.46) / (height * 0.44)) ** 2)
        self.halo_base = np.clip(1.0 - halo_r * 0.72, 0.0, 1.0) ** 1.8

        # Slatted crimson wall backdrop (Ref 2)
        slatted = Image.new("RGB", (width, height), (16, 4, 5))
        sd = ImageDraw.Draw(slatted)
        for y in range(0, height, 42):
            shade = 38 + int(20 * math.sin(y * 0.015))
            sd.rectangle([0, y, width, y + 36], fill=(shade, 6, 7))
            sd.line([(0, y + 38), (width, y + 38)], fill=(10, 2, 3), width=4)
        self.slatted_bg = np.asarray(slatted, dtype=np.float32)

        # Precompute 6 charcoal edge noise banks for 10fps line boil (changes every 3 frames @ 30fps)
        rng = np.random.default_rng(777)
        self.boil_banks = []
        for _ in range(6):
            coarse = rng.normal(0.0, 28.0, (height // 6, width // 6)).astype(np.float32)
            up = np.repeat(np.repeat(coarse, 6, axis=0), 6, axis=1)
            self.boil_banks.append(up)


def _draw_jointed_limb(draw: ImageDraw.ImageDraw, p0, angle_deg: float, length: float, w0: float, w1: float, fill):
    rad = math.radians(angle_deg)
    p1 = (p0[0] + math.cos(rad) * length, p0[1] + math.sin(rad) * length)
    nx, ny = -math.sin(rad), math.cos(rad)
    poly = [
        (p0[0] + nx * w0, p0[1] + ny * w0),
        (p1[0] + nx * w1, p1[1] + ny * w1),
        (p1[0] - nx * w1, p1[1] - ny * w1),
        (p0[0] - nx * w0, p0[1] - ny * w0),
    ]
    draw.polygon(poly, fill=fill)
    draw.ellipse([p1[0] - w1, p1[1] - w1, p1[0] + w1, p1[1] + w1], fill=fill)
    return p1


def draw_rigged_silhouette(
    draw: ImageDraw.ImageDraw,
    cx: float,
    bottom_y: float,
    height: float,
    head_snap_deg: float = 0.0,
    breath: float = 0.0,
    left_arm=(102.0, 96.0),
    right_arm=(78.0, 84.0),
    hair_sway: float = 0.0,
    long_hair: bool = True,
    color=(6, 5, 7, 255),
):
    """Draws a 2D horror silhouette with articulated shoulder/elbow joints and head-snap angle."""
    head_r = height * 0.102
    breath_dy = breath * height * 0.008
    snap_rad = math.radians(head_snap_deg)
    hx = cx + math.sin(snap_rad) * head_r * 0.9
    hy = bottom_y - height + head_r * 1.15 + breath_dy
    shoulder_y = hy + head_r * 1.28
    waist_y = bottom_y - height * 0.42
    sw = height * 0.145 * (1.0 + 0.025 * breath)
    hw = height * 0.19 if long_hair else height * 0.13

    body_ctrl = [
        (cx - head_r * 0.35, shoulder_y - 6),
        (cx - sw * 0.78, shoulder_y + 2),
        (cx - sw * 1.04, shoulder_y + height * 0.07),
        (cx - sw * 0.82, waist_y),
        (cx - hw, bottom_y - height * 0.03),
        (cx - hw * 0.4, bottom_y),
        (cx + hw * 0.4, bottom_y),
        (cx + hw, bottom_y - height * 0.03),
        (cx + sw * 0.82, waist_y),
        (cx + sw * 1.04, shoulder_y + height * 0.07),
        (cx + sw * 0.78, shoulder_y + 2),
        (cx + head_r * 0.35, shoulder_y - 6),
    ]
    draw.polygon(smooth_curve(body_ctrl), fill=color)

    # Articulated arms: (upper_angle_deg, forearm_angle_deg)
    u_len, f_len = height * 0.21, height * 0.20
    lw0, lw1, lw2 = height * 0.026, height * 0.019, height * 0.013

    l_sh = (cx - sw * 0.88, shoulder_y + height * 0.03)
    l_elb = _draw_jointed_limb(draw, l_sh, left_arm[0], u_len, lw0, lw1, color)
    _draw_jointed_limb(draw, l_elb, left_arm[1], f_len, lw1, lw2, color)

    r_sh = (cx + sw * 0.88, shoulder_y + height * 0.03)
    r_elb = _draw_jointed_limb(draw, r_sh, right_arm[0], u_len, lw0, lw1, color)
    _draw_jointed_limb(draw, r_elb, right_arm[1], f_len, lw1, lw2, color)

    # Neck & head
    draw.line([(cx, shoulder_y + 8), (hx, hy + head_r * 0.5)], fill=color, width=max(6, int(head_r * 0.55)))
    draw.ellipse([hx - head_r * 0.92, hy - head_r * 1.08, hx + head_r * 0.92, hy + head_r * 1.05], fill=color)

    if long_hair:
        hair_ctrl = [
            (hx - head_r * 1.08, hy - head_r * 0.2),
            (hx - head_r * 0.82, hy - head_r * 1.12),
            (hx, hy - head_r * 1.22),
            (hx + head_r * 0.82, hy - head_r * 1.12),
            (hx + head_r * 1.08, hy - head_r * 0.2),
            (hx + head_r * 1.38 + hair_sway * 18, hy + head_r * 1.8),
            (hx + head_r * 1.25 + hair_sway * 28, hy + head_r * 3.1),
            (hx + head_r * 0.55 + hair_sway * 14, hy + head_r * 2.4),
            (hx - head_r * 0.55 + hair_sway * 14, hy + head_r * 2.4),
            (hx - head_r * 1.25 + hair_sway * 28, hy + head_r * 3.1),
            (hx - head_r * 1.38 + hair_sway * 18, hy + head_r * 1.8),
        ]
        draw.polygon(smooth_curve(hair_ctrl), fill=color)
        for sign in (-1, 1):
            for k in range(3):
                sx = hx + sign * head_r * (0.95 + 0.14 * k)
                tx = sx + sign * (18 + k * 12) + hair_sway * (18 + k * 6)
                ty = hy + head_r * (2.5 + 0.55 * k)
                draw.line([(sx, hy - head_r * 0.2), (tx, ty)], fill=color, width=max(3, int(head_r * 0.12)))
    else:
        for ang_deg in range(-165, 175, 22):
            ang = math.radians(ang_deg)
            bx = hx + math.cos(ang) * head_r * 0.78
            by = hy + math.sin(ang) * head_r * 0.78
            len_f = 1.25 + 0.22 * math.sin(ang_deg * 1.7 + hair_sway * 2.0)
            tx = hx + math.cos(ang) * head_r * len_f
            ty = hy + math.sin(ang) * head_r * len_f
            draw.line([(bx, by), (tx, ty)], fill=color, width=max(4, int(head_r * 0.16)))

    return hx, hy, head_r


def _apply_rim_and_texture(
    ctx: SilhouetteContext,
    bg: np.ndarray,
    ov: Image.Image,
    t_local: float,
    rim_color=(220, 65, 45),
    rim_shift=(5, -2),
    rim_strength: float = 0.55,
) -> np.ndarray:
    """Applies charcoal boil texture on alpha contour + directional rim light over background."""
    ov_arr = np.asarray(ov, dtype=np.float32)
    alpha = ov_arr[..., 3]

    if ctx.texture == "charcoal_boil":
        boil_idx = int(t_local * 10.0) % len(ctx.boil_banks)
        edge_band = np.clip((alpha * (255.0 - alpha)) / (127.5 ** 2), 0.0, 1.0)
        alpha = np.clip(alpha + ctx.boil_banks[boil_idx] * edge_band, 0.0, 255.0)

    a = (alpha / 255.0)[..., None]

    # Rim light from shifted alpha difference
    shifted_a = np.roll(np.roll(a, rim_shift[0], axis=1), rim_shift[1], axis=0)
    rim_mask = np.clip(a - shifted_a, 0.0, 1.0) * rim_strength

    fg_rgb = ov_arr[..., :3] + np.array(rim_color, dtype=np.float32).reshape(1, 1, 3) * rim_mask
    fg_rgb = np.clip(fg_rgb, 0.0, 255.0)
    return np.clip(bg * (1.0 - a) + fg_rgb * a, 0.0, 255.0)


def _add_foreground_parallax(frame: np.ndarray, w: int, h: int, p: float) -> np.ndarray:
    """Adds subtle foreground doorframe/branch parallax silhouette on left & right edges."""
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    shift = int(28 * p)
    # Left pillar / door edge
    d.rectangle([0, 0, 95 - shift, h], fill=(3, 2, 4, 215))
    # Right crooked branch tips
    d.polygon([(w, 0), (w - 130 - shift, 0), (w - 40 - shift, 280), (w, 340)], fill=(3, 2, 4, 200))
    fg_blur = fg.filter(ImageFilter.GaussianBlur(radius=3))
    fg_arr = np.asarray(fg_blur, dtype=np.float32)
    a = fg_arr[..., 3:4] / 255.0
    return frame * (1.0 - a) + fg_arr[..., :3] * a


def render_silhouette_frame(
    ctx: SilhouetteContext,
    preset: str,
    t_local: float,
    dur: float,
    act: int = 2,
) -> np.ndarray:
    """Renders one 1920x1080 uint8 RGB24 frame for the requested silhouette preset."""
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset '{preset}', expected one of {PRESETS}")

    p = ease_in_out(t_local / max(0.01, dur))
    pal = act_palette(act)
    w, h = ctx.w, ctx.h

    if preset == "doorway_threshold":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        door_cx, door_w_max = int(w * 0.66), 390
        door_w = int(door_w_max * (0.24 + 0.76 * ease_out_cubic(clamp01(t_local / (dur * 0.85)))))
        dt, db = 155, 860
        dl, dr = door_cx - door_w // 2, door_cx + door_w // 2
        d.polygon([(dl, db), (dr, db), (dr + 440, h), (dl - 650, h)], fill=(145, 24, 12, 235))
        d.rectangle([door_cx - door_w_max // 2 - 14, dt - 14, door_cx + door_w_max // 2 + 14, db + 8], fill=(10, 3, 4, 255))
        d.rectangle([dl, dt, dr, db], fill=(225, 42, 16, 255))
        if door_w > 60:
            pad = max(10, int(door_w * 0.16))
            d.rectangle([dl + pad, dt + 24, dr - pad, db], fill=(250, 92, 30, 255))

        fig_h = 540 + 50 * p
        hx, hy, hr = draw_rigged_silhouette(
            d, door_cx + 10 * math.sin(t_local * 1.4), db, fig_h,
            head_snap_deg=-8.0, breath=math.sin(t_local * 2.1),
            left_arm=(100, 92), right_arm=(72, 48 - 20 * p),
            hair_sway=math.sin(t_local * 2.2) * 0.4, long_hair=True, color=(20, 4, 5, 255),
        )
        for ex in (hx - hr * 0.34, hx + hr * 0.34):
            d.ellipse([ex - 6, hy - 5, ex + 6, hy + 5], fill=(255, 240, 205, 255))
        draw_rigged_silhouette(
            d, 490 - 16 * p, 945, 395, head_snap_deg=12.0,
            left_arm=(96, 95), right_arm=(84, 82),
            hair_sway=math.sin(t_local * 1.8) * 0.3, long_hair=False, color=(6, 4, 6, 255),
        )
        comp = _apply_rim_and_texture(ctx, ctx.slatted_bg, ov, t_local, rim_color=pal["rim"])
        comp = _add_foreground_parallax(comp, w, h, p)
        return np.clip(comp, 0, 255).astype(np.uint8)

    if preset == "closeup_eyes_mist":
        bg = np.zeros((h, w, 3), dtype=np.float32)
        for c in range(3):
            bg[..., c] = pal["bg"][c] + ctx.halo_base * pal["glow"][c] * (0.8 + 0.25 * p)
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        fig_h = 1150 + 220 * p
        cx = w * 0.5 + 14 * math.sin(t_local * 0.9)
        bot_y = h + 460 - 20 * p
        snap = 32.0 * ease_out_cubic(clamp01((t_local - dur * 0.55) / 0.14)) if t_local > dur * 0.55 else 4.0 * math.sin(t_local * 1.4)
        hx, hy, hr = draw_rigged_silhouette(
            od, cx, bot_y, fig_h, head_snap_deg=snap, breath=math.sin(t_local * 2.0),
            hair_sway=math.sin(t_local * 2.5) * 1.1, long_hair=True, color=(5, 5, 6, 255),
        )
        comp = _apply_rim_and_texture(ctx, bg, ov, t_local, rim_color=pal["rim"], rim_strength=0.4)

        # Blink briefly mid-shot, then piercing white eyes
        blink = 0.15 if (0.42 < (t_local / max(0.01, dur)) < 0.47) else 1.0
        eye_sep = hr * 0.34
        eye_r = 9.0 + 4.0 * p
        eye_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ed = ImageDraw.Draw(eye_layer)
        for ex in (hx - eye_sep, hx + eye_sep):
            ed.ellipse([ex - eye_r * 2.5, hy - eye_r * 2.0 * blink, ex + eye_r * 2.5, hy + eye_r * 2.0 * blink], fill=(255, 255, 255, 115))
            ed.ellipse([ex - eye_r, hy - eye_r * 0.85 * blink, ex + eye_r, hy + eye_r * 0.85 * blink], fill=(255, 255, 255, 255))
        eb_arr = np.asarray(eye_layer.filter(ImageFilter.GaussianBlur(radius=9)), dtype=np.float32)
        ea = eb_arr[..., 3:4] / 255.0
        comp = np.clip(comp + eb_arr[..., :3] * ea, 0, 255)
        el_arr = np.asarray(eye_layer, dtype=np.float32)
        la = el_arr[..., 3:4] / 255.0
        comp = np.clip(comp * (1.0 - la * 0.85) + el_arr[..., :3] * la, 0, 255)
        return comp.astype(np.uint8)

    if preset == "cast_shadow":
        # Elongated distorted wall shadow looming while human stands small
        bg = np.zeros((h, w, 3), dtype=np.float32)
        grad = np.clip(1.0 - np.abs(ctx.xx - w * 0.62) / (w * 0.55), 0.0, 1.0)[..., None]
        for c in range(3):
            bg[..., c] = pal["bg"][c] + grad[..., 0] * pal["glow"][c] * 0.65
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        # Giant warped shadow stretching up the wall with unnaturally long reaching arm
        draw_rigged_silhouette(
            od, cx=w * 0.62, bottom_y=h + 80, height=820 + 260 * p,
            head_snap_deg=-25.0 * p, left_arm=(110, 120), right_arm=(15 - 35 * p, -10 - 25 * p),
            hair_sway=math.sin(t_local * 2.0) * 0.7, long_hair=True, color=(7, 5, 8, 225),
        )
        comp = _apply_rim_and_texture(ctx, bg, ov, t_local, rim_color=pal["rim"], rim_strength=0.25)
        comp = _add_foreground_parallax(comp, w, h, p)
        return np.clip(comp, 0, 255).astype(np.uint8)

    if preset == "flashlight_window":
        # Sweeping flashlight cone or lightning flash revealing silhouette behind window bars
        sweep_x = w * (0.18 + 0.64 * p)
        cone_dist = np.sqrt(((ctx.xx - sweep_x) / 340.0) ** 2 + ((ctx.yy - h * 0.48) / 360.0) ** 2)
        beam = np.clip(1.0 - cone_dist, 0.0, 1.0) ** 1.6
        lightning = 0.85 if (0.58 < (t_local / max(0.01, dur)) < 0.64) else 0.0
        light = np.clip(beam * 0.85 + lightning, 0.04, 1.0)

        bg = np.zeros((h, w, 3), dtype=np.float32)
        for c in range(3):
            bg[..., c] = pal["bg"][c] + light * (pal["glow"][c] * 1.15 + lightning * 140.0)

        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        # Window bars
        for bx in range(420, 1520, 210):
            od.rectangle([bx, 0, bx + 22, h], fill=(5, 5, 7, 240))
        od.rectangle([0, 490, w, 514], fill=(5, 5, 7, 240))
        hx, hy, hr = draw_rigged_silhouette(
            od, cx=w * 0.56, bottom_y=h + 40, height=790,
            head_snap_deg=18.0 * p, breath=math.sin(t_local * 2.4),
            left_arm=(105, 110), right_arm=(75, 70),
            hair_sway=math.sin(t_local * 2.0) * 0.5, long_hair=True, color=(6, 6, 8, 255),
        )
        for ex in (hx - hr * 0.34, hx + hr * 0.34):
            od.ellipse([ex - 5, hy - 4, ex + 5, hy + 4], fill=(255, 245, 225, int(190 + 65 * lightning)))
        comp = _apply_rim_and_texture(ctx, bg, ov, t_local, rim_color=pal["rim"], rim_strength=0.45)
        return np.clip(comp, 0, 255).astype(np.uint8)

    # hand_prop_detail: Articulated long-fingered hand reaching toward door handle / shoulder
    bg = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        bg[..., c] = pal["bg"][c] + ctx.halo_base * pal["glow"][c] * 0.9
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # Door knob/frame on right
    od.rectangle([1460, 0, w, h], fill=(12, 8, 10, 235))
    od.ellipse([1425, 540, 1485, 600], fill=(15, 10, 12, 255))
    # Articulated arm + elongated fingers creeping from left
    reach = ease_out_cubic(p)
    elbow = _draw_jointed_limb(od, (-40, 740), -12.0 + 4.0 * reach, 680 + 180 * reach, 62, 44, (5, 4, 6, 255))
    wrist = _draw_jointed_limb(od, elbow, -4.0 - 5.0 * reach, 480 + 140 * reach, 42, 28, (5, 4, 6, 255))
    for f_idx, ang in enumerate((-22, -10, 2, 14, 28)):
        _draw_jointed_limb(od, wrist, ang - 4 * math.sin(t_local * 3 + f_idx), 145 - abs(f_idx - 2) * 18, 11, 4, (5, 4, 6, 255))
    comp = _apply_rim_and_texture(ctx, bg, ov, t_local, rim_color=pal["rim"], rim_shift=(4, -4), rim_strength=0.6)
    comp = _add_foreground_parallax(comp, w, h, p)
    return np.clip(comp, 0, 255).astype(np.uint8)


def export_overlay_sprite(out_png_path: str, height: int = 760, pose: str = "reach", texture: str = "charcoal_boil"):
    """Exports a reusable transparent RGBA horror silhouette sprite for FFmpeg overlay."""
    w, h = 560, height + 110
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    arm_r = (35.0, 10.0) if pose == "reach" else (80.0, 86.0)
    draw_rigged_silhouette(
        od, cx=w * 0.5, bottom_y=h - 10, height=height,
        head_snap_deg=-12.0, left_arm=(102, 98), right_arm=arm_r,
        hair_sway=0.35, long_hair=True, color=(5, 4, 6, 200),
    )
    if texture == "charcoal_boil":
        ov = ov.filter(ImageFilter.GaussianBlur(radius=2.5))
    ov.save(out_png_path)
    return out_png_path
