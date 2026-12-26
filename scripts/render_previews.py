#!/usr/bin/python3
"""
Renders all animation GIFs, pose map, cursor directions chart, expressions card,
idle-jump-idle transition GIF, and full Donut showcase GIF + MP4.
"""
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "/home/antigravity/donut"
ANIM_DIR = os.path.join(OUT_DIR, "animations")
PREV_DIR = os.path.join(OUT_DIR, "previews")
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(PREV_DIR, exist_ok=True)

CW, CH = 192, 208
COLS, ROWS = 8, 11

ROW_SPECS = [
    (0, "idle",          6, [280, 110, 110, 140, 140, 320]),
    (1, "running-right", 8, [120]*7 + [220]),
    (2, "running-left",  8, [120]*7 + [220]),
    (3, "waving",        4, [140]*3 + [280]),
    (4, "jumping",       5, [140]*4 + [280]),
    (5, "failed",        8, [140]*7 + [240]),
    (6, "waiting",       6, [150]*5 + [260]),
    (7, "running",       6, [120]*5 + [220]),
    (8, "review",        6, [150]*5 + [280]),
]

LOOK_LABELS = [
    "000 up", "022.5 up-right", "045 up-right", "067.5 up-right",
    "090 right", "112.5 down-right", "135 down-right", "157.5 down-right",
    "180 down", "202.5 down-left", "225 down-left", "247.5 down-left",
    "270 left", "292.5 up-left", "315 up-left", "337.5 up-left",
]


def save_transparent_gif(frames_rgba, durations_ms, out_path):
    """Saves high-quality transparent animated GIF without black/white matte artifacts."""
    p_frames = []
    for fr in frames_rgba:
        alpha = fr[:, :, 3]
        # Composite onto clean soft neutral warm-white before quantizing RGB so edge pixels quantize cleanly, then apply alpha mask
        rgb = fr[:, :, :3].copy()
        rgb[alpha < 96] = [255, 255, 255]
        pil_rgb = Image.fromarray(rgb, mode="RGB")
        quant = pil_rgb.quantize(colors=255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q_arr = np.array(quant)
        # Shift palette indices by +1 so index 0 is reserved strictly for transparency
        pal = quant.getpalette()[:255*3]
        new_pal = [0, 0, 0] + pal
        q_arr = q_arr + 1
        q_arr[alpha < 96] = 0
        p_im = Image.fromarray(q_arr.astype(np.uint8), mode="P")
        p_im.putpalette(new_pal)
        p_im.info["transparency"] = 0
        p_frames.append(p_im)

    p_frames[0].save(
        out_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=durations_ms,
        loop=0,
        disposal=2,
        transparency=0,
    )


def make_checker(w, h, tile=16, c1=(244, 244, 244), c2=(230, 230, 230)):
    yy = (np.arange(h)[:, None] // tile)
    xx = (np.arange(w)[None, :] // tile)
    mask = ((yy + xx) % 2 == 0)
    out = np.empty((h, w, 3), dtype=np.uint8)
    out[mask] = c1
    out[~mask] = c2
    return out


def alpha_composite_rgb(bg_rgb, fg_rgba):
    a = fg_rgba[:, :, 3:4].astype(np.float32) / 255.0
    comp = fg_rgba[:, :, :3].astype(np.float32) * a + bg_rgb.astype(np.float32) * (1.0 - a)
    return np.clip(np.round(comp), 0, 255).astype(np.uint8)


def main():
    atlas = np.array(Image.open(os.path.join(OUT_DIR, "Donut.png")).convert("RGBA"))

    def get_cell(r, c):
        return atlas[r*CH:(r+1)*CH, c*CW:(c+1)*CW]

    # 1. Per-row animation GIFs
    for r, name, nframes, holds in ROW_SPECS:
        frames = [get_cell(r, c) for c in range(nframes)]
        save_transparent_gif(frames, holds, os.path.join(ANIM_DIR, f"{name}.gif"))

    # Cursor tracking animations/look.gif (16 clockwise steps)
    look_frames = [get_cell(9, c) for c in range(8)] + [get_cell(10, c) for c in range(8)]
    save_transparent_gif(look_frames, [150]*16, os.path.join(ANIM_DIR, "look.gif"))

    # previews/idle-jump-idle.gif
    idle_f = [get_cell(0, c) for c in range(6)]
    jump_f = [get_cell(4, c) for c in range(5)]
    trans_frames = idle_f + jump_f + idle_f
    trans_holds = [280, 110, 110, 140, 140, 320] + [140, 140, 160, 140, 280] + [280, 110, 110, 140, 140, 320]
    save_transparent_gif(trans_frames, trans_holds, os.path.join(PREV_DIR, "idle-jump-idle.gif"))

    # 2. previews/poses.png (matching Big Yellow pose map)
    hdr_h = 26
    total_h = ROWS * (hdr_h + CH)
    poses_im = Image.new("RGB", (COLS * CW, total_h), (18, 18, 20))
    draw = ImageDraw.Draw(poses_im)
    row_titles = [
        ("row 0: idle", "6 + neutral", 7),
        ("row 1: running-right", "8 frames", 8),
        ("row 2: running-left", "8 frames", 8),
        ("row 3: waving", "4 frames", 4),
        ("row 4: jumping", "5 frames", 5),
        ("row 5: failed", "8 frames", 8),
        ("row 6: waiting", "6 frames", 6),
        ("row 7: running", "6 frames", 6),
        ("row 8: review", "6 frames", 6),
        ("row 9: look 000-157.5", "8 frames", 8),
        ("row 10: look 180-337.5", "8 frames", 8),
    ]
    checker = make_checker(CW, CH)
    for r, (title, right_lbl, occ) in enumerate(row_titles):
        y_top = r * (hdr_h + CH)
        draw.rectangle([0, y_top, COLS * CW, y_top + hdr_h], fill=(18, 18, 20))
        draw.text((8, y_top + 6), title, fill=(235, 235, 235))
        draw.text((COLS * CW - 92, y_top + 6), right_lbl, fill=(200, 200, 200))
        cy = y_top + hdr_h
        for c in range(COLS):
            cx = c * CW
            comp = alpha_composite_rgb(checker, get_cell(r, c))
            poses_im.paste(Image.fromarray(comp), (cx, cy))
            border_col = (46, 139, 87) if c < occ else (180, 60, 60)
            draw.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], outline=border_col, width=1)
            draw.text((cx + 4, cy + 3), str(c), fill=(90, 90, 90))
    poses_im.save(os.path.join(PREV_DIR, "poses.png"), optimize=True)

    # 3. previews/directions.png (neutral + 16 full poses + 16 face-zoom poses)
    lbl_h = 26
    dir_im = Image.new("RGB", (8 * CW, 5 * (lbl_h + CH)), (255, 255, 255))
    ddraw = ImageDraw.Draw(dir_im)
    card_bg = np.full((CH, CW, 3), 242, dtype=np.uint8)

    # Row 0: neutral at col 0
    ddraw.text((6, 6), "neutral", fill=(30, 30, 30))
    dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, get_cell(0, 6))), (0, lbl_h))

    for idx, label in enumerate(LOOK_LABELS):
        rr = 1 + (idx // 8)
        cc = idx % 8
        y0 = rr * (lbl_h + CH)
        x0 = cc * CW
        ddraw.text((x0 + 6, y0 + 6), label, fill=(30, 30, 30))
        cell = get_cell(9 + (idx // 8), cc)
        dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, cell)), (x0, y0 + lbl_h))

        # Zoom row (crop upper head portion and scale 1.45x)
        zrr = 3 + (idx // 8)
        zy0 = zrr * (lbl_h + CH)
        ddraw.text((x0 + 6, zy0 + 6), f"zoom {label}", fill=(30, 30, 30))
        head_crop = cell[18:148, 26:166]
        zoomed = np.array(Image.fromarray(head_crop).resize((CW, CH), Image.Resampling.LANCZOS))
        dir_im.paste(Image.fromarray(alpha_composite_rgb(card_bg, zoomed)), (x0, zy0 + lbl_h))
    dir_im.save(os.path.join(PREV_DIR, "directions.png"), optimize=True)

    # 4. previews/Expressions.png (dark banner showing Donut's 4 signature expressions)
    exp_w, exp_h = 840, 270
    exp_im = Image.new("RGB", (exp_w, exp_h), (31, 36, 45))
    edraw = ImageDraw.Draw(exp_im)
    highlights = [
        (get_cell(0, 0), "Googly upward gaze"),
        (get_cell(6, 3), "Expectant boof"),
        (get_cell(7, 2), "Carrot toy joy"),
        (get_cell(8, 2), "Ear scratch"),
    ]
    dark_tile = np.full((CH, CW, 3), [31, 36, 45], dtype=np.uint8)
    for i, (cell, caption) in enumerate(highlights):
        x0 = 20 + i * 205
        comp = alpha_composite_rgb(dark_tile, cell)
        exp_im.paste(Image.fromarray(comp), (x0, 12))
        tw = len(caption) * 7
        edraw.text((x0 + (CW - tw) // 2, 232), caption, fill=(230, 214, 190))
    exp_im.save(os.path.join(PREV_DIR, "Expressions.png"), optimize=True)

    # 5. previews/Donut.gif & previews/Donut.mp4 (3x3 showcase reel of all 9 animated states + look!)
    # Render a clean 5x2 showcase dashboard at 100ms ticks over 4.8 seconds (48 frames)
    panel_w, panel_h = CW, CH + 24
    reel_cols, reel_rows = 5, 2
    rw, rh = reel_cols * panel_w, reel_rows * panel_h
    states_10 = [
        ("idle (googly up)", [get_cell(0, c) for c in range(6)], [3, 1, 1, 1, 1, 3]),
        ("waiting",          [get_cell(6, c) for c in range(6)], [2, 1, 2, 2, 1, 2]),
        ("waving",           [get_cell(3, c) for c in range(4)], [2, 2, 2, 3]),
        ("jumping (carrot)", [get_cell(4, c) for c in range(5)], [2, 1, 2, 1, 3]),
        ("running (carrot)", [get_cell(7, c) for c in range(6)], [1, 1, 1, 1, 1, 2]),
        ("running-right",    [get_cell(1, c) for c in range(8)], [1]*8),
        ("running-left",     [get_cell(2, c) for c in range(8)], [1]*8),
        ("review (scratch)", [get_cell(8, c) for c in range(6)], [2, 1, 1, 1, 2, 3]),
        ("failed (flop)",    [get_cell(5, c) for c in range(8)], [2, 1, 1, 1, 1, 1, 2, 5]),
        ("cursor look 360",  look_frames,                        [1]*16),
    ]

    expanded = []
    for title, frs, ticks in states_10:
        seq = []
        for f, t in zip(frs, ticks):
            seq.extend([f] * t)
        expanded.append((title, seq))

    n_ticks = 48
    reel_frames_pil = []
    tmp_mp4_dir = "/tmp/donut_reel_frames"
    os.makedirs(tmp_mp4_dir, exist_ok=True)
    tile_bg = np.full((CH, CW, 3), [247, 245, 241], dtype=np.uint8)

    for tick in range(n_ticks):
        canvas = Image.new("RGB", (rw, rh), (247, 245, 241))
        cdraw = ImageDraw.Draw(canvas)
        for idx, (title, seq) in enumerate(expanded):
            pc, pr = idx % reel_cols, idx // reel_cols
            x0, y0 = pc * panel_w, pr * panel_h
            fr = seq[tick % len(seq)]
            comp = alpha_composite_rgb(tile_bg, fr)
            canvas.paste(Image.fromarray(comp), (x0, y0 + 22))
            cdraw.rectangle([x0, y0, x0 + panel_w - 1, y0 + panel_h - 1], outline=(224, 218, 210), width=1)
            cdraw.text((x0 + 8, y0 + 5), title, fill=(78, 56, 42))
        reel_frames_pil.append(canvas)
        canvas.save(os.path.join(tmp_mp4_dir, f"f_{tick:03d}.png"))

    reel_frames_pil[0].save(
        os.path.join(PREV_DIR, "Donut.gif"),
        save_all=True,
        append_images=reel_frames_pil[1:],
        duration=110,
        loop=0,
        optimize=True,
    )

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", "9",
        "-i", os.path.join(tmp_mp4_dir, "f_%03d.png"),
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        os.path.join(PREV_DIR, "Donut.mp4"),
    ], check=True)
    print("Rendered all animations/ and previews/ successfully!")


if __name__ == "__main__":
    main()
