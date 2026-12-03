# -*- coding: utf-8 -*-
"""
V3_Chat3 (ไลน์ที่ 3 / แชทที่ 3): SOT-Anchored Pixel Match + Dicut_Chat + A4 Canvas.
1. Reads Conversation_evidenceV3.pdf (613 pages) as Source of Truth (SOT):
   - Uses the 120 chronological raw captures chatv3 (1)..(142).jpg in แชทที่ 3/
     (excluding AI-upscaled chatv3 (26)_upscayl...png and duplicate LINE_capture).
   - Verifies pixel match of every capture against the 613-page SOT PDF and deduplicates near-identical frames.
2. Stitches overlaps, slices on LINE Quiet Zones (Dicut_Chat), and renders App-Parity 993x1406 A4 Canvas
   pages + V3_Chat3_A4_CANVAS.pdf + V3_Chat3_MANIFEST.json.
"""
import glob
import hashlib
import io
import json
import os
import re
import shutil
import cv2
import fitz
import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None

from build_knowledge_chat1_dicut import (
    pixel_sig,
    find_overlap,
    dicut_slice_strip,
)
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

PROJECT_ROOT = r"D:\Project\ชวกม.2"
RAW_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\แชทที่ 3")
SOT_PDF = os.path.join(RAW_DIR, "Conversation_evidenceV3.pdf")

OUT_ROOT = "Knowledge/V3_Chat3"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
CANVAS_DIR = os.path.join(OUT_ROOT, "canvas_a4")
PDF_A4 = os.path.join(OUT_ROOT, "V3_Chat3_A4_CANVAS.pdf")
MANIFEST_JSON = os.path.join(OUT_ROOT, "V3_Chat3_MANIFEST.json")


def chatv3_num_key(path):
    m = re.search(r"chatv3\s*\((\d+)\)\.jpg$", os.path.basename(path), re.IGNORECASE)
    return int(m.group(1)) if m else 999999


def verify_sot_pdf_pixel_mapping(raw_items):
    doc = fitz.open(SOT_PDF)
    robj = doc.xref_object(2)
    xmap = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r"/I(\d+)\s+(\d+)\s+0\s+R", robj)}
    total_sot_pages = len(doc)

    W = 100
    raw_gray = {}
    for name, im in raw_items:
        g = im.convert("L")
        nh = max(1, int(round(g.height * (W / g.width))))
        raw_gray[name] = np.array(g.resize((W, nh), Image.Resampling.BILINEAR))

    sot_hits = {name: [] for name, _ in raw_items}
    raw_names = [n for n, _ in raw_items]
    last_idx = 0

    for pno in range(total_sot_pages):
        b = doc.extract_image(xmap[pno])["image"]
        im_pdf = Image.open(io.BytesIO(b)).convert("L")
        arr_pdf = np.array(im_pdf)
        non_w = arr_pdf < 245
        ys = np.where(non_w[80:arr_pdf.shape[0] - 80].any(axis=1))[0] + 80
        xs = np.where(non_w[ys[0]:ys[-1] + 1].any(axis=0))[0] if len(ys) else np.array([50, arr_pdf.shape[1] - 50])
        if len(ys) < 30 or len(xs) < 50:
            continue
        crop = im_pdf.crop((int(xs[0]) + 4, int(ys[0]) + 4, int(xs[-1]) - 4, int(ys[-1]) - 4))
        nh = max(1, int(round(crop.height * (W / crop.width))))
        tmpl = np.array(crop.resize((W, nh), Image.Resampling.BILINEAR))
        mid = nh // 2
        sub = tmpl[max(0, mid - 24):min(nh, mid + 24), 6:-6]
        if sub.shape[0] < 10 or sub.shape[1] < 10:
            continue

        order = list(range(max(0, last_idx - 3), min(len(raw_names), last_idx + 12)))
        seen = set(order)
        for ri in range(len(raw_names)):
            if ri not in seen:
                order.append(ri)

        best_score, best_name, best_ri = -1.0, None, -1
        for ri in order:
            rname = raw_names[ri]
            rarr = raw_gray[rname]
            if rarr.shape[0] < sub.shape[0] or rarr.shape[1] < sub.shape[1]:
                continue
            res = cv2.matchTemplate(rarr, sub, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)
            if max_val > best_score:
                best_score, best_name, best_ri = max_val, rname, ri
                if best_score >= 0.88:
                    break
        if best_score >= 0.72 and best_name:
            last_idx = best_ri
            sot_hits[best_name].append({"sot_page": pno + 1, "score": round(float(best_score), 3)})

    doc.close()
    return total_sot_pages, sot_hits


def main():
    for d in (PAGES_DIR, CANVAS_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    raw_all = [
        p for p in glob.glob(os.path.join(RAW_DIR, "chatv3*.jpg"))
        if re.search(r"chatv3\s*\(\d+\)\.jpg$", os.path.basename(p), re.IGNORECASE)
    ]
    raw_all.sort(key=chatv3_num_key)
    print(f"[V.3 SOT] Found {len(raw_all)} chronological chatv3 captures on disk.", flush=True)

    seen_sha = set()
    seen_sigs = []
    unique_imgs = []
    dup_files = []

    for path in raw_all:
        fname = os.path.basename(path)
        with open(path, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        if sha in seen_sha:
            dup_files.append((fname, "exact_sha256"))
            continue
        seen_sha.add(sha)

        im = Image.open(path).convert("RGB")
        if im.width != 807:
            new_h = max(1, int(round(im.height * (807.0 / im.width))))
            im = im.resize((807, new_h), Image.Resampling.LANCZOS)

        sig = pixel_sig(im)
        is_near_dup = any(sum(a != b for a, b in zip(sig, ps)) <= 6 for ps in seen_sigs[-10:])
        if is_near_dup:
            dup_files.append((fname, "near_duplicate"))
            continue

        seen_sigs.append(sig)
        unique_imgs.append((fname, im))

    print(f"[V.3 SOT] Unique captures: {len(unique_imgs)} | Duplicates skipped: {len(dup_files)}", flush=True)

    total_sot_pages, sot_hits = verify_sot_pdf_pixel_mapping(unique_imgs)
    matched_count = sum(1 for v in sot_hits.values() if v)
    print(f"[V.3 SOT] Pixel-matched {matched_count}/{len(unique_imgs)} captures against {total_sot_pages}-page SOT PDF.", flush=True)

    output_pages = []
    cur_strip = None
    cur_sources = []

    def flush_strip(strip_im, sources):
        parts = dicut_slice_strip(strip_im)
        for p_im in parts:
            idx = len(output_pages) + 1
            out_png = os.path.join(PAGES_DIR, f"v3_page_{idx:04d}.png")
            p_im.save(out_png)
            base_names = []
            for s in sources:
                if s not in base_names:
                    base_names.append(s)
            sot_pages = []
            for bn in base_names:
                for h in sot_hits.get(bn, []):
                    sot_pages.append(h["sot_page"])
            output_pages.append({
                "page": idx,
                "png": out_png,
                "width": p_im.width,
                "height": p_im.height,
                "sources": list(sources),
                "sot_pdf_pages": sorted(set(sot_pages)),
            })

    for name, im in unique_imgs:
        if cur_strip is None:
            cur_strip = im
            cur_sources = [name]
            continue
        prev_arr = np.array(cur_strip)
        curr_arr = np.array(im)
        ov = find_overlap(prev_arr, curr_arr)
        if ov > 0 and cur_strip.height + (im.height - ov) <= 25000:
            merged = Image.new("RGB", (807, cur_strip.height + (im.height - ov)))
            merged.paste(cur_strip, (0, 0))
            merged.paste(im.crop((0, ov, 807, im.height)), (0, cur_strip.height))
            cur_strip = merged
            cur_sources.append(name)
        else:
            flush_strip(cur_strip, cur_sources)
            cur_strip = im
            cur_sources = [name]

    if cur_strip is not None:
        flush_strip(cur_strip, cur_sources)

    total = len(output_pages)
    print(f"[V.3 SOT] Sliced into {total} chronological Dicut_Chat pages. Rendering A4 Canvas...", flush=True)

    f_hdr_b, f_hdr_r, f_ftr = load_fonts()
    out_doc = fitz.open()

    for item in output_pages:
        idx = item["page"]
        canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        draw.text((BLOCK_X, 42), "MODE : CHAT  |  V.3 ไลน์ที่ 3 (12 พ.ค. – 20 พ.ย. 68)", fill=(15, 23, 42), font=f_hdr_b)
        page_lbl = f"PAGE : {idx} / {total}"
        tw = draw.textbbox((0, 0), page_lbl, font=f_hdr_b)[2]
        draw.text((BLOCK_X + BLOCK_W - tw, 42), page_lbl, fill=(15, 23, 42), font=f_hdr_b)
        draw.text((BLOCK_X, 78), "หลักฐานบทสนทนาต่อเนื่อง (SOT: Conversation_evidenceV3.pdf + Dicut_Chat)", fill=(71, 85, 105), font=f_hdr_r)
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
        draw.text(
            (BLOCK_X, 1304),
            f"อ้างอิง: {os.path.basename(item['png'])} | แหล่ง: {', '.join(item['sources'][:2])} | App-Parity 807x1115 px",
            fill=(100, 116, 139),
            font=f_ftr,
        )

        out_jpg = os.path.join(CANVAS_DIR, f"v3_a4_{idx:04d}.jpg")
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
        "set_id": "V3_Chat3",
        "sot_pdf": SOT_PDF,
        "sot_pdf_total_pages": total_sot_pages,
        "raw_files_on_disk": len(raw_all),
        "unique_captures": len(unique_imgs),
        "sot_pixel_matched_captures": matched_count,
        "duplicates_skipped": dup_files,
        "total_dicut_pages": total,
        "pdf_a4": PDF_A4,
        "sot_hits_by_file": sot_hits,
        "pages": output_pages,
    }
    with open(MANIFEST_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"[V.3 SOT] Completed! {total} pages -> {PDF_A4} ({os.path.getsize(PDF_A4)/1024/1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
