# -*- coding: utf-8 -*-
"""
V1_Set1_1-100 OCR, In-Chat Slip Extractor & 2,835-Pool Slip Indexer (Step 2).
1. 8-thread Tesseract OCR (tha+eng) over all chronological Set 1 Dicut pages.
2. Automatically detects & crops every in-chat slip card (stitching across page boundary if split)
   into Knowledge/V1_Set1_1-100/inchat_slips/ and OCRs its Reference No, Date, Time, Amount, Sender, Receiver.
3. Indexes the 2,835-image pool (Done/ 806 unique + Duplicate/ cross-ref + เพิ่มเติม 35 รายการ.pdf + Excel)
   using ACTUAL verified OCR dates from the slip images (preventing มี.ค. -> ม.ค. Excel bugs).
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
DONE_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Done")
DUP_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\Duplicate")
XLSX_PATH = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Jinnipa_Report_Final.xlsx")
EXTRA35_PDF = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\เพิ่มเติม 35 รายการ.pdf")

OUT_ROOT = "Knowledge/V1_Set1_1-100"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
INCHAT_DIR = os.path.join(OUT_ROOT, "inchat_slips")
OCR_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_SLIPS.json")
DONE_CACHE = os.path.join(OUT_ROOT, "done_slips_index.json")
EXT_DONE_CACHE = os.path.join(PROJECT_ROOT, r"Knowledge\V1_Set1_1-100\done_slips_index.json")

DATE_RE = re.compile(
    r"(\d{1,2}\s*(?:ม\.?ค\.?|มกราคม|ก\.?พ\.?|กุมภาพันธ์|มี\.?ค\.?|มีนาคม)\s*(?:25\d{2}|68|58)?)",
    re.IGNORECASE,
)
MONEY_KW_RE = re.compile(
    r"(โอน|สลิป|ยืม|กู้|บาท|บัญชี|พร้อมเพย์|กสิกร|กรุงไทย|กรุงศรี|ออมสิน|ไทยพาณิชย์|คืน|จ่าย|ค่า|ตังค์|เงิน|เลข|ส่ง|ดอก|ต้น|หนี้|อัลบั้ม)"
)
AMOUNT_RE = re.compile(r"(?<!\d)(\d{1,3}(?:,\d{3})+|\d{2,6})(?:\.\d{2})?(?!\d)")


def normalize_thai_slip_date(raw_text):
    """Parse Thai slip date carefully, distinguishing ม.ค. (Jan), ก.พ./n.w. (Feb), มี.ค. (Mar)."""
    if not raw_text:
        return None, None
    s = str(raw_text)
    m = re.search(
        r"(\d{1,2})\s*(ม\.?ค\.?|มกราคม|มี\.?ค\.?|มีนาคม|ก\.?พ\.?|กุมภาพันธ์|n\.?w\.?|nw|เม\.?ย\.?|พ\.?ค\.?)\s*(25\d{2}|68|58)",
        s,
        re.IGNORECASE,
    )
    if not m:
        return None, None
    day = int(m.group(1))
    mon_tok = m.group(2).lower().replace(" ", "")
    yr = m.group(3)
    if yr in ("2558", "58"):
        yr_full = 2568
    else:
        yr_full = int(yr) if len(yr) == 4 else 2500 + int(yr)

    if "มี" in mon_tok:
        mon = 3
    elif "เม" in mon_tok:
        mon = 4
    elif "พ.ค" in mon_tok or "พค" in mon_tok:
        mon = 5
    elif "ก" in mon_tok or "n.w" in mon_tok or "nw" in mon_tok:
        mon = 2
    elif "ม" in mon_tok:
        mon = 1
    else:
        return None, None

    norm = f"{yr_full:04d}-{mon:02d}-{day:02d}"
    in_set1 = (yr_full == 2568) and (
        (mon == 1 and 19 <= day <= 31) or (mon == 2 and 1 <= day <= 20)
    )
    return in_set1, norm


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
    """Detect the white/bright banking slip card inside a LINE chat screenshot."""
    arr = np.array(im_rgb)
    h, w, _ = arr.shape
    # Slips are bright white/light-pastel cards (>232 on R,G,B) much larger than small chat bubbles
    bright = (arr[:, :, 0] > 232) & (arr[:, :, 1] > 232) & (arr[:, :, 2] > 232)
    mask = bright.astype(np.uint8) * 255
    # Close small gaps inside the slip card
    kernel = np.ones((9, 9), np.uint8)
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(closed)
    best = None
    best_area = 0
    for lbl in range(1, num_labels):
        x, y, bw, bh, area = stats[lbl]
        # A real bank slip card is at least 260px wide and 260px tall
        if bw >= 260 and bh >= 260 and area > best_area:
            best_area = area
            best = (max(0, x - 6), max(0, y - 6), min(w, x + bw + 6), min(h, y + bh + 6))
    if best:
        x1, y1, x2, y2 = best
        bw = x2 - x1
        # Expand upward to include the colored bank header banner (e.g. Krungthai rainbow/pink top)
        # stopping when rows match LINE chat background on the left/right edges inside [x1..x2]
        banner_pad = int(bw * 0.32)
        new_y1 = max(0, y1 - banner_pad)
        # Refine new_y1 downward past any pure LINE camo rows at top of crop
        strip = arr[new_y1:y1, x1:x2, :]
        if strip.shape[0] > 0:
            # Camo bg is roughly RGB(224,214,195); bank banner has saturated/bright/dark pixels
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
        if "ถูกเพิ่มในอัลบั้ม" in t or "ถูกเพิ่มในอัลบัม" in t:
            continue
        if any(k in t for k in slip_kw) and (
            "XXX-" in t or "บาท" in t or "THB" in t or "Krungthai" in t or "กรุงไทย" in t or "krungsri" in t.lower() or "จิณห์นิภา" in t
        ):
            candidate_pages.append(p["page"])

    extracted = []
    skip_pages = set()
    ref_re = re.compile(r"(?:รหัสอ้างอิง|หมายเลขอ้างอิง|อ้างอิง)\s*([A-Za-z0-9]{8,})")
    acc_re = re.compile(r"(XXX-X-XX\d{3}-\d|XXX-\d-\d{5}-X|XXX\s+XXX\s+\d{4}|\d{10})")

    for pg in candidate_pages:
        if pg in skip_pages:
            continue
        p_path = os.path.join(PAGES_DIR, f"set1_page_{pg:04d}.png")
        pg_txt = ocr_pages[pg - 1]["text"]
        pg_has_footer = any(k in pg_txt for k in ("วันที่ทำรายการ", "วันที่ทํารายการ", "ค่าธรรมเนียม", "BAYM", "THB"))
        with Image.open(p_path) as im1:
            im1 = im1.convert("RGB")
            combined = im1
            pages_used = [pg]
            # Only stitch pg + pg+1 if pg does NOT already contain the bottom slip footer (date/fee)
            if (not pg_has_footer) and (pg + 1) <= len(ocr_pages):
                p2_path = os.path.join(PAGES_DIR, f"set1_page_{pg+1:04d}.png")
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
        in_s1, norm_date = normalize_thai_slip_date(txt_src)
        tm_m = re.search(r"(?:2568|68)\s*[-,]?\s*(\d{2}:\d{2})", txt_src)
        time_str = tm_m.group(1) if tm_m else None

        direction = "VICTIM_TO_DEFENDANT"
        if "JINNIPA PASAT" in txt_src and "สิบตรีณัฐชัย" in txt_src:
            # Check order: JINNIPA appears before สิบตรีณัฐชัย -> Defendant sent to Victim (refund)
            if txt_src.find("JINNIPA PASAT") < txt_src.find("สิบตรีณัฐชัย"):
                direction = "DEFENDANT_TO_VICTIM"

        extracted.append({
            "pages": pages_used,
            "crop_rel": crop_rel,
            "refs": refs,
            "accounts": list(dict.fromkeys(accs)),
            "amount": max(amt_vals) if amt_vals else None,
            "norm_date": norm_date,
            "in_set1_window": in_s1,
            "time": time_str,
            "direction": direction,
            "ocr_text": " | ".join(l.strip() for l in txt_src.splitlines() if l.strip())[:450],
        })

    return extracted


def load_or_build_done_index():
    if os.path.exists(DONE_CACHE):
        with open(DONE_CACHE, encoding="utf-8") as f:
            return json.load(f)
    if os.path.exists(EXT_DONE_CACHE):
        shutil.copy2(EXT_DONE_CACHE, DONE_CACHE)
        with open(DONE_CACHE, encoding="utf-8") as f:
            return json.load(f)
    raise FileNotFoundError("done_slips_index.json not found!")


def build_pool_slips():
    done_idx = load_or_build_done_index()
    # Map Excel metadata by file_name for sender/receiver enrichment,
    # NEVER overriding the true OCR image date!
    wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    ws = wb.active
    headers = [c for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    xlsx_by_fn = {}
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not any(row):
            continue
        rec = dict(zip(headers, row))
        xlsx_by_fn[str(rec.get("File Name") or "").strip()] = rec

    pool_set1 = []
    ocr_mislabeled_audit = []

    for item in done_idx:
        fn = item["file_name"]
        txt = item.get("text") or ""
        in_s1, norm_date = normalize_thai_slip_date(item.get("date_raw") or txt)
        xrec = xlsx_by_fn.get(fn)

        # Check if Excel claimed Set 1 when actual image date is outside Set 1 (e.g., 31 มี.ค. 2568!)
        if xrec:
            x_in_s1, x_norm = normalize_thai_slip_date(xrec.get("Date"))
            if x_in_s1 and norm_date and not in_s1:
                ocr_mislabeled_audit.append({
                    "file_name": fn,
                    "excel_date": str(xrec.get("Date")),
                    "excel_norm": x_norm,
                    "actual_ocr_date": item.get("date_raw"),
                    "actual_norm": norm_date,
                    "amount": xrec.get("Amount"),
                    "reason": f"Excel มีการอ่านเดือนผิดพลาด ({xrec.get('Date')}) ทั้งที่ภาพสลิปจริงระบุ {norm_date} (อยู่นอกกรอบ Set 1)",
                })
                continue

        if not in_s1:
            continue

        amts = [float(a.replace(",", "")) for a in (item.get("amounts") or []) if float(a.replace(",", "")) > 0]
        amt = amts[0] if amts else 0.0
        if xrec and xrec.get("Amount"):
            try:
                amt = float(str(xrec["Amount"]).replace(",", ""))
            except ValueError:
                pass

        # Determine recipient from Excel or OCR text
        rec_name = (xrec.get("Receiver Name") if xrec else None) or ""
        if not rec_name:
            if "จิณห์นิภา" in txt or "วจิณห์นิภา" in txt:
                rec_name = "น.ส. จิณห์นิภา ประสาทเขตรการ"
            elif "ณัชชา" in txt or "กพณะระะร" in txt or item.get("ref_id") == "A055c4896a58d4e05":
                rec_name = "นางสาว ณัชชา ขันกสิกรรม (Proxy)"
            elif "ณัฐชัย" in txt:
                rec_name = "ณัฐชัย รักษาวงษ์ (โอนเข้าบัญชีตนเอง/บิล)"

        sender_name = (xrec.get("Sender Name") if xrec else None) or "สิบตรีณัฐชัย รักษาวงษ์"

        pool_set1.append({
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

    # Also scan เพิ่มเติม 35 รายการ.pdf for any Set 1 slips (e.g. 20 ก.พ. 2568)
    extra_set1 = []
    doc = fitz.open(EXTRA35_PDF)
    for pno in range(len(doc)):
        pix = doc[pno].get_pixmap(dpi=150)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        txt = pytesseract.image_to_string(im, lang="tha+eng", config="--psm 6")
        in_s1, norm_date = normalize_thai_slip_date(txt)
        if in_s1:
            amts = re.findall(r"(\d{1,3}(?:,\d{3})*\.\d{2})", txt)
            ref_m = re.search(r"([A-Za-z0-9]{14,25})", txt)
            extra_set1.append({
                "pdf_page": pno + 1,
                "norm_date": norm_date,
                "amounts": amts,
                "ref_id": ref_m.group(1) if ref_m else None,
                "ocr_snippet": " | ".join(ln.strip() for ln in txt.splitlines() if ln.strip())[:300],
            })
    doc.close()

    return pool_set1, ocr_mislabeled_audit, extra_set1


def main():
    import sys
    if "--slips-only" in sys.argv and os.path.exists(OCR_JSON):
        with open(OCR_JSON, encoding="utf-8") as f:
            results = json.load(f)["pages"]
        print(f"[OCR] Reusing existing {OCR_JSON} ({len(results)} pages).", flush=True)
    else:
        t0 = time.time()
        pages = sorted(glob.glob(os.path.join(PAGES_DIR, "set1_page_*.png")))
        print(f"[OCR] Processing {len(pages)} chronological Set 1 pages with 8 threads...", flush=True)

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
            "set_id": "V1_Set1_1-100",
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

    pool_set1, ocr_mislabeled_audit, extra_set1 = build_pool_slips()
    slips_out = {
        "date_window": "2568-01-19 .. 2568-02-20 (ตามเนื้อหาจริงของ Conversation_evidence1-100.pdf)",
        "inchat_slips_count": len(inchat_slips),
        "inchat_slips": inchat_slips,
        "pool_set1_count": len(pool_set1),
        "pool_set1_records": pool_set1,
        "ocr_mislabeled_audit": ocr_mislabeled_audit,
        "extra35_set1_records": extra_set1,
    }
    with open(SLIPS_JSON, "w", encoding="utf-8") as f:
        json.dump(slips_out, f, ensure_ascii=False, indent=2)
    print(
        f"[SLIPS] Saved {SLIPS_JSON}: inchat={len(inchat_slips)}, pool_set1={len(pool_set1)}, "
        f"mislabeled_audit={len(ocr_mislabeled_audit)}, extra35={len(extra_set1)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
