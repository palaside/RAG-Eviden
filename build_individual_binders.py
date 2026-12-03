# -*- coding: utf-8 -*-
"""
Build 9 Individual Court Indictment Dossiers (HTML + Chrome PDF) for third-party /
proxy bank account holders who received Plaintiff transfers under Jinnipa's orders.
Total: 9 Individuals | 13 Counts (จ.17, จ.22, จ.29, จ.37, จ.68, จ.69, จ.71, จ.72, จ.74, จ.77, จ.78, จ.94, จ.96) = 91,408.00 THB.
Follows individual-court-indictment SKILL.md + Locked Court Reference Template (ZERO Type3 Emoji).
"""
import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

from set1_forensic_profiles import SET1_PROFILES
from set2_forensic_profiles import SET2_PROFILES
from set3_forensic_profiles import SET3_PROFILES
from v3_forensic_profiles import V3_PROFILES

PROJECT_ROOT = r"D:\Project\ชวกม.2"
DONE_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Done")
CSS_SRC = "Knowledge/V1_Set1_1-100/binder.css"

OUT_ROOT = "Knowledge/Individual_Dossiers"
ASSETS_DIR = os.path.join(OUT_ROOT, "assets")
MIRROR_KNOWLEDGE = os.path.join(PROJECT_ROOT, r"Knowledge\Individual_Dossiers")
MIRROR_EDOK = os.path.join(PROJECT_ROOT, r"EDOK_NUI\INDIVIDUAL_DOSSIERS")

SOURCES = {
    "V1_Set1": ("Knowledge/V1_Set1_1-100", "Knowledge/V1_Set1_1-100/V1_Set1_1-100_6AGENTS_DATA.json", SET1_PROFILES),
    "V1_Set2": ("Knowledge/V1_Set2_101-200", "Knowledge/V1_Set2_101-200/V1_Set2_101-200_6AGENTS_DATA.json", SET2_PROFILES),
    "V1_Set3": ("Knowledge/V1_Set3_201-323", "Knowledge/V1_Set3_201-323/V1_Set3_201-323_6AGENTS_DATA.json", SET3_PROFILES),
    "V3_Chat3": ("Knowledge/V3_Chat3", "Knowledge/V3_Chat3/V3_Chat3_6AGENTS_DATA.json", V3_PROFILES),
}

TARGETS = [
    {
        "slug": "01_ปรียชาติ_ฉิมพลี",
        "code": "IND-01",
        "name": "น.ส. ปรียชาติ ฉิมพลี",
        "alias": "พี่แมว (ผู้รับโอนตามคำสั่ง น.ส. จิณห์นิภาฯ)",
        "role": "ตัวการร่วม (ป.อ. ม.๘๓) / ผู้สนับสนุน (ป.อ. ม.๘๖) / เจ้าของบัญชีรับโอน (พ.ร.ก.บัญชีม้า ม.๙)",
        "target_account": "ธนาคารกสิกรไทย (KBANK) เลขที่ 2812484551 (XXX-X-XX455-1)",
        "items": [("V3_Chat3", 69), ("V3_Chat3", 77), ("V3_Chat3", 78)],
        "subpoena_bank": "ธนาคารกสิกรไทย จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC ผู้เปิดบัญชี 2812484551, ภาพถ่ายเปิดบัญชี และ Statement วันที่ 25 พ.ค. – 10 มิ.ย. 2568 เพื่อตรวจสอบเส้นทางเงินโอนต่อให้ น.ส. จิณห์นิภาฯ หรือบุคคลในเครือข่าย",
        "amlc_note": "รับโอนต่อเนื่องถึง 3 ครั้งภายใน 14 วัน (26 พ.ค., 2 มิ.ย., 8 มิ.ย. 68) รวม 31,500.00 บาท เข้าลักษณะเป็นปกติธุระและหมุนเวียนทรัพย์สินที่เกี่ยวกับการกระทำความผิดมูลฐานฉ้อโกง (พ.ร.บ.ฟอกเงินฯ ม.๓(๑๘), ม.๕, ม.๖๐)",
        "extra_note": "น.ส. จิณห์นิภาฯ มักอ้างชื่อ 'พี่แมว' ทวงหนี้หรือเร่งยอดเงินในแชท V.3 แล้วส่งเลขบัญชี KBANK 2812484551 ของ น.ส. ปรียชาติฯ ให้โจทก์โอนตรง",
    },
    {
        "slug": "02_วันวิศา_ประสาทเขตรการ",
        "code": "IND-02",
        "name": "นางสาว วันวิศา ประสาทเขตรการ",
        "alias": "พี่สาว/เครือญาติ น.ส. จิณห์นิภา ประสาทเขตรการ",
        "role": "ตัวการร่วม (ป.อ. ม.๘๓) / ผู้สมคบเครือญาติรับโอนเงินและฟอกเงิน (พ.ร.ก.บัญชีม้า ม.๙ + พ.ร.บ.ฟอกเงินฯ)",
        "target_account": "ธนาคารออมสิน (GSB) เลขที่ 020333988630 (XXX-X-XXXX8-630)",
        "items": [("V3_Chat3", 71)],
        "subpoena_bank": "ธนาคารออมสิน สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี 020333988630 และ Statement วันที่ 26–28 พ.ค. 2568 เพื่อพิสูจน์ว่าเงินก้อน 21,000.00 บาทถูกโอนต่อหรือเบิกถอนให้ น.ส. จิณห์นิภาฯ (น้องสาว/เครือญาติ) หรือไม่",
        "amlc_note": "นามสกุลเดียวกัน ('ประสาทเขตรการ') กับจำเลยหลักและ น.ส. ทัศติการฯ โดยในวันเดียว (27 พ.ค. 68) มีการแบ่งโอนเข้าบัญชีเครือญาตินามสกุลเดียวกันรวม 39,500.00 บาท (วันวิศา 21,000 + ทัศติการ 5,000 + 13,500)",
        "extra_note": "ความสัมพันธ์ทางสายเลือด/เครือญาติทำลายข้ออ้างความบริสุทธิ์ว่า 'ไม่รู้เห็นกับผู้สั่งโอน' ได้ชัดเจน",
    },
    {
        "slug": "03_ทัศติการ_ประสาทเขตรการ",
        "code": "IND-03",
        "name": "น.ส. ทัศติการ (ทัศติกาล) ประสาทเขตรการ",
        "alias": "น้อง/พี่สาว/เครือญาติ น.ส. จิณห์นิภา ประสาทเขตรการ",
        "role": "ตัวการร่วม (ป.อ. ม.๘๓) / ผู้สมคบเครือญาติรับโอนเงินผ่านพร้อมเพย์ (พ.ร.ก.บัญชีม้า ม.๙ + พ.ร.บ.ฟอกเงินฯ)",
        "target_account": "พร้อมเพย์ (PromptPay) หมายเลข 091-263-4123 (XXX XXX 4123)",
        "items": [("V3_Chat3", 72), ("V3_Chat3", 74)],
        "subpoena_bank": "ผู้ให้บริการเครือข่ายโทรศัพท์และธนาคารปลายทางที่ผูกพร้อมเพย์ 0912634123 — ขอข้อมูลผู้จดทะเบียนซิมการ์ด, บัญชีธนาคารผูกพร้อมเพย์ และ Statement วันที่ 27 พ.ค. 2568 (ทั้งรอบ 10:01 น. และ 21:33 น.)",
        "amlc_note": "รับโอนถึง 2 รอบในวันเดียว (27 พ.ค. 68 ยอด 5,000 + 13,500 = 18,500.00 บ.) นามสกุลเดียวกับจำเลยหลัก สัมพันธ์ต่อเนื่องกับการโอนเข้า น.ส. วันวิศาฯ ในเช้าวันเดียวกัน",
        "extra_note": "ใน V.3 หน้า 245 จำเลยพิมพ์อ้างเองว่า 'พี่สาวก็โตมาบ่นหาว่าไปกู้เงินใครมา' ก่อนส่งพร้อมเพย์ 0912634123 ให้โอนเพิ่ม 13,500 บาท",
    },
    {
        "slug": "04_อลงกรณ์_แจ่มเมือง",
        "code": "IND-04",
        "name": "นางสาว อลงกรณ์ แจ่มเมือง",
        "alias": "บุคคลภายนอก/ตัวกลางตามคำสั่งในแชท V.3",
        "role": "ตัวการร่วมหรือผู้สนับสนุน (ป.อ. ม.๘๓/๘๖) / เจ้าของบัญชีรับโอน (พ.ร.ก.บัญชีม้า ม.๙)",
        "target_account": "ธนาคารกรุงไทย (KTB) เลขที่ 2050262591 (XXX-X-XX259-1)",
        "items": [("V3_Chat3", 68)],
        "subpoena_bank": "ธนาคารกรุงไทย จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี 2050262591 และ Statement วันที่ 26 พ.ค. 2568 เวลา 16:52 น. ถึง 27 พ.ค. 2568",
        "amlc_note": "รับโอน 5,600.00 บาทจากการหลอกลวงผ่านแชท ป.อ. ม.341 + พ.ร.บ.คอมฯ ม.14(1) หากเจ้าของบัญชีอ้างไม่รู้เห็นต้องคืนเงินฐานลาภมิควรได้ (ป.พ.พ. ม.412) และตรวจสอบสถานะบัญชีม้า ม.9",
        "extra_note": "สลิปจริงยืนยันในคลัง dup_EDOKORIGI (26).png ตรงกับแชท V.3 หน้า 219–220",
    },
    {
        "slug": "05_กนกวรรณ_พุทธศรี",
        "code": "IND-05",
        "name": "นางสาว กนกวรรณ พุทธศรี",
        "alias": "บุคคลภายนอก/บัญชีรับโอนตามคำสั่งในแชท V.3",
        "role": "ตัวการร่วมหรือผู้สนับสนุน (ป.อ. ม.๘๓/๘๖) / เจ้าของบัญชีรับโอน (พ.ร.ก.บัญชีม้า ม.๙)",
        "target_account": "ธนาคารไทยพาณิชย์ (SCB) เลขที่ 4231350400 (XXX-X-XX040-0)",
        "items": [("V3_Chat3", 94)],
        "subpoena_bank": "ธนาคารไทยพาณิชย์ จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี 4231350400 และ Statement วันที่ 7–8 ก.ค. 2568 (Ref 202507071502400465)",
        "amlc_note": "รับโอน 4,950.00 บาทจากคำลวง 'กำลังรวบรวมเงิน' หน้า 470 ของ V.3 ก่อนสั่งโอนตรงเข้า SCB 4231350400 ทันที",
        "extra_note": "ใน V.3 หน้า 470 ปรากฏทั้งเลขบัญชีและชื่อ-สกุลครบถ้วนตรงกับสลิป ttb → SCB",
    },
    {
        "slug": "06_ณัชชา_ขันกสิกรรม",
        "code": "IND-06",
        "name": "นางสาว ณัชชา ขันกสิกรรม",
        "alias": "บัญชีพร้อมเพย์ตัวกลางที่รับโอนซ้ำ 2 ครั้งข้ามเดือน (ก.พ. 68)",
        "role": "ตัวการร่วม (ป.อ. ม.๘๓) / ผู้สนับสนุน (ป.อ. ม.๘๖) / เจ้าของพร้อมเพย์รับโอน (พ.ร.ก.บัญชีม้า ม.๙)",
        "target_account": "พร้อมเพย์ (PromptPay) หมายเลข 088-153-2327 (XXX XXX 2327)",
        "items": [("V1_Set1", 17), ("V1_Set2", 22)],
        "subpoena_bank": "ผู้ให้บริการเครือข่ายและธนาคารที่ผูกพร้อมเพย์ 0881532327 — ขอข้อมูลผู้จดทะเบียนและ Statement วันที่ 16 ก.พ. 2568 (จ.17) และ 21 ก.พ. 2568 (จ.22)",
        "amlc_note": "รับโอนต่างกรรมต่างวาระ 2 ครั้ง (16 ก.พ. = 3,000 บ. และ 21 ก.พ. = 1,000 บ. รวม 4,000.00 บ.) แสดงว่าไม่ใช่ความบังเอิญครั้งเดียว",
        "extra_note": "ตรวจพบการรับโอนผ่านพร้อมเพย์หมายเลขเดิม 0881532327 ทั้งใน V.1 ชุดที่ 1 (จ.17) และ V.1 ชุดที่ 2 (จ.22)",
    },
    {
        "slug": "07_ยุวดี_มีเสมอ",
        "code": "IND-07",
        "name": "น.ส. ยุวดี มีเสมอ",
        "alias": "บุคคลภายนอก/บัญชีรับโอนตามคำสั่งในแชท V.1 ชุดที่ 2",
        "role": "ตัวการร่วมหรือผู้สนับสนุน (ป.อ. ม.๘๓/๘๖) / เจ้าของบัญชีรับโอน (พ.ร.ก.บัญชีม้า ม.๙)",
        "target_account": "ธนาคารกสิกรไทย (KBANK) เลขที่ 2812627174 (XXX-X-XX717-4)",
        "items": [("V1_Set2", 29)],
        "subpoena_bank": "ธนาคารกสิกรไทย จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี 2812627174 และ Statement วันที่ 8 มี.ค. 2568 (Ref A847b6b683cd84e71)",
        "amlc_note": "รับโอน 3,000.00 บาท วันที่ 8 มี.ค. 68 เวลา 12:00 น. มีสลิปสแกน A4_IMG_(98).PNG ยืนยันคู่กับแชท V.1 ชุดที่ 2 หน้า 305–310",
        "extra_note": "เหมาะสำหรับออกหมายเรียกตรวจสอบเส้นทางการเงินว่าโอนกลับไปยังบัญชี ttb 996-5 ของ น.ส. จิณห์นิภาฯ หรือไม่",
    },
    {
        "slug": "08_พัฒนะ_คำไทย",
        "code": "IND-08",
        "name": "นาย พัฒนะ คำไทย",
        "alias": "บัญชีเครือข่าย/เจ้าหนี้จำเลย (พบทั้งโจทก์โอน และจำเลยเองก็โอนเข้าบัญชีนี้ใน V.3 หน้า 491)",
        "role": "ผู้รับโอนปลายทางตามคำสั่งจำเลย / บุคคลในเครือข่ายการเงินของจำเลย (ป.พ.พ. ม.๔๑๒, ๔๒๐ / ตรวจสอบ พ.ร.บ.ฟอกเงินฯ)",
        "target_account": "ธนาคารกสิกรไทย (KBANK) เลขที่ XXX-X-XX215-5",
        "items": [("V3_Chat3", 96)],
        "subpoena_bank": "ธนาคารกสิกรไทย จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี XXX-X-XX215-5 ชื่อ นาย พัฒนะ คำไทย และ Statement ช่วงเดือน ก.ค. 2568 (รวมวันที่ 10 ก.ค. 68)",
        "amlc_note": "เชื่อมโยงเป็นเครือข่ายการเงินเดียวกับจำเลยอย่างชัดเจน เนื่องจากในแชท V.3 หน้า 491 ปรากฏหลักฐานว่า น.ส. จิณห์นิภาฯ เองก็ส่งสลิปโอนเงินเข้าบัญชี KBANK ชื่อ นาย พัฒนะ คำไทย เช่นเดียวกัน",
        "extra_note": "เป็นหลักฐานสำคัญพิสูจน์ว่าจำเลยนำเงินที่หลอกจากโจทก์ (จ.96: 2,700.00 บ.) ไปหมุนจ่ายหนี้/เครือข่ายของตนเอง",
    },
    {
        "slug": "09_อนุชิต_โพธิ์สาจันทร์",
        "code": "IND-09",
        "name": "นาย อนุชิต โพธิ์สาจันทร์",
        "alias": "บัญชีตัวกลางตามคำสั่งในแชท V.1 ชุดที่ 3",
        "role": "ผู้รับโอนปลายทาง/เจ้าของบัญชีตัวกลางตามคำสั่งในแชท (พ.ร.ก.บัญชีม้า ม.๙ / ป.พ.พ. ม.๔๑๒)",
        "target_account": "ธนาคารกสิกรไทย (KBANK) เลขที่ 5562211979 (XXX-X-XX197-9)",
        "items": [("V1_Set3", 37)],
        "subpoena_bank": "ธนาคารกสิกรไทย จำกัด (มหาชน) สำนักงานใหญ่ — ขอข้อมูล KYC บัญชี 5562211979 และ Statement วันที่ 30 มี.ค. 2568 เวลา 12:42 น. (Ref Acbed44b95ff34a86)",
        "amlc_note": "รับโอน 158.00 บาท วันที่ 30 มี.ค. 68 เวลา 12:42 น. ตามคำสั่งในแชท V.1 ชุดที่ 3 หน้า 79–80 (หมาย จ.37)",
        "extra_note": "แม้ยอดเงินรายนี้จะน้อย (158.00 บ.) แต่ในทางคดีอาญาเป็นตัวเชื่อมเครือข่ายการใช้บัญชีบุคคลอื่นรับโอนค่าใช้จ่ายแทนจำเลย",
    },
]


def prepare_asset_image(src_path, dst_name, trim_a4=False):
    if not src_path or not os.path.exists(src_path):
        return None
    os.makedirs(ASSETS_DIR, exist_ok=True)
    dst = os.path.join(ASSETS_DIR, dst_name)
    if trim_a4:
        with Image.open(src_path) as im:
            rgb = im.convert("RGB")
            arr = np.asarray(rgb)
            mask = np.any(arr < 245, axis=2)
            ys, xs = np.where(mask)
            if len(xs) and len(ys):
                x1, y1 = max(0, int(xs.min()) - 20), max(0, int(ys.min()) - 20)
                x2, y2 = min(rgb.width, int(xs.max()) + 20), min(rgb.height, int(ys.max()) + 20)
                rgb.crop((x1, y1, x2, y2)).save(dst, optimize=True)
                return f"assets/{dst_name}"
    shutil.copy2(src_path, dst)
    return f"assets/{dst_name}"


def load_all_txs():
    loaded = {}
    for key, (root, jpath, profs) in SOURCES.items():
        with open(jpath, encoding="utf-8") as f:
            d = json.load(f)
        by_idx = {t["index"]: t for t in d["transactions"]}
        loaded[key] = (root, by_idx, profs)
    return loaded


def build_person_dossier(person, loaded, chrome_bin, profile_dir):
    slug = person["slug"]
    out_html = os.path.join(OUT_ROOT, f"{slug}.html")
    out_pdf = os.path.abspath(os.path.join(OUT_ROOT, f"{slug}.pdf"))

    records = []
    for src_key, idx in person["items"]:
        root, by_idx, profs = loaded[src_key]
        tx = by_idx[idx]
        prof = profs[idx]

        pool_rel = None
        if tx.get("pool_file"):
            p_src = os.path.join(DONE_DIR, tx["pool_file"])
            is_a4 = tx["pool_file"].upper().startswith("A4_IMG_")
            safe_ext = os.path.splitext(tx["pool_file"])[1].lower()
            pool_rel = prepare_asset_image(p_src, f"{slug}_j{idx}_pool{safe_ext}", trim_a4=is_a4)

        strip_rel = None
        if tx.get("issue_strip_rel"):
            s_src = os.path.join(root, tx["issue_strip_rel"])
            strip_rel = prepare_asset_image(s_src, f"{slug}_j{idx}_strip.png", trim_a4=False)

        records.append((src_key, idx, tx, prof, pool_rel, strip_rel))

    total_amt = sum(r[2]["amount"] for r in records)
    ex_list_str = ", ".join(f"จ.{r[1]}" for r in records)
    dates_str = ", ".join(sorted(set(r[2]["norm_date"] for r in records)))
    total_pages = 1 + len(records) * 2

    jump_options = [
        f'<option value="#cover">หน้าปก &amp; สารบบคดีเฉพาะบุคคล ({html.escape(person["name"])})</option>'
    ]
    toc_rows = []
    spread_sections = []

    for pos, (src_key, idx, tx, prof, pool_rel, strip_rel) in enumerate(records, start=1):
        amt_str = f"{tx['amount']:,.2f} บาท"
        jump_options.append(f'<option value="#count-{idx}">กระทง จ.{idx} ({tx["norm_date"]} | {amt_str})</option>')

        toc_rows.append(
            f'<tr>'
            f'<td class="num-col"><a href="#count-{idx}"><strong>จ.{idx}</strong></a></td>'
            f'<td class="num-col">{html.escape(tx["norm_date"])} {html.escape(str(tx.get("time") or ""))}</td>'
            f'<td class="amt-col">{amt_str}</td>'
            f'<td><code>{html.escape(str(tx.get("bank") or ""))}</code></td>'
            f'<td><code>{html.escape(str(tx.get("ref_id") or "-"))}</code></td>'
            f'<td>{html.escape(src_key)} (หน้า {", ".join(str(p) for p in (tx.get("selected_strip_pages") or tx.get("chat_pages") or []))})</td>'
            f'</tr>'
        )

        if pool_rel and strip_rel:
            exhibit_html = (
                f'<div class="evidence-grid-2">'
                f'<div class="evidence-col">'
                f'<div class="evidence-col-label">หลักฐานสลิปโอนเงินจริง (ต้นฉบับคลัง {html.escape(str(tx["pool_file"]))})</div>'
                f'<img class="evidence-img dual" style="max-height:195mm;" src="{html.escape(pool_rel)}" alt="จ.{idx} Slip" />'
                f'</div>'
                f'<div class="evidence-col">'
                f'<div class="evidence-col-label">บริบทแชทคำสั่งโอนจาก น.ส. จิณห์นิภาฯ (หมาย จ.{idx})</div>'
                f'<img class="evidence-img dual" style="max-height:195mm;" src="{html.escape(strip_rel)}" alt="จ.{idx} Strip" />'
                f'</div>'
                f'</div>'
            )
        else:
            exhibit_html = (
                f'<div class="evidence-grid-2">'
                f'<div class="evidence-col" style="grid-column: 1 / -1;">'
                f'<div class="evidence-col-label">หลักฐานแชทคำสั่งโอนคู่สลิปธนาคารในห้องสนทนา (หมาย จ.{idx})</div>'
                f'<img class="evidence-img" style="max-height:198mm; width:auto; margin:0 auto;" src="{html.escape(strip_rel)}" alt="จ.{idx} Strip" />'
                f'</div></div>'
            )

        steps_html = "".join(
            f'<div class="step-row">'
            f'<span class="step-badge">{html.escape(badge)}</span>'
            f'<div class="step-text">{html.escape(q_text)} <span class="expected-ans">[{html.escape(ans)}]</span></div>'
            f'</div>'
            for badge, q_text, ans in prof["steps"]
        )

        p_left = 1 + (pos - 1) * 2 + 1
        p_right = p_left + 1
        pgs_str = ", ".join(str(p) for p in (tx.get("selected_strip_pages") or tx.get("chat_pages") or []))
        sot_str = ", ".join(str(p) for p in (tx.get("sot_pdf_pages") or [])[:8]) or "-"

        spread_sections.append(f"""
        <!-- ==================== COUNT จ.{idx} LEFT PAGE ==================== -->
        <section class="a4-page" id="count-{idx}">
          <div class="page-header">
            <div class="ph-left">พยานเอกสาร {html.escape(person['code'])} | หมาย จ.{idx} ({html.escape(person['name'])})</div>
            <div class="ph-right"><span class="exhibit-stamp">หมาย จ.{idx}</span></div>
          </div>
          <div class="page-body">
            <div class="meta-strip">
              <span><strong>ผู้รับโอน:</strong> {html.escape(person['name'])}</span>
              <span><strong>ผู้สั่งโอนในแชท:</strong> น.ส. จิณห์นิภาฯ</span>
              <span><strong>จำนวนเงิน:</strong> {amt_str}</span>
            </div>

            {exhibit_html}

            <div class="meta-strip" style="font-size:11pt;">
              <span><strong>เส้นทางเงิน:</strong> {html.escape(str(tx.get('bank') or ''))}</span>
              <span><strong>รหัสอ้างอิง:</strong> {html.escape(str(tx.get('ref_id') or '-'))} | {html.escape(src_key)} หน้า {pgs_str}</span>
            </div>
          </div>
          <div class="page-footer">
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูข้อกล่าวหาเฉพาะบุคคล หมายเรียก &amp; คำถามซักค้านที่หน้าขวา →</span>
            <span>หน้า {p_left} / {total_pages} | จ.{idx} (๑/๒)</span>
          </div>
        </section>

        <!-- ==================== COUNT จ.{idx} RIGHT PAGE ==================== -->
        <section class="a4-page">
          <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
            <div class="ph-left">แผ่นข้อกล่าวหา ซักค้าน &amp; คำขอหมายเรียก — หมาย จ.{idx} ({html.escape(person['name'])})</div>
            <div class="ph-right">{amt_str}</div>
          </div>
          <div class="page-body" style="gap:5px;">

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๒. ข้อมูลธุรกรรมการเงิน &amp; บัญชีเป้าหมาย (Agent 2)</span>
                <span class="tag-pill">หลักฐานตรงตัวบุคคล {html.escape(person['code'])}</span>
              </div>
              <div class="sec-content" style="padding:5px 9px; font-size:12px; line-height:1.35;">
                <table class="court-table">
                  <tr>
                    <th style="width:16%;">วัน/เวลา</th>
                    <td style="width:34%;">{html.escape(prof['thai_datetime'])}</td>
                    <th style="width:16%;">จำนวนเงิน</th>
                    <td style="width:34%;"><strong>{amt_str}</strong> (อ้างอิงสำนวนหลัก หมาย จ.{idx})</td>
                  </tr>
                  <tr>
                    <th>เจ้าของบัญชี</th>
                    <td>{html.escape(person['name'])}</td>
                    <th>ข้อมูลสลิป</th>
                    <td>{html.escape(prof['slip_summary'])}</td>
                  </tr>
                </table>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๓. คำสั่งโอนในแชท &amp; จุดตายความเชื่อมโยงเครือข่าย (Agent 3)</span>
                <span class="tag-pill">{html.escape(prof['typology'])}</span>
              </div>
              <div class="sec-content" style="padding:5px 9px; font-size:12px; line-height:1.35;">
                <div class="quote-box" style="padding:4px 8px; margin-bottom:3px;">“{html.escape(prof['verbatim_quote'].strip('“”"'))}”</div>
                <div style="margin-top:2px; font-size:11.8px; line-height:1.34;"><strong>พฤติการณ์เชื่อมโยง:</strong> {html.escape(prof['psy_analysis'])}</div>
                <div class="smoking-box" style="margin-top:3px; padding:4px 8px; font-size:11.8px; line-height:1.34;">
                  <span class="smoking-tag">จุดตายมัดตัว (Smoking Gun):</span> {html.escape(prof['smoking_gun'])}
                </div>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๔. ข้อกล่าวหาเฉพาะรายบุคคล &amp; คำขอออกหมายเรียก/อายัด (Agent 4–5)</span>
                <span class="tag-pill">จ.{idx} (หน้า {pgs_str} | SOT: {html.escape(sot_str)})</span>
              </div>
              <div class="sec-content" style="padding:5px 9px; font-size:11.5px; line-height:1.32;">
                <div><strong>ฐานความผิดรายบุคคล:</strong> <strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑, ๓๔๒, ๓๔๓ ประกอบ ม.๘๓/๘๖ &nbsp;|&nbsp; <strong style="color:#7c2d12;">[บัญชีม้า]</strong> พ.ร.ก.ฯ ๒๕๖๖ ม.๙ &nbsp;|&nbsp; <strong style="color:#1d4ed8;">[ฟอกเงิน]</strong> พ.ร.บ.ฟอกเงินฯ ม.๓(๑๘), ๕, ๖๐ &nbsp;|&nbsp; <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๔๓๘, ๔๑๒ (ลาภมิควรได้) + ม.๒๒๔</div>
                <div style="margin-top:2px;"><strong>วิเคราะห์องค์ประกอบ:</strong> {html.escape(prof['legal_analysis'])}</div>
                <div style="margin-top:2px;"><strong>ไทม์ไลน์เชื่อมโยง:</strong> {html.escape(prof['timeline_summary'])}</div>
                <div style="margin-top:2px;"><strong>คำขอหมายเรียกธนาคาร &amp; ปปง.:</strong> {html.escape(person['subpoena_bank'])}</div>
              </div>
            </div>

            <div class="sec-block" style="flex:1; display:flex; flex-direction:column;">
              <div class="sec-head dark" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๕. ชุดคำถามสอบปากคำ/ซักค้านฉีกหน้าผู้รับโอน Step-by-Step (Agent 6)</span>
                <span>ใช้ซักค้าน {html.escape(person['name'])}</span>
              </div>
              <div class="sec-content" style="padding:5px 9px; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                  {steps_html}
                </div>
                <div style="border-top:1px solid #94a3b8; padding:4px 7px; font-size:11.5px; line-height:1.32; background:#f8fafc;">
                  <strong>เกราะแก้เกมหากอ้างว่า 'แค่ให้ยืมบัญชี/ไม่รู้เรื่อง' (Defense-Buster):</strong> {html.escape(prof['defense_summary'])}
                  <div style="margin-top:2px;">• <strong>แนวทางเรียกคืนทางแพ่ง:</strong> หากผู้รับโอนปฏิเสธการร่วมฉ้อโกงในทางอาญา ย่อมไม่มีมูลอันจะอ้างกฎหมายรับเงินไว้ได้ ต้องคืนเงินเต็มจำนวนฐานลาภมิควรได้ (ป.พ.พ. ม.๔๑๒) พร้อมดอกเบี้ย ๕% ต่อปี</div>
                </div>
              </div>
            </div>

          </div>
          <div class="page-footer" style="margin-top:4px; padding-top:3px;">
            <span>แผ่นปะทะข้อต่อสู้เฉพาะรายบุคคล (หน้าขวา) — ครบข้อ ๒ ถึง ข้อ ๕</span>
            <span>หน้า {p_right} / {total_pages} | {html.escape(person['code'])} | จ.{idx} (๒/๒)</span>
          </div>
        </section>
        """)

    full_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>สำนวนฟ้องร้องรายบุคคล {html.escape(person['code'])} : {html.escape(person['name'])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">{html.escape(person['code'])} | แฟ้มฟ้องร้องรายบุคคล: {html.escape(person['name'])} ({len(records)} กระทง = {total_amt:,.2f} บ.)</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {"".join(jump_options)}
      </select>
      <a class="tb-btn" href="INDEX_9_INDIVIDUALS.html">สารบัญรวม 9 ราย</a>
      <button class="tb-btn primary" onclick="window.print()">พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  <!-- ==================== COVER PAGE ==================== -->
  <section class="a4-page" id="cover">
    <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
      <div class="ph-left">แฟ้มสารบบคดีและสำนวนฟ้องร้องรายบุคคล — {html.escape(person['code'])}</div>
      <div class="ph-right">อ้างอิงสำนวนหลัก: {html.escape(ex_list_str)}</div>
    </div>
    <div class="page-body" style="gap:6px;">
      <div class="cover-box" style="padding:10px 14px;">
        <div class="cover-kicker">INDIVIDUAL COURT INDICTMENT DOSSIER • แยกฟ้องร้อง/แจ้งความดำเนินคดีรายบุคคล (ISO/IEC 27037)</div>
        <h1 class="cover-h1" style="font-size:21px; margin-bottom:2px;">ผู้ถูกกล่าวหา/เป้าหมาย : {html.escape(person['name'])}</h1>
        <div class="cover-sub" style="margin-bottom:7px;">บทบาทในเครือข่าย: {html.escape(person['alias'])}</div>
        <table class="court-table" style="font-size:11.6px;">
          <tr>
            <th style="width:28%;">สถานะทางกฎหมาย</th>
            <td><strong>{html.escape(person['role'])}</strong></td>
          </tr>
          <tr>
            <th>บัญชี/พร้อมเพย์รับโอนเป้าหมาย</th>
            <td><code>{html.escape(person['target_account'])}</code></td>
          </tr>
          <tr>
            <th>ช่วงวันเวลาเกิดเหตุ &amp; จำนวนกระทง</th>
            <td><strong>{len(records)} กระทง</strong> (วันที่ {html.escape(dates_str)}) | เชื่อมโยงหมายพยานเดิม <strong>{html.escape(ex_list_str)}</strong></td>
          </tr>
          <tr>
            <th>ยอดความเสียหายเฉพาะบุคคล</th>
            <td><strong style="color:#b91c1c; font-size:13px;">{total_amt:,.2f} บาท</strong> (นับรวมเป็นส่วนหนึ่งของยอดรวมทั้งคดี 610,063.00 บ. โดยไม่ฟ้องเบิ้ลยอดซ้ำ)</td>
          </tr>
          <tr>
            <th>ผู้เสียหาย (โจทก์/ผู้ร้องทุกข์)</th>
            <td>สิบตรี ณัฐชัย รักษาวงษ์ (ผู้โอนเงินตามคำสั่งของ น.ส. จิณห์นิภา ประสาทเขตรการ ในห้องแชทไลน์)</td>
          </tr>
        </table>
      </div>

      <div class="sec-block">
        <div class="sec-head dark" style="padding:4px 9px; font-size:12.5px;"><span>๑. บัญชีรายการธุรกรรมเฉพาะ {html.escape(person['name'])}</span><span>{len(records)} กระทง</span></div>
        <div class="sec-content" style="padding:4px 8px; font-size:11px;">
          <table class="court-table">
            <thead><tr><th>หมายพยาน</th><th>วัน/เวลา</th><th style="text-align:right;">จำนวนเงิน</th><th>เส้นทางบัญชี</th><th>รหัสอ้างอิงสลิป</th><th>แหล่งแชท SOT</th></tr></thead>
            <tbody>{"".join(toc_rows)}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head" style="padding:4px 9px; font-size:12.5px;"><span>๒. ฐานความผิดบังคับใช้, คำขอท้ายคำฟ้อง และประเด็นหมายเรียก ปปง.</span><span>Indictment Formulation</span></div>
        <div class="sec-content" style="padding:6px 10px; font-size:11.4px; line-height:1.34;">
          <p style="margin:0 0 4px;"><strong>๑) ฐานความผิดทางอาญาและไซเบอร์:</strong> <strong style="color:#b91c1c;">[ป.อ.]</strong> ม.๓๔๑, ๓๔๒, ๓๔๓ (ฉ้อโกง/ปกติธุระ) ประกอบ ม.๘๓ (ตัวการร่วม) หรือ ม.๘๖ (ผู้สนับสนุน) และ ม.๙๑ | <strong style="color:#7c2d12;">[บัญชีม้า]</strong> พ.ร.ก. มาตรการป้องกันและปราบปรามอาชญากรรมทางเทคโนโลยี พ.ศ. ๒๕๖๖ ม.๙ | <strong style="color:#1d4ed8;">[ฟอกเงิน]</strong> พ.ร.บ. ป้องกันและปราบปรามการฟอกเงิน พ.ศ. ๒๕๔๒ ม.๓(๑๘), ๕, ๙, ๖๐ | <strong style="color:#92400e;">[กู้ยืมฯ]</strong> พ.ร.ก. กู้ยืมเงินที่เป็นการฉ้อโกงประชาชนฯ พ.ศ. ๒๕๒๗ ม.๔, ๕, ๑๒ (กรณีพฤติการณ์ระดมเงินปกติธุระ)</p>
          <p style="margin:0 0 4px;"><strong>๒) ฐานเรียกร้องทางแพ่ง:</strong> ป.พ.พ. ม.๔๒๐, ๔๓๘ (ร่วมรับผิดในมูลละเมิด) และ ม.๔๑๒ (ลาภมิควรได้ — เรียกคืนเงิน {total_amt:,.2f} บ. โดยตรงจากเจ้าของบัญชีผู้รับโอน) พร้อมดอกเบี้ยผิดนัดร้อยละ ๕ ต่อปี (ม.๒๒๔)</p>
          <p style="margin:0 0 4px;"><strong>๓) คำขอออกหมายเรียก &amp; อายัดทรัพย์ ปปง.:</strong> {html.escape(person['subpoena_bank'])}</p>
          <p style="margin:0 0 4px;"><strong>๔) พฤติการณ์มัดตัวเฉพาะราย:</strong> {html.escape(person['amlc_note'])}</p>
          <p style="margin:0;"><strong>๕) หมายเหตุสืบสวนเพิ่ม:</strong> {html.escape(person['extra_note'])}</p>
        </div>
      </div>
    </div>
    <div class="page-footer" style="margin-top:4px; padding-top:3px;">
      <span>สำนวนฟ้องร้องรายบุคคล {html.escape(person['code'])} ({html.escape(person['name'])}) — Clean Court Edition</span>
      <span>หน้า 1 / {total_pages}</span>
    </div>
  </section>

  {"".join(spread_sections)}
</body>
</html>"""

    with open(out_html, "w", encoding="utf-8") as f:
        f.write(full_html)

    # Verify image links
    html_txt = full_html
    imgs = re.findall(r'src="([^"]+)"', html_txt)
    missing = [x for x in imgs if not os.path.exists(os.path.join(OUT_ROOT, x))]

    # Export Chrome PDF
    cmd = [
        chrome_bin,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--user-data-dir={profile_dir}",
        f"--print-to-pdf={out_pdf}",
        Path(os.path.abspath(out_html)).as_uri(),
    ]
    subprocess.run(cmd, check=True)

    doc = fitz.open(out_pdf)
    pdf_pages = len(doc)
    type3 = [i + 1 for i in range(pdf_pages) if any(f[3] == "Type3" for f in doc[i].get_fonts())]
    doc.close()

    return {
        "code": person["code"],
        "name": person["name"],
        "slug": slug,
        "counts": len(records),
        "exhibits": ex_list_str,
        "amount": total_amt,
        "account": person["target_account"],
        "html": f"{slug}.html",
        "pdf": f"{slug}.pdf",
        "expected_pages": total_pages,
        "pdf_pages": pdf_pages,
        "size_kb": os.path.getsize(out_pdf) / 1024,
        "imgs_total": len(imgs),
        "imgs_missing": len(missing),
        "type3_pages": type3,
    }


def main():
    if os.path.exists(OUT_ROOT):
        shutil.rmtree(OUT_ROOT)
    os.makedirs(ASSETS_DIR, exist_ok=True)
    if os.path.exists(CSS_SRC):
        shutil.copy2(CSS_SRC, os.path.join(OUT_ROOT, "binder.css"))

    loaded = load_all_txs()
    chrome_bin = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_bin):
        chrome_bin = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    profile_dir = os.path.abspath(
        r"C:\Users\EVE\.gemini\antigravity\brain\a8d46c55-8003-4102-af1c-cc87e64360d7\scratch\chrome_v4_profile"
    )
    os.makedirs(profile_dir, exist_ok=True)

    summary = []
    for person in TARGETS:
        res = build_person_dossier(person, loaded, chrome_bin, profile_dir)
        summary.append(res)
        print(
            f"[{res['code']}] {res['name']} | counts={res['counts']} ({res['amount']:,.2f} THB) "
            f"| pages={res['pdf_pages']}/{res['expected_pages']} | size={res['size_kb']:.1f}KB "
            f"| imgs={res['imgs_total']} miss={res['imgs_missing']} | type3={res['type3_pages']}",
            flush=True,
        )

    # Build quick index HTML for all 9 individuals
    rows_html = "".join(
        f'<tr>'
        f'<td class="num-col"><strong>{html.escape(s["code"])}</strong></td>'
        f'<td><strong>{html.escape(s["name"])}</strong></td>'
        f'<td class="num-col">{html.escape(s["exhibits"])}</td>'
        f'<td class="num-col">{s["counts"]}</td>'
        f'<td class="amt-col">{s["amount"]:,.2f}</td>'
        f'<td><code>{html.escape(s["account"])}</code></td>'
        f'<td class="num-col">{s["pdf_pages"]} หน้า</td>'
        f'<td><a class="tb-btn" href="{html.escape(s["html"])}">เปิด HTML</a> <a class="tb-btn primary" href="{html.escape(s["pdf"])}" target="_blank">เปิด PDF</a></td>'
        f'</tr>'
        for s in summary
    )
    grand_cnt = sum(s["counts"] for s in summary)
    grand_amt = sum(s["amount"] for s in summary)

    index_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>สารบัญรวมสำนวนฟ้องร้องรายบุคคล (9 เป้าหมาย / 13 กระทง = 91,408.00 บ.)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <section class="a4-page" style="min-height:auto;">
    <div class="page-header">
      <div class="ph-left">สารบัญรวมสำนวนฟ้องร้องรายบุคคล (บัญชีตัวกลาง/เครือญาติ 9 ราย)</div>
      <div class="ph-right">13 กระทง | {grand_amt:,.2f} บาท</div>
    </div>
    <div class="page-body">
      <div class="sec-block">
        <div class="sec-head dark"><span>เล่มสำนวนแยก 9 บุคคล (พร้อมยื่นฟ้อง/ร้องทุกข์ และขอหมายเรียกธนาคารทันที)</span><span>INDIVIDUAL DOSSIERS</span></div>
        <div class="sec-content" style="padding:8px;">
          <table class="court-table" style="font-size:12px;">
            <thead><tr><th>รหัส</th><th>ชื่อ-นามสกุลผู้รับโอน</th><th>หมายพยานเดิม</th><th>กระทง</th><th style="text-align:right;">ยอดเงิน (บาท)</th><th>บัญชี/พร้อมเพย์เป้าหมาย</th><th>จำนวนหน้า</th><th>ไฟล์เอกสาร</th></tr></thead>
            <tbody>
              {rows_html}
              <tr style="background:#fef3c7; font-weight:700;">
                <td colspan="3">รวมทั้งหมด 9 บุคคลเป้าหมาย</td>
                <td class="num-col">{grand_cnt}</td>
                <td class="amt-col">{grand_amt:,.2f}</td>
                <td colspan="3">เชื่อมโยงเป็นส่วนหนึ่งของสำนวนหลัก น.ส. จิณห์นิภาฯ (จ.1–จ.114 = 610,063.00 บ.)</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </section>
</body>
</html>"""
    with open(os.path.join(OUT_ROOT, "INDEX_9_INDIVIDUALS.html"), "w", encoding="utf-8") as f:
        f.write(index_html)

    with open(os.path.join(OUT_ROOT, "INDIVIDUAL_DOSSIERS_SUMMARY.json"), "w", encoding="utf-8") as f:
        json.dump({"targets": summary, "grand_counts": grand_cnt, "grand_amount_thb": grand_amt}, f, ensure_ascii=False, indent=2)

    # Mirror to D:\Project\ชวกม.2\Knowledge\Individual_Dossiers and D:\Project\ชวกม.2\EDOK_NUI\INDIVIDUAL_DOSSIERS
    for dst in (MIRROR_KNOWLEDGE, MIRROR_EDOK):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(OUT_ROOT, dst)
    shutil.copy2("build_individual_binders.py", os.path.join(PROJECT_ROOT, "build_individual_binders.py"))
    print("Mirrored cleanly to Knowledge/Individual_Dossiers and EDOK_NUI/INDIVIDUAL_DOSSIERS!", flush=True)


if __name__ == "__main__":
    main()
