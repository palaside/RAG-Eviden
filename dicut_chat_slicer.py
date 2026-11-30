# -*- coding: utf-8 -*-
"""
Dicut_Chat Quiet-Zone Slicer (Strict Implementation of Dicut_Chat SKILL.md).
Locates existing evidence regions inside full-scroll captures (count_XX.jpg),
detects horizontal Quiet Zones (>= 8px uniform background), and snaps top/bottom
boundaries so NO chat bubble, bank slip, or sticker is ever cut in half.
"""
import glob
import os
import re
import numpy as np
from PIL import Image


def find_quiet_zones(arr, tol=16, min_band=8):
    """Return list of (y_start, y_end, y_mid) for contiguous quiet background bands."""
    h, w, _ = arr.shape
    # Sample background color from outer 12px margins on left & right
    margins = np.concatenate([arr[:, :12, :], arr[:, max(0, w - 12):, :]], axis=1)
    bg = np.median(margins.reshape(-1, 3), axis=0)

    diff = np.abs(arr.astype(np.int16) - bg.astype(np.int16))
    row_match = np.mean(np.all(diff <= tol, axis=2), axis=1)
    is_quiet = row_match >= 0.92

    bands = []
    in_band = False
    start = 0
    for y in range(h):
        if is_quiet[y] and not in_band:
            in_band = True
            start = y
        elif not is_quiet[y] and in_band:
            in_band = False
            if y - start >= min_band:
                bands.append((start, y - 1, (start + y - 1) // 2))
    if in_band and h - start >= min_band:
        bands.append((start, h - 1, (start + h - 1) // 2))
    return bands


def locate_subimage_y(full_arr, crop_arr):
    """Locate approximate Y offset of crop_arr inside full_arr using fast downsampled SAD."""
    fh, fw, _ = full_arr.shape
    ch, cw, _ = crop_arr.shape
    if ch > fh or abs(fw - cw) > 20:
        return None
    # Resize width if slight difference
    step_y = 4
    step_x = 8
    f_sub = full_arr[:, :min(fw, cw):step_x, :].astype(np.int16)
    c_sub = crop_arr[::step_y, :min(fw, cw):step_x, :].astype(np.int16)
    c_rows = c_sub.shape[0]
    best_y = 0
    best_err = float("inf")
    # Slide across full_arr
    for y in range(0, fh - ch + 1, 8):
        patch = f_sub[y:y + ch:step_y, :, :]
        if patch.shape[0] != c_rows:
            continue
        err = np.mean(np.abs(patch - c_sub))
        if err < best_err:
            best_err = err
            best_y = y
    return best_y if best_err < 18.0 else None


def snap_to_quiet_zones(bands, y_top, y_bot, full_h, max_expand=550):
    """Expand/snap y_top up and y_bot down to nearest Quiet Zone centers."""
    # Find closest quiet zone <= y_top + 25 (preferring <= y_top so nothing is clipped)
    top_candidates = [b[2] for b in bands if (y_top - max_expand) <= b[2] <= (y_top + 25)]
    if top_candidates:
        # Pick the one closest to y_top, preferring <= y_top
        le_top = [y for y in top_candidates if y <= y_top]
        new_top = max(le_top) if le_top else min(top_candidates)
    else:
        new_top = max(0, y_top)

    # Find closest quiet zone >= y_bot - 25 (preferring >= y_bot so full slip/bubble fits!)
    bot_candidates = [b[2] for b in bands if (y_bot - 25) <= b[2] <= (y_bot + max_expand)]
    if bot_candidates:
        ge_bot = [y for y in bot_candidates if y >= y_bot]
        new_bot = min(ge_bot) if ge_bot else max(bot_candidates)
    else:
        new_bot = min(full_h, y_bot)

    return max(0, new_top), min(full_h, new_bot)


def process_all_ctx_images():
    asset_dir = "EDOK_NUI/A4_EVIDENCE_ASSETS"
    ctx_files = sorted(glob.glob(os.path.join(asset_dir, "ctx_count_*.png")))
    fixed_count = 0

    for ctx_path in ctx_files:
        fname = os.path.basename(ctx_path)
        if "verified" in fname:
            continue
        m = re.match(r"ctx_count_(\d+)", fname)
        if not m:
            continue
        cnt = int(m.group(1))
        if cnt >= 22:
            # 22-26 are standalone screenshots/slips, not long chat scrolls
            continue

        full_path = os.path.join(asset_dir, f"count_{cnt:02d}.jpg")
        if not os.path.exists(full_path):
            continue

        full_im = Image.open(full_path).convert("RGB")
        crop_im = Image.open(ctx_path).convert("RGB")
        full_arr = np.array(full_im)
        crop_arr = np.array(crop_im)

        fh, fw, _ = full_arr.shape
        ch, cw, _ = crop_arr.shape

        if fh < 1000:
            continue

        y_off = locate_subimage_y(full_arr, crop_arr)
        if y_off is None:
            print(f"[SKIP] {fname}: could not locate inside count_{cnt:02d}.jpg")
            continue

        bands = find_quiet_zones(full_arr)
        if not bands:
            print(f"[SKIP] {fname}: no quiet zones detected")
            continue

        new_top, new_bot = snap_to_quiet_zones(bands, y_off, y_off + ch, fh, max_expand=650)
        if new_bot <= new_top + 100:
            continue

        # Save cleanly snapped image
        snapped = full_im.crop((0, new_top, fw, new_bot))
        snapped.save(ctx_path)
        fixed_count += 1
        print(f"[DICUT OK] {fname:22s} | old=({y_off}..{y_off+ch}, h={ch}) -> quiet=({new_top}..{new_bot}, h={new_bot-new_top})")

    print(f"\nCompleted Dicut_Chat Quiet-Zone Slicing on {fixed_count} evidence images!")


if __name__ == "__main__":
    process_all_ctx_images()
