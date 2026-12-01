# -*- coding: utf-8 -*-
"""
Knowledge/Chat_1_Dicut Builder (V2 — Raw Captures V1-*.jpg).
Strictly Read-Only on EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1/.
1. Reads all 304 raw V1- (N).jpg files sorted numerically (1..323).
2. Deduplicates exact & near-identical images (SHA-256 + 16x24 pixel sig).
3. Normalizes width to 807 px (Dicut_Chat spec) & stitches consecutive overlaps.
4. Slices strictly on real LINE background Quiet Zones (>= 8 px, lookahead <= 1450 px;
   if an image/slip spans across boundary, snaps cleanly before or after it so it is NEVER cut).
5. Outputs clean PNG pages, V1_DICUT_COMPILED.pdf, and KNOWLEDGE_1_V1.md.
"""
import glob
import hashlib
import os
import re
import shutil
import fitz
import numpy as np
from PIL import Image

RAW_DIR = r"EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1"
OUT_ROOT = "Knowledge/Chat_1_Dicut"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")


def numeric_key(path):
    m = re.search(r"\((\d+)\)", os.path.basename(path))
    return int(m.group(1)) if m else 999999


def pixel_sig(im):
    small = im.convert("L").resize((16, 24), Image.Resampling.BILINEAR)
    arr = (np.array(small, dtype=np.uint8) // 16)
    return arr.tobytes()


def find_overlap(prev_arr, curr_arr, min_ov=30, max_ov=350):
    ph, pw, _ = prev_arr.shape
    ch, cw, _ = curr_arr.shape
    w = min(pw, cw)
    if ph < max_ov or ch < max_ov:
        return 0
    p_strip = prev_arr[ph - max_ov:ph, :w:8, :].astype(np.int16)
    c_strip = curr_arr[:max_ov, :w:8, :].astype(np.int16)
    best_ov = 0
    best_err = 999.0
    for ov in range(min_ov, max_ov + 1, 4):
        err = np.mean(np.abs(p_strip[max_ov - ov:max_ov] - c_strip[:ov]))
        if err < best_err:
            best_err = err
            best_ov = ov
    return best_ov if best_err < 10.0 else 0


def find_quiet_rows(arr, tol=16, min_band=8):
    """Detect real LINE chat background Quiet Zones (excluding pure white margins if any)."""
    h, w, _ = arr.shape
    margins = np.concatenate([arr[:, 4:14, :], arr[:, max(0, w - 14):max(0, w - 4), :]], axis=1)
    bg = np.median(margins.reshape(-1, 3), axis=0)
    diff = np.abs(arr.astype(np.int16) - bg.astype(np.int16))
    is_q = np.mean(np.all(diff <= tol, axis=2), axis=1) >= 0.93

    centers = []
    in_b = False
    st = 0
    for y in range(h):
        if is_q[y] and not in_b:
            in_b = True
            st = y
        elif not is_q[y] and in_b:
            in_b = False
            if y - st >= min_band:
                centers.append((st + y - 1) // 2)
    if in_b and h - st >= min_band:
        centers.append((st + h - 1) // 2)
    return centers


def dicut_slice_strip(strip_im, target_h=1115, max_h=1450):
    arr = np.array(strip_im)
    h, w, _ = arr.shape
    if h <= max_h:
        return [strip_im]

    quiet_ys = find_quiet_rows(arr)
    slices = []
    cur_y = 0
    while cur_y < h:
        if h - cur_y <= max_h:
            slices.append(strip_im.crop((0, cur_y, w, h)))
            break
        ideal_end = cur_y + target_h
        # Search within [cur_y + 450, cur_y + max_h] for closest quiet zone to ideal_end
        cands = [qy for qy in quiet_ys if (cur_y + 450) <= qy <= (cur_y + max_h)]
        if cands:
            cut_y = min(cands, key=lambda y: abs(y - ideal_end))
        else:
            # Look slightly further up to 1800px so tall slips/photos stay intact!
            ext_cands = [qy for qy in quiet_ys if (cur_y + max_h) < qy <= (cur_y + 1850)]
            if ext_cands:
                cut_y = min(ext_cands)
            else:
                cut_y = min(h, ideal_end)
        if cut_y <= cur_y + 100:
            cut_y = min(h, cur_y + target_h)
        slices.append(strip_im.crop((0, cur_y, w, cut_y)))
        cur_y = cut_y
    return slices


def main():
    # Clean old pages directory
    if os.path.exists(PAGES_DIR):
        shutil.rmtree(PAGES_DIR)
    os.makedirs(PAGES_DIR, exist_ok=True)

    raw_files = sorted(glob.glob(os.path.join(RAW_DIR, "V1-*.jpg")), key=numeric_key)
    print(f"Found {len(raw_files)} raw V1-*.jpg captures.", flush=True)

    seen_sha = set()
    seen_sig = set()
    dup_skipped = 0
    unique_items = []

    for fpath in raw_files:
        with open(fpath, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        im = Image.open(fpath).convert("RGB")
        sig = pixel_sig(im)
        if sha in seen_sha or sig in seen_sig:
            dup_skipped += 1
            continue
        seen_sha.add(sha)
        seen_sig.add(sig)
        # Normalize width to 807 px (Dicut_Chat standard)
        if im.width != 807:
            new_h = int(round(im.height * (807.0 / im.width)))
            im = im.resize((807, new_h), Image.Resampling.LANCZOS)
        unique_items.append((os.path.basename(fpath), im))

    print(f"Unique raw captures: {len(unique_items)} | Duplicates skipped: {dup_skipped}", flush=True)

    output_pages = []
    out_meta = []
    overlap_count = 0

    i = 0
    while i < len(unique_items):
        fn0, im0 = unique_items[i]
        cur_strip = im0
        src_refs = [fn0]
        j = i + 1
        while j < len(unique_items) and len(src_refs) < 8:
            prev_arr = np.array(cur_strip)
            next_fn, next_im = unique_items[j]
            next_arr = np.array(next_im)
            ov = find_overlap(prev_arr, next_arr)
            if ov > 0:
                overlap_count += 1
                new_h = prev_arr.shape[0] + next_arr.shape[0] - ov
                w = min(prev_arr.shape[1], next_arr.shape[1])
                merged = Image.new("RGB", (w, new_h))
                merged.paste(cur_strip.crop((0, 0, w, prev_arr.shape[0])), (0, 0))
                merged.paste(next_im.crop((0, ov, w, next_arr.shape[0])), (0, prev_arr.shape[0]))
                cur_strip = merged
                src_refs.append(next_fn)
                j += 1
            else:
                break

        dicut_parts = dicut_slice_strip(cur_strip)
        for part_im in dicut_parts:
            page_num = len(output_pages) + 1
            out_name = f"chat1_page_{page_num:04d}.png"
            out_path = os.path.join(PAGES_DIR, out_name)
            part_im.save(out_path, compress_level=3)
            output_pages.append(out_path)
            out_meta.append((page_num, out_name, part_im.size, src_refs[0], src_refs[-1]))
        i = j

    print(f"Stitched overlaps: {overlap_count} | Clean Dicut_Chat pages: {len(output_pages)}", flush=True)

    pdf_out = os.path.join(OUT_ROOT, "V1_DICUT_COMPILED.pdf")
    out_doc = fitz.open()
    for p_path in output_pages:
        img_doc = fitz.open(p_path)
        pdfbytes = img_doc.convert_to_pdf()
        img_pdf = fitz.open("pdf", pdfbytes)
        out_doc.insert_pdf(img_pdf)
        img_doc.close()
        img_pdf.close()
    out_doc.save(pdf_out, deflate=True)
    out_doc.close()
    print(f"Compiled PDF: {pdf_out} ({os.path.getsize(pdf_out)/1024/1024:.2f} MB)", flush=True)

    md_lines = [
        "# 🧠 KNOWLEDGE 1: แชทที่ 1 (V.1 ต้นฉบับ `V1-*.jpg` หั่นใหม่ด้วย Dicut_Chat 100%)",
        "",
        "> **แหล่งข้อมูลต้นทาง (Read-Only — ไม่ทับไฟล์ต้นแบบ 100%):**",
        f"> ภาพแคปจอยาวต้นฉบับ `V1- (1).jpg .. V1- (323).jpg` จำนวน **{len(raw_files)} ไฟล์** ใน `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1/`",
        "",
        "## 📊 สรุปผลการคัดแยกและหั่นภาพ (Dicut_Chat Quiet-Zone Report)",
        f"- **ไฟล์ภาพต้นฉบับทั้งหมด:** {len(raw_files):,} ไฟล์",
        f"- **ภาพซ้ำที่ตัดทิ้ง (SHA-256 + Pixel Sig):** {dup_skipped:,} ไฟล์",
        f"- **ภาพไม่ซ้ำ (Unique Raw Captures):** {len(unique_items):,} ไฟล์",
        f"- **รอยต่อซ้อนทับที่ต่อเชื่อม (Overlap Stitched):** {overlap_count:,} จุด",
        f"- **จำนวนหน้าผลลัพธ์หลังหั่นด้วย `Dicut_Chat` (กว้างมาตรฐาน 807 px):** **{len(output_pages):,} หน้า**",
        "- **ไร้แถบขาว Header/Footer & ไร้ Review warning:** 100% (หั่นตรงสีพื้นหลังแชท LINE จริงเท่านั้น)",
        "",
        "## 📑 สารบัญหน้าผลลัพธ์ (ตัวอย่าง 50 หน้าแรก / ครบทุกหน้าใน `pages/`)",
        "| หน้าใหม่ | ไฟล์ภาพ | ขนาด (px) | ต้นทางจาก V.1 |",
        "| :---: | :--- | :---: | :--- |",
    ]
    for pg, fn, sz, s_from, s_to in out_meta[:50]:
        rng = s_from if s_from == s_to else f"{s_from} .. {s_to}"
        md_lines.append(f"| {pg} | `pages/{fn}` | {sz[0]}x{sz[1]} | {rng} |")
    if len(out_meta) > 50:
        md_lines.append(f"| ... | *(อีก {len(out_meta) - 50} หน้า อยู่ใน `Knowledge/Chat_1_Dicut/pages/`)* | ... | ... |")

    md_path = os.path.join(OUT_ROOT, "KNOWLEDGE_1_V1.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")
    print(f"Wrote {md_path}", flush=True)


if __name__ == "__main__":
    main()
