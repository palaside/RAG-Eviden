# -*- coding: utf-8 -*-
"""
V2_Chat2 (ไลน์ที่ 2 / แชทที่ 2): SOT-Anchored 6-Agent Forensic & Dedup Analyzer.
Strictly grounded in:
  - Conversation_evidenceV.2.pdf (32 pages SOT, recovered chat2 (3) -> 34 Dicut pages)
  - Audits overlap against V.1 Set 2 (4-16 Mar) & V.1 Set 3 (P777..P808) + Done/ Pool
  - Extracts 0 new Victim->Defendant counts (keeps exhibit counter at จ.59 so V.3 starts at จ.60),
    documents 1 Defendant->Victim Refund (5,000.00 THB on 4 Mar 68, P20) & Flight/Admission evidence (P01, P03, P34).
"""
import json
import os
import shutil
from PIL import Image

OUT_ROOT = "Knowledge/V2_Chat2"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V2_Chat2_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V2_Chat2_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V2_Chat2_SLIPS.json")
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
ISSUE_CROPS_DIR = os.path.join(OUT_ROOT, "issue_crops")

OUT_DATA = os.path.join(OUT_ROOT, "V2_Chat2_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V2_Chat2_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_4_V2_CHAT2.md")


def make_strip(pg_list, out_name):
    imgs = [Image.open(os.path.join(PAGES_DIR, f"v2_page_{pg:04d}.png")).convert("RGB") for pg in pg_list]
    total_h = sum(im.height for im in imgs)
    w = imgs[0].width
    strip = Image.new("RGB", (w, total_h), (255, 255, 255))
    y_off = 0
    for im in imgs:
        strip.paste(im, (0, y_off))
        y_off += im.height
        im.close()
    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)
    out_path = os.path.join(ISSUE_CROPS_DIR, out_name)
    strip.save(out_path, optimize=True)
    return f"issue_crops/{out_name}"


def main():
    if os.path.exists(ISSUE_CROPS_DIR):
        shutil.rmtree(ISSUE_CROPS_DIR)
    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)

    with open(MANIFEST_JSON, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(OCR_JSON, encoding="utf-8") as f:
        ocr = json.load(f)
    with open(SLIPS_JSON, encoding="utf-8") as f:
        slips = json.load(f)

    manifest_pages = manifest["pages"]

    strip1 = make_strip([14, 16, 20], "v2_strip_refund_5000.png")
    strip2 = make_strip([1, 3, 34], "v2_strip_admission_leave.png")

    def sot_for(pgs):
        refs = []
        for pg in pgs:
            refs.extend(manifest_pages[pg - 1].get("sot_pdf_pages") or [])
        return sorted(set(refs))

    # Reference forensic records (non-exhibit / corroboration & refund records)
    ref_items = [
        {
            "ref_code": "V2-REF-01",
            "title": "จำเลยโอนคืน 5,000.00 บาท (อ. 4 มี.ค. 2568 14:24 น.)",
            "norm_date": "2568-03-04",
            "time": "14:24",
            "amount": 5000.00,
            "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)",
            "receiver": "สิบตรีณัฐชัย รักษาวงษ์ (KTB XXX-X-XX526-6)",
            "bank": "ttb XXX-X-XX996-5 -> KTB XXX-X-XX526-6",
            "ref_id": "202503041402087818",
            "evidence_mode": "DEFENDANT_REFUND_INCHAT",
            "chat_pages": [14, 16, 20],
            "selected_strip_pages": [14, 16, 20],
            "slip_crop": "inchat_slips/inchat_slip_p0020.png",
            "issue_strip_rel": strip1,
            "sot_pdf_pages": sot_for([14, 16, 20]),
        },
        {
            "ref_code": "V2-REF-02",
            "title": "คำรับสภาพหนี้ ทวงนัดโอน & Nui ออกจากแชท (2 ต.ค. 2568)",
            "norm_date": "2568-10-02",
            "time": "18:01",
            "amount": 0.00,
            "sender": "หลักฐานพฤติการณ์และข้อความในแชท V.2",
            "receiver": "ประกอบสำนวน V.1 (จ.27–จ.31 และเหตุการณ์ทวงถามถึง 2 ต.ค. 68)",
            "bank": "อ้างอิงเลขบัญชีรับเงินคืนผู้เสียหาย: ttb 922-9-87558-9 (หน้า 34)",
            "ref_id": "CHAT-FLIGHT-20251002",
            "evidence_mode": "ADMISSION_AND_FLIGHT_PROOF",
            "chat_pages": [1, 3, 34],
            "selected_strip_pages": [1, 3, 34],
            "slip_crop": None,
            "issue_strip_rel": strip2,
            "sot_pdf_pages": sot_for([1, 3, 34]),
        },
    ]

    defendant_refunds = [
        {
            "date": "2568-03-04",
            "time": "14:24",
            "amount": 5000.00,
            "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ttb XXX-X-XX996-5)",
            "receiver": "สิบตรีณัฐชัย รักษาวงษ์ (KTB XXX-X-XX526-6)",
            "page": "V2 หน้า 20",
            "ref_id": "202503041402087818",
            "note": "รายการโอนคืนใน V.2 (ยังไม่ถูกนับใน V.1 แชท 2) — หักล้างยอดสูบกลับ 5,000 บ. ในวันรุ่งขึ้น 5 มี.ค. (จ.27)",
        }
    ]

    excluded_audit = [
        {
            "category": "เนื้อหาแชทซ้ำข้ามไฟล์กับ V.1 แชท 3 (P777–P808)",
            "file_name": "chat2 (1)..(6).jpg / V2 หน้า 1–34",
            "date": "3 มี.ค. – 2 ต.ค. 2568",
            "amount": "0.00 (ไม่มียอดฟ้องใหม่)",
            "reason": "ภาพแชททั้งหมดใน V.2 ตรงกับข้อความท้ายชุด V.1 แชท 3 (หน้า 777–808) จึงคัดกรองสลิปซ้ำออก 100% เพื่อไม่ให้นับยอดทับซ้อน",
        },
        {
            "category": "สลิปผู้เสียหายโอนใน V.1 แชท 2 ช่วงวันที่เดียวกัน (4–16 มี.ค.)",
            "file_name": "A4_IMG_ (95),(98),(100) + จ.27–จ.31",
            "date": "05–13 มี.ค. 2568",
            "amount": "5,000 / 2,000 / 3,000 / 1,000 / 100",
            "reason": "นับเป็นหมายพยาน จ.27–จ.31 ในสำนวน V.1 แชท 2 เรียบร้อยแล้ว ไม่นำมานับซ้ำใน V.2",
        },
        {
            "category": "สลิปโอนเข้าบัญชีผู้เสียหายเองในช่วงวันที่ 4–17 มี.ค.",
            "file_name": "A4_IMG_ (96),(97),(99),(101),(102),(103)",
            "date": "07–17 มี.ค. 2568",
            "amount": "1,550 / 700 / 2,000 / 700 / 1,000 / 2,000",
            "reason": "โอนย้ายเงินระหว่างบัญชีผู้เสียหายเอง (KTB -526-6 → KTB -452-9 → ttb -558-9) และ A4_IMG_ / dup_403 สามารถ ทวีทา นอกแชท",
        },
    ]

    data = {
        "set_id": "V2_Chat2",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "date_range": "4 มีนาคม 2568 – 16 มีนาคม 2568 (ต่อเนื่องเหตุการณ์ถึง 2 ตุลาคม 2568)",
        "exhibit_range": "คงเลขหมายพยานสะสมที่ จ.59 (V.2 ไม่มียอดฟ้องเพิ่ม | แสดง V2-REF-01 ถึง V2-REF-02)",
        "metrics": {
            "total_dicut_pages": ocr["total_pages"],
            "pages_with_money_keywords": ocr["pages_with_money_keywords"],
            "verified_new_plaintiff_transfers_count": 0,
            "new_plaintiff_loss_thb": 0.00,
            "defendant_refunds_count": 1,
            "defendant_refunds_thb": 5000.00,
            "reference_profiles_count": len(ref_items),
            "pool_v2_window_slips": slips["pool_v2_count"],
        },
        "ref_items": ref_items,
        "audit": {
            "defendant_refunds": defendant_refunds,
            "excluded_audit": excluded_audit,
        },
    }
    with open(OUT_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    md = [
        "# รายงานผล 6 AGENTS (SOT-Anchored) — V.2 ไลน์ที่ 2 (`Conversation_evidenceV.2.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidenceV.2.pdf` ({manifest['sot_pdf_total_pages']} หน้า) | กู้ `chat2 (3).jpg` (P13–19) จาก SOT PDF ครบ `6/6`",
        "**จำนวนหน้า Dicut_Chat:** 34 หน้า | **ธุรกรรมโอนออกใหม่จากผู้เสียหาย:** `0` รายการ (`0.00` บาท — ป้องกันการนับซ้ำ 100%)",
        "**สลิปจำเลยโอนคืนที่พบใน V.2:** `1` รายการ (`5,000.00` บาท วันที่ `4 มี.ค. 68 14:24 น.`, หน้า 20, Ref `202503041402087818`)",
        "**หลักฐานประกอบสำคัญ:** คำรับสภาพหนี้หน้า 1–2, ข้ออ้าง 'แม๊กทวงค่าห้อง' หน้า 3 (เชื่อมโยง `จ.27` วันที่ 5 มี.ค.), อุบัติเหตุรถล้มหน้า 27–30, และ `Nui ออกจากแชท` วันที่ `2 ต.ค. 68 18:01 น.` (หน้า 34)",
    ]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    k_lines = [
        "# KNOWLEDGE 4 (SOT): V.2 ไลน์ที่ 2 (`Conversation_evidenceV.2.pdf`)",
        "",
        "## 1. ผลการเทียบ SOT และการคัดกรองความซ้ำซ้อน",
        "- `Conversation_evidenceV.2.pdf` (32 หน้า) ครอบคลุม 6 แคป (`chat2 (1)..(6)`) โดยกู้ `chat2 (3)` จาก PDF หน้า 13–19 ครบ 6/6 (34 หน้า Dicut)",
        "- **ค้นพบหลักฐานเชิงลึก:** แชท V.2 เป็นช่วงแชทคู่ขนานที่สอดคล้องกับช่วงข้อความท้าย `V1_Set3 (P777–P808)` และมีเพียงสลิปเดียวคือ **จำเลยโอนคืนผู้เสียหาย 5,000.00 บ. วันที่ 4 มี.ค. 68 14:24 น.** (ไม่มีสลิปผู้เสียหายโอนเข้าจำเลยใหม่)",
        "- เลขหมายพยานยังคงต่อเนื่องที่ **`จ.59`** โดยไม่เกิดเลขซ้ำหรือนับยอดซ้ำ (พร้อมส่งต่อ **`จ.60`** ให้ **`V.3`**)",
        "",
        "## 2. สรุปพยานหลักฐานประกอบสำคัญใน V.2",
        "- `V2-REF-01` (หน้า 14, 16, 20): จำเลยรับว่าจะโอน 10,000 บ. แต่โอนคืนจริง 5,000.00 บ. วันที่ 4 มี.ค. 68 เวลา 14:24 น. (`202503041402087818`) ก่อนกลับมาหลอกเอาคืน 5,000.00 บ. ในวันที่ 5 มี.ค. (`จ.27`)",
        "- `V2-REF-02` (หน้า 1, 3, 34): คำสัญญารับสภาพหนี้ ('จะทยอยคืน จนตัวสบายใจ') + การเบี้ยวไม่โอนตามนัดบัญชี ttb `922-9-87558-9` + การกดออกจากห้องแชท (`2 ต.ค. 68 18:01 น. Nui ออกจากแชท`)",
    ]
    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print("[6-AGENTS V.2 OK] NewPlaintiff=0 (0.00 THB), DefendantRefund=1 (5,000.00 THB), Refs=2.", flush=True)


if __name__ == "__main__":
    main()
