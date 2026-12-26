#!/usr/bin/python3
"""
Validates Donut.png against the ChatGPT Pets v2 sprite-sheet contract
(work-pets 0.1.10 validate_atlas.py + validate_pet_quality.py checks).
"""
import hashlib
import json
import os
import sys
import numpy as np
from PIL import Image

CW, CH = 192, 208
COLS, ROWS = 8, 11
EXPECTED_W, EXPECTED_H = 1536, 2288
MAX_BYTES = 20 * 1024 * 1024  # 20 MiB

# Required occupied columns per row for a complete 74-cell v2 sheet (including resting pose at 0,6)
OCCUPIED_SPEC = {
    0: set(range(7)),  # 0..5 idle + 6 resting pose
    1: set(range(8)),  # running-right
    2: set(range(8)),  # running-left
    3: set(range(4)),  # waving
    4: set(range(5)),  # jumping
    5: set(range(8)),  # failed
    6: set(range(6)),  # waiting
    7: set(range(6)),  # running (work)
    8: set(range(6)),  # review
    9: set(range(8)),  # look 0..157.5
    10: set(range(8)), # look 180..337.5
}


def validate(path, min_pixels=50, max_coverage=0.95, min_jump_lift=8):
    errors = []
    warnings = []

    if not os.path.exists(path):
        return {"valid": False, "errors": [f"File not found: {path}"]}

    size_bytes = os.path.getsize(path)
    with open(path, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()

    if size_bytes > MAX_BYTES:
        errors.append(f"File size {size_bytes} exceeds 20 MiB ({MAX_BYTES})")

    im = Image.open(path)
    if im.format not in ("PNG", "WEBP"):
        errors.append(f"Format {im.format} must be PNG or WEBP")
    if im.mode != "RGBA":
        errors.append(f"Mode {im.mode} must be RGBA")
        im = im.convert("RGBA")

    w, h = im.size
    if (w, h) != (EXPECTED_W, EXPECTED_H):
        errors.append(f"Canvas {w}x{h} must be exactly {EXPECTED_W}x{EXPECTED_H}")
        return {"valid": False, "errors": errors}

    arr = np.array(im)
    alpha = arr[:, :, 3]

    # 1. Four canvas corners clear
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if alpha[cy, cx] != 0:
            errors.append(f"Canvas corner ({cx},{cy}) is not transparent (alpha={alpha[cy, cx]})")

    # 2. Pure RGBA(0,0,0,0) on all transparent pixels
    zero_a = (alpha == 0)
    dirty_transparent = int((arr[zero_a][:, :3] != 0).any(axis=1).sum())
    if dirty_transparent > 0:
        errors.append(f"{dirty_transparent} transparent pixels do not have clean RGBA(0,0,0,0)")

    # 3. Per-cell occupancy & boundary bleed check
    cell_stats = {}
    occupied_count = 0
    empty_count = 0
    for r in range(ROWS):
        for c in range(COLS):
            cell = arr[r*CH:(r+1)*CH, c*CW:(c+1)*CW]
            ca = cell[:, :, 3]
            nz = int((ca > 0).sum())
            cov = nz / float(CW * CH)
            should_occupy = c in OCCUPIED_SPEC[r]

            if should_occupy:
                occupied_count += 1
                if nz < min_pixels:
                    errors.append(f"Cell ({r},{c}) has only {nz} visible pixels (min {min_pixels})")
                if cov > max_coverage:
                    errors.append(f"Cell ({r},{c}) coverage {cov:.2%} exceeds {max_coverage:.0%}")
                if nz > 0:
                    ys, xs = np.where(ca > 0)
                    xmin, xmax = int(xs.min()), int(xs.max())
                    ymin, ymax = int(ys.min()), int(ys.max())
                    # Check cell border spill
                    border_px = int((ca[0, :] > 0).sum() + (ca[-1, :] > 0).sum() + (ca[:, 0] > 0).sum() + (ca[:, -1] > 0).sum())
                    if border_px > 0:
                        warnings.append(f"Cell ({r},{c}) touches cell edge ({border_px} border px)")
                    cell_stats[(r, c)] = {"nz": nz, "cov": round(cov, 4), "bbox": [xmin, ymin, xmax, ymax]}
            else:
                empty_count += 1
                if nz != 0:
                    errors.append(f"Empty cell ({r},{c}) has {nz} non-transparent pixels (must be 0)")

    # 4. Motion quality: non-duplicate consecutive frames in rows 0..8
    row_frame_counts = {0: 6, 1: 8, 2: 8, 3: 4, 4: 5, 5: 8, 6: 6, 7: 6, 8: 6}
    for r, nframes in row_frame_counts.items():
        for c in range(nframes - 1):
            c1 = arr[r*CH:(r+1)*CH, c*CW:(c+1)*CW].astype(np.int32)
            c2 = arr[r*CH:(r+1)*CH, (c+1)*CW:(c+2)*CW].astype(np.int32)
            mad = float(np.abs(c1 - c2).mean())
            if mad < 0.15:
                errors.append(f"Row {r} frames {c} and {c+1} appear nearly identical (MAD={mad:.3f})")

    # 5. Standard jumping lift check (Row 4)
    jump_ymaxs = [cell_stats[(4, c)]["bbox"][3] for c in range(5) if (4, c) in cell_stats]
    jump_lift = max(jump_ymaxs) - min(jump_ymaxs) if jump_ymaxs else 0
    if jump_lift < min_jump_lift:
        errors.append(f"Jumping lift {jump_lift}px is below minimum {min_jump_lift}px")

    # 6. Cursor look body stability (Rows 9 & 10)
    look_lower_cxs = []
    look_ymaxs = []
    for r in (9, 10):
        for c in range(8):
            cell = arr[r*CH:(r+1)*CH, c*CW:(c+1)*CW]
            lower_a = cell[int(0.72*CH):, :int(0.78*CW), 3].astype(np.float32)
            xs = np.arange(lower_a.shape[1], dtype=np.float32)[None, :]
            lcx = float((lower_a * xs).sum() / max(lower_a.sum(), 1.0))
            look_lower_cxs.append(lcx)
            look_ymaxs.append(cell_stats[(r, c)]["bbox"][3])
    cx_span = max(look_lower_cxs) - min(look_lower_cxs)
    ymax_span = max(look_ymaxs) - min(look_ymaxs)
    if cx_span > 10.0:
        warnings.append(f"Cursor poses lower-body horizontal span is {cx_span:.1f}px")
    if ymax_span > 2:
        warnings.append(f"Cursor poses baseline span is {ymax_span}px")

    return {
        "valid": len(errors) == 0,
        "file": path,
        "bytes": size_bytes,
        "sha256": sha256,
        "canvas": f"{w}x{h}",
        "occupied_cells": occupied_count,
        "empty_cells": empty_count,
        "jump_lift_px": jump_lift,
        "cursor_paw_drift_px": round(cx_span, 2),
        "cursor_baseline_span_px": ymax_span,
        "errors": errors,
        "warnings": warnings,
    }


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "/home/antigravity/donut/Donut.png"
    res = validate(target)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["valid"] else 1)
