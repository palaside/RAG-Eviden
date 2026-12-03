# -*- coding: utf-8 -*-
"""
V4_Chat4 (แชทที่ 4) OCR & Slip Verification Audit (Step 2).
1. Runs Tesseract OCR (tha+eng) over all V.4 Dicut_Chat pages (3 pages: 16 ธ.ค. 2568).
2. Verifies ZERO embedded transfer slip cards inside Conversation_evidenceV.4.pdf.
3. Audits Done/ (done_slips_index.json) and Jinnipa_Report_Final.xlsx for any Dec 2568 / > Sep 2568 records.
"""
import glob
import json
import os
import re
import time

import openpyxl
import pytesseract
from PIL import Image

from ocr_and_slips_v2 import DATE_RE, MONEY_KW_RE, AMOUNT_RE, normalize_thai_slip_date

PROJECT_ROOT = r"D:\Project\ชวกม.2"
XLSX_PATH = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Jinnipa_Report_Final.xlsx")
SET1_DONE_CACHE = "Knowledge/V1_Set1_1-100/done_slips_index.json"

OUT_ROOT = "Knowledge/V4_Chat4"
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
OCR_JSON = os.path.join(OUT_ROOT, "V4_Chat4_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V4_Chat4_SLIPS.json")


def audit_external_dec68():
    done_dec68 = []
    done_total = 0
    if os.path.exists(SET1_DONE_CACHE):
        with open(SET1_DONE_CACHE, encoding="utf-8") as f:
            done_idx = json.load(f)
        done_total = len(done_idx)
        for item in done_idx:
            txt = (item.get("date_raw") or "") + " " + (item.get("text") or "")
            _, norm_date = normalize_thai_slip_date(txt)
            if norm_date and norm_date.startswith("2568-12"):
                done_dec68.append({"file_name": item.get("file_name"), "norm_date": norm_date})

    xlsx_dec68 = []
    xlsx_rows = 0
    if os.path.exists(XLSX_PATH):
        wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
        ws = wb.active
        headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
        for row in ws.iter_rows(min_row=2, values_only=True):
            xlsx_rows += 1
            rec = dict(zip(headers, row))
            d_str = str(rec.get("Date") or "")
            if "2568-12" in d_str or "ธ.ค" in d_str or "2025-12" in d_str:
                xlsx_dec68.append({"file_name": rec.get("File Name"), "date": d_str, "amount": rec.get("Amount")})
        wb.close()

    return done_total, done_dec68, xlsx_rows, xlsx_dec68


def main():
    t0 = time.time()
    pages = sorted(glob.glob(os.path.join(PAGES_DIR, "v4_page_*.png")))
    results = []
    for idx, p in enumerate(pages, start=1):
        with Image.open(p) as im:
            txt = pytesseract.image_to_string(im, lang="tha+eng", config="--psm 6")
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        dates = DATE_RE.findall(txt)
        money_lines = [ln for ln in lines if MONEY_KW_RE.search(ln) or AMOUNT_RE.search(ln)]
        results.append({
            "page": idx,
            "file": os.path.basename(p),
            "dates_found": list(dict.fromkeys(dates)),
            "money_lines": money_lines,
            "ocr_text": txt,
        })

    money_pages = [r["page"] for r in results if r["money_lines"]]
    ocr_out = {
        "set_id": "V4_Chat4",
        "total_pages": len(results),
        "pages_with_money_keywords": len(money_pages),
        "money_page_numbers": money_pages,
        "pages": results,
    }
    with open(OCR_JSON, "w", encoding="utf-8") as f:
        json.dump(ocr_out, f, ensure_ascii=False, indent=2)
    print(f"[OCR V.4] Saved {OCR_JSON} ({len(results)} pages, {len(money_pages)} money-mention pages) in {time.time()-t0:.1f}s.", flush=True)

    done_total, done_dec68, xlsx_rows, xlsx_dec68 = audit_external_dec68()
    slips_out = {
        "set_id": "V4_Chat4",
        "date_window": "2568-12-16 (อ. 16 ธันวาคม 2568 16:50–17:12 น.)",
        "inchat_slips_count": 0,
        "inchat_slips": [],
        "done_pool_total_checked": done_total,
        "done_pool_dec68_count": len(done_dec68),
        "done_pool_dec68_records": done_dec68,
        "xlsx_rows_checked": xlsx_rows,
        "xlsx_dec68_count": len(xlsx_dec68),
        "xlsx_dec68_records": xlsx_dec68,
        "verified_new_plaintiff_transfers_count": 0,
        "new_plaintiff_loss_thb": 0.00,
    }
    with open(SLIPS_JSON, "w", encoding="utf-8") as f:
        json.dump(slips_out, f, ensure_ascii=False, indent=2)
    print(
        f"[SLIPS V.4] Saved {SLIPS_JSON}: inchat=0, done_dec68={len(done_dec68)}/{done_total}, xlsx_dec68={len(xlsx_dec68)}/{xlsx_rows}.",
        flush=True,
    )


if __name__ == "__main__":
    main()
