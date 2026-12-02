# -*- coding: utf-8 -*-
"""
Rebuild V1_Set1_1-100_COURT_DOCUMENT.html (Step 4: Self-Contained Clean Court A4 Edition).
- Copies matched Done/ pool slips into pool_slips/ so HTML has 0 broken relative paths anywhere.
- Left Page (หมาย จ.N): Displays High-Res Pool Slip &/or In-Chat Extracted Slip + Multi-Page Issue Strip.
- Right Page (ข้อ ๒–๕): Displays Financial Details, Full Issue-to-Slip Trace, Legal Corpus, 4-Step Cross-Exam.
- Appendix: Excluded Out-of-SOT OCR-Mislabeled Slips (e.g. 31 มี.ค. 18,000), 3D Duplicate Slips,
  and Defendant-to-Victim Partial Refunds (50 + 700 THB).
"""
import html
import json
import os
import shutil

from set1_forensic_profiles import SET1_PROFILES

PROJECT_ROOT = r"D:\Project\ชวกม.2"
DONE_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Done")

OUT_ROOT = "Knowledge/V1_Set1_1-100"
DATA_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_6AGENTS_DATA.json")
POOL_COPY_DIR = os.path.join(OUT_ROOT, "pool_slips")
OUT_HTML = os.path.join(OUT_ROOT, "V1_Set1_1-100_COURT_DOCUMENT.html")


def copy_pool_slip(file_name):
    if not file_name:
        return None
    src = os.path.join(DONE_DIR, file_name)
    if not os.path.exists(src):
        return None
    os.makedirs(POOL_COPY_DIR, exist_ok=True)
    dst = os.path.join(POOL_COPY_DIR, file_name)
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
    return f"pool_slips/{file_name}"


def mode_badge(mode):
    if mode == "INCHAT_AND_POOL":
        return "สลิปในแชท + เทียบคลัง 2,835 รูป"
    if mode == "INCHAT_AND_EXTRA35":
        return "สลิปในแชท + ไฟล์เพิ่มเติม 35 รายการ"
    if mode == "CHAT_ISSUE_MATCHED_TO_POOL":
        return "ไล่ประเด็นแชท ➔ ดึงสลิปจากคลัง 2,835 รูป"
    return "ดูดสลิปตรงจากภาพแชท SOT"


def main():
    if os.path.exists(POOL_COPY_DIR):
        shutil.rmtree(POOL_COPY_DIR)
    os.makedirs(POOL_COPY_DIR, exist_ok=True)

    with open(DATA_JSON, encoding="utf-8") as f:
        data = json.load(f)

    txs = data["transactions"]
    m = data["metrics"]
    audit = data["audit"]

    total_pages_est = 2 + len(txs) * 2 + 1

    jump_options = [
        '<option value="#cover">📄 หน้าปก &amp; สรุปคดีชุดที่ 1 (SOT)</option>',
        f'<option value="#toc">📑 สารบัญสืบค้นเร็ว ({len(txs)} รายการ)</option>',
    ]
    toc_rows = []
    spread_sections = []

    for tx in txs:
        idx = tx["index"]
        amt_str = f"{tx['amount']:,.2f} บาท"
        jump_options.append(f'<option value="#count-{idx}">รายการที่ {idx} (จ.{idx}) — {tx["norm_date"]} — {amt_str}</option>')

        pool_rel = copy_pool_slip(tx.get("pool_file"))
        inchat_rel = tx.get("inchat_crop")
        strip_rel = tx.get("issue_strip_rel")
        pr_str = f"หน้า {tx['traced_page_range'][0]}–{tx['traced_page_range'][1]}"
        sot_str = ", ".join(str(p) for p in (tx.get("sot_pdf_pages") or [])[:6]) or "-"

        # Left Page Exhibit Grid: Slip(s) on Left Column + Multi-Page Issue Strip on Right Column
        slip_imgs_html = []
        if pool_rel:
            slip_imgs_html.append(
                f'<div style="font-size:10.5pt;font-weight:700;color:#1e293b;margin-bottom:2px;">สลิปคลังกลาง ({html.escape(tx["pool_file"])})</div>'
                f'<img class="evidence-img dual" style="max-height:{"96mm" if inchat_rel else "195mm"};" src="{html.escape(pool_rel)}" alt="Pool Slip {idx}" />'
            )
        if inchat_rel:
            slip_imgs_html.append(
                f'<div style="font-size:10.5pt;font-weight:700;color:#1e293b;margin:4px 0 2px;">สลิปที่ดูดตรงจากแชท SOT</div>'
                f'<img class="evidence-img dual" style="max-height:{"94mm" if pool_rel else "195mm"};" src="{html.escape(inchat_rel)}" alt="In-Chat Slip {idx}" />'
            )

        left_col = (
            f'<div class="evidence-col">'
            f'<div class="evidence-col-label">หลักฐานสลิปโอนเงิน ({html.escape(mode_badge(tx["evidence_mode"]))})</div>'
            f'{"".join(slip_imgs_html)}'
            f'</div>'
        )
        right_col = (
            f'<div class="evidence-col">'
            f'<div class="evidence-col-label">บริบทแชทไล่ประเด็น ({pr_str} | หน้า {", ".join(str(p) for p in tx["selected_strip_pages"])})</div>'
            f'<img class="evidence-img dual" style="max-height:195mm;" src="{html.escape(strip_rel)}" alt="Issue Strip {idx}" />'
            f'</div>'
        )
        exhibit_html = f'<div class="evidence-grid-2">{left_col}{right_col}</div>'

        src_file_lbl = tx.get("pool_file") or (os.path.basename(inchat_rel) if inchat_rel else "-")
        toc_rows.append(
            f'<tr>'
            f'<td class="num-col"><a class="toc-link" href="#count-{idx}">จ.{idx}</a></td>'
            f'<td class="num-col">{html.escape(tx["norm_date"])} {html.escape(tx["time"])}</td>'
            f'<td><a class="toc-link" href="#count-{idx}">{html.escape(tx["receiver"])}</a></td>'
            f'<td class="amt-col">{amt_str}</td>'
            f'<td class="num-col">{pr_str}</td>'
            f'<td><code>{html.escape(src_file_lbl)}</code></td>'
            f'</tr>'
        )

        prof = SET1_PROFILES[idx]
        proxy_law = (
            ' &nbsp;|&nbsp; <strong style="color:#0369a1;">[บัญชีม้า]</strong> พ.ร.ก.ฯ ๒๕๖๖ ม.๙'
            if "ณัชชา" in tx["receiver"]
            else ""
        )
        steps_html = "".join(
            f'<div class="step-row">'
            f'<span class="step-badge">{html.escape(badge)}</span>'
            f'<div class="step-text">{html.escape(q_text)} <span class="expected-ans">[{html.escape(ans)}]</span></div>'
            f'</div>'
            for badge, q_text, ans in prof["steps"]
        )

        p_left = 2 + (idx - 1) * 2 + 1
        p_right = p_left + 1

        spread_sections.append(f"""
        <!-- ==================== SPREAD {idx}: LEFT PAGE ==================== -->
        <section class="a4-page" id="count-{idx}">
          <div class="page-header">
            <div class="ph-left">รายการที่ {idx} : ธุรกรรมวันที่ {html.escape(tx['norm_date'])} เวลา {html.escape(tx['time'] or '-')}</div>
            <div class="ph-right"><span class="exhibit-stamp">หมาย จ.{idx}</span></div>
          </div>
          <div class="page-body">
            <div class="meta-strip">
              <span><strong>ผู้รับโอน:</strong> {html.escape(tx['receiver'])}</span>
              <span><strong>ที่มา:</strong> {html.escape(mode_badge(tx['evidence_mode']))}</span>
              <span><strong>ยอดเงิน:</strong> {amt_str}</span>
            </div>

            {exhibit_html}

            <div class="meta-strip" style="font-size:11pt;">
              <span><strong>ไฟล์สลิป:</strong> {html.escape(src_file_lbl)}</span>
              <span><strong>ไล่ประเด็นแชท:</strong> {pr_str} (PDF SOT: {html.escape(sot_str)})</span>
              <span><strong>รหัสอ้างอิง:</strong> {html.escape(str(tx.get('ref_id') or '-'))}</span>
            </div>
          </div>
          <div class="page-footer">
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูประเด็นคำพูดและคำถามซักค้านที่หน้าขวาถัดไป ➔</span>
            <span>หน้า {p_left} / {total_pages_est} | หมาย จ.{idx} (๑/๒)</span>
          </div>
        </section>

        <!-- ==================== SPREAD {idx}: RIGHT PAGE ==================== -->
        <section class="a4-page">
          <div class="page-header" style="margin-bottom:6px; padding-bottom:4px;">
            <div class="ph-left">แผ่นซักค้านและข้อกฎหมาย — รายการที่ {idx} (ประกอบหมาย จ.{idx})</div>
            <div class="ph-right">ยอดเงิน: {amt_str}</div>
          </div>
          <div class="page-body" style="gap:6px;">

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๒. ข้อมูลธุรกรรมการเงิน &amp; สลิป (Agent 2)</span>
                <span class="tag-pill">{html.escape(mode_badge(tx['evidence_mode']))}</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:12.2px; line-height:1.38;">
                <table class="court-table">
                  <tr>
                    <th style="width:16%;">วัน/เวลา</th>
                    <td style="width:34%;">{html.escape(prof['thai_datetime'])}</td>
                    <th style="width:16%;">จำนวนเงิน</th>
                    <td style="width:34%;"><strong>{amt_str}</strong></td>
                  </tr>
                  <tr>
                    <th>ผู้รับโอน</th>
                    <td>{html.escape(tx['receiver'])}</td>
                    <th>ข้อมูลสลิป</th>
                    <td>{html.escape(prof['slip_summary'])}</td>
                  </tr>
                </table>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๓. คำพูดลวงคำต่อคำ &amp; จุดตายพิสูจน์เท็จ (Agent 3)</span>
                <span class="tag-pill">{html.escape(prof['typology'])}</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:12.2px; line-height:1.38;">
                <div class="quote-box" style="padding:5px 9px; margin-bottom:3px;">“{html.escape(prof['verbatim_quote'].strip('“”"'))}”</div>
                <div style="margin-top:2px; font-size:12px; line-height:1.36;"><strong>กลอุบายจิตวิทยา:</strong> {html.escape(prof['psy_analysis'])}</div>
                <div class="smoking-box" style="margin-top:3px; padding:4px 8px; font-size:12px; line-height:1.35;">
                  <span class="smoking-tag">จุดตาย (Smoking Gun):</span> {html.escape(prof['smoking_gun'])}
                </div>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๔. ฐานความผิด ไทม์ไลน์ และคำขอศาล (Agent 4–5)</span>
                <span class="tag-pill">รายการที่ {idx} / {len(txs)} ({pr_str} | SOT PDF: {html.escape(sot_str)})</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:11.8px; line-height:1.35;">
                <div><strong>ฐานความผิด:</strong> <strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง) &nbsp;|&nbsp; <strong style="color:#1d4ed8;">[ไซเบอร์]</strong> พ.ร.บ.คอมฯ ม.๑๔(๑) &nbsp;|&nbsp; <strong style="color:#92400e;">[โทษ]</strong> ป.อ. ม.๙๑ (กระทง {idx}/{len(txs)}) &nbsp;|&nbsp; <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๔๓๘ + ม.๒๒๔ (๕%/ปี){proxy_law}</div>
                <div style="margin-top:2px;"><strong>วิเคราะห์องค์ประกอบ:</strong> {html.escape(prof['legal_analysis'])}</div>
                <div style="margin-top:2px;"><strong>ไทม์ไลน์เชื่อมโยง:</strong> {html.escape(prof['timeline_summary'])}</div>
                <div style="margin-top:2px;"><strong>แนวทางดำเนินคดี/หมายเรียก:</strong> {html.escape(prof['motion_summary'])}</div>
              </div>
            </div>

            <div class="sec-block" style="flex:1; display:flex; flex-direction:column;">
              <div class="sec-head dark" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๕. ชุดคำถามซักค้านฉีกหน้าจำเลย Step-by-Step (Agent 6)</span>
                <span>ใช้ซักค้านคู่หมาย จ.{idx}</span>
              </div>
              <div class="sec-content" style="padding:5px 10px; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                  {steps_html}
                </div>
                <div style="border-top:1px solid #94a3b8; padding:5px 8px; font-size:11.8px; line-height:1.35; background:#f8fafc;">
                  <strong>เกราะแก้เกมหากจำเลยเถียง (Defense-Buster):</strong> {html.escape(prof['defense_summary'])}
                  <div style="margin-top:2px;">• <strong>หักล้างข้ออ้างแพ่ง:</strong> {html.escape(prof['civil_rebuttal'])}</div>
                </div>
              </div>
            </div>

          </div>
          <div class="page-footer" style="margin-top:5px; padding-top:3px;">
            <span>แผ่นปะทะจำเลยและข้อกฎหมาย (หน้าขวา) — ครบข้อ ๒ ถึง ข้อ ๕</span>
            <span>หน้า {p_right} / {total_pages_est} | หมาย จ.{idx} (๒/๒)</span>
          </div>
        </section>
        """)

    jump_options.append('<option value="#appendix-audit">📎 ภาคผนวก: รายการคัดออก &amp; ความโปร่งใส</option>')

    mislabeled_rows = "".join(
        f'<tr><td><code>{html.escape(x["file_name"])}</code></td>'
        f'<td class="num-col">{html.escape(str(x["excel_date"]))}</td>'
        f'<td class="num-col">{html.escape(str(x["actual_ocr_date"]))}</td>'
        f'<td class="amt-col">{html.escape(str(x["amount"]))}</td>'
        f'<td>{html.escape(x["reason"])}</td></tr>'
        for x in audit.get("ocr_mislabeled_excluded", [])
    ) or '<tr><td colspan="5" style="text-align:center;">ไม่มี</td></tr>'

    dup_rows = "".join(
        f'<tr><td class="num-col">{html.escape(d["norm_date"])}</td>'
        f'<td class="num-col">{html.escape(d["time"])}</td>'
        f'<td class="amt-col">{d["amount"]:,.2f}</td>'
        f'<td><code>{html.escape(d["file_name"])}</code></td>'
        f'<td><code>{html.escape(d["master_file"])}</code></td></tr>'
        for d in audit.get("duplicate_slips", [])
    ) or '<tr><td colspan="5" style="text-align:center;">ไม่มี</td></tr>'

    refund_rows = "".join(
        f'<tr><td class="num-col">{html.escape(str(r["norm_date"]))}</td>'
        f'<td class="num-col">{html.escape(str(r["time"]))}</td>'
        f'<td class="amt-col">{(r["amount"] or 0):,.2f}</td>'
        f'<td class="num-col">หน้า {html.escape(str(r["chat_pages"]))}</td>'
        f'<td>{html.escape(r["note"])}</td></tr>'
        for r in audit.get("defendant_refunds", [])
    ) or '<tr><td colspan="5" style="text-align:center;">ไม่มี</td></tr>'

    full_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>แฟ้มสำนวนพยานหลักฐาน V.1 ชุดที่ 1 (SOT: Conversation_evidence1-100.pdf)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">📘 V.1 ชุดที่ 1 (SOT: Conversation_evidence1-100.pdf): {len(txs)} รายการ ({m['net_loss_thb']:,.2f} บ.) | {m['total_dicut_pages']} หน้า</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {"".join(jump_options)}
      </select>
      <a class="tb-btn" href="V1_Set1_1-100_A4_CANVAS.pdf" target="_blank">📄 PDF แชท {m['total_dicut_pages']} หน้า</a>
      <button class="tb-btn primary" onclick="window.print()">🖨️ พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  <!-- ==================== COVER PAGE ==================== -->
  <section class="a4-page" id="cover">
    <div class="page-header">
      <div class="ph-left">แฟ้มสำนวนสืบพยานและซักค้าน — V.1 ชุดที่ 1 (SOT GROUNDED)</div>
      <div class="ph-right">รหัสชุด: V1-SET-01 (SOT 645 หน้า)</div>
    </div>
    <div class="page-body">
      <div class="cover-box">
        <div class="cover-kicker">สำนวนพยานหลักฐานดิจิทัล • อ้างอิง Conversation_evidence1-100.pdf เป็น SOT สูงสุด</div>
        <h1 class="cover-h1">แชทที่ 1 ชุดที่ 1 : นางสาว จิณห์นิภา ปราสาทเขตรการ (และบัญชีตัวกลาง)</h1>
        <div class="cover-sub">ช่วงเวลาตาม SOT จริง: 19 มกราคม 2568 – 20 กุมภาพันธ์ 2568 (เรียงเวลาต่อเนื่อง 21 ➔ 22 ➔ 23 ม.ค. ไม่ย้อนแย้ง)</div>
        <table class="court-table">
          <tr>
            <th style="width:32%;">แหล่งความจริงต้นทาง (SOT)</th>
            <td><code>Conversation_evidence1-100.pdf</code> ({data['sot_pdf_total_pages']} หน้า) เทียบพิกเซลกับภาพแคปดิบในโฟลเดอร์ <code>แชทที่ 1</code></td>
          </tr>
          <tr>
            <th>จำนวนหน้าแชทต่อเนื่อง (Dicut_Chat)</th>
            <td><strong>{m['total_dicut_pages']} หน้า</strong> (ตัดซ้ำและจัดลำดับเวลาใหม่ 100% บนแคนวาส <code>807×1115 px</code>)</td>
          </tr>
          <tr>
            <th>ธุรกรรมโอนเงินยืนยันจริง (จ.1–จ.{len(txs)})</th>
            <td><strong>{len(txs)} รายการ</strong> — ยอดเงินโอนรวม <strong>{m['net_loss_thb']:,.2f} บาท</strong> (รวมสลิปที่ดูดตรงจากแชทและสลิปจากคลัง 2,835 รูป)</td>
          </tr>
          <tr>
            <th>สลิปนอกช่วง/ผิดเดือนที่คัดออก</th>
            <td><strong>{m['ocr_mislabeled_excluded_count']} รายการ</strong> (ตรวจพบ <code>A4_IMG_ (107).PNG</code> 18,000 บ. วันที่จริงบนภาพคือ <code>31 มี.ค. 2568</code> ไม่ใช่ <code>31 ม.ค.</code>)</td>
          </tr>
          <tr>
            <th>จำเลยโอนทอน/คืนในแชท (ภาคผนวก)</th>
            <td><strong>{m['defendant_refunds_count']} รายการ</strong> ({m['defendant_refunds_thb']:,.2f} บาท) — ยอดสุทธิหลังหักโอนคืน = <strong>{m['net_loss_thb'] - m['defendant_refunds_thb']:,.2f} บาท</strong></td>
          </tr>
        </table>
      </div>
      <div class="sec-block">
        <div class="sec-head dark"><span>หลักการประมวลผลชุดข้อมูลนี้ (Zero-Drop &amp; Issue-to-Slip Tracing)</span><span>ISO/IEC 27037</span></div>
        <div class="sec-content">
          <p style="margin:0 0 4px;">1. <strong>ยึด SOT 100%:</strong> ตรวจสอบทุกหน้าของ <code>Conversation_evidence1-100.pdf</code> เทียบพิกเซลกับภาพดิบใน <code>แชทที่ 1</code> และแก้รอยต่อ <code>V1-(6)</code> vs <code>V1-(7)</code> ให้วันที่เรียง 21 ➔ 22 ➔ 23 ม.ค. ถูกต้อง</p>
          <p style="margin:0 0 4px;">2. <strong>ดึงสลิปสองทาง:</strong> พบสลิปในแชท ➔ ดูดสลิปและเทียบคลัง 2,835 รูป; ไม่พบภาพสลิปในแชท (เช่น 18 ก.พ. 2,600 บ.) ➔ ดึงจากคลัง 2,835 รูปมาประกบคู่ประเด็น</p>
          <p style="margin:0;">3. <strong>อิสระในการไล่ประเด็น:</strong> ไม่ยึดติดภาพแคนวาส 1 หน้าตายตัว แต่ไล่คำพูดที่มีประเด็นข้ามหน้าต่อเนื่องจนชนสลิปทุกกรรม</p>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>แฟ้มสำนวน V.1 ชุดที่ 1 (SOT Grounded) — Clean Court Edition</span>
      <span>หน้า 1 / {total_pages_est}</span>
    </div>
  </section>

  <!-- ==================== TOC PAGE ==================== -->
  <section class="a4-page" id="toc">
    <div class="page-header">
      <div class="ph-left">สารบัญสืบค้นเร็ว — ธุรกรรมที่สอดคล้องกับ SOT ({len(txs)} รายการ)</div>
      <div class="ph-right">ยอดโอน {m['net_loss_thb']:,.2f} บาท</div>
    </div>
    <div class="page-body">
      <table class="court-table">
        <thead>
          <tr>
            <th style="width:48px; text-align:center;">หมาย</th>
            <th style="width:128px; text-align:center;">วัน / เวลา</th>
            <th>ผู้รับโอน</th>
            <th style="width:105px; text-align:right;">จำนวนเงิน</th>
            <th style="width:92px; text-align:center;">แชทประเด็น</th>
            <th>ไฟล์หลักฐาน</th>
          </tr>
        </thead>
        <tbody>
          {"".join(toc_rows)}
        </tbody>
      </table>
    </div>
    <div class="page-footer">
      <span>สารบัญชุดที่ 1 — คลิกที่หมายเลขหมาย จ. เพื่อกระโดดไปยังชุดคู่พยานหลักฐาน</span>
      <span>หน้า 2 / {total_pages_est}</span>
    </div>
  </section>

  {"".join(spread_sections)}

  <!-- ==================== APPENDIX ==================== -->
  <section class="a4-page" id="appendix-audit">
    <div class="page-header">
      <div class="ph-left">ภาคผนวก: การตรวจสอบความถูกต้องและคัดแยกข้อมูล (Forensic Audit)</div>
      <div class="ph-right">Zero Hallucination &amp; Transparency</div>
    </div>
    <div class="page-body">
      <div class="sec-block">
        <div class="sec-head dark"><span>๑. สลิปที่ถูกตัดออกจาก Set 1 เนื่องจาก Excel อ่านเดือนผิดพลาด</span><span>SOT Guard</span></div>
        <div class="sec-content">
          <table class="court-table">
            <thead><tr><th>ไฟล์</th><th>วันที่ใน Excel</th><th>วันที่จริงบนภาพสลิป</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลการคัดออก</th></tr></thead>
            <tbody>{mislabeled_rows}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head"><span>๒. รายการจำเลยโอนทอน/คืนในแชทชุดที่ 1 (แสดงเพื่อความสุจริตสองด้าน)</span><span>Reconciliation</span></div>
        <div class="sec-content">
          <table class="court-table">
            <thead><tr><th>วันที่</th><th>เวลา</th><th style="text-align:right;">จำนวนเงิน</th><th>หน้าแชท</th><th>หมายเหตุ</th></tr></thead>
            <tbody>{refund_rows}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head"><span>๓. สลิปสำเนาซ้ำซ้อนในคลังที่คัดออก ({len(audit.get('duplicate_slips', []))} รายการ)</span><span>3D Dedup</span></div>
        <div class="sec-content">
          <table class="court-table">
            <thead><tr><th>วันที่</th><th>เวลา</th><th style="text-align:right;">จำนวนเงิน</th><th>ไฟล์ซ้ำ</th><th>ตรงกับต้นฉบับ</th></tr></thead>
            <tbody>{dup_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>ภาคผนวกตรวจสอบความซ้ำซ้อนและความบริสุทธิ์ของข้อมูล — V.1 ชุดที่ 1</span>
      <span>หน้า {total_pages_est} / {total_pages_est}</span>
    </div>
  </section>
</body>
</html>"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"[HTML OK] Built {OUT_HTML} ({len(txs)} counts, {total_pages_est} printable A4 pages).", flush=True)


if __name__ == "__main__":
    main()
