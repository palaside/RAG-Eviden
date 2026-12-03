# -*- coding: utf-8 -*-
"""
V3_Chat3 (V.3 แชท 3): SOT-Anchored 6-Agent Forensic Pipeline & Issue-to-Slip Tracer (Step 3).
Strictly grounded in:
  - Conversation_evidenceV3.pdf (613 pages SOT, 120 raw chatv3 captures -> 521 Dicut pages)
  - V3_Chat3_MANIFEST.json, V3_Chat3_OCR.json, V3_Chat3_SLIPS.json
  - Sequential exhibits continue cleanly from V.1 แชท 3 (จ.37–จ.59) & V.2 (0 new) => จ.60–จ.114 (55 counts).
"""
import json
import os
import re
import shutil
from PIL import Image

OUT_ROOT = "Knowledge/V3_Chat3"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V3_Chat3_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V3_Chat3_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V3_Chat3_SLIPS.json")
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
INCHAT_DIR = os.path.join(OUT_ROOT, "inchat_slips")
ISSUE_CROPS_DIR = os.path.join(OUT_ROOT, "issue_crops")
DONE_DIR = r"D:\Project\ชวกม.2\EDOK_NUI\FOR TEST In EDOK_NUI\Done"

OUT_DATA = os.path.join(OUT_ROOT, "V3_Chat3_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V3_Chat3_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_5_V3_CHAT3.md")

ISSUE_KW_RE = re.compile(
    r"(ยืม|กู้|โอน|สลิป|บัญชี|พร้อมเพย์|กรุงไทย|กรุงศรี|กสิกร|ออมสิน|ไทยพาณิชย์|บาท|เงิน|ขาด|ค่า|คืน|จ่าย|น้ำมัน|ข้าว|ลูกหนี้|VIP|หนี้|ดอก|ต้น|หัก|ปิดยอด|ศักรินทร์|อลงกรณ์|ปรียชาติ|พี่แมว|วันวิศา|ทัศติกา|กนกวรรณ|พัฒนะ|ธีระพล|วิลาวัลย์|ไอ้ดา|เฟิร์น|กวาง|แป้ง|เกรส|2050262591|2812484551|020333988630|0912634123|4231350400|350,000|450,000|35000|35,000|26400|26,400|21000|21,000|20700|20,700|15000|15,000|13500|13,500|10000|10,000|9800|9,800|9000|9,000|8100|8,100|8000|8,000|7200|7,200|7000|7,000|5600|5,600|5400|5,400|5000|5,000|4950|4,950|4500|4,500|4000|4,000|3000|3,000|2700|2,700|2250|2,250|2000|2,000|1800|1,800|1500|1,500|1000|1,000|900|600|550|300|200|160|100|อัลบั้ม|เนื้อหา)",
    re.IGNORECASE,
)


def clean_dialogue_lines(text):
    out = []
    for raw in (text or "").splitlines():
        ln = raw.strip()
        if len(ln) < 2:
            continue
        if re.fullmatch(r"[\W_0-9]+", ln) and not re.search(
            r"(2050262591|2812484551|020333988630|0912634123|4231350400|35000|26400|21000|20700|15000|13500|10000|9800|9000|8100|8000|7200|7000|5600|5400|5000|4950|4500|4000|3000|2700|2250|2000|1800|1500|1000|900|600|550|300|200|160|100)",
            ln,
        ):
            continue
        if ln in ("อ่านแล้ว", "อาบแล้ว", "อานแลว", "ครบ", "ครับ"):
            continue
        out.append(ln)
    return out


def annotate_page_dates(ocr_pages):
    """Assign approximate chronological norm_date (2568-05-12 .. 2569-02-12) across V3 pages 1..521."""
    anchors = [
        (1, "2568-05-12"),
        (84, "2568-05-15"),
        (106, "2568-05-16"),
        (148, "2568-05-18"),
        (172, "2568-05-21"),
        (191, "2568-05-22"),
        (218, "2568-05-26"),
        (235, "2568-05-27"),
        (255, "2568-05-28"),
        (264, "2568-05-30"),
        (281, "2568-05-31"),
        (286, "2568-06-02"),
        (305, "2568-06-08"),
        (309, "2568-06-09"),
        (320, "2568-06-10"),
        (323, "2568-06-11"),
        (345, "2568-06-17"),
        (347, "2568-06-18"),
        (354, "2568-06-19"),
        (356, "2568-06-20"),
        (388, "2568-06-26"),
        (400, "2568-06-27"),
        (428, "2568-07-03"),
        (461, "2568-07-02"),
        (468, "2568-07-03"),
        (469, "2568-07-06"),
        (470, "2568-07-07"),
        (471, "2568-07-08"),
        (472, "2568-07-10"),
        (476, "2568-07-16"),
        (489, "2568-07-19"),
        (498, "2568-07-22"),
        (500, "2568-07-26"),
        (501, "2568-07-31"),
        (502, "2568-08-05"),
        (503, "2568-08-07"),
        (505, "2568-08-10"),
        (506, "2568-08-11"),
        (508, "2568-08-12"),
        (509, "2568-08-15"),
        (510, "2568-08-16"),
        (511, "2568-08-17"),
        (512, "2568-08-18"),
        (514, "2568-08-19"),
        (515, "2568-08-20"),
        (516, "2568-08-26"),
        (517, "2568-09-01"),
        (518, "2568-11-20"),
        (519, "2568-11-29"),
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


def _crop_rel(src_rel_page, box_frac, out_name):
    src = os.path.join(PAGES_DIR, src_rel_page)
    out = os.path.join(INCHAT_DIR, out_name)
    if os.path.exists(src):
        with Image.open(src) as im:
            im_rgb = im.convert("RGB")
            w, h = im_rgb.size
            x1, y1, x2, y2 = box_frac
            crop = im_rgb.crop((int(w * x1), int(h * y1), int(w * x2), int(h * y2)))
            crop.save(out, optimize=True)


def prepare_special_slip_crops():
    """Extract dedicated crisp individual slip crops for split/missed/album/stacked V.3 slips."""
    os.makedirs(INCHAT_DIR, exist_ok=True)
    # P106 (160.00 ttb) & P107 (200.00 Krungthai) were merged in initial detector
    _crop_rel("v3_page_0106.png", (0.465, 0.285, 0.975, 0.925), "inchat_slip_p0106_160.png")
    _crop_rel("v3_page_0107.png", (0.350, 0.220, 0.975, 0.755), "inchat_slip_p0107_200.png")
    # P148 (100.00 ttb) recovered by broad sweep
    _crop_rel("v3_page_0148.png", (0.465, 0.195, 0.975, 0.775), "inchat_slip_p0148_100.png")
    # P194 dual side-by-side slips (20.00 + 80.00)
    _crop_rel("v3_page_0194.png", (0.350, 0.155, 0.660, 0.382), "inchat_slip_p0194_left20.png")
    _crop_rel("v3_page_0194.png", (0.662, 0.155, 0.975, 0.382), "inchat_slip_p0194_right80.png")
    # P236 vertical dual Krungthai slips (21,000 วันวิศา + 5,000 ทัศติการ)
    _crop_rel("v3_page_0236.png", (0.375, 0.055, 0.975, 0.488), "inchat_slip_p0236_top21k.png")
    _crop_rel("v3_page_0236.png", (0.375, 0.500, 0.975, 0.985), "inchat_slip_p0236_bot5k.png")
    # P284 left album thumbnail (26,400.00)
    _crop_rel("v3_page_0284.png", (0.375, 0.000, 0.680, 0.245), "album_thumb_p0284_26400.png")
    # P510 (10,000.00) & P511 (9,800.00) & P512 (4,500.00)
    _crop_rel("v3_page_0510.png", (0.465, 0.185, 0.975, 0.775), "inchat_slip_p0510_10k.png")
    _crop_rel("v3_page_0511.png", (0.465, 0.085, 0.975, 0.610), "inchat_slip_p0511_9800.png")
    _crop_rel("v3_page_0512.png", (0.465, 0.275, 0.975, 0.915), "inchat_slip_p0512_4500.png")


def build_verified_transactions():
    """
    55 Verified Victim->Defendant / Proxy Counts (จ.60 – จ.114) in V.3 แชท 3,
    sorted strictly chronologically by transaction timestamp,
    plus exact Refunds, Excluded Third-Party/Outflow/External Audit, and 3D Dedup Ledger.
    """
    tx_specs = [
        {
            "index": 60,
            "norm_date": "2568-05-15",
            "time": "18:21",
            "amount": 200.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505151803118349",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [89, 90],
            "inchat_crop": "inchat_slips/inchat_slip_p0090.png",
            "pool_file": "dup_EDOKFINAL (3).JPG",
            "extra35_page": None,
        },
        {
            "index": 61,
            "norm_date": "2568-05-16",
            "time": "09:49",
            "amount": 160.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505160901084590",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [106],
            "inchat_crop": "inchat_slips/inchat_slip_p0106_160.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 62,
            "norm_date": "2568-05-16",
            "time": "10:28",
            "amount": 200.00,
            "sender": "ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "A3556845723fa431e",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [107],
            "inchat_crop": "inchat_slips/inchat_slip_p0107_200.png",
            "pool_file": "dup_EDOKFINAL (6).JPG",
            "extra35_page": None,
        },
        {
            "index": 63,
            "norm_date": "2568-05-18",
            "time": "10:12",
            "amount": 100.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505181000792407",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [148],
            "inchat_crop": "inchat_slips/inchat_slip_p0148_100.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 64,
            "norm_date": "2568-05-18",
            "time": "20:01",
            "amount": 200.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505182003077448",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [158, 159],
            "inchat_crop": "inchat_slips/inchat_slip_p0159.png",
            "pool_file": "dup_EDOKFINAL (16).JPG",
            "extra35_page": None,
        },
        {
            "index": 65,
            "norm_date": "2568-05-21",
            "time": "14:17",
            "amount": 550.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A5886ce0776c74244",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [174, 175],
            "inchat_crop": "inchat_slips/inchat_slip_p0175.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 66,
            "norm_date": "2568-05-22",
            "time": "11:23",
            "amount": 20.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505221101172727",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [193, 194],
            "inchat_crop": "inchat_slips/inchat_slip_p0194_left20.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 67,
            "norm_date": "2568-05-22",
            "time": "11:25",
            "amount": 80.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202505221101181145",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [193, 194],
            "inchat_crop": "inchat_slips/inchat_slip_p0194_right80.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 68,
            "norm_date": "2568-05-26",
            "time": "16:52",
            "amount": 5600.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว อลงกรณ์ แจ่มเมือง (บัญชีรับโอนตามคำสั่งจำเลย / กรุงไทย 2050262591)",
            "bank": "Krungthai XXX-X-XX526-6 -> KTB XXX-X-XX259-1",
            "ref_id": "Aa7e0058a52854e5c",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [219, 220],
            "inchat_crop": "inchat_slips/inchat_slip_p0220.png",
            "pool_file": "dup_EDOKORIGI (26).png",
            "extra35_page": None,
        },
        {
            "index": 69,
            "norm_date": "2568-05-26",
            "time": "17:02",
            "amount": 9000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ปรียชาติ ฉิมพลี (บัญชีรับโอนตามคำสั่งจำเลย / พี่แมว กสิกร 2812484551)",
            "bank": "Krungthai XXX-X-XX526-6 -> KBANK XXX-X-XX455-1",
            "ref_id": "A26ab85acef2640fa",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [221, 222],
            "inchat_crop": "inchat_slips/inchat_slip_p0222.png",
            "pool_file": "dup_EDOKFINAL (47).jpg",
            "extra35_page": None,
        },
        {
            "index": 70,
            "norm_date": "2568-05-26",
            "time": "20:52",
            "amount": 600.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Ad4be1bd87e1e44c9",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [229],
            "inchat_crop": "inchat_slips/inchat_slip_p0229.png",
            "pool_file": "dup_EDOKFINAL (49).JPG",
            "extra35_page": None,
        },
        {
            "index": 71,
            "norm_date": "2568-05-27",
            "time": "10:00",
            "amount": 21000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว วันวิศา ประสาทเขตรการ (บัญชีพี่สาวตามคำสั่งจำเลย / ออมสิน 020333988630)",
            "bank": "Krungthai XXX-X-XX452-9 -> GSB XXX-X-XXXX8-630",
            "ref_id": "A7f942724e56a49ef",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [228, 236],
            "inchat_crop": "inchat_slips/inchat_slip_p0236_top21k.png",
            "pool_file": "dup_EDOKFINAL (52).JPG",
            "extra35_page": None,
        },
        {
            "index": 72,
            "norm_date": "2568-05-27",
            "time": "10:01",
            "amount": 5000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ทัศติการ (ทัศติกาล) ประสาทเขตรการ (บัญชีน้อง/พี่สาวตามคำสั่งจำเลย / พร้อมเพย์ 0912634123)",
            "bank": "Krungthai XXX-X-XX452-9 -> PromptPay XXX XXX 4123",
            "ref_id": "A42dd31c55a3840dc",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [228, 236],
            "inchat_crop": "inchat_slips/inchat_slip_p0236_bot5k.png",
            "pool_file": "dup_EDOKFINAL (53).JPG",
            "extra35_page": None,
        },
        {
            "index": 73,
            "norm_date": "2568-05-27",
            "time": "10:06",
            "amount": 10000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "Ace77af11b4fd4d70",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [228, 237],
            "inchat_crop": "inchat_slips/inchat_slip_p0237.png",
            "pool_file": "dup_EDOKFINAL (54).JPG",
            "extra35_page": None,
        },
        {
            "index": 74,
            "norm_date": "2568-05-27",
            "time": "21:33",
            "amount": 13500.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ทัศติการ ประสาทเขตรการ (บัญชีตามคำสั่งจำเลย / พร้อมเพย์ 0912634123)",
            "bank": "Krungthai XXX-X-XX452-9 -> PromptPay XXX XXX 4123",
            "ref_id": "A4b1d1c1e3d1f47b2",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [245, 247],
            "inchat_crop": "inchat_slips/inchat_slip_p0247.png",
            "pool_file": "dup_EDOKFINAL (59).jpg",
            "extra35_page": None,
        },
        {
            "index": 75,
            "norm_date": "2568-05-30",
            "time": "14:21",
            "amount": 35000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "Af2cfb29c1f9e40ae",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [264, 265],
            "inchat_crop": "inchat_slips/inchat_slip_p0265.png",
            "pool_file": "dup_EDOKFINAL (12).PNG",
            "extra35_page": None,
        },
        {
            "index": 76,
            "norm_date": "2568-05-31",
            "time": "20:04",
            "amount": 26400.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Ad376c9bab2034e41",
            "evidence_mode": "INCHAT_ALBUM_THUMBNAIL",
            "chat_pages": [282, 284],
            "inchat_crop": "inchat_slips/album_thumb_p0284_26400.png",
            "pool_file": "dup_EDOKFINAL (85).JPG",
            "extra35_page": None,
        },
        {
            "index": 77,
            "norm_date": "2568-06-02",
            "time": "16:45",
            "amount": 9000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ปรียชาติ ฉิมพลี (บัญชีพี่แมวตามคำสั่งจำเลย)",
            "bank": "Krungthai XXX-X-XX526-6 -> KBANK XXX-X-XX455-1",
            "ref_id": "A5c3c853dc2a848fb",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [286],
            "inchat_crop": "inchat_slips/inchat_slip_p0286.png",
            "pool_file": "dup_EDOKFINAL (89).JPG",
            "extra35_page": 26,
        },
        {
            "index": 78,
            "norm_date": "2568-06-08",
            "time": "19:41",
            "amount": 13500.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. ปรียชาติ ฉิมพลี (บัญชีพี่แมวตามคำสั่งจำเลย)",
            "bank": "Krungthai XXX-X-XX526-6 -> KBANK XXX-X-XX455-1",
            "ref_id": "Aac2ae61641ea42fb",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [306],
            "inchat_crop": "inchat_slips/inchat_slip_p0306.png",
            "pool_file": "dup_EDOKFINAL (113).JPG",
            "extra35_page": 30,
        },
        {
            "index": 79,
            "norm_date": "2568-06-09",
            "time": "14:45",
            "amount": 5000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Afe1cd222498c42a5",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [309],
            "inchat_crop": "inchat_slips/inchat_slip_p0309.png",
            "pool_file": "dup_EDOKFINAL (114).JPG",
            "extra35_page": None,
        },
        {
            "index": 80,
            "norm_date": "2568-06-10",
            "time": "19:54",
            "amount": 8100.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A7755e7adb0054140",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [320],
            "inchat_crop": "inchat_slips/inchat_slip_p0320.png",
            "pool_file": "dup_EDOKFINAL (123).JPG",
            "extra35_page": None,
        },
        {
            "index": 81,
            "norm_date": "2568-06-11",
            "time": "22:40",
            "amount": 10000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A885bbdab3b674862",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [323, 324],
            "inchat_crop": "inchat_slips/inchat_slip_p0323.png",
            "pool_file": "dup_EDOKFINAL (130).JPG",
            "extra35_page": 28,
        },
        {
            "index": 82,
            "norm_date": "2568-06-17",
            "time": "15:51",
            "amount": 7200.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202506171502627774",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [345, 346],
            "inchat_crop": "inchat_slips/inchat_slip_p0346.png",
            "pool_file": "dup_EDOKFINAL (135).JPG",
            "extra35_page": None,
        },
        {
            "index": 83,
            "norm_date": "2568-06-18",
            "time": "16:27",
            "amount": 2700.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202506181602395662",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [347],
            "inchat_crop": "inchat_slips/inchat_slip_p0347.png",
            "pool_file": "dup_EDOKFINAL (136).JPG",
            "extra35_page": None,
        },
        {
            "index": 84,
            "norm_date": "2568-06-19",
            "time": "20:04",
            "amount": 5000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A807378ad33074d28",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [353, 355],
            "inchat_crop": "inchat_slips/inchat_slip_p0355.png",
            "pool_file": "dup_EDOKFINAL (138).JPG",
            "extra35_page": None,
        },
        {
            "index": 85,
            "norm_date": "2568-06-20",
            "time": "14:15",
            "amount": 3000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A82bde77a7ade414c",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [356],
            "inchat_crop": "inchat_slips/inchat_slip_p0356.png",
            "pool_file": "dup_EDOKFINAL (141).JPG",
            "extra35_page": None,
        },
        {
            "index": 86,
            "norm_date": "2568-06-20",
            "time": "18:12",
            "amount": 2000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Aa23be3092def41c3",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [357, 358],
            "inchat_crop": "inchat_slips/inchat_slip_p0358.png",
            "pool_file": "dup_EDOKFINAL (142).JPG",
            "extra35_page": None,
        },
        {
            "index": 87,
            "norm_date": "2568-06-26",
            "time": "19:06",
            "amount": 1800.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202506261903485402",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [388, 389],
            "inchat_crop": "inchat_slips/inchat_slip_p0389.png",
            "pool_file": "dup_EDOKFINAL (159).JPG",
            "extra35_page": None,
        },
        {
            "index": 88,
            "norm_date": "2568-06-27",
            "time": "10:20",
            "amount": 1000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A459600976b4942fe",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [402, 403],
            "inchat_crop": "inchat_slips/inchat_slip_p0403.png",
            "pool_file": "dup_EDOKFINAL (160).JPG",
            "extra35_page": None,
        },
        {
            "index": 89,
            "norm_date": "2568-07-02",
            "time": "12:57",
            "amount": 10000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507021202096599",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [462],
            "inchat_crop": "inchat_slips/inchat_slip_p0462.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 90,
            "norm_date": "2568-07-02",
            "time": "20:51",
            "amount": 15000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Aa1e0ccb752684935",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [464, 467],
            "inchat_crop": "inchat_slips/inchat_slip_p0467.png",
            "pool_file": "dup_EDOKFINAL (171).JPG",
            "extra35_page": 31,
        },
        {
            "index": 91,
            "norm_date": "2568-07-03",
            "time": "10:54",
            "amount": 4500.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507031001260219",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [468],
            "inchat_crop": "inchat_slips/inchat_slip_p0468.png",
            "pool_file": None,
            "extra35_page": 17,
        },
        {
            "index": 92,
            "norm_date": "2568-07-03",
            "time": "18:52",
            "amount": 900.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507031803455058",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [431, 460],
            "inchat_crop": "inchat_slips/inchat_slip_p0431.png",
            "pool_file": "dup_EDOKFINAL (177).JPG",
            "extra35_page": None,
        },
        {
            "index": 93,
            "norm_date": "2568-07-06",
            "time": "17:27",
            "amount": 2000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507061702658468",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [469],
            "inchat_crop": "inchat_slips/inchat_slip_p0469.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 94,
            "norm_date": "2568-07-07",
            "time": "15:28",
            "amount": 4950.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "นางสาว กนกวรรณ พุทธศรี (บัญชีรับโอนตามคำสั่งจำเลย / SCB 4231350400)",
            "bank": "ttb XXX-X-XX558-9 -> SCB XXX-X-XX040-0",
            "ref_id": "202507071502400465",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [470],
            "inchat_crop": "inchat_slips/inchat_slip_p0470.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 95,
            "norm_date": "2568-07-08",
            "time": "19:44",
            "amount": 1500.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507081903566513",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [471],
            "inchat_crop": "inchat_slips/inchat_slip_p0471.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 96,
            "norm_date": "2568-07-10",
            "time": "10:52",
            "amount": 2700.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "นาย พัฒนะ คำไทย (บัญชีเครือข่าย/เจ้าหนี้จำเลย — จำเลยโอนเข้าบัญชีเดียวกันในหน้า 491)",
            "bank": "ttb XXX-X-XX558-9 -> KBANK XXX-X-XX215-5",
            "ref_id": "202507101001081709",
            "evidence_mode": "INCHAT_PROXY_EXTRACTED",
            "chat_pages": [472, 473],
            "inchat_crop": "inchat_slips/inchat_slip_p0472.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 97,
            "norm_date": "2568-07-10",
            "time": "11:00",
            "amount": 300.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507101001109243",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [472, 475],
            "inchat_crop": "inchat_slips/inchat_slip_p0475.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 98,
            "norm_date": "2568-07-22",
            "time": "10:31",
            "amount": 2250.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507221000966517",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [498, 499],
            "inchat_crop": "inchat_slips/inchat_slip_p0499.png",
            "pool_file": "A4_IMG_ (49).PNG",
            "extra35_page": None,
        },
        {
            "index": 99,
            "norm_date": "2568-07-26",
            "time": "10:50",
            "amount": 5400.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507261001111031",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [500],
            "inchat_crop": "inchat_slips/inchat_slip_p0500.png",
            "pool_file": None,
            "extra35_page": 22,
        },
        {
            "index": 100,
            "norm_date": "2568-07-31",
            "time": "09:50",
            "amount": 7000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202507310901505780",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [498, 501],
            "inchat_crop": "inchat_slips/inchat_slip_p0501.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 101,
            "norm_date": "2568-08-05",
            "time": "17:06",
            "amount": 5400.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508051702952674",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [502],
            "inchat_crop": "inchat_slips/inchat_slip_p0502.png",
            "pool_file": "dup_EDOKFINAL (189).JPG",
            "extra35_page": None,
        },
        {
            "index": 102,
            "norm_date": "2568-08-07",
            "time": "09:50",
            "amount": 2700.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508070900947612",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [503],
            "inchat_crop": "inchat_slips/inchat_slip_p0503.png",
            "pool_file": "dup_EDOKFINAL (192).JPG",
            "extra35_page": None,
        },
        {
            "index": 103,
            "norm_date": "2568-08-07",
            "time": "20:02",
            "amount": 20700.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Abb8aa9e3a914494c",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [504],
            "inchat_crop": "inchat_slips/inchat_slip_p0504.png",
            "pool_file": "dup_EDOKFINAL (193).JPG",
            "extra35_page": None,
        },
        {
            "index": 104,
            "norm_date": "2568-08-10",
            "time": "12:28",
            "amount": 10000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "A424485d147d34d46",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [505],
            "inchat_crop": "inchat_slips/inchat_slip_p0505.png",
            "pool_file": "dup_EDOKFINAL (197).JPG",
            "extra35_page": None,
        },
        {
            "index": 105,
            "norm_date": "2568-08-11",
            "time": "20:41",
            "amount": 4500.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Af8408aee619d42e9",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [506, 507],
            "inchat_crop": "inchat_slips/inchat_slip_p0506.png",
            "pool_file": "dup_EDOKFINAL (198).JPG",
            "extra35_page": None,
        },
        {
            "index": 106,
            "norm_date": "2568-08-12",
            "time": "09:17",
            "amount": 5000.00,
            "sender": "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX526-6 -> ttb XXX-X-XX996-5",
            "ref_id": "Aa810152dd3a343a6",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [508],
            "inchat_crop": "inchat_slips/inchat_slip_p0508.png",
            "pool_file": "dup_EDOKFINAL (199).JPG",
            "extra35_page": None,
        },
        {
            "index": 107,
            "norm_date": "2568-08-15",
            "time": "13:28",
            "amount": 3000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508151302242176",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [509],
            "inchat_crop": "inchat_slips/inchat_slip_p0509.png",
            "pool_file": "dup_EDOKFINAL (200).JPG",
            "extra35_page": None,
        },
        {
            "index": 108,
            "norm_date": "2568-08-16",
            "time": "19:18",
            "amount": 10000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508161903564508",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [510],
            "inchat_crop": "inchat_slips/inchat_slip_p0510_10k.png",
            "pool_file": "dup_EDOKFINAL (201).jpg",
            "extra35_page": None,
        },
        {
            "index": 109,
            "norm_date": "2568-08-17",
            "time": "17:15",
            "amount": 9800.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508171702519442",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [511],
            "inchat_crop": "inchat_slips/inchat_slip_p0511_9800.png",
            "pool_file": "dup_EDOKFINAL (202).JPG",
            "extra35_page": None,
        },
        {
            "index": 110,
            "norm_date": "2568-08-18",
            "time": "21:02",
            "amount": 4500.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508182103646526",
            "evidence_mode": "INCHAT_AND_POOL",
            "chat_pages": [512],
            "inchat_crop": "inchat_slips/inchat_slip_p0512_4500.png",
            "pool_file": "dup_EDOKFINAL (203).JPG",
            "extra35_page": None,
        },
        {
            "index": 111,
            "norm_date": "2568-08-19",
            "time": "09:26",
            "amount": 1000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508190900772820",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [514],
            "inchat_crop": "inchat_slips/inchat_slip_p0514.png",
            "pool_file": None,
            "extra35_page": 4,
        },
        {
            "index": 112,
            "norm_date": "2568-08-20",
            "time": "16:43",
            "amount": 4000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "Krungthai XXX-X-XX452-9 -> ttb XXX-X-XX996-5",
            "ref_id": "A3c12b12578ec4010",
            "evidence_mode": "INCHAT_AND_EXTRA35",
            "chat_pages": [515],
            "inchat_crop": "inchat_slips/inchat_slip_p0515.png",
            "pool_file": None,
            "extra35_page": 15,
        },
        {
            "index": 113,
            "norm_date": "2568-08-26",
            "time": "11:26",
            "amount": 8000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202508261101743218",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [516],
            "inchat_crop": "inchat_slips/inchat_slip_p0516.png",
            "pool_file": None,
            "extra35_page": None,
        },
        {
            "index": 114,
            "norm_date": "2568-09-01",
            "time": "17:37",
            "amount": 3000.00,
            "sender": "นาย ณัฐชัย รักษาวงษ์",
            "receiver": "น.ส. จิณห์นิภา ประสาทเขตรการ",
            "bank": "ttb XXX-X-XX558-9 -> ttb XXX-X-XX996-5",
            "ref_id": "202509011704028585",
            "evidence_mode": "INCHAT_EXTRACTED",
            "chat_pages": [517],
            "inchat_crop": "inchat_slips/inchat_slip_p0517.png",
            "pool_file": None,
            "extra35_page": None,
        },
    ]

    dup_slips = [
        {"file": "chatv3 (26)_upscayl_5x...png (ไฟล์เพิ่มขนาดซ้ำ)", "ref_id": "CHATV3-26", "amount": 0.00, "note": "ไฟล์ภาพแชทขยายซ้ำกับ chatv3 (26).jpg ตัดออกตั้งแต่ขั้นตอน Dicut"},
        {"file": "v3_page_0284.png (อัลบั้มขวา 35,000 บ.)", "ref_id": "Af2cfb29c1f9e40ae", "amount": 35000.00, "note": "ภาพย่อยขวาในอัลบั้ม 31/5/68 ซ้ำกับสลิปชัดเจนหน้า 265 (จ.75)"},
        {"file": "v3_page_0315.png (เพิ่มเข้าอัลบั้ม 31/5/68)", "ref_id": "Afe1cd222498c42a5", "amount": 5000.00, "note": "แจ้งเตือนอัลบั้มหน้า 315 แสดงสลิปซ้ำกับหน้า 309 (จ.79)"},
        {"file": "v3_page_0324.png (Nuttachai ลบอัลบั้ม 12/6/68)", "ref_id": "A885bbdab3b674862", "amount": 10000.00, "note": "การ์ดอัลบั้มหน้า 324 แสดงสลิปซ้ำกับหน้า 323 (จ.81)"},
        {"file": "v3_page_0507.png (เพิ่มเข้าอัลบั้ม 31/5/68)", "ref_id": "Af8408aee619d42e9", "amount": 4500.00, "note": "แจ้งเตือนอัลบั้มหน้า 507 แสดงสลิปซ้ำกับหน้า 506 (จ.105)"},
        {"file": "v3_page_0511.png (การ์ดอัลบั้มขวาล่าง 10,000 บ.)", "ref_id": "202508161903564508", "amount": 10000.00, "note": "การ์ดอัลบั้ม 17/8/68 ขวาซ้ำกับหน้า 510 (จ.108)"},
        {"file": "คลัง Done/ (38 กลุ่ม A4_IMG_ / dup_EDOKFINAL / dup_EDOKORIGI)", "ref_id": "38 กลุ่มใน V3", "amount": 284750.00, "note": "จับคู่เชื่อมโยงกับ จ.60–จ.110 เรียบร้อยแล้ว ไม่นับซ้ำเป็นยอดใหม่"},
        {"file": "เพิ่มเติม 35 รายการ.pdf (หน้า 4, 15, 17, 22, 26, 28, 30, 31)", "ref_id": "8 รายการ", "amount": 57400.00, "note": "ซ้ำตรงกับ จ.77, จ.78, จ.81, จ.90, จ.91, จ.99, จ.111, จ.112"},
    ]

    defendant_refunds = [
        {"page": 84, "date": "2568-05-15", "time": "13:03", "amount": 200.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9)", "ref_id": "202505151301767192"},
        {"page": 87, "date": "2568-05-15", "time": "17:27", "amount": 800.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9) [โอนใช้หนี้หมดแล้ว]", "ref_id": "202505151702835681"},
        {"page": 255, "date": "2568-05-28", "time": "12:37", "amount": 60.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "สิบตรีณัฐชัย รักษาวงษ์ (KTB XXX-X-XX526-6 / 6050685266)", "ref_id": "202505281201823584"},
        {"page": 489, "date": "2568-07-19", "time": "18:20", "amount": 300.00, "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)", "receiver": "นาย ณัฐชัย รักษาวงษ์ (ttb XXX-X-XX558-9)", "ref_id": "202507191802858405"},
    ]

    excluded_audit = [
        {
            "category": "บุคคลภายนอกโอนแทนผู้เสียหายเข้าบัญชีน้องสาวจำเลย",
            "file_name": "v3_page_0476.png (Ref 202507161402030730)",
            "date": "16 ก.ค. 68, 14:04 น.",
            "amount": "4,500.00",
            "reason": "ผู้โอนคือ นาย ธีระพล เรืองอำพันธุ์ (ttb XX151-0) โอนเข้า น.ส. ทัศติการ ประสาทเขตรการ (พร้อมเพย์ 0912634123) ตามข้อความ 'บัญชีน้อง' และจำเลยรับ 'เข้าแล้วคะ' — คัดออกจากยอดโอนตรงจากบัญชีโจทก์เพื่อป้องกันข้อโต้แย้งเรื่องเจ้าของบัญชี",
        },
        {
            "category": "ผู้เสียหายชำระคืนเจ้าหนี้นอกระบบ (นาย ศักรินทร์ บุญฤทธิ์)",
            "file_name": "v3_page_0518.png / v3_page_0519.png",
            "date": "20 พ.ย. 68 (20:18) / 29 พ.ย. 68 (10:05)",
            "amount": "25,300.00 + 20,000.00 (45,300.00 บ.)",
            "reason": "โอนชำระหนี้นอกระบบให้ นาย ศักรินทร์ บุญฤทธิ์ (ttb XX192-4) ซึ่งเป็นผู้ปล่อยกู้ที่ผู้เสียหายกู้ 20,700 บ. มาให้จำเลยเมื่อ 7 ส.ค. 68 (จ.103) — คัดออกเพื่อไม่ให้นับเงินต้นซ้ำกับ จ.103 และแยกฐานความรับผิดชัดเจน",
        },
        {
            "category": "สลิปจำเลยโอนออกจากบัญชีตนเองในแชท (Defendant Outflows)",
            "file_name": "v3_page_0321.png / v3_page_0491.png",
            "date": "10 มิ.ย. 68 (19:59) / 19 ก.ค. 68 (22:22)",
            "amount": "8,000.00 + 3,000.00 (11,000.00 บ.)",
            "reason": "จำเลย (จิณห์นิภา ttb 996-5) โอนให้ วันวิศา ประสาทเขตรการ (GSB 8630) และ นาย พัฒนะ คำไทย (KBANK 215-5) — ใช้เป็นหลักฐานพิสูจน์ว่าทั้งสองเป็นบัญชีเครือข่าย/เจ้าหนี้ที่จำเลยใช้รับโอนแทนใน จ.71 และ จ.96",
        },
        {
            "category": "โอนเข้าบัญชีตนเอง (Self) & สลิปนอกแชทในคลัง Done/",
            "file_name": "คลัง Done/ (เช่น 19 พ.ค. 1,500 / 2 ก.ค. กัญญาภัค / 5 ส.ค. 10,000)",
            "date": "พ.ค. – พ.ย. 2568",
            "amount": "ตามบัญชีแยกเฉพาะรายการใน Done/",
            "reason": "เป็นการโอนระหว่างบัญชีของณัฐชัยเอง หรือสลิปที่ไม่มีข้อความยืนยันในแชท V.3 นี้ (รอตรวจสอบใน V.4 ไลน์หลัก) ตามกฎ Strict SOT Grounding จึงไม่ดึงมานับโดยปราศจากแชทประกอบ",
        },
    ]

    return tx_specs, dup_slips, defendant_refunds, excluded_audit


def trace_issue_to_slip(tx, ocr_pages, page_dates, manifest_pages):
    idx = tx["index"]
    # Curated windows grounded in visual inspection across all 55 V.3 counts
    curated = {
        60: (87, 90, [88, 89, 90]),
        61: (106, 106, [106]),
        62: (106, 107, [106, 107]),
        63: (147, 148, [147, 148]),
        64: (158, 160, [158, 159]),
        65: (174, 175, [174, 175]),
        66: (193, 194, [193, 194]),
        67: (193, 194, [193, 194]),
        68: (218, 220, [219, 220]),
        69: (221, 222, [221, 222]),
        70: (228, 229, [229]),
        71: (228, 236, [228, 236]),
        72: (228, 236, [228, 236]),
        73: (228, 237, [228, 237]),
        74: (244, 247, [245, 247]),
        75: (264, 265, [264, 265]),
        76: (282, 284, [282, 284]),
        77: (286, 286, [286]),
        78: (305, 306, [306]),
        79: (309, 309, [309]),
        80: (320, 321, [320, 321]),
        81: (323, 324, [323, 324]),
        82: (345, 346, [345, 346]),
        83: (347, 348, [347, 348]),
        84: (353, 355, [353, 355]),
        85: (356, 356, [356]),
        86: (357, 358, [357, 358]),
        87: (386, 389, [388, 389]),
        88: (400, 403, [402, 403]),
        89: (462, 463, [462]),
        90: (464, 467, [464, 467]),
        91: (468, 468, [468]),
        92: (431, 460, [460, 431]),
        93: (469, 469, [469]),
        94: (470, 470, [470]),
        95: (471, 471, [471]),
        96: (472, 473, [472, 473]),
        97: (472, 475, [472, 475]),
        98: (498, 499, [498, 499]),
        99: (498, 500, [498, 500]),
        100: (498, 501, [498, 501]),
        101: (502, 502, [502]),
        102: (503, 503, [503]),
        103: (504, 504, [504]),
        104: (505, 505, [505]),
        105: (506, 507, [506, 507]),
        106: (508, 508, [508]),
        107: (509, 509, [509]),
        108: (510, 510, [510]),
        109: (511, 511, [511]),
        110: (512, 512, [512]),
        111: (514, 514, [514]),
        112: (515, 515, [515]),
        113: (516, 516, [516]),
        114: (517, 517, [517]),
    }
    start_pg, end_pg, selected_pgs = curated[idx]
    traced_pages = sorted(set(selected_pgs) | {tx["chat_pages"][0]})

    issue_quotes = []
    for pg in selected_pgs:
        lines = clean_dialogue_lines(ocr_pages[pg - 1]["text"])
        hi_lines = [ln for ln in lines if ISSUE_KW_RE.search(ln)]
        if not hi_lines:
            hi_lines = lines[:3]
        if hi_lines:
            issue_quotes.append({
                "page": pg,
                "date": tx["norm_date"],
                "snippet": " / ".join(hi_lines[:4])[:220],
            })

    sot_refs = []
    for pg in traced_pages:
        sot_refs.extend(manifest_pages[pg - 1].get("sot_pdf_pages") or [])
    sot_refs = sorted(set(sot_refs))

    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)
    imgs = [Image.open(os.path.join(PAGES_DIR, f"v3_page_{pg:04d}.png")).convert("RGB") for pg in selected_pgs]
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
        "traced_page_range": [min(selected_pgs), max(selected_pgs)],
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
        "set_id": "V3_Chat3",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "date_range": "12 พฤษภาคม 2568 – กุมภาพันธ์ 2569 (ธุรกรรมยืนยัน 15 พ.ค. – 1 ก.ย. 2568)",
        "exhibit_range": "จ.60 – จ.114",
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
        "# รายงานผล 6 AGENTS (SOT-Anchored) — V.3 แชท 3 (`Conversation_evidenceV3.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidenceV3.pdf` ({manifest['sot_pdf_total_pages']} หน้า | 120 ไฟล์ภาพดิบ -> {ocr['total_pages']} หน้าแชท Dicut)",
        f"**จำนวนรายการโอนออกยืนยันจริง (จ.60–จ.114):** {len(enriched_txs)} รายการ | **ยอดรวม:** {net_loss:,.2f} บาท",
        f"**จำเลยโอนคืนในแชท (ภาคผนวก):** {len(defendant_refunds)} รายการ ({refund_amt:,.2f} บาท)",
        "",
        "## รายการหลักฐานเชื่อมโยงแชท -> สลิป (จ.60–จ.114)",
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
        "# KNOWLEDGE 5 (SOT): V.3 แชท 3 (`Conversation_evidenceV3.pdf`)",
        "",
        "## 1. แหล่งความจริงสูงสุด (Source of Truth)",
        f"- **ไฟล์ SOT:** `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 3/Conversation_evidenceV3.pdf` ({manifest['sot_pdf_total_pages']} หน้า)",
        f"- **การกู้/ประกอบแคนวาส Dicut_Chat:** ภาพ `chatv3 (1)..(142)` จำนวน {ocr['total_pages']} หน้า (เรียงธุรกรรม จ.60–จ.114 ตามลำดับเวลาจริง)",
        "",
        "## 2. สรุปยอดความเสียหายแท้จริงแห่งชุด V.3 แชท 3 (จ.60–จ.114)",
        f"- ธุรกรรมโอนเงินจากผู้เสียหายไปยังจำเลยและบัญชีตัวกลาง (อลงกรณ์ / ปรียชาติ / วันวิศา / ทัศติการ / กนกวรรณ / พัฒนะ): **{len(enriched_txs)} รายการ** ยอดรวม **{net_loss:,.2f} บาท**",
        f"- ยอดโอนคืนโดยจำเลยในแชท (ภาคผนวก): **{len(defendant_refunds)} รายการ** ยอดรวม **{refund_amt:,.2f} บาท** (ยอดสุทธิชุด V.3 หลังหักโอนคืน = **{net_loss - refund_amt:,.2f} บาท**)",
        "- **รายการคัดออกสำคัญเพื่อความบริสุทธิ์ของสำนวน:** ธีระพลโอนแทน 4,500 บ. (P476), ชำระหนี้ศักรินทร์ 45,300 บ. (P518–519), จำเลยโอนออกพิสูจน์เครือข่าย 11,000 บ. (P321, P491)",
        "",
        "## 3. สรุปรายการไล่ประเด็นจากคำพูดในแชทจนเจอสลิป (จ.60–จ.114)",
    ]
    for t in enriched_txs:
        quotes = " -> ".join(f"[หน้า {q['page']}] {q['snippet'][:85]}" for q in t["issue_quotes"][:3])
        k_lines.append(f"- **จ.{t['index']} ({t['norm_date']} {t['time']} | {t['amount']:,.2f} บ.):** {quotes}")
    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print(
        f"[6-AGENTS V3 OK] Verified={len(enriched_txs)} (จ.60–จ.114, {net_loss:,.2f} THB), "
        f"Dups={len(dup_slips)}, Refunds={len(defendant_refunds)} ({refund_amt:,.2f} THB)",
        flush=True,
    )


if __name__ == "__main__":
    main()
