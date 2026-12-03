# -*- coding: utf-8 -*-
"""
V1_Set3_201-323 (V.1 แชท 3): SOT-Anchored 6-Agent Forensic Pipeline & Issue-to-Slip Tracer (Step 3).
Strictly grounded in:
  - Conversation_evidence201-323.pdf (797 pages SOT) via V1_Set3_201-323_MANIFEST.json & OCR.json
  - V1_Set3_201-323_SLIPS.json (in-chat slips + Done/ 2,835-pool + เพิ่มเติม 35 รายการ.pdf)
  - Exhibits continue sequentially from Set 2 (จ.21–จ.36) => จ.37–จ.59.
"""
import json
import os
import re
import shutil
from PIL import Image

from ocr_and_slips_v1_set3 import detect_slip_bbox_on_image

OUT_ROOT = "Knowledge/V1_Set3_201-323"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_SLIPS.json")
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
INCHAT_DIR = os.path.join(OUT_ROOT, "inchat_slips")
ISSUE_CROPS_DIR = os.path.join(OUT_ROOT, "issue_crops")
DONE_DIR = r"D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI\Done"

OUT_DATA = os.path.join(OUT_ROOT, "V1_Set3_201-323_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V1_Set3_201-323_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_3_V1_SET3.md")

ISSUE_KW_RE = re.compile(
    r"(ยืม|กู้|โอน|สลิป|บัญชี|พร้อมเพย์|กรุงไทย|กรุงศรี|กสิกร|บาท|เงิน|ขาด|ค่า|คืน|จ่าย|น้ำมัน|อาหารแมว|หนี้|ดอก|ต้น|ปิดยอด|รับผิดชอบ|ทวง|แม่|ซุป|รายวัน|สวัสดิการ|8031133850|5562211979|อนุชิต|ดาด้า|อลงกรณ์|ลัดดาวรรณ|กณิเชษฐ์|วิลาวัลย์|สุพัตรา|วันวิศา|33300|33,300|33000|32000|29700|29,700|25000|25,000|18000|18,000|15000|15,000|13500|13,500|7000|7,000|5000|5,000|1500|1,500|1400|1,400|1000|1,000|600|500|275|158|150|100|อัลบั้ม|เนื้อหา)",
    re.IGNORECASE,
)


def clean_dialogue_lines(text):
    out = []
    for raw in (text or "").splitlines():
        ln = raw.strip()
        if len(ln) < 2:
            continue
        if re.fullmatch(r"[\W_0-9]+", ln) and not re.search(
            r"(33300|33000|32000|29700|25000|18000|15000|13500|7000|5000|1500|1400|1000|600|500|275|158|150|8031133850|5562211979)",
            ln,
        ):
            continue
        if ln in ("อ่านแล้ว", "อาบแล้ว", "อานแลว", "ครบ", "ครับ"):
            continue
        out.append(ln)
    return out


def annotate_page_dates(ocr_pages):
    """Assign exact chronological norm_date (2568-03-28 .. 2568-10-02) across Set 3 pages 1..808."""
    anchors = [
        (1, "2568-03-28"),
        (79, "2568-03-30"),
        (108, "2568-03-31"),
        (127, "2568-04-01"),
        (165, "2568-04-02"),
        (200, "2568-04-03"),
        (238, "2568-04-04"),
        (268, "2568-04-05"),
        (294, "2568-04-07"),
        (317, "2568-04-10"),
        (344, "2568-04-12"),
        (372, "2568-04-13"),
        (391, "2568-04-15"),
        (416, "2568-04-17"),
        (428, "2568-04-18"),
        (433, "2568-04-19"),
        (457, "2568-04-21"),
        (555, "2568-04-26"),
        (584, "2568-04-28"),
        (612, "2568-04-30"),
        (650, "2568-05-03"),
        (676, "2568-05-05"),
        (690, "2568-05-06"),
        (699, "2568-05-07"),
        (723, "2568-05-08"),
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


def prepare_special_slip_crops():
    """Create crisp crops for จ.38 (pool blank-album match) and จ.49 (2-item album thumbnail)."""
    os.makedirs(INCHAT_DIR, exist_ok=True)

    # จ.38: Crop Krungthai card tightly from Done/A4_IMG_ (107).PNG (31 มี.ค. 2568 - 09:01, 18,000.00 THB)
    p107 = os.path.join(DONE_DIR, "A4_IMG_ (107).PNG")
    out38 = os.path.join(INCHAT_DIR, "pool_slip_e038_18000.png")
    if os.path.exists(p107):
        with Image.open(p107) as im:
            im_rgb = im.convert("RGB")
            w, h = im_rgb.size
            # Tight card crop removing outer A4 white scan borders
            bbox = (int(w * 0.265), int(h * 0.28), int(w * 0.735), int(h * 0.71))
            im_rgb.crop(bbox).save(out38, optimize=True)

    # จ.49: Crop right-hand ttb 275.00 THB thumbnail inside album card on set3_page_0430.png
    p430 = os.path.join(PAGES_DIR, "set3_page_0430.png")
    out49 = os.path.join(INCHAT_DIR, "album_thumb_p0430_275.png")
    if os.path.exists(p430):
        with Image.open(p430) as im:
            im_rgb = im.convert("RGB")
            w, h = im_rgb.size
            # Right thumbnail sits around x=[68%..97%], y=[45.5%..66.5%] (verified visually)
            crop49 = im_rgb.crop((int(w * 0.68), int(h * 0.455), int(w * 0.968), int(h * 0.662)))
            crop49.save(out49, optimize=True)


def build_verified_transactions():
    """
    23 Verified Victim->Defendant / Proxy Counts (จ.37 – จ.59) in V.1 แชท 3 (201-323),
    plus exact Refunds & Excluded Audit Ledger.
    """
    tx_specs = [
        {
            "index": 37,
            "norm_date": "2568-03-30",
            "time": "12:42",
            "amount": 158.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "นาย อนุชิต โพธิ์สาจันทร์ (บัญชีตัวกลางตามคำสั่งจำเลยในแชท / กสิกร 5562211979)",
            "bank": "Krungthai XXX-X-XX526-6 -> KBANK XXX-X-XX197-9",
            "ref_id": "Acbed44b95ff34a86",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [79, 80],
            "inchat_crop": "inchat_slips/inchat_slip_p0080.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 38,
            "norm_date": "2568-03-31",
            "time": "09:01",
            "amount": 18000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "Ac1ccf6960c5b452a",
            "evidence_mode": "POOL_MATCHED_TO_BLANK_ALBUM",
            "chat_pages": [108, 109, 110],
            "inchat_crop": "inchat_slips/pool_slip_e038_18000.png",
            "pool_file": "A4_IMG_ (107).PNG",
            "extra35_page": None,
        },
        {
            "index": 39,
            "norm_date": "2568-04-01",
            "time": "07:02",
            "amount": 5000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา บุญประเสริฐ",
            "bank": "ttb XXX-X-XX558-9 -> KTB XXX-X-XX764-0",
            "ref_id": "202504010700463400",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [127],
            "inchat_crop": "inchat_slips/inchat_slip_p0127.png",
            "pool_file": "dup_EDOKFINAL (406).JPG",
            "extra35_page": None,
        },
        {
            "index": 40,
            "norm_date": "2568-04-02",
            "time": "18:21",
            "amount": 500.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> BAY XXX-X-XX385-0 (8031133850)",
            "ref_id": "Ae6a6099604994a56",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [167],
            "inchat_crop": "inchat_slips/inchat_slip_p0167.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 41,
            "norm_date": "2568-04-03",
            "time": "11:14",
            "amount": 25000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "Afcdad3ed34294baa",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [202],
            "inchat_crop": "inchat_slips/inchat_slip_p0202.png",
            "pool_file": "A4_IMG_ (109).PNG",
            "extra35_page": None,
        },
        {
            "index": 42,
            "norm_date": "2568-04-04",
            "time": "16:06",
            "amount": 15000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "A785efee8358b4e89",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [240],
            "inchat_crop": "inchat_slips/inchat_slip_p0240.png",
            "pool_file": "A4_IMG_ (1).PNG",
            "extra35_page": None,
        },
        {
            "index": 43,
            "norm_date": "2568-04-05",
            "time": "12:58",
            "amount": 100.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "A72bd99926bd54827",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [270],
            "inchat_crop": "inchat_slips/inchat_slip_p0270.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 44,
            "norm_date": "2568-04-07",
            "time": "12:26",
            "amount": 13500.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "A9bb5475a10ef44de",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [296],
            "inchat_crop": "inchat_slips/inchat_slip_p0296.png",
            "pool_file": None,
            "extra35_page": 29,
        },
        {
            "index": 45,
            "norm_date": "2568-04-07",
            "time": "12:30",
            "amount": 1400.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "Afd1d46f5b5d44fcb",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [297],
            "inchat_crop": "inchat_slips/inchat_slip_p0297.png",
            "pool_file": None,
            "extra35_page": 9,
        },
        {
            "index": 46,
            "norm_date": "2568-04-10",
            "time": "20:45",
            "amount": 18000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "Af3b854d8a13845d7",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [319],
            "inchat_crop": "inchat_slips/inchat_slip_p0319.png",
            "pool_file": None,
            "extra35_page": 33,
        },
        {
            "index": 47,
            "norm_date": "2568-04-12",
            "time": "16:17",
            "amount": 29700.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> BAY XXX-X-XX385-0",
            "ref_id": "A1cb0e78074834861",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [346],
            "inchat_crop": "inchat_slips/inchat_slip_p0346.png",
            "pool_file": None,
            "extra35_page": 34,
        },
        {
            "index": 48,
            "norm_date": "2568-04-15",
            "time": "19:12",
            "amount": 1400.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> SCB XXX-X-XX313-5",
            "ref_id": "202504151902531655",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [394],
            "inchat_crop": "inchat_slips/inchat_slip_p0394.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 49,
            "norm_date": "2568-04-17",
            "time": "19:07",
            "amount": 275.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202504171903001581",
            "evidence_mode": "INCHAT_ALBUM_THUMBNAIL",
            "chat_pages": [430],
            "inchat_crop": "inchat_slips/album_thumb_p0430_275.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 50,
            "norm_date": "2568-04-18",
            "time": "20:13",
            "amount": 1000.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "A8985bb66347f4836",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [430],
            "inchat_crop": "inchat_slips/inchat_slip_p0430.png",
            "pool_file": None,
            "extra35_page": 3,
        },
        {
            "index": 51,
            "norm_date": "2568-04-19",
            "time": "09:57",
            "amount": 100.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "Ae6b49262b2534d26",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [434],
            "inchat_crop": "inchat_slips/inchat_slip_p0434.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 52,
            "norm_date": "2568-04-21",
            "time": "13:46",
            "amount": 100.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "A8ab65666dbaa4b27",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [457],
            "inchat_crop": "inchat_slips/inchat_slip_p0457.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 53,
            "norm_date": "2568-04-26",
            "time": "19:33",
            "amount": 150.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202504261903334014",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [557, 558],
            "inchat_crop": "inchat_slips/inchat_slip_p0557.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 54,
            "norm_date": "2568-04-28",
            "time": "19:51",
            "amount": 600.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202504281903587028",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [586],
            "inchat_crop": "inchat_slips/inchat_slip_p0586.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 55,
            "norm_date": "2568-05-03",
            "time": "16:47",
            "amount": 33300.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A5171dda5ad7f4deb",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [659],
            "inchat_crop": "inchat_slips/inchat_slip_p0659.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 56,
            "norm_date": "2568-05-05",
            "time": "14:42",
            "amount": 1500.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505051402101702",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [678, 679],
            "inchat_crop": "inchat_slips/inchat_slip_p0678.png",
            "pool_file": None,
            "extra35_page": 10,
        },
        {
            "index": 57,
            "norm_date": "2568-05-06",
            "time": "18:21",
            "amount": 5000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A6126875695af43de",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [691],
            "inchat_crop": "inchat_slips/inchat_slip_p0691.png",
            "pool_file": None,
            "extra35_page": 20,
        },
        {
            "index": 58,
            "norm_date": "2568-05-07",
            "time": "08:35",
            "amount": 1400.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505070800638100",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [699, 700],
            "inchat_crop": "inchat_slips/inchat_slip_p0699.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 59,
            "norm_date": "2568-05-07",
            "time": "19:53",
            "amount": 7000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Ae998dbd4f3364a12",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [722],
            "inchat_crop": "inchat_slips/inchat_slip_p0722.png",
            "pool_file": None,
            "extra35_page": 24,
        },
    ]

    dup_slips = [
        {"file": "A4_IMG_ (109).PNG / dup_EDOKFINAL (109).PNG", "ref_id": "Afcda43ed34294baa", "amount": 25000.00, "note": "ซ้ำกับ จ.41 (03 เม.ย. 11:14 น. หน้า 202)"},
        {"file": "A4_IMG_ (1).PNG / dup_EDOKFINAL (113).PNG", "ref_id": "A785efee8358b4e89", "amount": 15000.00, "note": "ซ้ำกับ จ.42 (04 เม.ย. 16:06 น. หน้า 240)"},
        {"file": "dup_EDOKFINAL (107).PNG", "ref_id": "Ac1ccf6960c5b452a", "amount": 18000.00, "note": "ซ้ำกับ จ.38 (A4_IMG_ (107).PNG / 31 มี.ค. 09:01 น.)"},
        {"file": "dup_EDOKFINAL (406).JPG", "ref_id": "202504010700463400", "amount": 5000.00, "note": "ซ้ำกับ จ.39 (01 เม.ย. 07:02 น. หน้า 127)"},
        {"file": "inchat_slip_p0087.png (แคปซ้ำใน V1-213)", "ref_id": "Acbed44b95ff34a86", "amount": 158.00, "note": "ภาพหน้า 87 แคปแชทซ้ำกับหน้า 80 (จ.37)"},
        {"file": "inchat_slip_p0692.png (สลิปบน)", "ref_id": "A6126875695af43de", "amount": 5000.00, "note": "สลิปอัลบั้มบนหน้า 692 ซ้ำกับสลิปชัดเจนหน้า 691 (จ.57)"},
        {"file": "เพิ่มเติม 35 รายการ.pdf (หน้า 3, 9, 10, 20, 24, 29, 33, 34)", "ref_id": "8 รายการ", "amount": 77100.00, "note": "สลิปซ้ำกับ จ.44, จ.45, จ.46, จ.47, จ.50, จ.56, จ.57, จ.59 ในแชท V.1 ชุดที่ 3"},
    ]

    defendant_refunds = [
        {"page": 125, "date": "2568-03-31", "time": "20:53", "amount": 5000.00, "sender": "นางสาว จิณห์นิภา ประสาทเขตรการ (SCB XXX-X-XX313-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb x-5589)", "ref_id": "202503310duKEiV2ITmfb9QWu"},
        {"page": 392, "date": "2568-04-15", "time": "17:37", "amount": 1400.00, "sender": "นางสาว จิณห์นิภา ประสาทเขตรการ (SCB XXX-X-XX313-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb x-5589)", "ref_id": "202504156AWbIZEIScOFZ4VVW"},
        {"page": 612, "date": "2568-04-30", "time": "19:52", "amount": 600.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9)", "ref_id": "202504301905017215"},
        {"page": 666, "date": "2568-05-03", "time": "19:43", "amount": 8000.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9)", "ref_id": "202505031903496815"},
        {"page": 697, "date": "2568-05-06", "time": "21:10", "amount": 1500.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9)", "ref_id": "202505062103764152"},
    ]

    excluded_audit = [
        {
            "category": "โอนเข้าบัญชีตนเอง (Self-Transfer)",
            "file_name": "A4_IMG_ (108),(111),(112).PNG",
            "date": "01 เม.ย. 10:04 / 04 เม.ย. 16:01, 16:05",
            "amount": "5,000 / 10,000 / 4,000 (19,000 บ.)",
            "reason": "เป็นการโอนระหว่างบัญชีกรุงไทยของผู้เสียหายเอง (XXX-X-XX526-6 ➔ XXX-X-XX452-9) ไม่ใช่การโอนให้จำเลย",
        },
        {
            "category": "สลิปอดีตถูกส่งอ้างอิงซ้ำในแชทเดือน ก.ย.",
            "file_name": "set3_page_0784.png",
            "date": "4 มี.ค. 68, 14:24 น.",
            "amount": "5,000.00",
            "reason": "เป็นสลิปเก่าวันที่ 4 มี.ค. 68 (จำเลยโอนให้ผู้เสียหาย Ref 202503041402087818) ซึ่งจำเลยส่งรูปซ้ำในแชทปลาย ก.ย. (หน้า 784)",
        },
        {
            "category": "สลิปภายนอกและช่วงทับซ้อนแชทอื่น (ไม่ปรากฏในแชท V.1 ชุดที่ 3)",
            "file_name": "A4_IMG_ (105),(106),(110) + สลิป พ.ค.–ก.ย.",
            "date": "26 มี.ค. – ก.ย. 2568",
            "amount": "1,200 / 7,020 / 1,100 + ยอด พ.ค.–ก.ย.",
            "reason": "โอนให้บุคคลภายนอกที่ไม่มีในบทสนทนา V.1 (สุธีรัตน์ / จุรีพร / ขวัญตา) หรือเป็นสลิปช่วง พ.ค.–ก.ย. ที่เกิดขึ้นในไลน์ V.2/V.3 (แยกประมวลผลตามแชท)",
        },
        {
            "category": "สลิปจำเลยโอนให้บุคคลอื่นเองในแชท (Outflows)",
            "file_name": "P110 / P207 / P261 / P347 / P373 / P665 / P692(ล่าง)",
            "date": "31 มี.ค. – 6 พ.ค. 2568",
            "amount": "18,000 / 25,000 / 15,000 / 30,000 / 300 / 33,000 / 2,000",
            "reason": "เป็นการโอนออกจากบัญชีจำเลยไปหาบุคคลอื่น (อลงกรณ์ / ลัดดาวรรณ / กณิเชษฐ์ / วิลาวัลย์ / วันวิศา / สุพัตรา) ใช้เป็นหลักฐานเส้นทางการเงินปลายทาง",
        },
    ]

    return tx_specs, dup_slips, defendant_refunds, excluded_audit


def trace_issue_to_slip(tx, ocr_pages, page_dates, manifest_pages):
    idx = tx["index"]
    target_pg = tx["chat_pages"][0]
    nd = tx["norm_date"]

    start_pg = target_pg
    for pg in range(target_pg - 1, max(0, target_pg - 8), -1):
        p_txt = ocr_pages[pg - 1]["text"]
        p_date = page_dates.get(pg)
        if p_date != nd and pg < target_pg - 2:
            break
        if pg < target_pg - 1 and ("โอนเงินสำเร็จ" in p_txt or "โอนเงินสําเร็จ" in p_txt or "โอนเงินสําเรือ" in p_txt):
            break
        if ISSUE_KW_RE.search(p_txt):
            start_pg = pg
        elif start_pg - pg >= 2:
            break

    end_pg = min(len(ocr_pages), tx["chat_pages"][-1] + 1)
    if end_pg > tx["chat_pages"][-1]:
        if page_dates.get(end_pg) != nd or not ISSUE_KW_RE.search(ocr_pages[end_pg - 1]["text"]):
            end_pg = tx["chat_pages"][-1]

    # Curated windows grounded in Set 3 visual/OCR inspection
    curated = {
        37: (79, 80, [79, 80]),
        38: (108, 110, [108, 109, 110]),
        39: (126, 128, [126, 127, 128]),
        40: (165, 167, [166, 167]),
        41: (200, 203, [200, 201, 202]),
        42: (238, 240, [238, 240]),
        43: (268, 270, [268, 270]),
        44: (294, 296, [295, 296]),
        45: (296, 297, [296, 297]),
        46: (317, 319, [318, 319]),
        47: (344, 347, [344, 346, 347]),
        48: (391, 394, [392, 394]),
        49: (420, 430, [420, 421, 430]),
        50: (428, 430, [429, 430]),
        51: (433, 434, [433, 434]),
        52: (455, 457, [456, 457]),
        53: (555, 558, [556, 557]),
        54: (584, 586, [584, 586]),
        55: (655, 665, [656, 659, 665]),
        56: (676, 678, [676, 677, 678]),
        57: (690, 692, [690, 691]),
        58: (698, 700, [699, 700]),
        59: (720, 722, [720, 721, 722]),
    }
    if idx in curated:
        c_start, c_end, selected_pgs = curated[idx]
        start_pg = c_start
        end_pg = c_end
    else:
        selected_pgs = [target_pg]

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
    sot_refs = sorted(set(sot_refs))

    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)
    imgs = [Image.open(os.path.join(PAGES_DIR, f"set3_page_{pg:04d}.png")).convert("RGB") for pg in selected_pgs]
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
    prepare_special_slip_crops()

    with open(MANIFEST_JSON, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(OCR_JSON, encoding="utf-8") as f:
        ocr = json.load(f)

    ocr_pages = ocr["pages"]
    manifest_pages = manifest["pages"]
    page_dates = annotate_page_dates(ocr_pages)

    tx_specs, dup_slips, defendant_refunds, excluded_audit = build_verified_transactions()
    enriched_txs = []
    for tx in tx_specs:
        trace = trace_issue_to_slip(tx, ocr_pages, page_dates, manifest_pages)
        t_full = dict(tx)
        t_full.update(trace)
        enriched_txs.append(t_full)

    net_loss = round(sum(t["amount"] for t in enriched_txs), 2)
    refund_amt = round(sum(r["amount"] or 0 for r in defendant_refunds), 2)

    data = {
        "set_id": "V1_Set3_201-323",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "date_range": "28 มีนาคม 2568 – 2 ตุลาคม 2568 (ธุรกรรมยืนยัน 30 มี.ค. – 7 พ.ค. 2568)",
        "exhibit_range": "จ.37 – จ.59",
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
        "# รายงานผล 6 AGENTS (SOT-Anchored) — V.1 แชท 3 (`Conversation_evidence201-323.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidence201-323.pdf` ({manifest['sot_pdf_total_pages']} หน้า) | กู้ภาพที่ขาด 8 ไฟล์ (202, 204, 206, 211, 213, 215, 217, 219) จาก SOT PDF ครบ 123/123",
        "**ช่วงเวลาจริงตาม SOT:** 28 มีนาคม 2568 – 2 ตุลาคม 2568",
        f"**จำนวนหน้าแชท Dicut_Chat:** {ocr['total_pages']} หน้า | **ธุรกรรมโอนออกยืนยันจริง (จ.37–จ.59):** {len(enriched_txs)} รายการ | **ยอดรวม:** {net_loss:,.2f} บาท",
        f"**จำเลยโอนคืนในแชท (ภาคผนวก):** {len(defendant_refunds)} รายการ ({refund_amt:,.2f} บาท)",
        "",
        "## รายการหลักฐานเชื่อมโยงแชท ➔ สลิป (จ.37–จ.59)",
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
        "# KNOWLEDGE 3 (SOT): V.1 แชท 3 (`Conversation_evidence201-323.pdf`)",
        "",
        "## 1. แหล่งความจริงสูงสุด (Source of Truth)",
        f"- **ไฟล์ SOT:** `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1/Conversation_evidence201-323.pdf` ({manifest['sot_pdf_total_pages']} หน้า)",
        "- **การกู้ภาพที่ขาดจากโฟลเดอร์:** พบ `V1- (202),(204),(206),(211),(213),(215),(217),(219)` ไม่อยู่ในโฟลเดอร์ `แชทที่ 1/` จึงสกัดภาพดิบจาก SOT PDF มาต่อครบ 123/123 และหั่น Dicut ได้ 808 หน้า",
        "",
        "## 2. สรุปยอดความเสียหายแท้จริงแห่งชุด V.1 แชท 3 (จ.37–จ.59)",
        f"- ธุรกรรมโอนเงินจากผู้เสียหายไปยังจำเลยและบัญชีตัวกลาง (อนุชิต): **{len(enriched_txs)} รายการ** ยอดรวม **{net_loss:,.2f} บาท**",
        f"- ยอดโอนคืนโดยจำเลยในแชท (แยกแสดงในภาคผนวก): **{len(defendant_refunds)} รายการ** ยอดรวม **{refund_amt:,.2f} บาท** (ยอดสุทธิหลังหักโอนคืน = **{net_loss - refund_amt:,.2f} บาท**)",
        "",
        "## 3. ตารางไล่ประเด็นจากคำพูดในแชทจนเจอสลิป",
    ]
    for t in enriched_txs:
        quotes = " ➔ ".join(f"[หน้า {q['page']}] {q['snippet'][:85]}" for q in t["issue_quotes"][:3])
        k_lines.append(f"- **จ.{t['index']} ({t['norm_date']} {t['time']} | {t['amount']:,.2f} บ.):** {quotes}")
    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print(
        f"[6-AGENTS SET3 OK] Verified={len(enriched_txs)} (จ.37–จ.59, {net_loss:,.2f} THB), "
        f"Dups={len(dup_slips)}, Refunds={len(defendant_refunds)} ({refund_amt:,.2f} THB)",
        flush=True,
    )


if __name__ == "__main__":
    main()
