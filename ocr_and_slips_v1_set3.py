# -*- coding: utf-8 -*-
"""
V1_Set3_201-323 (V.1 แชท 3) OCR, In-Chat Slip Extractor & 2,835-Pool Slip Indexer (Step 2).
1. 8-thread Tesseract OCR (tha+eng) over all Set 3 Dicut_Chat pages.
2. Automatically detects & crops every in-chat slip card (including album slips, flagged with is_album_post)
   into Knowledge/V1_Set3_201-323/inchat_slips/ and OCRs Ref No, Date, Time, Amount, Sender, Receiver.
3. Indexes Done/ (806 unique of 2,835 pool) + เพิ่มเติม 35 รายการ.pdf + Jinnipa_Report_Final.xlsx
   for Mar 25 .. Oct 31, 2568 (using ACTUAL OCR dates from images).
"""
import glob
import json
import os
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import cv2
import fitz
import numpy as np
import openpyxl
import pytesseract
from PIL import Image

PROJECT_ROOT = r"D:\Project\ชวกม.2"
XLSX_PATH = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Jinnipa_Report_Final.xlsx")
EXTRA35_PDF = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\เพิ่มเติม 35 รายการ.pdf")

OUT_ROOT = "Knowledge/V1_Set3_201-323"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
INCHAT_DIR = os.path.join(OUT_ROOT, "inchat_slips")
OCR_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_SLIPS.json")
DONE_CACHE = os.path.join(OUT_ROOT, "done_slips_index.json")
SET1_DONE_CACHE = "Knowledge/V1_Set1_1-100/done_slips_index.json"

MONTH_MAP = [
    ("มกราคม", 1), ("ม.ค", 1), ("มค", 1),
    ("กุมภาพันธ์", 2), ("ก.พ", 2), ("กพ", 2), ("n.w", 2), ("nw", 2),
    ("มีนาคม", 3), ("มี.ค", 3), ("มีค", 3),
    ("เมษายน", 4), ("เม.ย", 4), ("เมย", 4), ("i.e", 4),
    ("พฤษภาคม", 5), ("พ.ค", 5), ("พค", 5), ("w.a", 5),
    ("มิถุนายน", 6), ("มิ.ย", 6), ("มิย", 6),
    ("กรกฎาคม", 7), ("ก.ค", 7), ("กค", 7),
    ("สิงหาคม", 8), ("ส.ค", 8), ("สค", 8),
    ("กันยายน", 9), ("ก.ย", 9), ("กย", 9),
    ("ตุลาคม", 10), ("ต.ค", 10), ("ตค", 10),
    ("พฤศจิกายน", 11), ("พ.ย", 11), ("พย", 11),
    ("ธันวาคม", 12), ("ธ.ค", 12), ("ธค", 12),
]

DATE_RE = re.compile(
    r"(\d{1,2}\s*(?:ม\.?ค\.?|มกราคม|ก\.?พ\.?|กุมภาพันธ์|มี\.?ค\.?|มีนาคม|เม\.?ย\.?|เมษายน|พ\.?ค\.?|พฤษภาคม|มิ\.?ย\.?|มิถุนายน|ก\.?ค\.?|กรกฎาคม|ส\.?ค\.?|สิงหาคม|ก\.?ย\.?|กันยายน|ต\.?ค\.?|ตุลาคม|พ\.?ย\.?|พฤศจิกายน|ธ\.?ค\.?|ธันวาคม)\s*(?:25\d{2}|68|58)?)",
    re.IGNORECASE,
)
MONEY_KW_RE = re.compile(
    r"(โอน|สลิป|ยืม|กู้|บาท|บัญชี|พร้อมเพย์|กสิกร|กรุงไทย|กรุงศรี|ออมสิน|ไทยพาณิชย์|คืน|จ่าย|ค่า|ตังค์|เงิน|เลข|ส่ง|ดอก|ต้น|หนี้|อัลบั้ม)"
)
AMOUNT_RE = re.compile(r"(?<!\d)(\d{1,3}(?:,\d{3})+|\d{2,6})(?:\.\d{2})?(?!\d)")


def normalize_thai_slip_date(raw_text):
    if not raw_text:
        return False, None
    s = str(raw_text)
    m = re.search(
        r"(\d{1,2})\s*(ม\.?ค\.?|มกราคม|ก\.?พ\.?|กุมภาพันธ์|n\.?w\.?|nw|มี\.?ค\.?|มีนาคม|เม\.?ย\.?|เมษายน|พ\.?ค\.?|พฤษภาคม|มิ\.?ย\.?|มิถุนายน|ก\.?ค\.?|กรกฎาคม|ส\.?ค\.?|สิงหาคม|ก\.?ย\.?|กันยายน|ต\.?ค\.?|ตุลาคม|พ\.?ย\.?|พฤศจิกายน|ธ\.?ค\.?|ธันวาคม)\s*(25\d{2}|68|58)",
        s,
        re.IGNORECASE,
    )
    if not m:
        return False, None
    day = int(m.group(1))
    mon_tok = m.group(2).lower().replace(" ", "").replace(".", "")
    yr = m.group(3)
    yr_full = 2568 if yr in ("2558", "58") else (int(yr) if len(yr) == 4 else 2500 + int(yr))

    mon = None
    for tok, num in MONTH_MAP:
        if tok.replace(".", "") in mon_tok:
            mon = num
            break
    if not mon or day < 1 or day > 31:
        return False, None

    norm = f"{yr_full:04d}-{mon:02d}-{day:02d}"
    in_set3_broad = (yr_full == 2568) and ("2568-03-25" <= norm <= "2568-10-31")
    return in_set3_broad, norm


def ocr_one_page(args):
    idx, path = args
    with Image.open(path) as im:
        txt = pytesseract.image_to_string(im, lang="tha+eng", config="--psm 6")
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    dates = DATE_RE.findall(txt)
    money_lines = [ln for ln in lines if MONEY_KW_RE.search(ln) or AMOUNT_RE.search(ln)]
    return {
        "page": idx,
        "file": os.path.basename(path),
        "dates_found": list(dict.fromkeys(dates)),
        "money_lines": money_lines,
        "text": "\n".join(lines),
    }


def detect_slip_bbox_on_image(im_rgb):
    arr = np.array(im_rgb)
    h, w, _ = arr.shape
    bright = (arr[:, :, 0] > 232) & (arr[:, :, 1] > 232) & (arr[:, :, 2] > 232)
    mask = bright.astype(np.uint8) * 255
    kernel = np.ones((9, 9), np.uint8)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(closed)
    best = None
    best_area = 0
    for lbl in range(1, num_labels):
        x, y, bw, bh, area = stats[lbl]
        if bw >= 260 and bh >= 260 and area > best_area:
            best_area = area
            best = (max(0, x - 6), max(0, y - 6), min(w, x + bw + 6), min(h, y + bh + 6))
    if best:
        x1, y1, x2, y2 = best
        bw = x2 - x1
        banner_pad = int(bw * 0.32)
        new_y1 = max(0, y1 - banner_pad)
        strip = arr[new_y1:y1, x1:x2, :]
        if strip.shape[0] > 0:
            bg_ref = np.array([224.0, 214.0, 195.0])
            row_diff = np.mean(np.abs(strip.astype(np.float32) - bg_ref), axis=(1, 2))
            non_bg = np.where(row_diff > 14.0)[0]
            if len(non_bg) > 0:
                new_y1 = max(0, new_y1 + int(non_bg[0]) - 4)
        best = (x1, new_y1, x2, y2)
    return best


def extract_and_crop_inchat_slips(ocr_pages):
    if os.path.exists(INCHAT_DIR):
        shutil.rmtree(INCHAT_DIR)
    os.makedirs(INCHAT_DIR, exist_ok=True)

    slip_kw = ("โอนเงินสำเร็จ", "โอนเงินสําเร็จ", "โอนเงินสําเรือ", "โอนเงินสาเรจ", "รหัสอ้างอิง", "หมายเลข", "ค่าธรรมเนียม")
    candidate_pages = []
    for p in ocr_pages:
        t = p["text"]
        if any(k in t for k in slip_kw) and (
            "XXX-" in t or "บาท" in t or "THB" in t or "Krungthai" in t or "กรุงไทย" in t or "krungsri" in t.lower() or "จิณห์นิภา" in t or "ณัฐชัย" in t
        ):
            candidate_pages.append(p["page"])

    extracted = []
    skip_pages = set()
    ref_re = re.compile(r"(?:รหัสอ้างอิง|หมายเลขอ้างอิง|อ้างอิง)\s*([A-Za-z0-9]{8,})")
    acc_re = re.compile(r"(XXX-X-XX\d{3}-\d|XXX-\d-\d{5}-X|XXX\s+XXX\s+\d{4}|\d{10})")

    for pg in candidate_pages:
        if pg in skip_pages:
            continue
        p_path = os.path.join(PAGES_DIR, f"set3_page_{pg:04d}.png")
        pg_txt = ocr_pages[pg - 1]["text"]
        is_album = ("ถูกเพิ่มในอัลบั้ม" in pg_txt or "ถูกเพิ่มในอัลบัม" in pg_txt)
        pg_has_footer = any(k in pg_txt for k in ("วันที่ทำรายการ", "วันที่ทํารายการ", "ค่าธรรมเนียม", "BAYM", "THB"))
        with Image.open(p_path) as im1:
            im1 = im1.convert("RGB")
            combined = im1
            pages_used = [pg]
            if (not pg_has_footer) and (not is_album) and (pg + 1) <= len(ocr_pages):
                p2_path = os.path.join(PAGES_DIR, f"set3_page_{pg+1:04d}.png")
                with Image.open(p2_path) as im2:
                    im2 = im2.convert("RGB")
                    a1 = np.array(im1)[-15:, :, :]
                    a2 = np.array(im2)[:15, :, :]
                    if np.mean(a1 > 230) > 0.20 and np.mean(a2 > 230) > 0.20:
                        stitched = Image.new("RGB", (im1.width, im1.height + im2.height))
                        stitched.paste(im1, (0, 0))
                        stitched.paste(im2, (0, im1.height))
                        combined = stitched
                        pages_used = [pg, pg + 1]
                        if (pg + 1) in candidate_pages:
                            skip_pages.add(pg + 1)

        bbox = detect_slip_bbox_on_image(combined)
        crop_rel = None
        crop_ocr = ""
        if bbox:
            slip_crop = combined.crop(bbox)
            crop_name = f"inchat_slip_p{pg:04d}.png"
            crop_path = os.path.join(INCHAT_DIR, crop_name)
            slip_crop.save(crop_path)
            crop_rel = f"inchat_slips/{crop_name}"
            crop_ocr = pytesseract.image_to_string(slip_crop, lang="tha+eng", config="--psm 6")

        txt_src = crop_ocr if crop_ocr.strip() else ocr_pages[pg - 1]["text"]
        refs = ref_re.findall(txt_src) or ref_re.findall(ocr_pages[pg - 1]["text"])
        accs = acc_re.findall(txt_src)
        amts = re.findall(r"\b(\d{1,3}(?:,\d{3})*\.\d{2})\b", txt_src)
        amt_vals = [float(a.replace(",", "")) for a in amts if float(a.replace(",", "")) > 0]
        in_s3, norm_date = normalize_thai_slip_date(txt_src)
        tm_m = re.search(r"(?:2568|68)\s*[-,]?\s*(\d{2}:\d{2})", txt_src)
        time_str = tm_m.group(1) if tm_m else None

        direction = "UNKNOWN"
        # Detect sender vs receiver cleanly
        from_idx = txt_src.find("จาก")
        to_idx = txt_src.find("ไปยัง")
        if to_idx != -1:
            after_to = txt_src[to_idx:]
            before_to = txt_src[max(0, from_idx):to_idx]
            if any(k in before_to for k in ("จิณห์นิภา", "JINNIPA", "ยุวดี", "ณัชชา")):
                direction = "DEFENDANT_OR_THIRD_PARTY_SENDER"
            elif any(k in after_to for k in ("ณัฐชัย", "NUTTACHAI")):
                direction = "DEFENDANT_TO_VICTIM"
            elif any(k in before_to for k in ("ณัฐชัย", "nigda", "niga", "nigsa")):
                direction = "VICTIM_TO_DEFENDANT"
        if direction == "UNKNOWN":
            if "JINNIPA PASAT" in txt_src and "สิบตรีณัฐชัย" in txt_src:
                if txt_src.find("JINNIPA PASAT") < txt_src.find("สิบตรีณัฐชัย"):
                    direction = "DEFENDANT_TO_VICTIM"
                else:
                    direction = "VICTIM_TO_DEFENDANT"

        extracted.append({
            "pages": pages_used,
            "is_album_post": is_album,
            "crop_rel": crop_rel,
            "refs": refs,
            "accounts": list(dict.fromkeys(accs)),
            "amount": max(amt_vals) if amt_vals else None,
            "norm_date": norm_date,
            "in_set3_broad": in_s3,
            "time": time_str,
            "direction": direction,
            "ocr_text": " | ".join(l.strip() for l in txt_src.splitlines() if l.strip())[:450],
        })

    return extracted


def load_or_build_done_index():
    if os.path.exists(DONE_CACHE):
        with open(DONE_CACHE, encoding="utf-8") as f:
            return json.load(f)
    if os.path.exists(SET1_DONE_CACHE):
        shutil.copy2(SET1_DONE_CACHE, DONE_CACHE)
        with open(DONE_CACHE, encoding="utf-8") as f:
            return json.load(f)
    raise FileNotFoundError("done_slips_index.json not found!")


def build_pool_slips():
    done_idx = load_or_build_done_index()
    wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    ws = wb.active
    headers = [c for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    xlsx_by_fn = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row):
            continue
        rec = dict(zip(headers, row))
        xlsx_by_fn[str(rec.get("File Name") or "").strip()] = rec

    pool_set3 = []
    ocr_mislabeled_audit = []

    for item in done_idx:
        fn = item["file_name"]
        txt = item.get("text") or ""
        in_s3, norm_date = normalize_thai_slip_date(item.get("date_raw") or txt)
        xrec = xlsx_by_fn.get(fn)

        if xrec:
            x_in_s3, x_norm = normalize_thai_slip_date(xrec.get("Date"))
            if x_in_s3 and norm_date and not in_s3:
                ocr_mislabeled_audit.append({
                    "file_name": fn,
                    "excel_date": str(xrec.get("Date")),
                    "excel_norm": x_norm,
                    "actual_ocr_date": item.get("date_raw"),
                    "actual_norm": norm_date,
                    "amount": xrec.get("Amount"),
                    "reason": f"Excel ระบุ {xrec.get('Date')} แต่ภาพสลิปจริงระบุ {norm_date}",
                })
                continue

        if not in_s3:
            continue

        amts = [float(a.replace(",", "")) for a in (item.get("amounts") or []) if float(a.replace(",", "")) > 0]
        amt = amts[0] if amts else 0.0
        if xrec and xrec.get("Amount"):
            try:
                amt = float(str(xrec["Amount"]).replace(",", ""))
            except ValueError:
                pass

        # Parse receiver strictly from section after ไปยัง
        to_idx = txt.find("ไปยัง")
        after_to = txt[to_idx:] if to_idx != -1 else txt
        rec_name = (xrec.get("Receiver Name") if xrec else None) or ""
        if not rec_name:
            if "จิณห์นิภา" in after_to or "วจิณห์นิภา" in after_to or "บุญประเสริฐ" in after_to:
                rec_name = "น.ส. จิณห์นิภา"
            elif "ณัชชา" in after_to:
                rec_name = "นางสาว ณัชชา ขันกสิกรรม (Proxy)"
            elif "ยุวดี" in after_to:
                rec_name = "น.ส. ยุวดี มีเสมอ (Proxy)"
            elif "ปรียาฉัตร" in after_to:
                rec_name = "ปรียาฉัตร (Proxy)"
            elif "วันวิสา" in after_to:
                rec_name = "วันวิสา (Proxy)"
            elif "ทัศนีย์" in after_to:
                rec_name = "ทัศนีย์ (Proxy)"
            elif "ณัฐชัย" in after_to or "ณรชูชย" in after_to:
                rec_name = "ณัฐชัย รักษาวงษ์ (โอนเข้าบัญชีตนเอง)"

        sender_name = (xrec.get("Sender Name") if xrec else None) or "สิบตรีณัฐชัย รักษาวงษ์"

        pool_set3.append({
            "file_name": fn,
            "source_pool": "Done (Master Unique of 2,835 pool)",
            "ref_id": item.get("ref_id"),
            "norm_date": norm_date,
            "time": item.get("time") or (str(xrec.get("Time") or "") if xrec else ""),
            "amount": amt,
            "sender": sender_name,
            "receiver": rec_name,
            "ocr_text": txt,
        })

    extra_set3 = []
    doc = fitz.open(EXTRA35_PDF)
    for pno in range(len(doc)):
        pix = doc[pno].get_pixmap(dpi=150)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        txt = pytesseract.image_to_string(im, lang="tha+eng", config="--psm 6")
        in_s3, norm_date = normalize_thai_slip_date(txt)
        if in_s3:
            amts = re.findall(r"(\d{1,3}(?:,\d{3})*\.\d{2})", txt)
            ref_m = re.search(r"([A-Za-z0-9]{14,25})", txt)
            extra_set3.append({
                "pdf_page": pno + 1,
                "norm_date": norm_date,
                "amounts": amts,
                "ref_id": ref_m.group(1) if ref_m else None,
                "ocr_snippet": " | ".join(ln.strip() for ln in txt.splitlines() if ln.strip())[:300],
            })
    doc.close()

    return pool_set3, ocr_mislabeled_audit, extra_set3


def main():
    t0 = time.time()
    pages = sorted(glob.glob(os.path.join(PAGES_DIR, "set3_page_*.png")))
    print(f"[OCR] Processing {len(pages)} Set 3 pages with 8 threads...", flush=True)

    results = [None] * len(pages)
    tasks = [(i + 1, p) for i, p in enumerate(pages)]
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(ocr_one_page, t): t[0] for t in tasks}
        done = 0
        for fut in as_completed(futs):
            res = fut.result()
            results[res["page"] - 1] = res
            done += 1
            if done % 150 == 0 or done == len(pages):
                print(f"[OCR] {done}/{len(pages)} pages done ({time.time()-t0:.1f}s)", flush=True)

    money_pages = [r["page"] for r in results if r["money_lines"]]
    ocr_out = {
        "set_id": "V1_Set3_201-323",
        "total_pages": len(results),
        "pages_with_money_keywords": len(money_pages),
        "money_page_numbers": money_pages,
        "pages": results,
    }
    with open(OCR_JSON, "w", encoding="utf-8") as f:
        json.dump(ocr_out, f, ensure_ascii=False, indent=2)
    print(f"[OCR] Saved {OCR_JSON} ({len(money_pages)} money-mention pages).", flush=True)

    inchat_slips = extract_and_crop_inchat_slips(results)
    print(f"[IN-CHAT SLIPS] Cropped & OCR'd {len(inchat_slips)} in-chat slip cards.", flush=True)

    pool_set3, ocr_mislabeled_audit, extra_set3 = build_pool_slips()
    slips_out = {
        "date_window": "2568-03-25 .. 2568-10-31 (broad window before SOT date trimming)",
        "inchat_slips_count": len(inchat_slips),
        "inchat_slips": inchat_slips,
        "pool_set3_count": len(pool_set3),
        "pool_set3_records": pool_set3,
        "ocr_mislabeled_audit": ocr_mislabeled_audit,
        "extra35_set3_records": extra_set3,
    }
    with open(SLIPS_JSON, "w", encoding="utf-8") as f:
        json.dump(slips_out, f, ensure_ascii=False, indent=2)
    print(
        f"[SLIPS] Saved {SLIPS_JSON}: inchat={len(inchat_slips)}, pool_set3={len(pool_set3)}, "
        f"mislabeled_audit={len(ocr_mislabeled_audit)}, extra35={len(extra_set3)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
