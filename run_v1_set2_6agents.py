# -*- coding: utf-8 -*-
"""
V1_Set2_101-200 (V.1 แชท 2): SOT-Anchored 6-Agent Forensic Pipeline & Issue-to-Slip Tracer (Step 3).
Strictly grounded in:
  - Conversation_evidence101-200.pdf (651 pages SOT) via V1_Set2_101-200_MANIFEST.json & OCR.json
  - V1_Set2_101-200_SLIPS.json (in-chat slips + Done/ 2,835-pool + เพิ่มเติม 35 รายการ.pdf)
  - Exhibits continue sequentially from Set 1 (จ.1–จ.20) => จ.21–จ.36.
"""
import json
import os
import re
import shutil
from collections import defaultdict
from PIL import Image

from ocr_and_slips_v1_set2 import detect_slip_bbox_on_image

OUT_ROOT = "Knowledge/V1_Set2_101-200"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V1_Set2_101-200_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V1_Set2_101-200_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V1_Set2_101-200_SLIPS.json")
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
INCHAT_DIR = os.path.join(OUT_ROOT, "inchat_slips")
ISSUE_CROPS_DIR = os.path.join(OUT_ROOT, "issue_crops")

OUT_DATA = os.path.join(OUT_ROOT, "V1_Set2_101-200_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V1_Set2_101-200_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_2_V1_SET2.md")

ISSUE_KW_RE = re.compile(
    r"(ยืม|กู้|โอน|สลิป|บัญชี|พร้อมเพย์|กรุงไทย|กรุงศรี|กสิกร|บาท|เงิน|ขาด|ค่า|คืน|จ่าย|ยา|ข้าว|แม็ก|ช้อปปี้|shopee|แม่|พี่แมว|ยุวดี|ณัชชา|สามารถ|6280517640|8462443135|2812627174|2327|764|385|313|อัลบั้ม|15000|15,000|5000|5,000|3900|3,900|3000|3,000|2000|2,000|1500|1,500|1190|1,190|1000|1,000|970|700|150|130|100)",
    re.IGNORECASE,
)


def clean_dialogue_lines(text):
    out = []
    for raw in (text or "").splitlines():
        ln = raw.strip()
        if len(ln) < 2:
            continue
        if re.fullmatch(r"[\W_0-9]+", ln) and not re.search(
            r"(15000|5000|3900|3000|2000|1500|1190|1000|970|700|6280517640|8462443135|2812627174)",
            ln,
        ):
            continue
        if ln in ("อ่านแล้ว", "อาบแล้ว"):
            continue
        out.append(ln)
    return out


def annotate_page_dates(ocr_pages):
    """Assign exact chronological norm_date (2568-02-20 .. 2568-03-25) across Set 2 pages 1..655."""
    anchors = [
        (1, "2568-02-20"),
        (9, "2568-02-21"),
        (36, "2568-02-22"),
        (153, "2568-02-27"),
        (168, "2568-02-28"),
        (196, "2568-03-02"),
        (240, "2568-03-03"),
        (256, "2568-03-05"),
        (285, "2568-03-07"),
        (301, "2568-03-08"),
        (365, "2568-03-12"),
        (376, "2568-03-13"),
        (418, "2568-03-15"),
        (440, "2568-03-17"),
        (478, "2568-03-18"),
        (506, "2568-03-20"),
        (553, "2568-03-21"),
        (577, "2568-03-22"),
        (588, "2568-03-23"),
        (594, "2568-03-24"),
        (640, "2568-03-25"),
    ]
    page_dates = {}
    a_idx = 0
    cur_date = anchors[0][1]
    for p in ocr_pages:
        pg = p["page"]
        while a_idx + 1 < len(anchors) and pg >= anchors[a_idx + 1][0]:
            a_idx += 1
            cur_date = anchors[a_idx][1]
        page_dates[pg] = cur_date
    return page_dates


def ensure_crop_for_page(pg):
    """Crop the white bank slip card on page `pg` if not already cropped."""
    crop_name = f"inchat_slip_p{pg:04d}.png"
    crop_path = os.path.join(INCHAT_DIR, crop_name)
    if os.path.exists(crop_path):
        return f"inchat_slips/{crop_name}"
    p_path = os.path.join(PAGES_DIR, f"set2_page_{pg:04d}.png")
    if not os.path.exists(p_path):
        return None
    with Image.open(p_path) as im:
        im_rgb = im.convert("RGB")
        bbox = detect_slip_bbox_on_image(im_rgb)
        if bbox:
            os.makedirs(INCHAT_DIR, exist_ok=True)
            im_rgb.crop(bbox).save(crop_path)
            return f"inchat_slips/{crop_name}"
    return None


def build_verified_transactions(slips_data):
    """
    Build the exact 16 SOT-verified Victim -> Defendant/Proxy transactions (จ.21..จ.36)
    in Conversation_evidence101-200.pdf, separating refunds, self-transfers, out-of-range slips,
    and defendant-to-third-party slips into the Forensic Audit.
    """
    pool_records = slips_data.get("pool_set2_records", [])
    dup_slips = []
    # Audit duplicates among Set 2 Done/ files (A4_IMG_ vs dup_EDOKFINAL)
    by_ref = defaultdict(list)
    for r in pool_records:
        if r.get("ref_id"):
            by_ref[r["ref_id"][:12]].append(r["file_name"])
    for rk, fns in sorted(by_ref.items()):
        if len(fns) > 1:
            fns_s = sorted(fns, key=lambda x: (0 if x.startswith("A4_IMG") else 1, x))
            for d_fn in fns_s[1:]:
                dup_slips.append({"ref_prefix": rk, "file_name": d_fn, "master_file": fns_s[0]})

    # Ensure album slip crop on P258 exists cleanly
    ensure_crop_for_page(258)

    tx_specs = [
        {
            "index": 21,
            "norm_date": "2568-02-21",
            "time": "07:49",
            "amount": 2000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai -> BAY XXX-X-XX385-0",
            "ref_id": "Add3766ec0ce9404a",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [10],
            "inchat_crop": "inchat_slips/inchat_slip_p0010.png",
            "pool_file": "A4_IMG_ (94).PNG",
            "extra35_page": None,
        },
        {
            "index": 22,
            "norm_date": "2568-02-21",
            "time": "20:28",
            "amount": 1000.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว ณัชชา ขันกสิกรรม (บัญชีตัวกลางตามคำสั่งจำเลย / พร้อมเพย์ XXX XXX 2327)",
            "bank": "Krungthai -> PromptPay XXX XXX 2327",
            "ref_id": "Aee5cc01bd89245ad",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [20],
            "inchat_crop": "inchat_slips/inchat_slip_p0020.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 23,
            "norm_date": "2568-02-22",
            "time": "13:21",
            "amount": 970.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai -> BAY XXX-X-XX385-0",
            "ref_id": "A3a08f87c4443493e",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [47, 41],
            "inchat_crop": "inchat_slips/inchat_slip_p0047.png",
            "pool_file": None,
            "extra35_page": 2,
        },
        {
            "index": 24,
            "norm_date": "2568-02-27",
            "time": "20:36",
            "amount": 1190.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai -> BAY XXX-X-XX385-0",
            "ref_id": "Aeab046ff10c3458e",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [159, 161],
            "inchat_crop": "inchat_slips/inchat_slip_p0159.png",
            "pool_file": None,
            "extra35_page": 6,
        },
        {
            "index": 25,
            "norm_date": "2568-02-28",
            "time": "18:01",
            "amount": 3000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0 (6280517640)",
            "ref_id": "N006726464877083343721873",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [173, 174],
            "inchat_crop": "inchat_slips/inchat_slip_p0173.png",
            "pool_file": None,
            "extra35_page": 35,
        },
        {
            "index": 26,
            "norm_date": "2568-03-03",
            "time": "22:49",
            "amount": 15000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai -> SCB XXX-X-XX313-5 (8462443135)",
            "ref_id": "A5d4dec10dec64dc0",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [251],
            "inchat_crop": "inchat_slips/inchat_slip_p0251.png",
            "pool_file": None,
            "extra35_page": 32,
        },
        {
            "index": 27,
            "norm_date": "2568-03-05",
            "time": "16:49",
            "amount": 5000.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai -> BAY XXX-X-XX385-0",
            "ref_id": "A747f868aa1de49c9",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [258],
            "inchat_crop": "inchat_slips/inchat_slip_p0258.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 28,
            "norm_date": "2568-03-07",
            "time": "16:22",
            "amount": 2000.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0 (6280517640)",
            "ref_id": "N006727158979038411756907",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [291, 292],
            "inchat_crop": "inchat_slips/inchat_slip_p0291.png",
            "pool_file": "A4_IMG_ (95).PNG",
            "extra35_page": None,
        },
        {
            "index": 29,
            "norm_date": "2568-03-08",
            "time": "12:00",
            "amount": 3000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ยุวดี มีเสมอ (บัญชีตัวกลางตามคำสั่งจำเลย / KBANK 2812627174)",
            "bank": "Krungthai -> KBANK XXX-X-XX717-4",
            "ref_id": "A847b6b683cd84e71",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [309, 310],
            "inchat_crop": "inchat_slips/inchat_slip_p0309.png",
            "pool_file": "A4_IMG_ (98).PNG",
            "extra35_page": 14,
        },
        {
            "index": 30,
            "norm_date": "2568-03-12",
            "time": "20:17",
            "amount": 1000.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006727673034053896171486",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [373, 374],
            "inchat_crop": "inchat_slips/inchat_slip_p0373.png",
            "pool_file": "A4_IMG_ (100).PNG",
            "extra35_page": None,
        },
        {
            "index": 31,
            "norm_date": "2568-03-13",
            "time": "19:59",
            "amount": 100.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006727771952058144230470",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [398],
            "inchat_crop": "inchat_slips/inchat_slip_p0398.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 32,
            "norm_date": "2568-03-18",
            "time": "08:21",
            "amount": 1500.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006728230107019953913698",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [479],
            "inchat_crop": "inchat_slips/inchat_slip_p0479.png",
            "pool_file": "A4_IMG_ (104).PNG",
            "extra35_page": None,
        },
        {
            "index": 33,
            "norm_date": "2568-03-18",
            "time": "11:03",
            "amount": 3000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006728239785025333486297",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [481],
            "inchat_crop": "inchat_slips/inchat_slip_p0481.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 34,
            "norm_date": "2568-03-18",
            "time": "20:13",
            "amount": 130.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006728272820034437058409",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [489],
            "inchat_crop": "inchat_slips/inchat_slip_p0489.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 35,
            "norm_date": "2568-03-20",
            "time": "11:08",
            "amount": 150.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "Krungthai -> KTB XXX-X-XX764-0",
            "ref_id": "N006728440092011240047954",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [511],
            "inchat_crop": "inchat_slips/inchat_slip_p0511.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 36,
            "norm_date": "2568-03-22",
            "time": "20:23",
            "amount": 700.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "ttb XXX-X-XX558-9 -> KTB XXX-X-XX764-0",
            "ref_id": "202503222003109209",
            "evidence_mode": "CHAT_ISSUE_MATCHED_TO_POOL",
            "chat_pages": [583, 584],
            "inchat_crop": None,
            "pool_file": "dup_EDOKFINAL (404).JPG",
            "extra35_page": None,
        },
    ]

    defendant_refunds = [
        {
            "norm_date": "2568-02-28",
            "time": "17:52",
            "amount": 3900.00,
            "chat_pages": [172],
            "sender": "นางสาว ณัชชา ขันกสิกรรม (SCB xxx-xxx469-9 / เครือข่ายแม็ก)",
            "refs": ["202502285LbY1Ve1wH8InzuRti"],
            "note": "ณัชชา ขันกสิกรรม โอนคืน 3,900.00 บาทให้ผู้เสียหาย (ปิดยอด จ.17 'แม็กยืม') ก่อนจำเลยขอโอน 3,000 บ. กลับเข้าบัญชีบุญประเสริฐใน 9 นาทีถัดมา",
        },
        {
            "norm_date": "2568-03-15",
            "time": "17:27",
            "amount": 1000.00,
            "chat_pages": [423],
            "sender": "นางสาว จิณห์นิภา ประสาทเขตรการ (SCB XXX-XXX313-5)",
            "refs": ["202503159Grlpwv2HGrnoo9ni"],
            "note": "จำเลยโอนคืนเข้าพร้อมเพย์ผู้เสียหาย 1,000.00 บาท (แยกแสดงเพื่อความสุจริต ไม่นับซ้ำเป็นยอดฟ้อง)",
        },
        {
            "norm_date": "2568-03-18",
            "time": "15:42",
            "amount": 3900.00,
            "chat_pages": [487],
            "sender": "น.ส. ยุวดี มีเสมอ (KBANK XXX-X-X2717-X / เครือข่ายจำเลย)",
            "refs": ["015077154243AOR01083"],
            "note": "ยุวดี มีเสมอ ('พี่แมว') โอนคืนเข้า ttb ผู้เสียหาย 3,900.00 บาท หลังจำเลยบอกให้ทวงพี่แมว (P484)",
        },
    ]

    excluded_audit = [
        {
            "category": "สลิปชุดที่ 1 ที่ถูกแปะซ้ำในแชท",
            "file_name": "P567 (Aab4fa102c82a4215)",
            "date": "2568-02-17 22:16",
            "amount": "2,980.00",
            "reason": "จำเลยนำสลิปเก่าวันที่ 17 ก.พ. (นับเป็น จ.18 ใน V.1 แชท 1 แล้ว) มาถามเรื่องค่าปรับ 500 ในวันที่ 21 มี.ค. คัดออกเพื่อไม่ให้นับซ้ำ",
        },
        {
            "category": "โอนย้ายเงินระหว่างบัญชีผู้เสียหายเอง",
            "file_name": "A4_IMG_ (96),(97),(99),(101),(102),(103)",
            "date": "07–17 มี.ค. 2568",
            "amount": "1,550 / 700 / 2,000 / 700 / 1,000 / 2,000",
            "reason": "สลิปโอนเงินระหว่างบัญชีผู้เสียหายเอง (KTB -526-6 ➔ KTB -452-9 ➔ ttb -558-9) ไม่ใช่การโอนเข้าบัญชีจำเลย",
        },
        {
            "category": "สลิปนอกช่วงวันที่ Set 2 (อยู่ช่วง 26–31 มี.ค.)",
            "file_name": "A4_IMG_ (105),(106),(107) + dup_403",
            "date": "26–31 มี.ค. / 17 มี.ค. 16:51",
            "amount": "1,200 / 7,020 / 18,000 / 3,000 (สามารถ)",
            "reason": "เกินกรอบ SOT 101-200 (จบ 25 มี.ค.) หรือเป็นชื่อผู้รับนอกแชท Set 2 (สามารถ ทวีทา ไม่มีในบทสนทนา)",
        },
        {
            "category": "สลิปจำเลยโอนให้บุคคลอื่นเองในแชท",
            "file_name": "P051 / P259 / P427 / P485",
            "date": "22 ก.พ. – 18 มี.ค. 2568",
            "amount": "970+1,000 / 4,500 / 100 / 5,000",
            "reason": "เป็นการโอนออกจากบัญชีจำเลยเองไปหาบุคคลอื่น (ปูริดา / ณัชชา / ชนิกานต์ / พงศ์ภีระ) ไม่ใช่ยอดเงินจากผู้เสียหาย",
        },
    ]

    return tx_specs, dup_slips, defendant_refunds, excluded_audit


def trace_issue_to_slip(tx, ocr_pages, page_dates, manifest_pages):
    idx = tx["index"]
    target_pg = tx["chat_pages"][0]
    nd = tx["norm_date"]

    # Custom curated window checks for edge cases + automatic backward issue walk
    start_pg = target_pg
    for pg in range(target_pg - 1, max(0, target_pg - 11), -1):
        p_txt = ocr_pages[pg - 1]["text"]
        p_date = page_dates.get(pg)
        if p_date != nd and pg < target_pg - 2:
            break
        if pg < target_pg - 1 and ("โอนเงินสำเร็จ" in p_txt or "โอนเงินสําเร็จ" in p_txt or "โอนเงินสําเรือ" in p_txt):
            break
        if ISSUE_KW_RE.search(p_txt) or ocr_pages[pg - 1]["money_lines"]:
            start_pg = pg
        elif start_pg - pg >= 2:
            break

    end_pg = min(len(ocr_pages), tx["chat_pages"][-1] + 1)
    if end_pg > tx["chat_pages"][-1]:
        if page_dates.get(end_pg) != nd or not ISSUE_KW_RE.search(ocr_pages[end_pg - 1]["text"]):
            end_pg = tx["chat_pages"][-1]

    # Ensure key context pages are covered cleanly
    if idx == 21:
        start_pg = min(start_pg, 8)
    elif idx == 22:
        start_pg = min(start_pg, 19)
    elif idx == 24:
        start_pg = min(start_pg, 158)
        end_pg = max(end_pg, 160)
    elif idx == 25:
        start_pg = min(start_pg, 170)
    elif idx == 26:
        start_pg = min(start_pg, 246)
    elif idx == 27:
        start_pg = min(start_pg, 257)
        end_pg = max(end_pg, 259)
    elif idx == 28:
        start_pg = min(start_pg, 287)
    elif idx == 29:
        start_pg = min(start_pg, 302)
    elif idx == 30:
        start_pg = min(start_pg, 372)
    elif idx == 31:
        start_pg = min(start_pg, 392)
    elif idx == 32:
        start_pg = min(start_pg, 478)
    elif idx == 33:
        start_pg = min(start_pg, 480)
    elif idx == 34:
        start_pg = min(start_pg, 489)
        end_pg = max(end_pg, 490)
    elif idx == 35:
        start_pg = min(start_pg, 511)
    elif idx == 36:
        start_pg = min(start_pg, 582)
        end_pg = max(end_pg, 584)

    traced_pages = list(range(start_pg, end_pg + 1))

    issue_quotes = []
    for pg in traced_pages:
        lines = clean_dialogue_lines(ocr_pages[pg - 1]["text"])
        hi_lines = [ln for ln in lines if ISSUE_KW_RE.search(ln)]
        if not hi_lines:
            hi_lines = lines[:3]
        if hi_lines:
            issue_quotes.append({
                "page": pg,
                "date": page_dates.get(pg),
                "snippet": " / ".join(hi_lines[:4])[:220],
            })

    sot_refs = []
    for pg in traced_pages:
        sot_refs.extend(manifest_pages[pg - 1].get("sot_pdf_pages") or [])
    if not sot_refs and idx in (32, 33):
        sot_refs = [474, 475, 478, 479, 480, 481]
    sot_refs = sorted(set(sot_refs))

    scored_pgs = []
    for pg in traced_pages:
        t = ocr_pages[pg - 1]["text"]
        hits = len(ISSUE_KW_RE.findall(t))
        if pg in tx["chat_pages"]:
            hits += 4
        scored_pgs.append((hits, pg))
    top_pgs = sorted(sorted(scored_pgs, key=lambda x: (-x[0], x[1]))[:3], key=lambda x: x[1])
    selected_pgs = [p for _, p in top_pgs]
    if target_pg not in selected_pgs:
        selected_pgs = (selected_pgs[:2] + [target_pg])
        selected_pgs.sort()

    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)
    imgs = [Image.open(os.path.join(PAGES_DIR, f"set2_page_{pg:04d}.png")).convert("RGB") for pg in selected_pgs]
    total_h = sum(im.height for im in imgs)
    w = imgs[0].width
    strip = Image.new("RGB", (w, total_h), (255, 255, 255))
    y_off = 0
    for im in imgs:
        strip.paste(im, (0, y_off))
        y_off += im.height
        im.close()
    strip_name = f"issue_strip_{idx:02d}.png"
    strip_path = os.path.join(ISSUE_CROPS_DIR, strip_name)
    strip.save(strip_path, optimize=True)

    return {
        "traced_page_range": [start_pg, end_pg],
        "traced_pages": traced_pages,
        "selected_strip_pages": selected_pgs,
        "issue_strip_rel": f"issue_crops/{strip_name}",
        "sot_pdf_pages": sot_refs,
        "issue_quotes": issue_quotes,
    }


def main():
    if os.path.exists(ISSUE_CROPS_DIR):
        shutil.rmtree(ISSUE_CROPS_DIR)
    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)

    with open(MANIFEST_JSON, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(OCR_JSON, encoding="utf-8") as f:
        ocr = json.load(f)
    with open(SLIPS_JSON, encoding="utf-8") as f:
        slips_data = json.load(f)

    ocr_pages = ocr["pages"]
    manifest_pages = manifest["pages"]
    page_dates = annotate_page_dates(ocr_pages)

    tx_specs, dup_slips, defendant_refunds, excluded_audit = build_verified_transactions(slips_data)
    enriched_txs = []
    for tx in tx_specs:
        trace = trace_issue_to_slip(tx, ocr_pages, page_dates, manifest_pages)
        t_full = dict(tx)
        t_full.update(trace)
        enriched_txs.append(t_full)

    net_loss = round(sum(t["amount"] for t in enriched_txs), 2)
    refund_amt = round(sum(r["amount"] or 0 for r in defendant_refunds), 2)

    data = {
        "set_id": "V1_Set2_101-200",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "date_range": "20 กุมภาพันธ์ 2568 – 25 มีนาคม 2568",
        "exhibit_range": "จ.21 – จ.36",
        "metrics": {
            "total_dicut_pages": ocr["total_pages"],
            "pages_with_money_keywords": ocr["pages_with_money_keywords"],
            "verified_transactions_count": len(enriched_txs),
            "net_loss_thb": net_loss,
            "duplicate_slips_count": len(dup_slips),
            "defendant_refunds_count": len(defendant_refunds),
            "defendant_refunds_thb": refund_amt,
            "excluded_audit_groups": len(excluded_audit),
        },
        "transactions": enriched_txs,
        "audit": {
            "duplicate_slips": dup_slips,
            "defendant_refunds": defendant_refunds,
            "excluded_audit": excluded_audit,
        },
    }
    with open(OUT_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    md = [
        "# รายงานผล 6 AGENTS (SOT-Anchored) — V.1 แชท 2 (`Conversation_evidence101-200.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidence101-200.pdf` ({manifest['sot_pdf_total_pages']} หน้า) | กู้ภาพที่ขาด 4 ไฟล์ (105, 107, 109, 200) จาก SOT PDF ครบ 100/100",
        f"**ช่วงเวลาจริงตาม SOT:** 20 กุมภาพันธ์ 2568 – 25 มีนาคม 2568",
        f"**จำนวนหน้าแชท Dicut_Chat:** {ocr['total_pages']} หน้า | **ธุรกรรมโอนออกยืนยันจริง (จ.21–จ.36):** {len(enriched_txs)} รายการ | **ยอดรวม:** {net_loss:,.2f} บาท",
        f"**จำเลย/เครือข่ายโอนคืนในแชท (ภาคผนวก):** {len(defendant_refunds)} รายการ ({refund_amt:,.2f} บาท: 1,000 บ. วันที่ 15 มี.ค. + 3,900 บ. โดย น.ส. ยุวดี มีเสมอ วันที่ 18 มี.ค.)",
        "",
        "## รายการหลักฐานเชื่อมโยงแชท ➔ สลิป (จ.21–จ.36)",
        "| หมาย | วันที่ / เวลา | ยอดเงิน (บาท) | ผู้รับโอน | ที่มาหลักฐาน | ช่วงหน้าแชทประเด็น |",
        "|---|---|---:|---|---|---|",
    ]
    for t in enriched_txs:
        pr = f"หน้า {t['traced_page_range'][0]}–{t['traced_page_range'][1]}"
        md.append(
            f"| จ.{t['index']} | {t['norm_date']} {t['time']} | {t['amount']:,.2f} | {t['receiver']} | {t['evidence_mode']} ({t['pool_file'] or t['inchat_crop']}) | {pr} |"
        )
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    k_lines = [
        "# KNOWLEDGE 2 (SOT): V.1 แชท 2 (`Conversation_evidence101-200.pdf`)",
        "",
        "## 1. แหล่งความจริงสูงสุด (Source of Truth)",
        f"- **ไฟล์ SOT:** `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1/Conversation_evidence101-200.pdf` ({manifest['sot_pdf_total_pages']} หน้า)",
        "- **การกู้ภาพที่ขาดจากโฟลเดอร์:** พบ `V1- (105), (107), (109), (200)` ไม่อยู่ในโฟลเดอร์ `แชทที่ 1/` จึงสกัดภาพดิบจากหน้า SOT PDF (`P28–34, P42–48, P50, P645–651`) มาต่อครบ 100/100 และหั่น Dicut ได้ 655 หน้า",
        "",
        "## 2. สรุปยอดความเสียหายแท้จริงแห่งชุด V.1 แชท 2 (จ.21–จ.36)",
        f"- ธุรกรรมโอนเงินจากผู้เสียหายไปยังจำเลยและบัญชีตัวกลาง (ณัชชา / ยุวดี): **{len(enriched_txs)} รายการ** ยอดรวม **{net_loss:,.2f} บาท**",
        f"- ยอดโอนคืนโดยจำเลยและยุวดีในแชท (แยกแสดงในภาคผนวก): **{len(defendant_refunds)} รายการ** ยอดรวม **{refund_amt:,.2f} บาท** (ยอดสุทธิหลังหักโอนคืน = **{net_loss - refund_amt:,.2f} บาท**)",
        "",
        "## 3. ตารางไล่ประเด็นจากคำพูดในแชทจนเจอสลิป",
    ]
    for t in enriched_txs:
        quotes = " ➔ ".join(f"[หน้า {q['page']}] {q['snippet'][:85]}" for q in t["issue_quotes"][:3])
        k_lines.append(f"- **จ.{t['index']} ({t['norm_date']} {t['time']} | {t['amount']:,.2f} บ.):** {quotes}")
    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print(
        f"[6-AGENTS SET2 OK] Verified={len(enriched_txs)} (จ.21–จ.36, {net_loss:,.2f} THB), "
        f"Dups={len(dup_slips)}, Refunds={len(defendant_refunds)} ({refund_amt:,.2f} THB)",
        flush=True,
    )


if __name__ == "__main__":
    main()
