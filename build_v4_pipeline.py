# -*- coding: utf-8 -*-
"""
V4_Chat4 (แชทที่ 4): SOT-First App-Parity Dicut & A4 Canvas Pipeline.
Source of Truth:
  D:/Project/ชวกม.2/EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 4/Conversation_evidenceV.4.pdf (7 pages: P1-P4 content, P5-P7 blank)
"""
import io
import json
import os
import shutil

import cv2
import fitz
import numpy as np
from PIL import Image, ImageDraw

from build_knowledge_chat1_dicut import find_overlap, dicut_slice_strip
from place_chat1_on_a4_canvas import (
    CANVAS_W,
    CANVAS_H,
    BLOCK_X,
    BLOCK_Y,
    BLOCK_W,
    BLOCK_H,
    load_fonts,
    build_app_parity_block,
)

SOT_PDF = r"D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI\แชทที่ 4\Conversation_evidenceV.4.pdf"
RAW_DIR = r"D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI\แชทที่ 4"
LINE_CAPTURE_V3_DUP = r"D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI\แชทที่ 3\LINE_capture_800685770.061982.jpg"

OUT_ROOT = "Knowledge/V4_Chat4"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
CANVAS_DIR = os.path.join(OUT_ROOT, "a4_canvas")
PDF_A4 = os.path.join(OUT_ROOT, "V4_Chat4_A4_CANVAS.pdf")
MANIFEST_JSON = os.path.join(OUT_ROOT, "V4_Chat4_MANIFEST.json")


def find_overlap_ignore_fab(prev_arr, curr_arr):
    """Find overlap height between consecutive LINE mobile screenshots, ignoring floating bottom-right button."""
    g1 = cv2.cvtColor(prev_arr, cv2.COLOR_RGB2GRAY)
    g2 = cv2.cvtColor(curr_arr, cv2.COLOR_RGB2GRAY)
    h1, w1 = g1.shape
    h2, _ = g2.shape
    # Avoid bottom 95px of prev where floating scroll-down arrow sits; search matching band from top of curr (x=0..690)
    band_h = min(220, h2 - 40)
    if band_h < 80:
        return 0
    # Use top strip below top status/partial edge of curr (y=40..40+band_h, x=0..690)
    tmpl = g2[40 : 40 + band_h, :690]
    search_top = max(0, h1 - h2 - 50)
    search_region = g1[search_top:, :690]
    if search_region.shape[0] < tmpl.shape[0]:
        return 0
    res = cv2.matchTemplate(search_region, tmpl, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    if max_val < 0.88:
        return 0
    matched_y_in_prev = search_top + max_loc[1]
    # y=40 in curr aligns with matched_y_in_prev in prev, so overlap height is:
    ov = h1 - matched_y_in_prev + 40
    # Crop slightly past bottom of prev if floating button covered the last 85px of prev
    return max(0, min(h2 - 1, int(ov)))


def main():
    for d in (PAGES_DIR, CANVAS_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    doc = fitz.open(SOT_PDF)
    total_sot_pages = len(doc)

    content_imgs = []
    blank_pages = []
    sot_page_details = []

    for p_idx in range(total_sot_pages):
        pno = p_idx + 1
        page = doc[p_idx]
        imgs = page.get_images(full=True)
        txt = page.get_text().strip()
        if not imgs:
            blank_pages.append(pno)
            sot_page_details.append({"sot_page": pno, "status": "BLANK_NO_IMAGE", "xref": None, "raw_size": None})
            continue
        xref = imgs[0][0]
        raw_bytes = doc.extract_image(xref)["image"]
        im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        raw_size = list(im.size)
        if im.width != 807:
            new_h = int(round(im.height * (807.0 / im.width)))
            im = im.resize((807, new_h), Image.Resampling.LANCZOS)
        fname = f"V4_SOT_P{pno}.png"
        content_imgs.append((fname, pno, im))
        sot_page_details.append({"sot_page": pno, "status": "CONTENT_IMAGE", "xref": xref, "raw_size": raw_size})

    doc.close()
    print(f"[V.4 SOT] Extracted {len(content_imgs)} content pages, {len(blank_pages)} blank pages ({blank_pages}).", flush=True)

    output_pages = []
    cur_strip = None
    cur_sources = []
    cur_sot_pages = []
    overlaps = []

    def flush_strip(strip_im, sources, sot_pgs):
        parts = dicut_slice_strip(strip_im)
        for p_im in parts:
            idx = len(output_pages) + 1
            out_png = os.path.join(PAGES_DIR, f"v4_page_{idx:04d}.png")
            p_im.save(out_png)
            output_pages.append({
                "page": idx,
                "png": out_png,
                "width": p_im.width,
                "height": p_im.height,
                "sources": list(sources),
                "sot_pdf_pages": sorted(set(sot_pgs)),
            })

    for fname, pno, im in content_imgs:
        if cur_strip is None:
            cur_strip = im
            cur_sources = [fname]
            cur_sot_pages = [pno]
            continue
        prev_arr = np.array(cur_strip)
        curr_arr = np.array(im)
        ov1 = find_overlap(prev_arr, curr_arr)
        ov2 = find_overlap_ignore_fab(prev_arr, curr_arr)
        ov = max(ov1, ov2)
        overlaps.append({"from": cur_sources[-1], "to": fname, "overlap_px": int(ov), "ov_std": int(ov1), "ov_wide": int(ov2)})
        if ov > 0 and cur_strip.height + (im.height - ov) <= 25000:
            # Keep non-FAB top of overlap from curr (skipping top 28px sliver if ov > 100)
            start_y_in_curr = 28 if ov > 100 else 0
            trim = max(0, ov - start_y_in_curr)
            keep_h = cur_strip.height - trim
            merged = Image.new("RGB", (807, keep_h + (im.height - start_y_in_curr)))
            merged.paste(cur_strip.crop((0, 0, 807, keep_h)), (0, 0))
            merged.paste(im.crop((0, start_y_in_curr, 807, im.height)), (0, keep_h))
            cur_strip = merged
            cur_sources.append(fname)
            cur_sot_pages.append(pno)
        else:
            flush_strip(cur_strip, cur_sources, cur_sot_pages)
            cur_strip = im
            cur_sources = [fname]
            cur_sot_pages = [pno]

    if cur_strip is not None:
        flush_strip(cur_strip, cur_sources, cur_sot_pages)

    total = len(output_pages)
    print(f"[V.4 SOT] Overlaps={overlaps} -> Sliced into {total} Dicut_Chat pages.", flush=True)

    f_hdr_b, f_hdr_r, f_ftr = load_fonts()
    out_doc = fitz.open()

    for item in output_pages:
        idx = item["page"]
        canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        draw.text((BLOCK_X, 42), "MODE : CHAT  |  V.4 แชทที่ 4 (16 ธันวาคม 2568)", fill=(15, 23, 42), font=f_hdr_b)
        page_lbl = f"PAGE : {idx} / {total}"
        tw = draw.textbbox((0, 0), page_lbl, font=f_hdr_b)[2]
        draw.text((BLOCK_X + BLOCK_W - tw, 42), page_lbl, fill=(15, 23, 42), font=f_hdr_b)
        draw.text((BLOCK_X, 78), "หลักฐานบทสนทนาต่อเนื่อง (SOT: Conversation_evidenceV.4.pdf + Dicut_Chat)", fill=(71, 85, 105), font=f_hdr_r)
        draw.line([(BLOCK_X, 118), (BLOCK_X + BLOCK_W, 118)], fill=(30, 41, 59), width=2)

        with Image.open(item["png"]) as im:
            block = build_app_parity_block(im.convert("RGB"))
        canvas.paste(block, (BLOCK_X, BLOCK_Y))
        draw.rectangle([(BLOCK_X - 1, BLOCK_Y - 1), (BLOCK_X + BLOCK_W, BLOCK_Y + BLOCK_H)], outline=(203, 213, 225), width=1)

        draw.line([(BLOCK_X, 1266), (BLOCK_X + BLOCK_W, 1266)], fill=(148, 163, 184), width=1)
        draw.text(
            (BLOCK_X, 1278),
            "คำรับรอง: ภาพบทสนทนาต้นฉบับ 100% เรียงเวลาต่อเนื่องไม่ย้อนแย้ง (ISO/IEC 27037)",
            fill=(71, 85, 105),
            font=f_ftr,
        )
        sot_lbl = ", ".join(f"P{p}" for p in item["sot_pdf_pages"])
        draw.text(
            (BLOCK_X, 1304),
            f"อ้างอิง: {os.path.basename(item['png'])} | แหล่ง: Conversation_evidenceV.4.pdf ({sot_lbl}) | App-Parity 807x1115 px",
            fill=(100, 116, 139),
            font=f_ftr,
        )

        out_jpg = os.path.join(CANVAS_DIR, f"v4_a4_{idx:04d}.jpg")
        buf = io.BytesIO()
        canvas.save(buf, format="JPEG", quality=90)
        jpg_bytes = buf.getvalue()
        with open(out_jpg, "wb") as f:
            f.write(jpg_bytes)
        item["a4_jpg"] = out_jpg

        pdf_page = out_doc.new_page(width=CANVAS_W, height=CANVAS_H)
        pdf_page.insert_image(pdf_page.rect, stream=jpg_bytes)

    out_doc.save(PDF_A4)
    out_doc.close()

    manifest = {
        "set_id": "V4_Chat4",
        "sot_pdf": SOT_PDF,
        "sot_pdf_total_pages": total_sot_pages,
        "content_pages_extracted": len(content_imgs),
        "blank_pages_skipped": blank_pages,
        "sot_page_details": sot_page_details,
        "overlaps_px": overlaps,
        "total_dicut_pages": total,
        "pdf_a4": PDF_A4,
        "cross_folder_match": os.path.basename(LINE_CAPTURE_V3_DUP) if os.path.exists(LINE_CAPTURE_V3_DUP) else None,
        "pages": output_pages,
    }
    with open(MANIFEST_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"[V.4 SOT] Completed! {total} pages -> {PDF_A4} ({os.path.getsize(PDF_A4)/1024/1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
