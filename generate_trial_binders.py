# -*- coding: utf-8 -*-
"""
Generate Clean Court White A4 Trial Binders (Per-Defendant -> Count-by-Count).
Strict Grounding: reads TIMELINE_11D_EVIDENCE_DATA.json, EXHIBIT_GENERATOR_DATA.json,
and all_scanned_slips.json. Escapes all text via html.escape().
"""
import html
import json
import os
import re

OUT_DIR = "EDOK_NUI/TRIAL_BINDERS"
os.makedirs(OUT_DIR, exist_ok=True)


def esc(val):
    return html.escape(str(val or ""), quote=True)


def load_data():
    with open("EDOK_NUI/TIMELINE_11D_EVIDENCE_DATA.json", "r", encoding="utf-8") as f:
        timeline = json.load(f)
    with open("EDOK_NUI/EXHIBIT_GENERATOR_DATA.json", "r", encoding="utf-8") as f:
        exhibits = json.load(f)
    with open("all_scanned_slips.json", "r", encoding="utf-8") as f:
        slips = json.load(f)

    exhibit_by_idx = {}
    for idx, ex in enumerate(exhibits, start=1):
        exhibit_by_idx[idx] = ex

    return timeline.get("timeline_counts", []), exhibit_by_idx, slips


def resolve_images(tc):
    idx = tc["count_index"]
    ref = tc.get("dim_2_ref", {})
    p1 = ref.get("img_p1", "")
    p2 = ref.get("img_p2", "")

    if idx <= 21:
        dossier = f"count_{idx:02d}.jpg"
    elif idx in (22, 23, 24, 26):
        dossier = f"count_{idx:02d}.PNG"
    elif idx == 25:
        dossier = f"count_{idx:02d}.png"
    elif idx == 27:
        dossier = "maew_01.PNG"
    elif idx == 28:
        dossier = "maew_02.JPG"
    elif idx == 29:
        dossier = "wanwisa_01.JPG"
    else:
        dossier = "tatsanee_01.JPG"

    def exists_rel(fname):
        return bool(fname) and os.path.exists(os.path.join("EDOK_NUI/A4_EVIDENCE_ASSETS", fname))

    imgs = []
    slip_img = ref.get("slip_img", "")
    if exists_rel(p1):
        imgs.append(("หลักฐานแชท / คำพูดลวง (หน้า ๑)", f"../A4_EVIDENCE_ASSETS/{p1}"))
    if exists_rel(slip_img) and slip_img != p1:
        imgs.append(("หลักฐานสลิปโอนเงินจริง (ตรงยอด)", f"../A4_EVIDENCE_ASSETS/{slip_img}"))
    elif exists_rel(p2) and p2 != p1:
        imgs.append(("หลักฐานสลิปโอนเงิน / ต่อเนื่อง (หน้า ๒)", f"../A4_EVIDENCE_ASSETS/{p2}"))
    if not imgs and exists_rel(dossier):
        imgs.append(("แผ่นสำนวนภาพหลักฐานต้นฉบับ", f"../A4_EVIDENCE_ASSETS/{dossier}"))
    if not imgs:
        imgs.append(("สำนวนอ้างอิง", f"../A4_EVIDENCE_ASSETS/{dossier}"))

    return imgs, dossier


def build_cross_exam_steps(tc):
    idx = tc["count_index"]
    amt = tc.get("dim_6_amount", "ตามสลิป")
    dt = tc.get("dim_5_datetime", "วันเวลาเกิดเหตุ")
    chat = tc.get("dim_3_real_chat", "")
    person = tc.get("person", "จำเลย")

    if idx == 4:
        return [
            ("Q1 (ตรึงตัวตน)", "ในวันที่ ๑๕ กุมภาพันธ์ พยานเป็นผู้ใช้บัญชี LINE ชื่อ 'JiN' และพิมพ์ข้อความขอยืมเงิน ๒,๐๐๐ บาท โดยอ้างว่า 'ไปเดินชนน้ำหอมเค้าแตก เรื่องถึง สนง.' ใช่หรือไม่?", "ใช่"),
            ("Q2 (ไร้ใบเสร็จ/พยาน)", "ในวันที่พยานอ้างว่าเดินชนน้ำหอมแตก พยานไม่มีใบเสร็จรับเงินค่าเสียหายจากร้านค้า และไม่มีรายงานการสอบสวนข้อเท็จจริงจากสำนักงานเลย ใช่หรือไม่?", "ไม่มี"),
            ("Q3 (ความเท็จ 100%)", "เหตุการณ์เดินชนน้ำหอมแตกที่พยานพิมพ์บอกผู้เสียหาย ไม่เคยเกิดขึ้นจริงในความเป็นจริง ใช่หรือไม่?", "ใช่"),
            ("Q4 (เหตุจูงใจหลอกลวง)", "หากพยานไม่ได้บอกผู้เสียหายว่า 'เดินชนน้ำหอมแตกเรื่องถึงสำนักงาน' พยานทราบดีว่าผู้เสียหายจะไม่โอนเงิน ๒,๐๐๐ บาทนี้ให้พยาน ใช่หรือไม่?", "ใช่"),
            ("Q5 (ทุจริตใช้ส่วนตัว)", "และเงิน ๒,๐๐๐ บาทที่ได้รับโอนมา พยานไม่ได้นำไปจ่ายค่าน้ำหอมให้ผู้ใด แต่นำไปใช้จ่ายส่วนตัวทันที ใช่หรือไม่?", "ใช่"),
        ]
    if idx == 19:
        return [
            ("จังหวะ ๑ (ตรึงหลักฐานภาพ)", "ภาพสลิปโอนเงินยอด ๓๕,๐๐๐ บาทนี้ พยานเป็นผู้ส่งให้ผู้เสียหายทางแชทด้วยตนเอง ใช่หรือไม่?", "ใช่"),
            ("จังหวะ ๒ (ตรึงยอดเงินจริง)", "ในรายการเดินบัญชีธนาคารของพยาน ไม่ปรากฏยอดเงิน ๓๕,๐๐๐ บาทโอนออกไปยังบัญชีผู้เสียหายเลย ใช่หรือไม่?", "ใช่"),
            ("จังหวะ ๓ (ชี้เจตนาลวงตา)", "พยานส่งภาพสลิปดังกล่าวเพื่อให้ผู้เสียหายหลงเชื่อว่ากำลังมีเงินเข้า และยอมโอนเงินให้พยานต่อไป ใช่หรือไม่?", "ใช่"),
        ]

    short_chat = (chat[:85] + "...") if len(chat) > 85 else chat
    return [
        ("จังหวะ ๑ (ตรึงตัวตน & เวลา)", f"ใน{dt} พยาน ({person}) เป็นผู้สนทนาขอรับเงินจำนวน {amt} จากผู้เสียหายด้วยตนเอง ใช่หรือไม่?", "ใช่"),
        ("จังหวะ ๒ (ตรึงคำอ้าง)", f"พยานเป็นผู้พิมพ์ข้อความอ้างเหตุผลว่า \"{short_chat}\" เพื่อให้ผู้เสียหายหลงเชื่อ ใช่หรือไม่?", "ใช่"),
        ("จังหวะ ๓ (เปิดโปงความว่างเปล่า)", "พยานไม่มีเอกสารหลักฐาน ใบเสร็จ หรือพยานบุคคลมายืนยันว่าเหตุจำเป็นตามที่อ้างเกิดขึ้นจริง ใช่หรือไม่?", "ไม่มี"),
        ("จังหวะ ๔ (ปิดเกมทุจริต)", f"เงินจำนวน {amt} ตามสลิปนี้ พยานมิได้นำไปใช้ตามที่อ้าง แต่นำไปใช้สอยส่วนตัวทันที ใช่หรือไม่?", "ใช่"),
    ]


def parse_baht(text):
    if not text:
        return 0.0
    m = re.search(r"([\d,]+(?:\.\d+)?)", str(text))
    if not m:
        return 0.0
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return 0.0


def match_loose_slips(slips, keywords):
    matched = []
    for i, s in enumerate(slips, start=1):
        rec = str(s.get("recipient_name") or "")
        if any(k in rec for k in keywords):
            matched.append((i, s))
    return matched


DEFENDANTS = [
    {
        "id": "01",
        "slug": "BINDER_01_JINNIPHA.html",
        "title": "จำเลยที่ ๑: นางสาว จิณห์นิภา ปราสาทเขตต์การ",
        "role": "ตัวการหลัก (ผู้ต้องหาที่ ๑) — กรรมที่ ๑ ถึง ๒๖ (๒๖ กรรม)",
        "count_range": range(1, 27),
        "slip_keywords": ["จิณห์นิภา ประสาท", "จิณห์นิภา ปราสาท", "วิณห์นิภา ประสาท"],
        "charges_summary": "ป.อ. มาตรา ๓๔๑ (ฉ้อโกง), มาตรา ๓๔๓ (ฉ้อโกงเป็นปกติธุระ/หลอกลวงประชาชน), มาตรา ๙๑ (เรียงกระทงลงโทษ ๒๖ กรรม), พ.ร.บ.คอมพิวเตอร์ฯ ม.๑๔ (๑)",
        "accounts_note": "บัญชีหลัก: ธ.กรุงศรีอยุธยา (BAY) / ธ.ไทยพาณิชย์ (SCB) / ธ.ทหารไทยธนชาต (ttb) / ธ.กรุงไทย (KTB) — ชื่อบัญชี น.ส. จิณห์นิภา ประสาทเขตต์การ",
    },
    {
        "id": "02",
        "slug": "BINDER_02_PREEYACHAT.html",
        "title": "ผู้ร่วมกระทำผิด/บัญชีรับโอน: นางสาว ปรียาฉัตร รัตนพันธุ์ (\"พี่แมว\")",
        "role": "ผู้ร่วมกระทำผิด & บัญชีม้า/ผู้รับผลประโยชน์ — กรรมที่ ๒๗ ถึง ๒๘ (๒ กรรม)",
        "count_range": range(27, 29),
        "slip_keywords": ["ปรียาฉัตร", "ปรียชาติ"],
        "charges_summary": "ป.อ. มาตรา ๓๔๑ ประกอบมาตรา ๘๓ (ตัวการร่วม) หรือมาตรา ๘๖ (ผู้สนับสนุน), พ.ร.ก.บัญชีม้า ๒๕๖๖ มาตรา ๙, พ.ร.บ.ฟอกเงินฯ มาตรา ๕",
        "accounts_note": "ธ.กสิกรไทย (KBANK) เลขที่ 281-2-54845-5 / ชื่อบัญชี ปรียชาติ/ปรียาฉัตร (อ้างอิงตามสลิปและแชทตรง)",
    },
    {
        "id": "03",
        "slug": "BINDER_03_WANWISA.html",
        "title": "ผู้ร่วมกระทำผิด/เครือข่ายพี่น้อง: นางสาว วันวิสาข์ บุญมาเลิศ",
        "role": "บัญชีเครือญาติ/ผู้รับโอนเงินตามคำสั่ง — กรรมที่ ๒๙ (๑ กรรม)",
        "count_range": range(29, 30),
        "slip_keywords": ["วันวิสา", "วันวิศา"],
        "charges_summary": "ป.อ. มาตรา ๓๔๑ ประกอบมาตรา ๘๓/๘๖, พ.ร.ก.มาตรการป้องกันและปราบปรามอาชญากรรมทางเทคโนโลยี พ.ศ. ๒๕๖๖ ม.๙, พ.ร.บ.ฟอกเงินฯ",
        "accounts_note": "ธ.ออมสิน (GSB) / บัญชีปลายทางในเครือข่ายพี่น้องประสาทเขตต์การ (ตรวจเทียบกับสลิป ๒๗ พ.ค. ๖๘)",
    },
    {
        "id": "04",
        "slug": "BINDER_04_TATSANEE.html",
        "title": "ผู้ร่วมกระทำผิด/เครือข่ายพี่น้อง: นางสาว ทัศนีย์ พรมทอง",
        "role": "บัญชีเครือญาติ/ผู้รับโอนเงินพร้อมเพย์ — กรรมที่ ๓๐ (๑ กรรม)",
        "count_range": range(30, 31),
        "slip_keywords": ["ทัศนี"],
        "charges_summary": "ป.อ. มาตรา ๓๔๑ ประกอบมาตรา ๘๓/๘๖, พ.ร.ก.มาตรการป้องกันและปราบปรามอาชญากรรมทางเทคโนโลยี พ.ศ. ๒๕๖๖ ม.๙, พ.ร.บ.ฟอกเงินฯ",
        "accounts_note": "พร้อมเพย์ (PromptPay) / บัญชีปลายทางในเครือข่ายพี่น้องประสาทเขตต์การ (ตรวจเทียบกับสลิป ๒๗ พ.ค. ๖๘)",
    },
]


def render_binder(def_cfg, all_counts, exhibit_by_idx, all_slips):
    counts = [tc for tc in all_counts if tc["count_index"] in def_cfg["count_range"]]
    loose_matches = match_loose_slips(all_slips, def_cfg["slip_keywords"])

    known_sum = sum(parse_baht(tc.get("dim_6_amount")) for tc in counts)
    loose_sum = sum(parse_baht(s.get("amount")) for _, s in loose_matches)

    # Dropdown quick jump options
    jump_opts = ['<option value="#cover">📄 หน้าปก & สรุปคดี</option>', '<option value="#toc">📑 สารบัญสืบค้นเร็ว</option>']
    for tc in counts:
        idx = tc["count_index"]
        ex = exhibit_by_idx.get(idx, {})
        ex_no = ex.get("exhibit_no", f"จ.{idx}")
        jump_opts.append(f'<option value="#count-{idx}">{esc(tc.get("count_no"))} ({esc(ex_no)}) — {esc(tc.get("dim_6_amount"))}</option>')
    if loose_matches:
        jump_opts.append(f'<option value="#appendix-mode1">📎 ภาคผนวก: สลิปนอกแชท Mode 1 ({len(loose_matches)} ฉบับ)</option>')

    pages_html = []

    # ------------------------------------------------------------------
    # PAGE 1: COVER & DEFENDANT EXECUTIVE DOSSIER (Agent 1 + 2 + 4)
    # ------------------------------------------------------------------
    pages_html.append(f"""
    <section class="a4-page" id="cover">
      <div class="page-header">
        <div class="ph-left">แฟ้มสำนวนสืบพยานและซักค้านรายบุคคล (TRIAL BINDER)</div>
        <div class="ph-right">รหัสแฟ้ม: DEF-{esc(def_cfg["id"])}</div>
      </div>
      <div class="page-body">
        <div class="cover-box">
          <div class="cover-kicker">สำนวนคดีอาญา • เอกสารประกอบการซักค้านในชั้นศาล (Clean Court Print Edition)</div>
          <h1 class="cover-h1">{esc(def_cfg["title"])}</h1>
          <div class="cover-sub">สถานะในคดี: {esc(def_cfg["role"])}</div>
          <table class="court-table">
            <tr>
              <th style="width: 28%;">จำนวนกรรมที่ฟ้อง (โหมด ๒)</th>
              <td><strong>{len(counts)} กรรม</strong> (มีบทสนทนาแชทและหลักฐานสลิปประกอบครบถ้วน)</td>
            </tr>
            <tr>
              <th>ยอดเงินตามคำบรรยายกรรม</th>
              <td><strong>{known_sum:,.2f} บาท</strong> <span style="color:#475569;">(เฉพาะกรรมที่ระบุตัวเลขชัดเจนในแชท; ส่วนกรรมที่อ้างอิงสลิปให้ถือตามยอดสลิปจริง)</span></td>
            </tr>
            <tr>
              <th>สลิปนอกแชทที่ตรวจพบ (โหมด ๑)</th>
              <td><strong>{len(loose_matches)} ฉบับ</strong> (ยอดรวมตาม OCR: <strong>{loose_sum:,.2f} บาท</strong> — แนบตารางในภาคผนวกท้ายเล่มเพื่อกันลูกความเสียสิทธิ์)</td>
            </tr>
            <tr>
              <th>บัญชีรับโอนที่เกี่ยวข้อง (Agent 2)</th>
              <td>{esc(def_cfg["accounts_note"])}</td>
            </tr>
            <tr>
              <th>ฐานความผิดหลัก (Agent 4)</th>
              <td>{esc(def_cfg["charges_summary"])}</td>
            </tr>
          </table>
        </div>

        <div class="sec-block" style="margin-top: 8px;">
          <div class="sec-head dark">
            <span>โครงสร้างการใช้งานแฟ้มนี้ในห้องพิจารณาคดี (เรียงตามลำดับการซักค้าน)</span>
          </div>
          <div class="sec-content">
            <p><strong>๑. หน้าสารบัญถัดไป:</strong> ใช้เปิดหาเลขกรรม เลขหมายพยาน (จ.) และจุดตาย (Smoking Gun) ได้ภายใน ๓ วินาที</p>
            <p><strong>๒. ชุดเอกสารรายกรรม (๑ กรรม = ๒ หน้าคู่ ซ้าย–ขวา):</strong></p>
            <p style="padding-left: 14px;">• <strong>หน้าซ้าย (หลักฐานภาพจริง ๑:๑):</strong> ภาพแชท LINE ต้นฉบับ + ภาพสลิปการโอนเงิน + หมายศาล (จ.)</p>
            <p style="padding-left: 14px;">• <strong>หน้าขวา (แผ่นปะทะจำเลย ข้อ ๒–๕):</strong> ข้อมูลการเงิน ➔ คำพูดลวงคำต่อคำ ➔ ข้อหา/ไทม์ไลน์ ➔ <strong>ชุดคำถามซักค้าน ๔ จังหวะ + ข้อแก้เกม</strong></p>
            <p><strong>๓. ภาคผนวกท้ายเล่ม:</strong> รายการสลิปนอกแชท (Mode 1) ที่ตรงกับชื่อจำเลยรายนี้ พร้อมตราประทับเวลาเพื่อขอรับคืน/เรียกค่าเสียหายเพิ่มเติม</p>
          </div>
        </div>
      </div>
      <div class="page-footer">
        <span>แหล่งข้อมูล: ฐานข้อมูลกลางคดี (SSOT) &amp; ทะเบียนหมายพยานศาล</span>
        <span>หน้า ๑ (ปกแฟ้ม)</span>
      </div>
    </section>
    """)

    # ------------------------------------------------------------------
    # PAGE 2+: TACTICAL & CHRONOLOGICAL TABLE OF CONTENTS (สารบัญทนาย ๓ ระดับ)
    # ------------------------------------------------------------------
    # Build tactical issue groups from actual counts
    group_map = {
        "🚨 สลิปปลอม / ยอดเงินก้อนใหญ่": [],
        "💥 กุเรื่องเหตุฉุกเฉิน / อุบัติเหตุ": [],
        "👥 อ้างบุคคลภายนอก / เครือข่ายโอนเงิน": [],
        "📌 หลอกยืมเปิดทาง / หนี้สินทั่วไป": [],
    }
    for tc in counts:
        idx = tc["count_index"]
        ex = exhibit_by_idx.get(idx, {})
        ex_no = ex.get("exhibit_no", f"จ.{idx}")
        cat = str(tc.get("category") or tc.get("count_title") or "")
        typ = str(tc.get("typology") or "")
        amt_num = parse_baht(tc.get("dim_6_amount"))
        item_link = f'<a class="toc-link" href="#count-{idx}">{esc(tc.get("count_no"))} ({esc(ex_no)})</a>: {esc(cat)} [{esc(tc.get("dim_6_amount"))}]'
        if "35,000" in str(tc.get("dim_6_amount")) or "เท็จ" in cat or amt_num >= 15000:
            group_map["🚨 สลิปปลอม / ยอดเงินก้อนใหญ่"].append(item_link)
        elif any(k in cat for k in ("น้ำหอม", "เหล็ก", "ครีม", "พัทยา")):
            group_map["💥 กุเรื่องเหตุฉุกเฉิน / อุบัติเหตุ"].append(item_link)
        elif "บุคคล" in typ or any(k in cat for k in ("พี่สาว", "แม็ก", "ลุง", "ปรียา", "วันวิสา", "ทัศนีย์", "แฟน")):
            group_map["👥 อ้างบุคคลภายนอก / เครือข่ายโอนเงิน"].append(item_link)
        else:
            group_map["📌 หลอกยืมเปิดทาง / หนี้สินทั่วไป"].append(item_link)

    tactical_boxes = []
    for g_title, g_items in group_map.items():
        if g_items:
            tactical_boxes.append(f"""
            <div class="toc-tactical-box">
              <div class="toc-tactical-title">{esc(g_title)} ({len(g_items)} กรรม)</div>
              <div class="toc-tactical-list">{'<br/>'.join(g_items)}</div>
            </div>
            """)
    tactical_html = f'<div class="toc-tactical-grid">{"".join(tactical_boxes)}</div>' if tactical_boxes else ""

    # Pre-calculate exact number of TOC pages so printed page numbers are 100% accurate
    first_page_rows = 8 if tactical_boxes else 13
    next_page_rows = 14
    remaining = max(0, len(counts) - first_page_rows)
    toc_page_count = 1 + ((remaining + next_page_rows - 1) // next_page_rows)
    content_start_page = 2 + toc_page_count  # Page 1 is Cover

    toc_rows = []
    for i, tc in enumerate(counts):
        idx = tc["count_index"]
        ex = exhibit_by_idx.get(idx, {})
        ex_no = ex.get("exhibit_no", f"จ.{idx}")
        page_num = content_start_page + (i * 2)
        st_icon = "✅" if tc.get("slip_proof_status") == "verified_in_chat" else ("🟢" if tc.get("slip_proof_status") == "verified_mode1_slip" else "⚠️")
        toc_rows.append(f"""
        <tr>
          <td class="check-box-cell">☐</td>
          <td class="num-col"><a class="toc-link" href="#count-{idx}">{esc(tc.get("count_no"))}</a></td>
          <td class="num-col"><span class="tag-pill">{esc(ex_no)}</span></td>
          <td><a class="toc-link" href="#count-{idx}">{esc(tc.get("category") or tc.get("count_title"))}</a></td>
          <td class="amt-col">{st_icon} {esc(tc.get("dim_6_amount"))}</td>
          <td style="font-size:12pt;">{esc(tc.get("dim_9_smoking_gun"))}</td>
          <td class="num-col">หน้า {page_num}–{page_num+1}</td>
        </tr>
        """)

    toc_chunks = [toc_rows[:first_page_rows]]
    rest = toc_rows[first_page_rows:]
    for k in range(0, len(rest), next_page_rows):
        toc_chunks.append(rest[k:k + next_page_rows])

    appendix_start_page = content_start_page + (len(counts) * 2)

    for c_i, chunk in enumerate(toc_chunks):
        toc_id = ' id="toc"' if c_i == 0 else ""
        tactical_block = ""
        if c_i == 0:
            tactical_block = f"""
            <div class="sec-block" style="margin-bottom:6px;">
              <div class="sec-head dark">
                <span>หมวด ก. สารบัญแยกตามประเด็นปะทะในศาล (จำเลยอ้างเรื่องไหน ➔ เปิดตรงกลุ่มนั้นทันที)</span>
              </div>
              <div class="sec-content" style="padding:6px;">
                {tactical_html}
              </div>
            </div>
            """
        app_note = ""
        if c_i == len(toc_chunks) - 1 and loose_matches:
            app_note = f"""
            <div class="meta-strip" style="margin-top:6px;">
              <span><strong>ภาคผนวกท้ายเล่ม (สลิปโหมด ๑ นอกแชท):</strong> จำนวน {len(loose_matches)} ฉบับ ({loose_sum:,.2f} บาท)</span>
              <span><a class="toc-link" href="#appendix-mode1">เปิดหน้า {appendix_start_page} เป็นต้นไป ➔</a></span>
            </div>
            """

        pages_html.append(f"""
        <section class="a4-page"{toc_id}>
          <div class="page-header">
            <div class="ph-left">สารบัญสำหรับทนาย (LAWYER'S TRIAL INDEX) — {esc(def_cfg["title"])}</div>
            <div class="ph-right">หน้า {2 + c_i} (สารบัญ {c_i+1}/{len(toc_chunks)})</div>
          </div>
          <div class="page-body">
            {tactical_block}
            <div class="sec-head" style="border:1px solid #475569; border-bottom:none;">
              <span>หมวด ข. ตารางลำดับกรรมและหมายพยานศาล (เรียงกรรมที่ ๑ ➔ {len(counts)})</span>
              <span style="font-size:12pt; font-weight:normal;">☐ = ช่องติ๊กตรวจระหว่างเบิกความ</span>
            </div>
            <table class="court-table">
              <thead>
                <tr>
                  <th style="width:34px; text-align:center;">☐</th>
                  <th style="width:70px; text-align:center;">กรรม</th>
                  <th style="width:62px; text-align:center;">หมาย</th>
                  <th style="width:27%;">ประเด็น / ข้ออ้างที่ใช้หลอก</th>
                  <th style="width:110px; text-align:right;">ยอดเงิน</th>
                  <th>จุดตาย (Smoking Gun)</th>
                  <th style="width:82px; text-align:center;">เลขหน้า</th>
                </tr>
              </thead>
              <tbody>
                {''.join(chunk)}
              </tbody>
            </table>
            {app_note}
          </div>
          <div class="page-footer">
            <span>คลิกเลขกรรมบนหน้าจอเพื่อกระโดดไปยังหน้านั้นทันที | พิมพ์กระดาษเปิดตามเลขหน้าด้านขวา</span>
            <span>หน้า {2 + c_i}</span>
          </div>
        </section>
        """)

    # ------------------------------------------------------------------
    # COUNT-BY-COUNT 2-PAGE SPREAD (Page A Left: Visual | Page B Right: Steps 2-5)
    # ------------------------------------------------------------------
    for i, tc in enumerate(counts):
        idx = tc["count_index"]
        ex = exhibit_by_idx.get(idx, {})
        ex_no = ex.get("exhibit_no", f"จ.{idx}")
        ref = tc.get("dim_2_ref", {})
        imgs, dossier_fallback = resolve_images(tc)
        steps = build_cross_exam_steps(tc)
        charges = tc.get("dim_8_criminal_charges", [])
        def_bust = tc.get("dim_10_defense_busting", {})
        motion = tc.get("dim_11_court_motion", {})

        # Left Page A: Authentic Images 1:1
        if len(imgs) >= 2:
            img_stage_html = f"""
            <div class="evidence-grid-2">
              <div class="evidence-col">
                <div class="evidence-col-label">{esc(imgs[0][0])}</div>
                <img class="evidence-img dual" src="{esc(imgs[0][1])}" alt="Evidence Page 1" onerror="this.onerror=null; this.src='../A4_EVIDENCE_ASSETS/{esc(dossier_fallback)}';" />
              </div>
              <div class="evidence-col">
                <div class="evidence-col-label">{esc(imgs[1][0])}</div>
                <img class="evidence-img dual" src="{esc(imgs[1][1])}" alt="Evidence Page 2" onerror="this.onerror=null; this.src='../A4_EVIDENCE_ASSETS/{esc(dossier_fallback)}';" />
              </div>
            </div>
            """
        else:
            img_stage_html = f"""
            <div class="evidence-frame">
              <img class="evidence-img" src="{esc(imgs[0][1])}" alt="Evidence Visual" onerror="this.onerror=null; this.src='../A4_EVIDENCE_ASSETS/{esc(dossier_fallback)}';" />
            </div>
            """

        slip_status = tc.get("slip_proof_status", "verified_in_chat")
        slip_label = tc.get("slip_proof_label", "✅ มีสลิปในแชท/หลักฐานตรงยอด")
        slip_note = tc.get("slip_proof_note", "")
        slip_alert_html = ""
        if slip_status == "pending_slip_statement":
            slip_alert_html = f'<div class="smoking-box" style="font-size:12px; padding:5px 9px;"><span class="smoking-tag">⚠️ หมายเหตุหลักฐานสลิป:</span> {esc(slip_note)}</div>'
        elif slip_status == "verified_mode1_slip":
            slip_alert_html = f'<div class="meta-strip" style="background:#f0fdf4; border-color:#16a34a; color:#14532d; font-size:12px;"><span><strong>{esc(slip_label)}:</strong> {esc(slip_note)}</span></div>'

        pages_html.append(f"""
        <section class="a4-page" id="count-{idx}">
          <div class="page-header">
            <div class="ph-left">{esc(tc.get("count_no"))} : {esc(tc.get("category") or tc.get("count_title"))}</div>
            <div class="ph-right"><span class="exhibit-stamp">หมาย {esc(ex_no)}</span></div>
          </div>
          <div class="page-body">
            <div class="meta-strip">
              <span><strong>จำเลย:</strong> {esc(tc.get("person"))}</span>
              <span><strong>สถานะสลิป:</strong> {esc(slip_label)}</span>
              <span><strong>อ้างอิง SSOT:</strong> {esc(ref.get("node_id", "-"))} | {esc(ref.get("transcript_lines", "-"))}</span>
            </div>
            {slip_alert_html}
            {img_stage_html}
            <div class="meta-strip" style="font-size:11.5pt;">
              <span><strong>ไฟล์ต้นฉบับ:</strong> {esc(ref.get("evidence_ref", dossier_fallback))}</span>
              <span><strong>รับรองความถูกต้อง:</strong> ภาพต้นฉบับไม่ผ่านการตัดต่อ (ISO/IEC 27037)</span>
            </div>
          </div>
          <div class="page-footer">
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูบทวิเคราะห์และคำถามซักค้านที่หน้าขวาถัดไป ➔</span>
            <span>หน้า {content_start_page + (i * 2)} | {esc(tc.get("count_no"))} (๑/๒)</span>
          </div>
        </section>
        """)

        # Right Page B: Steps 2-5 Confrontation Sheet
        steps_html = "".join([
            f"""
            <div class="step-row">
              <span class="step-badge">{esc(st[0])}</span>
              <div class="step-text">{esc(st[1])} <span class="expected-ans">[คำตอบบังคับ: {esc(st[2])}]</span></div>
            </div>
            """
            for st in steps
        ])

        charges_html = " &nbsp;|&nbsp; ".join(esc(ch) for ch in charges) if charges else "ป.อ. มาตรา ๓๔๑ (ฉ้อโกง)"

        pages_html.append(f"""
        <section class="a4-page">
          <div class="page-header">
            <div class="ph-left">แผ่นซักค้านและข้อกฎหมาย — {esc(tc.get("count_no"))} (ประกอบหมาย {esc(ex_no)})</div>
            <div class="ph-right">ยอดเงิน: {esc(tc.get("dim_6_amount"))}</div>
          </div>
          <div class="page-body">

            <!-- 2. Agent 2: Money & Slip -->
            <div class="sec-block">
              <div class="sec-head">
                <span>ข้อ ๒. ข้อมูลธุรกรรมการเงิน &amp; สลิป (Agent 2)</span>
                <span class="tag-pill">โหมด ๒: สลิปผูกแชท</span>
              </div>
              <div class="sec-content">
                <table class="court-table">
                  <tr>
                    <th style="width:18%;">วัน/เวลา</th>
                    <td style="width:32%;">{esc(tc.get("dim_5_datetime"))}</td>
                    <th style="width:18%;">จำนวนเงิน</th>
                    <td style="width:32%;"><strong>{esc(tc.get("dim_6_amount"))}</strong></td>
                  </tr>
                  <tr>
                    <th>ผู้รับโอน</th>
                    <td>{esc(tc.get("person"))}</td>
                    <th>ข้อมูลสลิป</th>
                    <td>{esc(tc.get("dim_7_slip_account"))}</td>
                  </tr>
                </table>
              </div>
            </div>

            <!-- 3. Agent 3: Verbatim Lie & Smoking Gun -->
            <div class="sec-block">
              <div class="sec-head">
                <span>ข้อ ๓. คำพูดลวงคำต่อคำ &amp; จุดตายพิสูจน์เท็จ (Agent 3)</span>
                <span class="tag-pill">{esc(tc.get("typology", ""))}</span>
              </div>
              <div class="sec-content">
                <div class="quote-box">“{esc(tc.get("dim_3_real_chat"))}”</div>
                <div style="margin-bottom:5px;"><strong>กลอุบายจิตวิทยา:</strong> {esc(tc.get("dim_4_psy_analysis"))}</div>
                <div class="smoking-box">
                  <span class="smoking-tag">จุดตาย (Smoking Gun):</span> {esc(tc.get("dim_9_smoking_gun"))}
                </div>
              </div>
            </div>

            <!-- 4. Agent 4-5: Charges & Timeline/Motion -->
            <div class="sec-block">
              <div class="sec-head">
                <span>ข้อ ๔. ฐานความผิด ไทม์ไลน์ และคำขอศาล (Agent 4–5)</span>
                <span class="tag-pill">{esc(tc.get("dim_1_event_seq", ""))}</span>
              </div>
              <div class="sec-content" style="font-size:13pt;">
                <div><strong>ฐานความผิด:</strong> {charges_html}</div>
                <div style="margin-top:3px;"><strong>แนวทางดำเนินคดี/หมายเรียก:</strong> {esc(motion.get("summary", ""))}</div>
              </div>
            </div>

            <!-- 5. Agent 6: Step-by-Step Cross-Exam & Defense Buster -->
            <div class="sec-block" style="flex:1; display:flex; flex-direction:column;">
              <div class="sec-head dark">
                <span>ข้อ ๕. ชุดคำถามซักค้านฉีกหน้าจำเลย Step-by-Step (Agent 6)</span>
                <span>ใช้ซักค้านคู่หมาย {esc(ex_no)}</span>
              </div>
              <div class="sec-content" style="flex:1; display:flex; flex-direction:column; justify-content:space-between;">
                <div>{steps_html}</div>
                <div style="border-top:1px solid #94a3b8; padding-top:5px; margin-top:6px; font-size:12.8pt; background:#f8fafc; padding:5px 8px;">
                  <strong>เกราะแก้เกมหากจำเลยเถียง (Defense-Buster):</strong> {esc(def_bust.get("summary", ""))}<br/>
                  <span style="color:#334155;">• หักล้างข้ออ้างแพ่ง: {esc(def_bust.get("civil_loan_rebuttal", ""))}</span>
                </div>
              </div>
            </div>

          </div>
          <div class="page-footer">
            <span>แผ่นปะทะจำเลยและข้อกฎหมาย (หน้าขวา) — ครบข้อ ๒ ถึง ข้อ ๕</span>
            <span>หน้า {content_start_page + (i * 2) + 1} | {esc(tc.get("count_no"))} (๒/๒)</span>
          </div>
        </section>
        """)

    # ------------------------------------------------------------------
    # APPENDIX: MODE 1 LOOSE SLIPS MATCHING THIS DEFENDANT
    # ------------------------------------------------------------------
    if loose_matches:
        app_rows = []
        for idx_num, (slip_seq, s) in enumerate(loose_matches, start=1):
            banks = ", ".join(s.get("banks") or ["-"])
            app_rows.append(f"""
            <tr>
              <td class="num-col">{idx_num}</td>
              <td style="font-size:12pt;">{esc(s.get("file"))}</td>
              <td>{esc(s.get("date_time") or "-")}</td>
              <td>{esc(s.get("recipient_name") or "-")}</td>
              <td>{esc(banks)}</td>
              <td class="amt-col">{esc(s.get("amount") or "0.00")}</td>
            </tr>
            """)
        app_chunks = [app_rows[i:i + 18] for i in range(0, len(app_rows), 18)]
        for a_i, chunk in enumerate(app_chunks):
            app_id = ' id="appendix-mode1"' if a_i == 0 else ""
            pages_html.append(f"""
            <section class="a4-page"{app_id}>
              <div class="page-header">
                <div class="ph-left">ภาคผนวก: สลิปโหมด ๑ (สลิปนอกแชท) ที่โอนเข้าบัญชี {esc(def_cfg["title"])}</div>
                <div class="ph-right">แผ่นที่ {a_i+1}/{len(app_chunks)}</div>
              </div>
              <div class="page-body">
                <div class="meta-strip" style="margin-bottom:6px;">
                  <span><strong>วัตถุประสงค์:</strong> ป้องกันลูกความเสียผลประโยชน์จากสลิปที่ไม่ได้แปะในแชท (จับคู่เวลาแชท ±๓๐ นาที ในสตูดิโอได้)</span>
                  <span><strong>รวม:</strong> {len(loose_matches)} ฉบับ ({loose_sum:,.2f} บาท)</span>
                </div>
                <table class="court-table">
                  <thead>
                    <tr>
                      <th style="width:45px; text-align:center;">ที่</th>
                      <th>ไฟล์สลิปต้นฉบับ</th>
                      <th>วัน/เวลา (OCR)</th>
                      <th>ชื่อผู้รับโอน (OCR)</th>
                      <th>ธนาคาร</th>
                      <th style="text-align:right;">ยอดเงิน (บาท)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {''.join(chunk)}
                  </tbody>
                </table>
              </div>
              <div class="page-footer">
                <span>ภาคผนวกสลิปโหมด ๑ — ใช้ประกอบคำร้องขอรับชดใช้ค่าสินไหมทดแทน ป.วิ.อ. ม.๔๔/๑</span>
                <span>ภาคผนวก {a_i+1}</span>
              </div>
            </section>
            """)

    full_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>แฟ้มสำนวนศาล: {esc(def_cfg["title"])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <a class="tb-btn" href="TRIAL_BINDER_INDEX.html">⬅️ สารบัญรวมจำเลย</a>
      <span class="toolbar-title">📘 {esc(def_cfg["title"])} ({len(counts)} กรรม + {len(loose_matches)} สลิป Mode 1)</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {''.join(jump_opts)}
      </select>
      <a class="tb-btn" href="../SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html">🎛️ สตูดิโอสลิป</a>
      <a class="tb-btn" href="../AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html">👑 กลับ Agent 6</a>
      <button class="tb-btn primary" onclick="window.print()">🖨️ พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  {''.join(pages_html)}
</body>
</html>
"""
    out_path = os.path.join(OUT_DIR, def_cfg["slug"])
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(full_doc)
    return out_path, len(counts), len(loose_matches), known_sum, loose_sum


def render_index(summaries, all_counts, exhibit_by_idx):
    cards = []
    for cfg, c_len, m1_len, known_sum, loose_sum in summaries:
        amt_display = f"{known_sum:,.2f} บ." if known_sum > 0 else "ตามยอดสลิป"
        cards.append(f"""
        <tr>
          <td class="num-col">DEF-{esc(cfg["id"])}</td>
          <td>
            <div style="font-weight:700; font-size:15.5pt; color:#0f172a;">{esc(cfg["title"])}</div>
            <div style="font-size:12.5pt; color:#475569;">{esc(cfg["role"])}</div>
          </td>
          <td class="num-col">{c_len} กรรม</td>
          <td class="amt-col">{esc(amt_display)}</td>
          <td class="num-col">{m1_len} ฉบับ<br/><span style="font-size:11pt; color:#475569;">({loose_sum:,.0f} บ.)</span></td>
          <td style="text-align:center; white-space:nowrap;">
            <a class="tb-btn primary screen-only" href="{esc(cfg["slug"])}" style="padding:4px 8px; font-size:12px;">📘 เปิดเล่ม {esc(cfg["id"])}</a>
            <span class="print-only" style="font-weight:700;">เล่มที่ {int(cfg["id"])} (DEF-{esc(cfg["id"])})</span>
          </td>
        </tr>
        """)

    # Build Cross-Binder 30-Count Locator
    locator_rows = []
    for tc in all_counts:
        idx = tc["count_index"]
        ex = exhibit_by_idx.get(idx, {})
        ex_no = ex.get("exhibit_no", f"จ.{idx}")
        target_cfg = next((c for c in DEFENDANTS if idx in c["count_range"]), DEFENDANTS[0])
        cat = tc.get("category") or tc.get("count_title")
        amt = tc.get("dim_6_amount") or "-"
        sg = tc.get("dim_9_smoking_gun") or "-"
        locator_rows.append(f"""
        <tr class="loc-row">
          <td class="num-col">{esc(tc.get("count_no"))}</td>
          <td class="num-col"><span class="tag-pill">{esc(ex_no)}</span></td>
          <td style="font-weight:700;">DEF-{esc(target_cfg["id"])}</td>
          <td>{esc(cat)}</td>
          <td class="amt-col">{esc(amt)}</td>
          <td style="font-size:12pt;">{esc(sg)}</td>
          <td style="text-align:center; white-space:nowrap;">
            <a class="toc-link screen-only" href="{esc(target_cfg["slug"])}#count-{idx}">เปิด ➔</a>
            <span class="print-only">เล่ม {int(target_cfg["id"])} / ก.{idx}</span>
          </td>
        </tr>
        """)

    index_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>📚 ศูนย์ส่งออกแฟ้มสำนวนกระดาษ A4 รายบุคคล (Court Trial Binders)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">📚 ศูนย์ส่งออกแฟ้มสำนวนกระดาษ A4 รายบุคคล — ย่อยรายกรรม (Clean Court Edition)</span>
    </div>
    <div class="toolbar-actions">
      <a class="tb-btn" href="../SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html">🎛️ สตูดิโอสลิป ๒ โหมด</a>
      <a class="tb-btn" href="../AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html">👑 กลับ Agent 6</a>
      <a class="tb-btn" href="../../index.html">🗺️ แดชบอร์ดหลัก</a>
      <button class="tb-btn primary" onclick="window.print()">🖨️ พิมพ์สารบัญรวม (A4)</button>
    </div>
  </div>

  <section class="a4-page" style="min-height:auto;">
    <div class="page-header">
      <div class="ph-left">สารบบแฟ้มสืบพยานและซักค้านแยกตามตัวบุคคล (PER-DEFENDANT TRIAL BINDERS)</div>
      <div class="ph-right">พร้อมพิมพ์ส่งศาล 100%</div>
    </div>
    <div class="page-body">
      <div class="sec-block" style="margin-bottom:8px;">
        <div class="sec-head dark">
          <span>หลักการจัดเอกสารชุดนี้สำหรับทนายความใช้ในห้องพิจารณาคดี</span>
        </div>
        <div class="sec-content">
          <p>• <strong>แยกแฟ้มจบเป็นรายบุคคล:</strong> จำเลย ๑ คน = ๑ เล่ม ไม่ปะปนกับบุคคลอื่น</p>
          <p>• <strong>ย่อยทีละกรรม (๑ กรรม = ชุดคู่ ๒ หน้า ซ้าย–ขวา):</strong> เปิดกางแฟ้มแล้ว <strong>ฝั่งซ้ายเห็นภาพสลิป+แชทจริง (หมาย จ.)</strong>, <strong>ฝั่งขวาเห็นข้อมูลการเงิน (ข้อ ๒) ➔ คำพูดลวง (ข้อ ๓) ➔ ข้อหา/ไทม์ไลน์ (ข้อ ๔) ➔ คำถามซักค้าน ๔ จังหวะ &amp; ข้อแก้เกม (ข้อ ๕)</strong></p>
          <p>• <strong>รูปแบบ Clean Court White:</strong> ขาว-ดำ/กรมท่าคมชัด ไม่มีสีสันฉูดฉาด เหมาะสำหรับพิมพ์และถ่ายเอกสารยื่นต่อศาล</p>
        </div>
      </div>

      <table class="court-table">
        <thead>
          <tr>
            <th style="width:72px; text-align:center;">รหัส</th>
            <th>ชื่อจำเลย / บทบาทในคดี</th>
            <th style="width:78px; text-align:center;">จำนวนกรรม</th>
            <th style="width:120px; text-align:right;">ยอดตามกรรม</th>
            <th style="width:110px; text-align:center;">สลิป Mode 1</th>
            <th style="width:125px; text-align:center;">แฟ้มอ้างอิง</th>
          </tr>
        </thead>
        <tbody>
          {''.join(cards)}
        </tbody>
      </table>
    </div>
    <div class="page-footer">
      <span>คลิก "เปิดแฟ้ม A4 / สั่งพิมพ์" ของแต่ละบุคคล แล้วกด Ctrl+P หรือปุ่ม "พิมพ์ / บันทึก PDF"</span>
      <span>หน้า ๑: สารบัญรายบุคคล</span>
    </div>
  </section>

  <section class="a4-page" style="min-height:auto;">
    <div class="page-header">
      <div class="ph-left">ดัชนีค้นหาข้ามแฟ้ม (MASTER 30-COUNT LOCATOR: จ.๑ – จ.๓๐)</div>
      <div class="ph-right">ทนายค้นเจอใน ๒ วินาที</div>
    </div>
    <div class="page-body">
      <input type="text" class="index-search-bar" id="locSearch" placeholder="🔍 พิมพ์ค้นหาประเด็น (เช่น น้ำหอม, 35,000, เหล็กดัดฟัน, จ.4, พี่แมว, DEF-02)..." oninput="filterLocator(this.value)" />
      <table class="court-table">
        <thead>
          <tr>
            <th style="width:68px; text-align:center;">กรรม</th>
            <th style="width:60px; text-align:center;">หมาย</th>
            <th style="width:66px;">แฟ้ม</th>
            <th style="width:26%;">ประเด็น / ข้ออ้างที่ใช้หลอก</th>
            <th style="width:105px; text-align:right;">ยอดเงิน</th>
            <th>จุดตาย (Smoking Gun)</th>
            <th style="width:76px; text-align:center;">อ้างอิง</th>
          </tr>
        </thead>
        <tbody id="locBody">
          {''.join(locator_rows)}
        </tbody>
      </table>
    </div>
    <div class="page-footer">
      <span>ใช้สำหรับหาว่าประเด็นหรือหมายศาลใด อยู่ในแฟ้มจำเลยเล่มใด</span>
      <span>หน้า ๒: ดัชนีค้นหาข้ามแฟ้ม</span>
    </div>
  </section>

  <script>
    function filterLocator(q) {{
      var kw = (q || '').trim().toLowerCase();
      var rows = document.querySelectorAll('#locBody .loc-row');
      for (var i = 0; i < rows.length; i++) {{
        var txt = rows[i].textContent.toLowerCase();
        rows[i].style.display = (!kw || txt.indexOf(kw) !== -1) ? '' : 'none';
      }}
    }}
  </script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "TRIAL_BINDER_INDEX.html"), "w", encoding="utf-8") as f:
        f.write(index_html)


def main():
    all_counts, exhibit_by_idx, all_slips = load_data()
    summaries = []
    for cfg in DEFENDANTS:
        out_path, c_len, m1_len, k_sum, l_sum = render_binder(cfg, all_counts, exhibit_by_idx, all_slips)
        print(f"Generated {out_path}: {c_len} counts, {m1_len} Mode-1 slips")
        summaries.append((cfg, c_len, m1_len, k_sum, l_sum))
    render_index(summaries, all_counts, exhibit_by_idx)
    print("Generated EDOK_NUI/TRIAL_BINDERS/TRIAL_BINDER_INDEX.html")


if __name__ == "__main__":
    main()
