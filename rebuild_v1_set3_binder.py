# -*- coding: utf-8 -*-
"""
Rebuild V1_Set3_201-323_COURT_DOCUMENT.html (Step 4: Self-Contained Clean Court A4 Edition).
Follows the LOCKED Reference Template from V1_Set1_1-100 & V1_Set2_101-200:
  - Exhibits continue sequentially from V.1 แชท 2 (จ.21–จ.36) => จ.37–จ.59.
  - Left Page (หมาย จ.N): High-Res Pool Slip &/or In-Chat Extracted Slip + Multi-Page Issue Strip.
  - Right Page (ข้อ ๒–๕): Financial Table, Verbatim Lie + Smoking Gun, Legal/Timeline/Motion Analysis
    (pure CSS badges, ZERO Type3 Color Emoji), 4-Step Cross-Exam, Defense-Buster.
  - Appendix: Defendant Refunds (5 items = 16,500.00 THB), Excluded Audit (Self-Transfers /
    Outflows / Past-Ref / Out-of-Chat), and 3D Duplicate Index.
"""
import html
import json
import os
import shutil

from set3_forensic_profiles import SET3_PROFILES

PROJECT_ROOT = r"D:\Project\ชวกม.2"
DONE_DIR = os.path.join(PROJECT_ROOT, r"EDOK_NUI\FOR TEST In EDOK_NUI\Done")

OUT_ROOT = "Knowledge/V1_Set3_201-323"
CSS_SRC = "Knowledge/V1_Set1_1-100/binder.css"
CSS_DST = os.path.join(OUT_ROOT, "binder.css")
DATA_JSON = os.path.join(OUT_ROOT, "V1_Set3_201-323_6AGENTS_DATA.json")
POOL_COPY_DIR = os.path.join(OUT_ROOT, "pool_slips")
OUT_HTML = os.path.join(OUT_ROOT, "V1_Set3_201-323_COURT_DOCUMENT.html")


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
    if mode == "POOL_MATCHED_TO_BLANK_ALBUM":
        return "อัลบั้มภาพขาว → ดึงสลิปคลัง 2,835 รูป"
    if mode == "INCHAT_ALBUM_THUMBNAIL":
        return "สลิปย่อยในอัลบั้มแชท SOT"
    if mode == "INCHAT_PROXY_EXTRACTED":
        return "สลิปโอนบัญชีตัวกลางตามคำสั่งในแชท"
    return "ดูดสลิปตรงจากภาพแชท SOT"


def main():
    if os.path.exists(CSS_SRC):
        shutil.copy2(CSS_SRC, CSS_DST)

    if os.path.exists(POOL_COPY_DIR):
        shutil.rmtree(POOL_COPY_DIR)
    os.makedirs(POOL_COPY_DIR, exist_ok=True)

    with open(DATA_JSON, encoding="utf-8") as f:
        data = json.load(f)

    txs = data["transactions"]
    m = data["metrics"]
    audit = data["audit"]

    total_pages_est = 2 + len(txs) * 2 + 2  # Cover + TOC + 23*2 + 2 Appendix pages = 50 pages

    jump_options = [
        '<option value="#cover">📄 หน้าปก &amp; สรุปคดี V.1 แชท 3 (SOT)</option>',
        f'<option value="#toc">📑 สารบัญสืบค้นเร็ว ({len(txs)} รายการ: จ.37–จ.59)</option>',
    ]
    toc_rows = []
    spread_sections = []

    for pos, tx in enumerate(txs, start=1):
        idx = tx["index"]  # 37..59
        amt_str = f"{tx['amount']:,.2f} บาท"
        jump_options.append(f'<option value="#count-{idx}">รายการที่ {idx} (จ.{idx}) — {tx["norm_date"]} — {amt_str}</option>')

        pool_rel = copy_pool_slip(tx.get("pool_file"))
        inchat_rel = tx.get("inchat_crop")
        strip_rel = tx.get("issue_strip_rel")
        pr_str = f"หน้า {tx['traced_page_range'][0]}–{tx['traced_page_range'][1]}"
        sot_str = ", ".join(str(p) for p in (tx.get("sot_pdf_pages") or [])[:6]) or "-"

        slip_imgs_html = []
        if pool_rel:
            slip_imgs_html.append(
                f'<div style="font-size:10.5pt;font-weight:700;color:#1e293b;margin-bottom:2px;">สลิปคลังกลาง ({html.escape(tx["pool_file"])})</div>'
                f'<img class="evidence-img dual" style="max-height:{"96mm" if inchat_rel else "195mm"};" src="{html.escape(pool_rel)}" alt="Pool Slip {idx}" />'
            )
        if inchat_rel:
            lbl = "สลิปที่ดูดตรงจากแชท SOT" if not pool_rel or tx["evidence_mode"] != "POOL_MATCHED_TO_BLANK_ALBUM" else "ภาพขยายสลิปจากคลัง 2,835 รูป (จับคู่อัลบั้ม)"
            slip_imgs_html.append(
                f'<div style="font-size:10.5pt;font-weight:700;color:#1e293b;margin:4px 0 2px;">{lbl}</div>'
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

        prof = SET3_PROFILES[idx]
        proxy_law = (
            ' &nbsp;|&nbsp; <strong style="color:#0369a1;">[บัญชีม้า]</strong> พ.ร.ก.ฯ ๒๕๖๖ ม.๙'
            if "อนุชิต" in tx["receiver"]
            else ""
        )
        steps_html = "".join(
            f'<div class="step-row">'
            f'<span class="step-badge">{html.escape(badge)}</span>'
            f'<div class="step-text">{html.escape(q_text)} <span class="expected-ans">[{html.escape(ans)}]</span></div>'
            f'</div>'
            for badge, q_text, ans in prof["steps"]
        )

        p_left = 2 + (pos - 1) * 2 + 1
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
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูประเด็นคำพูดและคำถามซักค้านที่หน้าขวาถัดไป →</span>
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
                <span class="tag-pill">รายการที่ {pos} / {len(txs)} จ.{idx} ({pr_str} | SOT PDF: {html.escape(sot_str)})</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:11.8px; line-height:1.35;">
                <div><strong>ฐานความผิด:</strong> <strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง) &nbsp;|&nbsp; <strong style="color:#1d4ed8;">[ไซเบอร์]</strong> พ.ร.บ.คอมฯ ม.๑๔(๑) &nbsp;|&nbsp; <strong style="color:#92400e;">[โทษ]</strong> ป.อ. ม.๙๑ (กระทง {idx}) &nbsp;|&nbsp; <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๔๓๘ + ม.๒๒๔ (๕%/ปี){proxy_law}</div>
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

    jump_options.append('<option value="#appendix-audit">📎 ภาคผนวก: ยอดโอนคืน &amp; รายการคัดแยก</option>')

    refund_rows = "".join(
        f'<tr><td class="num-col">{html.escape(str(r["date"]))}</td>'
        f'<td class="num-col">{html.escape(str(r["time"]))}</td>'
        f'<td class="amt-col">{(r["amount"] or 0):,.2f}</td>'
        f'<td>{html.escape(str(r.get("sender") or ""))}</td>'
        f'<td class="num-col">หน้า {html.escape(str(r["page"]))}</td>'
        f'<td><code>{html.escape(str(r["ref_id"]))}</code></td></tr>'
        for r in audit.get("defendant_refunds", [])
    ) or '<tr><td colspan="6" style="text-align:center;">ไม่มี</td></tr>'

    excluded_rows = "".join(
        f'<tr><td>{html.escape(e["category"])}</td>'
        f'<td><code>{html.escape(e["file_name"])}</code></td>'
        f'<td class="num-col">{html.escape(e["date"])}</td>'
        f'<td class="amt-col">{html.escape(e["amount"])}</td>'
        f'<td>{html.escape(e["reason"])}</td></tr>'
        for e in audit.get("excluded_audit", [])
    ) or '<tr><td colspan="5" style="text-align:center;">ไม่มี</td></tr>'

    dup_rows = "".join(
        f'<tr><td><code>{html.escape(str(d["ref_id"]))}</code></td>'
        f'<td><code>{html.escape(d["file"])}</code></td>'
        f'<td class="amt-col">{(d["amount"] or 0):,.2f}</td>'
        f'<td>{html.escape(d["note"])}</td></tr>'
        for d in audit.get("duplicate_slips", [])
    ) or '<tr><td colspan="4" style="text-align:center;">ไม่มี</td></tr>'

    cum_total = 48130.0 + 39740.0 + m["net_loss_thb"]

    full_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>แฟ้มสำนวนพยานหลักฐาน V.1 แชท 3 (SOT: Conversation_evidence201-323.pdf)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
  <style>#appendix-audit .court-table th, #appendix-audit .court-table td {{ padding: 3px 6px; }}</style>
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">📘 V.1 แชท 3 (SOT: Conversation_evidence201-323.pdf): {len(txs)} รายการ (จ.37–จ.59 | {m['net_loss_thb']:,.2f} บ.) | {m['total_dicut_pages']} หน้า</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {"".join(jump_options)}
      </select>
      <a class="tb-btn" href="V1_Set3_201-323_A4_CANVAS.pdf" target="_blank">📄 PDF แชท {m['total_dicut_pages']} หน้า</a>
      <button class="tb-btn primary" onclick="window.print()">🖨️ พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  <!-- ==================== COVER PAGE ==================== -->
  <section class="a4-page" id="cover">
    <div class="page-header">
      <div class="ph-left">แฟ้มสำนวนสืบพยานและซักค้าน — V.1 แชท 3 (SOT GROUNDED)</div>
      <div class="ph-right">รหัสชุด: V1-SET-03 (SOT {data['sot_pdf_total_pages']} หน้า)</div>
    </div>
    <div class="page-body">
      <div class="cover-box">
        <div class="cover-kicker">สำนวนพยานหลักฐานดิจิทัล • อ้างอิง Conversation_evidence201-323.pdf เป็น SOT สูงสุด</div>
        <h1 class="cover-h1">V.1 แชทที่ 1 ชุดที่ 3 : นางสาว จิณห์นิภา ประสาทเขตรการ (และบัญชีตัวกลาง)</h1>
        <div class="cover-sub">ช่วงเวลาตาม SOT จริง: 28 มีนาคม 2568 – 2 ตุลาคม 2568 (หมายพยานต่อเนื่อง จ.37 – จ.59 ต่อจาก V.1 แชท 2)</div>
        <table class="court-table">
          <tr>
            <th style="width:32%;">แหล่งความจริงต้นทาง (SOT)</th>
            <td><code>Conversation_evidence201-323.pdf</code> ({data['sot_pdf_total_pages']} หน้า) เทียบพิกเซลกับภาพดิบใน <code>แชทที่ 1</code> + กู้ 8 ไฟล์ที่ขาด (202, 204, 206, 211, 213, 215, 217, 219) จาก SOT PDF ครบ 123/123</td>
          </tr>
          <tr>
            <th>จำนวนหน้าแชทต่อเนื่อง (Dicut_Chat)</th>
            <td><strong>{m['total_dicut_pages']} หน้า</strong> (จัดลำดับเวลาต่อเนื่องบนแคนวาส <code>807×1115 px</code>)</td>
          </tr>
          <tr>
            <th>ธุรกรรมโอนเงินยืนยันจริง (จ.37–จ.59)</th>
            <td><strong>{len(txs)} รายการ</strong> — ยอดเงินโอนรวม <strong>{m['net_loss_thb']:,.2f} บาท</strong> (รวมสลิปในแชท, สลิปอัลบั้มขาวจับคู่คลัง 2,835 รูป, สลิปย่อยอัลบั้ม และบัญชีตัวกลางอนุชิต)</td>
          </tr>
          <tr>
            <th>จำเลยโอนคืนในแชท (ภาคผนวก)</th>
            <td><strong>{m['defendant_refunds_count']} รายการ</strong> ({m['defendant_refunds_thb']:,.2f} บาท: 5,000 + 1,400 + 600 + 8,000 + 1,500) — ยอดสุทธิหลังหักโอนคืนชุดที่ 3 = <strong>{m['net_loss_thb'] - m['defendant_refunds_thb']:,.2f} บาท</strong></td>
          </tr>
          <tr>
            <th>ความต่อเนื่องสะสมทั้ง V.1 (ชุด 1+2+3)</th>
            <td>รวม <strong>20 + 16 + 23 = 59 รายการ</strong> (จ.1–จ.59) | ยอดโอนออกรวม <strong>48,130.00 + 39,740.00 + {m['net_loss_thb']:,.2f} = {cum_total:,.2f} บาท</strong></td>
          </tr>
        </table>
      </div>
      <div class="sec-block">
        <div class="sec-head dark"><span>หลักการประมวลผลชุดข้อมูลนี้ (Locked Ref. Template &amp; Zero-Drop SOT)</span><span>ISO/IEC 27037</span></div>
        <div class="sec-content">
          <p style="margin:0 0 4px;">1. <strong>ยึด SOT 100%:</strong> ตรวจสอบทุกหน้าของ <code>Conversation_evidence201-323.pdf</code> เทียบพิกเซลกลับภาพดิบและกู้ภาพที่ขาด 8 ไฟล์จากหน้า PDF ต้นฉบับจนครบ 123 ช่วง และกู้สลิป 18,000 บ. (31 มี.ค. 09:01) ที่ขึ้นกล่องขาวอัลบั้มหน้า 109 จากคลัง 2,835 รูป + สลิปย่อย 275 บ. (17 เม.ย.) ในอัลบั้มหน้า 430</p>
          <p style="margin:0 0 4px;">2. <strong>คัดกรองบัญชีตัวเอง/บุคคลภายนอก/Outflows ออก 100%:</strong> แยกสลิปโอนระหว่างบัญชีผู้เสียหายเอง 3 ใบ (19,000 บ.), สลิปเก่า 4 มี.ค. ที่จำเลยส่งซ้ำในหน้า 784, สลิปนอกแชทและช่วงไลน์ V.2/V.3 (พ.ค.–ก.ย.) และสลิปจำเลยโอนให้ผู้อื่นออกอย่างโปร่งใส</p>
          <p style="margin:0;">3. <strong>เทมเพลตมาตรฐานเดียวกับ V.1 แชท 1–2:</strong> ใช้โครงสร้างหน้าซ้าย–ขวาครบข้อ ๒–๕ ป้ายกฎหมาย CSS ปลอดอิโมจิ พร้อมวิเคราะห์องค์ประกอบและไทม์ไลน์เฉพาะกรรม</p>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>แฟ้มสำนวน V.1 แชท 3 (SOT Grounded) — Clean Court Edition</span>
      <span>หน้า 1 / {total_pages_est}</span>
    </div>
  </section>

  <!-- ==================== TOC PAGE ==================== -->
  <section class="a4-page" id="toc">
    <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
      <div class="ph-left">สารบัญสืบค้นเร็ว — ธุรกรรมที่สอดคล้องกับ SOT ({len(txs)} รายการ: จ.37–จ.59)</div>
      <div class="ph-right">ยอดโอน {m['net_loss_thb']:,.2f} บาท</div>
    </div>
    <div class="page-body">
      <table class="court-table" style="font-size:11.2px; line-height:1.25;">
        <thead>
          <tr>
            <th style="width:46px; text-align:center; padding:3px 4px;">หมาย</th>
            <th style="width:120px; text-align:center; padding:3px 4px;">วัน / เวลา</th>
            <th style="padding:3px 5px;">ผู้รับโอน</th>
            <th style="width:98px; text-align:right; padding:3px 5px;">จำนวนเงิน</th>
            <th style="width:86px; text-align:center; padding:3px 4px;">แชทประเด็น</th>
            <th style="padding:3px 5px;">ไฟล์หลักฐาน</th>
          </tr>
        </thead>
        <tbody>
          {"".join(toc_rows)}
        </tbody>
      </table>
    </div>
    <div class="page-footer" style="margin-top:4px; padding-top:3px;">
      <span>สารบัญ V.1 แชท 3 — คลิกที่หมายเลขหมาย จ. เพื่อกระโดดไปยังชุดคู่พยานหลักฐาน</span>
      <span>หน้า 2 / {total_pages_est}</span>
    </div>
  </section>

  {"".join(spread_sections)}

  <!-- ==================== APPENDIX PAGE 1 ==================== -->
  <section class="a4-page" id="appendix-audit">
    <div class="page-header" style="margin-bottom:4px; padding-bottom:3px;">
      <div class="ph-left">ภาคผนวก (๑/๒): รายการจำเลยโอนคืนและรายการคัดแยก (Forensic Audit)</div>
      <div class="ph-right">Zero Hallucination &amp; Transparency</div>
    </div>
    <div class="page-body" style="gap:5px;">
      <div class="sec-block">
        <div class="sec-head dark" style="padding:3px 8px; font-size:12.5px;"><span>๑. รายการจำเลยโอนคืนในแชท (แสดงเพื่อความสุจริตสองด้าน)</span><span>Reconciliation</span></div>
        <div class="sec-content" style="padding:4px 7px; font-size:10.5px; line-height:1.22;">
          <table class="court-table">
            <thead><tr><th>วันที่</th><th>เวลา</th><th style="text-align:right;">จำนวนเงิน</th><th>ผู้โอน</th><th>หน้าแชท</th><th>รหัสอ้างอิง</th></tr></thead>
            <tbody>{refund_rows}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head" style="padding:3px 8px; font-size:12.5px;"><span>๒. รายการที่คัดออกเพื่อความโปร่งใสและป้องกันการนับซ้ำ</span><span>SOT Guard</span></div>
        <div class="sec-content" style="padding:4px 7px; font-size:10.4px; line-height:1.22;">
          <table class="court-table">
            <thead><tr><th>หมวดคัดออก</th><th>ไฟล์/จุดอ้างอิง</th><th>วันที่</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลการคัดออก</th></tr></thead>
            <tbody>{excluded_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    <div class="page-footer" style="margin-top:3px; padding-top:2px;">
      <span>ภาคผนวก (๑/๒) — ยอดโอนคืนและรายการคัดแยกออกจากสำนวน</span>
      <span>หน้า {total_pages_est - 1} / {total_pages_est}</span>
    </div>
  </section>

  <!-- ==================== APPENDIX PAGE 2 ==================== -->
  <section class="a4-page" id="appendix-dedup">
    <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
      <div class="ph-left">ภาคผนวก (๒/๒): สารบัญสลิปสำเนาซ้ำซ้อนที่คัดออก (3D Dedup Ledger)</div>
      <div class="ph-right">Zero Double-Counting</div>
    </div>
    <div class="page-body" style="gap:7px;">
      <div class="sec-block">
        <div class="sec-head dark" style="padding:4px 9px; font-size:13px;"><span>๓. สลิปสำเนาซ้ำซ้อนในคลังและเพิ่มเติม 35 รายการที่คัดออก ({len(audit.get('duplicate_slips', []))} กลุ่ม)</span><span>3D Dedup</span></div>
        <div class="sec-content" style="padding:5px 8px; font-size:11.5px; line-height:1.3;">
          <table class="court-table">
            <thead><tr><th>รหัสอ้างอิง</th><th>ไฟล์ซ้ำ / จุดซ้ำ (คัดออก)</th><th style="text-align:right;">จำนวนเงิน</th><th>หมายเหตุต้นฉบับ</th></tr></thead>
            <tbody>{dup_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    <div class="page-footer" style="margin-top:5px; padding-top:3px;">
      <span>ภาคผนวก (๒/๒) — ตรวจสอบความซ้ำซ้อนและความบริสุทธิ์ของข้อมูล V.1 แชท 3</span>
      <span>หน้า {total_pages_est} / {total_pages_est}</span>
    </div>
  </section>
</body>
</html>"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"[HTML OK] Built {OUT_HTML} ({len(txs)} counts จ.37-จ.59, {total_pages_est} printable A4 pages).", flush=True)


if __name__ == "__main__":
    main()
