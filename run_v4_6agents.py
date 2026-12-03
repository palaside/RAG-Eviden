# -*- coding: utf-8 -*-
"""
V4_Chat4 (แชทที่ 4): SOT-Anchored 6-Agent Forensic & Dedup Analyzer.
Strictly grounded in:
  - Conversation_evidenceV.4.pdf (7 pages SOT: P1-P4 content -> 3 seamless Dicut pages; P5-P7 blank pages)
  - Cross-audits against Chat 3 duplicate file LINE_capture_800685770.061982.jpg
  - Cross-audits Done/ Dec 68 (5 dup_EDOKORIGI slips) & Jinnipa_Report_Final.xlsx Dec 68 (2 x 50 THB rows)
  - Extracts 0 new Plaintiff->Defendant transfers (keeps exhibit counter locked at จ.114 across V.1+V.2+V.3+V.4).
"""
import json
import os
import shutil

OUT_ROOT = "Knowledge/V4_Chat4"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V4_Chat4_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V4_Chat4_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V4_Chat4_SLIPS.json")

OUT_DATA = os.path.join(OUT_ROOT, "V4_Chat4_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V4_Chat4_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_6_V4_CHAT4.md")


def load_vol_metrics():
    vols = [
        ("V.1 ชุดที่ 1", "Knowledge/V1_Set1_1-100/V1_Set1_1-100_6AGENTS_DATA.json", "จ.1–จ.20"),
        ("V.1 ชุดที่ 2", "Knowledge/V1_Set2_101-200/V1_Set2_101-200_6AGENTS_DATA.json", "จ.21–จ.36"),
        ("V.1 ชุดที่ 3", "Knowledge/V1_Set3_201-323/V1_Set3_201-323_6AGENTS_DATA.json", "จ.37–จ.59"),
        ("V.2 แชท 2", "Knowledge/V2_Chat2/V2_Chat2_6AGENTS_DATA.json", "0 ใหม่ (คง จ.59)"),
        ("V.3 แชท 3", "Knowledge/V3_Chat3/V3_Chat3_6AGENTS_DATA.json", "จ.60–จ.114"),
    ]
    rows = []
    tot_counts = 0
    tot_gross = 0.0
    tot_refund_cnt = 0
    tot_refund_amt = 0.0
    tot_dicut = 0
    for name, path, ex_lbl in vols:
        with open(path, encoding="utf-8") as f:
            m = json.load(f)["metrics"]
        cnt = m.get("verified_transactions_count", m.get("verified_new_plaintiff_transfers_count", 0))
        gross = m.get("net_loss_thb", m.get("new_plaintiff_loss_thb", 0.0))
        rcnt = m.get("defendant_refunds_count", 0)
        ramt = m.get("defendant_refunds_thb", 0.0)
        pgs = m.get("total_dicut_pages", 0)
        tot_counts += cnt
        tot_gross += gross
        tot_refund_cnt += rcnt
        tot_refund_amt += ramt
        tot_dicut += pgs
        rows.append({
            "volume": name,
            "exhibit_range": ex_lbl,
            "dicut_pages": pgs,
            "verified_counts": cnt,
            "gross_loss_thb": gross,
            "refund_counts": rcnt,
            "refund_thb": ramt,
        })
    return rows, tot_counts, tot_gross, tot_refund_cnt, tot_refund_amt, tot_dicut


def main():
    with open(MANIFEST_JSON, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(OCR_JSON, encoding="utf-8") as f:
        ocr = json.load(f)
    with open(SLIPS_JSON, encoding="utf-8") as f:
        slips = json.load(f)

    vol_rows, tot_counts, tot_gross, tot_refund_cnt, tot_refund_amt, tot_dicut_prev = load_vol_metrics()
    v4_dicut = ocr["total_pages"]
    grand_dicut = tot_dicut_prev + v4_dicut
    vol_rows.append({
        "volume": "V.4 แชท 4 (ชุดนี้)",
        "exhibit_range": "0 ใหม่ (คง จ.114)",
        "dicut_pages": v4_dicut,
        "verified_counts": 0,
        "gross_loss_thb": 0.00,
        "refund_counts": 0,
        "refund_thb": 0.00,
    })

    ref_items = [
        {
            "ref_code": "V4-REF-01",
            "title": "รับสภาพหนี้ '700,000' ยินยอมเซ็นสัญญาทางไปรษณีย์ & เสนอผ่อน 3,000/เดือน (16 ธ.ค. 68)",
            "norm_date": "2568-12-16",
            "time": "16:50–17:07",
            "amount": 0.00,
            "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (จำเลย) ↔ ส.ต. ณัฐชัย รักษาวงษ์ (โจทก์)",
            "receiver": "ประกอบสำนวนหลัก V.1–V.3 (ยอดสลิปยืนยัน จ.1–จ.114 = 610,063.00 บ. | โจทก์ทวงในแชท 700,000 บ.)",
            "bank": "ไม่มีการโอนผ่านธนาคารในห้อง V.4 (อ้างอิงเฉพาะเงื่อนไขผ่อน '11 กพ. กับ 26 กพ. ครั้งละ 1500')",
            "ref_id": "CHAT-V4-ADMISSION-25681216",
            "evidence_mode": "WRITTEN_DEBT_ADMISSION",
            "left_img_rel": "pages/v4_page_0001.png",
            "right_img_rel": "pages/v4_page_0002.png",
            "left_label": "V.4 หน้า 1 (16:50–16:53 น.: ยอมเซ็นสัญญา / งวด 3,000/เดือน)",
            "right_label": "V.4 หน้า 2 (16:53–17:09 น.: ไม่โต้แย้ง '700,000' / รายได้ 15,000)",
            "selected_strip_pages": [1, 2],
            "sot_pdf_pages": [1, 2],
        },
        {
            "ref_code": "V4-REF-02",
            "title": "ท้าทายให้ฟ้อง 'เดี๋ยวไปปรานอมในศาลเอา' & เจตนาบิดผันเป็นคดีแพ่ง (16 ธ.ค. 68)",
            "norm_date": "2568-12-16",
            "time": "17:08–17:12",
            "amount": 0.00,
            "sender": "น.ส. จิณห์นิภา ประสาทเขตรการ (ชื่อQuote 'กระทหรี่ขอทาน') ↔ ส.ต. ณัฐชัย รักษาวงษ์",
            "receiver": "หลักฐานพฤติการณ์หลังเกิดเหตุ (ป.อ. ม.341 + คัดค้านรอลงอาญา/ประกันตัว)",
            "bank": "ไม่มีการโอนเงิน — ปรากฏคำท้า 'ถ้าไม่พอใจอย่างไงก็ไปฟ้องกผ้ได้ / เดี๋ยวไปปรานอมในศาลเอา'",
            "ref_id": "CHAT-V4-TAUNT-25681216",
            "evidence_mode": "CIVIL_EVASION_TAUNT",
            "left_img_rel": "pages/v4_page_0002.png",
            "right_img_rel": "pages/v4_page_0003.png",
            "left_label": "V.4 หน้า 2 (17:08–17:09 น.: ปฏิเสธส่ง 5,000 บ./เดือน)",
            "right_label": "V.4 หน้า 3 (17:09–17:12 น.: ท้าให้ฟ้อง & Quote 'กระทหรี่ขอทาน')",
            "selected_strip_pages": [2, 3],
            "sot_pdf_pages": [2, 3, 4],
        },
    ]

    excluded_audit = [
        {
            "category": "หน้าขาวเปล่าท้ายไฟล์ SOT PDF (Blank Pages)",
            "file_name": "Conversation_evidenceV.4.pdf (หน้า 5–7)",
            "date": "-",
            "amount": "0.00",
            "reason": "ตรวจโครงสร้าง PDF พบหน้า 5, 6 และ 7 ไม่มีรูปภาพ (imgs=0) และไม่มีข้อความใดๆ (text='') จึงคัดออกคงเหลือเฉพาะหน้า 1–4 ที่มีภาพแชทจริง",
        },
        {
            "category": "ไฟล์ภาพแคปซ้ำข้ามโฟลเดอร์ (Cross-Folder Match)",
            "file_name": "แชทที่ 3/LINE_capture_800685770.061982.jpg",
            "date": "16 ธ.ค. 2568",
            "amount": "0.00",
            "reason": "ตรวจเทียบพิกเซลพบว่า LINE_capture ในโฟลเดอร์แชทที่ 3 ตรงกับหน้า 1–4 ของ Conversation_evidenceV.4.pdf (score >= 0.956) และถูกตัดออกจากการนับใน V.3 แล้ว",
        },
        {
            "category": "สลิปนอกแชทในคลัง Done/ เดือน ธ.ค. 68 (5 ไฟล์)",
            "file_name": "dup_EDOKORIGI (226),(228),(232),(234),(236).jpeg",
            "date": "15–18 ธ.ค. 2568",
            "amount": "200 / 80 / 500 / 100 / G-Wallet",
            "reason": "เป็นการโอนระหว่างบัญชีโจทก์เอง (ttb→KTB 200 และ 100 บ.), โอนให้นายเตี้ย 80 บ., น.ส.ชนัญชิดามนต์ 500 บ. และเติม G-Wallet ไม่เกี่ยวข้องกับจำเลยและไม่ปรากฏใน V.4",
        },
        {
            "category": "แถว Excel เดือน ธ.ค. 68 นอกบริบทแชท (2 แถว)",
            "file_name": "dup_EDOKORIGI (92),(112).jpeg ใน Jinnipa_Report_Final.xlsx",
            "date": "16 และ 23 ธ.ค. 2568",
            "amount": "50.00 / 50.00",
            "reason": "ไม่ปรากฏบริบทการสั่งโอนหรือสลิปในห้องแชท V.4 (Conversation_evidenceV.4.pdf) จึงไม่นำมานับรวมเป็นยอดฟ้อง 100%",
        },
    ]

    data = {
        "set_id": "V4_Chat4",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "sot_content_pages": manifest["content_pages_extracted"],
        "sot_blank_pages": manifest["blank_pages_skipped"],
        "date_range": "อ. 16 ธันวาคม 2568 เวลา 16:50 – 17:12 น.",
        "exhibit_range": "คงเลขหมายพยานสะสมที่ จ.114 (V.4 ไม่มียอดฟ้องเพิ่ม | แสดง V4-REF-01 ถึง V4-REF-02)",
        "metrics": {
            "total_dicut_pages": v4_dicut,
            "pages_with_money_keywords": ocr["pages_with_money_keywords"],
            "verified_new_plaintiff_transfers_count": 0,
            "new_plaintiff_loss_thb": 0.00,
            "defendant_refunds_count": 0,
            "defendant_refunds_thb": 0.00,
            "reference_profiles_count": len(ref_items),
            "done_dec68_checked_excluded": slips["done_pool_dec68_count"],
            "xlsx_dec68_checked_excluded": slips["xlsx_dec68_count"],
        },
        "cumulative_4vol": {
            "volumes": vol_rows,
            "total_dicut_pages": grand_dicut,
            "total_verified_counts": tot_counts,
            "total_gross_loss_thb": tot_gross,
            "total_refund_counts": tot_refund_cnt,
            "total_refund_thb": tot_refund_amt,
            "net_after_refunds_thb": tot_gross - tot_refund_amt,
            "plaintiff_stated_debt_in_v4_thb": 700000.00,
        },
        "ref_items": ref_items,
        "audit": {
            "excluded_audit": excluded_audit,
        },
    }
    with open(OUT_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    md = [
        "# รายงานผล 6 AGENTS (SOT-Anchored) — V.4 แชทที่ 4 (`Conversation_evidenceV.4.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidenceV.4.pdf` ({manifest['sot_pdf_total_pages']} หน้า: หน้า 1–4 มีภาพแชท, หน้า 5–7 เป็นหน้าขาวเปล่า)",
        f"**จำนวนหน้า Dicut_Chat (ต่อภาพไร้รอยต่อ):** {v4_dicut} หน้า (`16 ธันวาคม 2568 16:50–17:12 น.`)",
        "**ธุรกรรมโอนออกใหม่จากผู้เสียหาย / จำเลยโอนคืนใน V.4:** `0` รายการ (`0.00` บาท — คงยอดหมายพยานสะสมตลอดคดี `จ.1–จ.114` = `610,063.00` บาท, โอนคืนสะสม `15` รายการ `32,410.00` บาท, สุทธิคงเหลือ `577,653.00` บาท)",
        "**หลักฐานสำคัญระดับ Smoking Gun:**",
        "- `V4-REF-01`: จำเลยสั่งให้โจทก์ 'ใส่ยอดมาให้เรียบร้อย / ส่งมาจะเซ็นให้ / ไม่สะดวกเจอ' และไม่โต้แย้งเมื่อโจทก์ระบุยอดรวม `'700,000 ส่งเดือนละ 3000'`",
        "- `V4-REF-02`: จำเลยท้าทายให้ไปฟ้อง `'ถ้าไม่พอใจอย่างไงก็ไปฟ้องกผ้ได้ / เดี๋ยวไปปรานอมในศาลเอา / แจ้งมาเพื่อบอกเท่านั้น'`",
    ]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    k_lines = [
        "# KNOWLEDGE 6 (SOT): V.4 แชทที่ 4 (`Conversation_evidenceV.4.pdf`)",
        "",
        "## 1. แหล่งความจริงสูงสุด (SOT) และการคัดแยกหน้าขาว",
        f"- **ไฟล์ SOT:** `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 4/Conversation_evidenceV.4.pdf` (7 หน้า: P1–P4 ภาพแชทวันที่ `16 ธ.ค. 2568`, P5–P7 หน้าขาวเปล่า)",
        f"- **ต่อภาพและหั่น Dicut_Chat:** ตัดส่วนซ้อนทับ `78 / 394 / 672 px` ออก ได้หน้าแชทต่อเนื่องสะอาดสมบูรณ์ **{v4_dicut} หน้า** (`v4_page_0001..0003.png`)",
        "- **ผลการตรวจซ้ำข้ามคลัง:** ภาพ P1–P4 ตรงกับ `LINE_capture_800685770.061982.jpg` ในโฟลเดอร์ `แชทที่ 3` (ซึ่งคัดแยกไว้แล้วใน V.3) และสลิปเดือน ธ.ค. 68 ในคลัง `Done/` (`5` ไฟล์ `dup_EDOKORIGI`) และ `Jinnipa_Report_Final.xlsx` (`2` แถว) ล้วนเป็นรายการนอกแชท/โอนบัญชีตัวเอง ไม่เกี่ยวพันกับห้อง V.4",
        "",
        "## 2. สรุปพยานหลักฐานสำคัญแห่งชุด V.4 (0 กระทงโอนใหม่ — หลักฐานรับสภาพหนี้ & เจตนาหลบเลี่ยงคดี)",
        "- **`V4-REF-01` (หน้า 1–2 | 16:50–17:07 น.):** จำเลยปฏิเสธพบหน้า ('ไม่สะดวกเจอ') แต่ขอส่งที่อยู่ให้เซ็นสัญญา ('ส่งมาจะเซ็นให้ / ใส่ยอดมาให้เรียบร้อย') เสนอจ่ายเดือนละ 3,000 บ. (วันที่ 11 และ 26 ครั้งละ 1,500 เริ่ม ก.พ.) และไม่ปฏิเสธตัวเลข **'700,000'** ที่โจทก์ทวง",
        "- **`V4-REF-02` (หน้า 2–3 | 17:08–17:12 น.):** จำเลยอ้างรายได้ 15,000 บ. ใช้กินเบรกวันละ 200 (เดือนละ 6,000) ก่อนท้าทายโจทก์ว่า **'ถ้าไม่พอใจอย่างไงก็ไปฟ้องกผ้ได้ / เดี๋ยวไปปรานอมในศาลเอา / แจ้งมาเพื่อบอกเท่านั้น'**",
        "",
        "## 3. สรุปยอดรวมสะสมทั้ง 4 ชุด (`V.1 + V.2 + V.3 + V.4` | สมบูรณ์ 100%)",
        f"- **หน้าแชท Dicut_Chat รวมทั้ง 4 ชุด:** `{grand_dicut:,} หน้า` (V.1: 2,072 + V.2: 34 + V.3: 521 + V.4: {v4_dicut})",
        f"- **หมายพยานสลิปโอนออกของโจทก์ที่ยืนยัน 100% (`จ.1–จ.114`):** `{tot_counts} กระทง` ยอดโอนรวม **{tot_gross:,.2f} บาท**",
        f"- **สลิปจำเลยโอนคืนในแชท (แสดงสุจริตในภาคผนวก):** `{tot_refund_cnt} รายการ` ยอดรวม **{tot_refund_amt:,.2f} บาท**",
        f"- **ยอดความเสียหายสุทธิหลังหักโอนคืน (ตามสลิปแชท V1–V4):** **{tot_gross - tot_refund_amt:,.2f} บาท** (หมายเหตุ: ยอดรวมที่โจทก์ทวงถามจำเลยในแชท V.4 คือ 700,000 บาท)",
    ]
    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print(
        f"[6-AGENTS V.4 OK] Pages={v4_dicut}, Cumulative จ.1–จ.{tot_counts}={tot_gross:,.2f} THB, NetAfterRefund={tot_gross - tot_refund_amt:,.2f} THB.",
        flush=True,
    )


if __name__ == "__main__":
    main()
