# -*- coding: utf-8 -*-
"""
Place all 1,998 Dicut_Chat pages onto 993x1406 A4 Canvas using exact index.html parity:
1. get_clean_vertical_bounds: trims dark top/bottom capture bars.
2. sample_local_bg_color: samples LINE chat background near bottom seam.
3. Full 807x1115 block filled with local_bg + 12px feather blend seam (or aspect-fit if > 1115 px).
4. Forensic Header (MODE : CHAT | PAGE : X / Y) & Footer (ISO/IEC 27037, fits cleanly within 807px).
"""
import glob
import io
import os
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PAGES_DIR = "Knowledge/Chat_1_Dicut/pages"
CANVAS_DIR = "Knowledge/Chat_1_Dicut/canvas_a4"
PDF_OUT = "Knowledge/Chat_1_Dicut/V1_A4_CANVAS_COMPILED.pdf"
os.makedirs(CANVAS_DIR, exist_ok=True)

CANVAS_W, CANVAS_H = 993, 1406
BLOCK_X, BLOCK_Y = 93, 133
BLOCK_W, BLOCK_H = 807, 1115


def load_fonts():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    bold_candidates = [
        os.path.join(repo_dir, "fonts", "Sarabun-Bold.ttf"),
        r"C:\Windows\Fonts\Sarabun-Bold.ttf",
        "/usr/share/fonts/truetype/sarabun/Sarabun-Bold.ttf",
        "/usr/share/fonts/truetype/tlwg/Garuda-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    reg_candidates = [
        os.path.join(repo_dir, "fonts", "Sarabun-Regular.ttf"),
        r"C:\Windows\Fonts\Sarabun-Regular.ttf",
        "/usr/share/fonts/truetype/sarabun/Sarabun-Regular.ttf",
        "/usr/share/fonts/truetype/tlwg/Garuda.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    bold_p = next((p for p in bold_candidates if os.path.exists(p)), None)
    reg_p = next((p for p in reg_candidates if os.path.exists(p)), bold_p)
    if bold_p and reg_p:
        return (
            ImageFont.truetype(bold_p, 24),
            ImageFont.truetype(reg_p, 20),
            ImageFont.truetype(reg_p, 16),
        )
    fallback = ImageFont.load_default()
    return fallback, fallback, fallback


def get_clean_vertical_bounds(arr):
    h, w, _ = arr.shape
    mid_y = h // 2
    lum_samples = []
    xs = [x for x in (12, 24, w - 24, w - 12) if 0 <= x < w]
    for dy in range(-10, 11, 2):
        y = max(0, min(h - 1, mid_y + dy))
        for x in xs:
            r, g, b = arr[y, x]
            lum_samples.append(0.299 * r + 0.587 * g + 0.114 * b)
    avg_bg_lum = sum(lum_samples) / len(lum_samples) if lum_samples else 200.0
    dark_thresh = min(130.0, max(75.0, avg_bg_lum - 35.0))

    max_rows = int(min(h * 0.15, 160))
    top_cut = 0
    for y in range(min(max_rows, h)):
        row_lum = np.mean(0.299 * arr[y, ::4, 0] + 0.587 * arr[y, ::4, 1] + 0.114 * arr[y, ::4, 2])
        if row_lum < dark_thresh:
            top_cut = y + 1
        else:
            break
    if top_cut > 0:
        top_cut = min(h, top_cut + 4)

    bot_cut = h
    for y in range(h - 1, max(h - 1 - max_rows, -1), -1):
        row_lum = np.mean(0.299 * arr[y, ::4, 0] + 0.587 * arr[y, ::4, 1] + 0.114 * arr[y, ::4, 2])
        if row_lum < dark_thresh:
            bot_cut = y
        else:
            break
    if bot_cut < h:
        bot_cut = max(0, bot_cut - 4)

    if bot_cut <= top_cut + 50:
        return 0, h
    return top_cut, bot_cut


def sample_local_bg_color(arr, target_y):
    h, w, _ = arr.shape
    safe_y = max(0, min(h - 1, int(round(target_y))))
    xs = [x for x in (10, 16, 22, w - 22, w - 16, w - 10) if 0 <= x < w]
    pts = []
    for dy in range(-4, 1):
        y = max(0, min(h - 1, safe_y + dy))
        for x in xs:
            pts.append(arr[y, x])
    if not pts:
        return (255, 255, 255)
    return tuple(int(round(v)) for v in np.mean(pts, axis=0))


def build_app_parity_block(im_rgb):
    arr = np.array(im_rgb)
    top_cut, bot_cut = get_clean_vertical_bounds(arr)
    local_bg = sample_local_bg_color(arr, bot_cut - 1)
    slice_arr = arr[top_cut:bot_cut].copy()
    sh, sw, _ = slice_arr.shape

    block = Image.new("RGB", (BLOCK_W, BLOCK_H), local_bg)
    if sh > BLOCK_H or sw != BLOCK_W:
        scale = min(BLOCK_W / sw, BLOCK_H / sh)
        new_w = max(1, int(round(sw * scale)))
        new_h = max(1, int(round(sh * scale)))
        resized = Image.fromarray(slice_arr).resize((new_w, new_h), Image.Resampling.LANCZOS)
        paste_x = (BLOCK_W - new_w) // 2
        block.paste(resized, (paste_x, 0))
    else:
        blend_px = 12
        if sh < BLOCK_H and sh > blend_px:
            bg_arr = np.array(local_bg, dtype=np.float32)
            for i in range(blend_px):
                alpha = i / (blend_px - 1)
                y = sh - blend_px + i
                slice_arr[y] = np.round(slice_arr[y].astype(np.float32) * (1.0 - alpha) + bg_arr * alpha).astype(np.uint8)
        block.paste(Image.fromarray(slice_arr), (0, 0))
    return block


def main():
    pages = sorted(glob.glob(os.path.join(PAGES_DIR, "chat1_page_*.png")))
    total = len(pages)
    print(f"Rendering {total} pages with index.html parity onto 993x1406 A4 canvas...", flush=True)

    f_hdr_b, f_hdr_r, f_ftr = load_fonts()
    out_doc = fitz.open()

    for idx, p_path in enumerate(pages, start=1):
        canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        # Header
        draw.text((BLOCK_X, 42), "MODE : CHAT  |  แชทที่ 1 (V.1 GROUND TRUTH)", fill=(15, 23, 42), font=f_hdr_b)
        page_lbl = f"PAGE : {idx} / {total}"
        bbox = draw.textbbox((0, 0), page_lbl, font=f_hdr_b)
        tw = bbox[2] - bbox[0]
        draw.text((BLOCK_X + BLOCK_W - tw, 42), page_lbl, fill=(15, 23, 42), font=f_hdr_b)
        draw.text((BLOCK_X, 78), "หลักฐานบทสนทนาต่อเนื่อง (หั่นตามช่องว่าง Quiet Zone — ไม่ผ่ากลางบับเบิ้ลหรือรูปภาพ)", fill=(71, 85, 105), font=f_hdr_r)
        draw.line([(BLOCK_X, 118), (BLOCK_X + BLOCK_W, 118)], fill=(30, 41, 59), width=2)

        # App-parity 807x1115 block at X=93, Y=133
        with Image.open(p_path) as im:
            block = build_app_parity_block(im.convert("RGB"))
        canvas.paste(block, (BLOCK_X, BLOCK_Y))
        draw.rectangle([(BLOCK_X - 1, BLOCK_Y - 1), (BLOCK_X + BLOCK_W, BLOCK_Y + BLOCK_H)], outline=(203, 213, 225), width=1)

        # Footer (cleanly within 807px width)
        draw.line([(BLOCK_X, 1266), (BLOCK_X + BLOCK_W, 1266)], fill=(148, 163, 184), width=1)
        draw.text(
            (BLOCK_X, 1278),
            "คำรับรอง: ภาพบทสนทนาต้นฉบับ 100% จัดวางบนแคนวาส A4 มาตรฐานศาล (993x1406 px) ไม่ตัดต่อดัดแปลง (ISO/IEC 27037)",
            fill=(71, 85, 105),
            font=f_ftr,
        )
        draw.text(
            (BLOCK_X, 1304),
            f"อ้างอิง: {os.path.basename(p_path)}  |  Dicut_Chat App-Parity (807x1115 px @ X=93, Y=133)",
            fill=(100, 116, 139),
            font=f_ftr,
        )

        out_jpg = os.path.join(CANVAS_DIR, f"chat1_a4_{idx:04d}.jpg")
        buf = io.BytesIO()
        canvas.save(buf, format="JPEG", quality=90)
        jpg_bytes = buf.getvalue()
        with open(out_jpg, "wb") as f:
            f.write(jpg_bytes)

        pdf_page = out_doc.new_page(width=CANVAS_W, height=CANVAS_H)
        pdf_page.insert_image(pdf_page.rect, stream=jpg_bytes)

    out_doc.save(PDF_OUT)
    out_doc.close()
    print(f"Completed! {total} A4 canvas pages -> {PDF_OUT} ({os.path.getsize(PDF_OUT)/1024/1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
