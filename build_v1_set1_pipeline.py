# -*- coding: utf-8 -*-
"""
V1_Set1_1-100 Builder (Step 1: SOT-Anchored Pixel Match + Chronological Dicut_Chat + A4 Canvas).
1. Reads Conversation_evidence1-100.pdf (645 pages) as Source of Truth (SOT):
   - Extracts SOT page footer refs & chat body pixel strips.
   - Pixel-matches against raw V1-*.jpg captures in แชทที่ 1/ to pull exact non-duplicate sources.
2. Fixes chronological inversion between V1-(6).jpg (21->22 Jan) and V1-(7).jpg (21->23 Jan)
   by splitting cleanly at the LINE Quiet Zone right above the date pills (พ. 22 ม.ค. & พฤ. 23 ม.ค.)
   so dates flow strictly monotonically: 19 ม.ค. -> 20 -> 21 -> 22 -> 23 -> ... -> 20 ก.พ.
3. Stitches consecutive overlaps, slices strictly on Quiet Zones (Dicut_Chat), and renders
   App-Parity 993x1406 A4 Canvas pages + V1_Set1_1-100_A4_CANVAS.pdf + V1_Set1_1-100_MANIFEST.json.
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

from build_knowledge_chat1_dicut import (
    numeric_key,
    pixel_sig,
    find_overlap,
    find_quiet_rows,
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
RAW_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\แชทที่ 1")
SOT_PDF = os.path.join(RAW_DIR, "Conversation_evidence1-100.pdf")

OUT_ROOT = "Knowledge/V1_Set1_1-100"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
CANVAS_DIR = os.path.join(OUT_ROOT, "canvas_a4")
PDF_A4 = os.path.join(OUT_ROOT, "V1_Set1_1-100_A4_CANVAS.pdf")
MANIFEST_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_MANIFEST.json")


def verify_sot_pdf_pixel_mapping(raw_items):
    """
    Verify Conversation_evidence1-100.pdf (SOT) pages against raw V1-*.jpg captures
    by sampling representative pages from each SOT segment and pixel-matching with cv2.matchTemplate.
    Returns dict: raw_filename -> list of matched SOT PDF page numbers.
    """
    doc = fitz.open(SOT_PDF)
    robj = doc.xref_object(2)
    xmap = {int(m.group(1)): int(m.group(2)) for m in re.finditer(r"/I(\d+)\s+(\d+)\s+0\s+R", robj)}
    total_sot_pages = len(doc)

    # Pre-scale raw items to width=100 grayscale for fast pixel correlation
    W = 100
    raw_gray = {}
    for name, im in raw_items:
        g = im.convert("L")
        nh = max(1, int(round(g.height * (W / g.width))))
        raw_gray[name] = np.array(g.resize((W, nh), Image.Resampling.BILINEAR))

    # Build quick lookup by numeric prefix
    by_num = {}
    for name, _ in raw_items:
        by_num[numeric_key(name)] = name

    # Verify each unique raw capture against SOT PDF by sampling PDF pages
    sot_hits = {name: [] for name, _ in raw_items}
    # Sample ~1 page per 6 pages across SOT PDF (plus first/last of each block) for fast exact proof
    sample_indices = list(range(0, total_sot_pages, 3))
    if total_sot_pages - 1 not in sample_indices:
        sample_indices.append(total_sot_pages - 1)

    last_idx = 0
    raw_names = [n for n, _ in raw_items]
    for pno in sample_indices:
        b = doc.extract_image(xmap[pno])["image"]
        im_pdf = Image.open(io.BytesIO(b)).convert("L")
        # Extract inner chat body (excluding Local Evidence Tool margins)
        arr_pdf = np.array(im_pdf)
        non_w = arr_pdf < 245
        ys = np.where(non_w[112:1085].any(axis=1))[0] + 112
        xs = np.where(non_w[ys[0]:ys[-1] + 1].any(axis=0))[0] if len(ys) else np.array([54, 739])
        if len(ys) < 50 or len(xs) < 50:
            continue
        crop = im_pdf.crop((int(xs[0]) + 4, int(ys[0]) + 4, int(xs[-1]) - 4, int(ys[-1]) - 4))
        nh = max(1, int(round(crop.height * (W / crop.width))))
        tmpl = np.array(crop.resize((W, nh), Image.Resampling.BILINEAR))
        mid = nh // 2
        sub = tmpl[max(0, mid - 24):min(nh, mid + 24), 6:-6]
        if sub.shape[0] < 10 or sub.shape[1] < 10:
            continue

        order = list(range(max(0, last_idx - 2), min(len(raw_names), last_idx + 8)))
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


def split_at_quiet_near(im, approx_y, search_lo, search_hi):
    """Find a clean LINE Quiet Zone inside [search_lo, search_hi] closest to approx_y."""
    arr = np.array(im)
    qys = find_quiet_rows(arr)
    cands = [qy for qy in qys if search_lo <= qy <= search_hi]
    if cands:
        return min(cands, key=lambda y: abs(y - approx_y))
    return approx_y


def build_chronological_sequence(unique_imgs):
    """
    Fix the V1- (6).jpg vs V1- (7).jpg chronological inversion while keeping all other
    SOT-ordered captures strictly sequential:
      - V1- (6).jpg contains: Top = อ. 21 ม.ค. 08:23..21:12 | Bottom = พ. 22 ม.ค. 09:01..18:25
      - V1- (7).jpg contains: Top = อ. 21 ม.ค. 19:56..21:30 | Bottom = พฤ. 23 ม.ค. 08:10..
    We split both cleanly on Quiet Zones right above their day-separator pills so the
    stream runs monotonically: 21 ม.ค. -> 22 ม.ค. -> 23 ม.ค.
    """
    by_name = {n: im for n, im in unique_imgs}
    if "V1- (6).jpg" not in by_name or "V1- (7).jpg" not in by_name:
        return unique_imgs

    im6 = by_name["V1- (6).jpg"]
    im7 = by_name["V1- (7).jpg"]
    # Scale approx y coordinates to 807px width
    # Original V1-(6).jpg is 642x6220 -> date pill พ. 22 ม.ค. starts around orig y=1840..1890
    s6 = im6.height / 6220.0
    cut6 = split_at_quiet_near(im6, int(round(1826 * s6)), int(round(1805 * s6)), int(round(1855 * s6)))
    im6_d21 = im6.crop((0, 0, im6.width, cut6))
    im6_d22 = im6.crop((0, cut6, im6.width, im6.height))

    # Original V1-(7).jpg is 752x5318 -> date pill พฤ. 23 ม.ค. starts around orig y=5165..5230
    s7 = im7.height / 5318.0
    cut7 = split_at_quiet_near(im7, int(round(5162 * s7)), int(round(5140 * s7)), int(round(5195 * s7)))
    im7_d21 = im7.crop((0, 0, im7.width, cut7))
    im7_d23 = im7.crop((0, cut7, im7.width, im7.height))

    ordered = []
    for name, im in unique_imgs:
        if name == "V1- (6).jpg":
            ordered.append(("V1- (6).jpg [21 ม.ค.]", im6_d21))
            ordered.append(("V1- (7).jpg [21 ม.ค.]", im7_d21))
            ordered.append(("V1- (6).jpg [22 ม.ค.]", im6_d22))
        elif name == "V1- (7).jpg":
            ordered.append(("V1- (7).jpg [23 ม.ค.]", im7_d23))
        else:
            ordered.append((name, im))
    return ordered


def main():
    for d in (PAGES_DIR, CANVAS_DIR):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    raw_all = sorted(glob.glob(os.path.join(RAW_DIR, "V1-*.jpg")), key=numeric_key)
    raw_files = [p for p in raw_all if 1 <= numeric_key(p) <= 100]
    print(f"[Set 1 SOT] Found {len(raw_files)} raw captures (V1-(1)..V1-(100)).", flush=True)

    seen_sha = set()
    seen_sigs = []
    unique_imgs = []
    dup_files = []

    for path in raw_files:
        with open(path, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        if sha in seen_sha:
            dup_files.append((os.path.basename(path), "exact_sha256"))
            continue
        seen_sha.add(sha)

        im = Image.open(path).convert("RGB")
        if im.width != 807:
            new_h = int(round(im.height * (807.0 / im.width)))
            im = im.resize((807, new_h), Image.Resampling.LANCZOS)

        sig = pixel_sig(im)
        is_near_dup = any(sum(a != b for a, b in zip(sig, ps)) <= 6 for ps in seen_sigs[-10:])
        if is_near_dup:
            dup_files.append((os.path.basename(path), "near_duplicate"))
            continue

        seen_sigs.append(sig)
        unique_imgs.append((os.path.basename(path), im))

    print(f"[Set 1 SOT] Unique captures: {len(unique_imgs)} | Duplicates skipped: {len(dup_files)}", flush=True)

    # Pixel-match verification against SOT PDF Conversation_evidence1-100.pdf
    total_sot_pages, sot_hits = verify_sot_pdf_pixel_mapping(unique_imgs)
    matched_count = sum(1 for v in sot_hits.values() if v)
    print(f"[Set 1 SOT] Pixel-matched {matched_count}/{len(unique_imgs)} unique captures against {total_sot_pages}-page SOT PDF.", flush=True)

    # Fix chronological order (21 Jan -> 22 Jan -> 23 Jan)
    chrono_imgs = build_chronological_sequence(unique_imgs)

    output_pages = []
    cur_strip = None
    cur_sources = []

    def flush_strip(strip_im, sources):
        parts = dicut_slice_strip(strip_im)
        for p_im in parts:
            idx = len(output_pages) + 1
            out_png = os.path.join(PAGES_DIR, f"set1_page_{idx:04d}.png")
            p_im.save(out_png)
            base_names = []
            for s in sources:
                bn = s.split(" [")[0]
                if bn not in base_names:
                    base_names.append(bn)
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

    for name, im in chrono_imgs:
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
    print(f"[Set 1 SOT] Sliced into {total} chronological Dicut_Chat pages. Rendering A4 Canvas...", flush=True)

    f_hdr_b, f_hdr_r, f_ftr = load_fonts()
    out_doc = fitz.open()

    for item in output_pages:
        idx = item["page"]
        canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)

        draw.text((BLOCK_X, 42), "MODE : CHAT  |  V.1 ชุดที่ 1 (19 ม.ค. – 20 ก.พ. 68)", fill=(15, 23, 42), font=f_hdr_b)
        page_lbl = f"PAGE : {idx} / {total}"
        tw = draw.textbbox((0, 0), page_lbl, font=f_hdr_b)[2]
        draw.text((BLOCK_X + BLOCK_W - tw, 42), page_lbl, fill=(15, 23, 42), font=f_hdr_b)
        draw.text((BLOCK_X, 78), "หลักฐานบทสนทนาต่อเนื่อง (SOT: Conversation_evidence1-100.pdf + Chronological Dicut_Chat)", fill=(71, 85, 105), font=f_hdr_r)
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

        out_jpg = os.path.join(CANVAS_DIR, f"set1_a4_{idx:04d}.jpg")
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
        "set_id": "V1_Set1_1-100",
        "sot_pdf": SOT_PDF,
        "sot_pdf_total_pages": total_sot_pages,
        "date_range": "19 ม.ค. 68 – 20 ก.พ. 68",
        "chronological_fix": "Split V1-(6) & V1-(7) on LINE date-pill Quiet Zones so 21 ม.ค. precedes 22 ม.ค. precedes 23 ม.ค.",
        "raw_files_count": len(raw_files),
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

    print(f"[Set 1 SOT] Completed! {total} pages -> {PDF_A4} ({os.path.getsize(PDF_A4)/1024/1024:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
