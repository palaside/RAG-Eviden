# -*- coding: utf-8 -*-
"""
Rebuild V4_Chat4_COURT_DOCUMENT.html (Step 4: Self-Contained Clean Court A4 Edition).
Follows the LOCKED Reference Template from V.1 / V.2:
  - Clarifies ZERO new Plaintiff transfers (exhibit numbering remains sequentially locked at จ.114 across V.1-V.4).
  - Presents 2 Reference Forensic Spreads (V4-REF-01: Debt Admission 700,000 + Sign Contract Offer;
    V4-REF-02: Defiant Civil-Court Evasion Taunt 'เดี๋ยวไปปรานอมในศาลเอา')
    + Grand 4-Volume Summary & Forensic Cross-File Audit Appendix (6 A4 pages total).
  - Pure CSS badges, ZERO Type3 Color Emoji.
"""
import html
import json
import os
import shutil

from v4_forensic_profiles import V4_PROFILES

OUT_ROOT = "Knowledge/V4_Chat4"
CSS_SRC = "Knowledge/V1_Set1_1-100/binder.css"
CSS_DST = os.path.join(OUT_ROOT, "binder.css")
DATA_JSON = os.path.join(OUT_ROOT, "V4_Chat4_6AGENTS_DATA.json")
OUT_HTML = os.path.join(OUT_ROOT, "V4_Chat4_COURT_DOCUMENT.html")


def mode_badge(mode):
    if mode == "WRITTEN_DEBT_ADMISSION":
        return "หลักฐานรับสภาพหนี้และขอเซ็นสัญญา (SOT)"
    return "หลักฐานพฤติการณ์ท้าทายและเจตนาหลบเลี่ยงคดี (SOT)"


def main():
    if os.path.exists(CSS_SRC):
        shutil.copy2(CSS_SRC, CSS_DST)

    with open(DATA_JSON, encoding="utf-8") as f:
        data = json.load(f)

    items = data["ref_items"]
    m = data["metrics"]
    audit = data["audit"]
    cum = data["cumulative_4vol"]

    total_pages_est = 1 + len(items) * 2 + 1  # Cover + 2*2 spreads + Appendix = 6 pages

    jump_options = [
        '<option value="#cover">หน้าปก &amp; สรุปคดี V.4 แชทที่ 4 (SOT)</option>',
    ]
    spread_sections = []

    for pos, item in enumerate(items, start=1):
        code = item["ref_code"]
        amt_str = "หลักฐานข้อความรับสภาพหนี้ &amp; พฤติการณ์ (0.00 บาท)"
        jump_options.append(f'<option value="#ref-{pos}">{code}: {html.escape(item["title"])}</option>')

        sot_str = ", ".join(f"P{p}" for p in (item.get("sot_pdf_pages") or [])) or "-"
        pgs_str = ", ".join(str(p) for p in item["selected_strip_pages"])

        left_col = (
            f'<div class="evidence-col">'
            f'<div class="evidence-col-label">{html.escape(item["left_label"])}</div>'
            f'<img class="evidence-img dual" style="max-height:198mm;" src="{html.escape(item["left_img_rel"])}" alt="{code} Left" />'
            f'</div>'
        )
        right_col = (
            f'<div class="evidence-col">'
            f'<div class="evidence-col-label">{html.escape(item["right_label"])}</div>'
            f'<img class="evidence-img dual" style="max-height:198mm;" src="{html.escape(item["right_img_rel"])}" alt="{code} Right" />'
            f'</div>'
        )
        exhibit_html = f'<div class="evidence-grid-2">{left_col}{right_col}</div>'

        prof = V4_PROFILES[code]
        steps_html = "".join(
            f'<div class="step-row">'
            f'<span class="step-badge">{html.escape(badge)}</span>'
            f'<div class="step-text">{html.escape(q_text)} <span class="expected-ans">[{html.escape(ans)}]</span></div>'
            f'</div>'
            for badge, q_text, ans in prof["steps"]
        )

        p_left = 1 + (pos - 1) * 2 + 1
        p_right = p_left + 1

        spread_sections.append(f"""
        <!-- ==================== SPREAD {code}: LEFT PAGE ==================== -->
        <section class="a4-page" id="ref-{pos}">
          <div class="page-header">
            <div class="ph-left">หลักฐานประกอบ {code} : {html.escape(item['title'])}</div>
            <div class="ph-right"><span class="exhibit-stamp">{code}</span></div>
          </div>
          <div class="page-body">
            <div class="meta-strip">
              <span><strong>คู่สนทนา:</strong> {html.escape(item['sender'])}</span>
              <span><strong>ที่มา:</strong> {html.escape(mode_badge(item['evidence_mode']))}</span>
              <span><strong>มูลค่า:</strong> {amt_str}</span>
            </div>

            {exhibit_html}

            <div class="meta-strip" style="font-size:11pt;">
              <span><strong>หน้า V.4 Dicut:</strong> หน้า {pgs_str} (PDF SOT: {html.escape(sot_str)})</span>
              <span><strong>รหัสอ้างอิง:</strong> {html.escape(str(item.get('ref_id') or '-'))}</span>
            </div>
          </div>
          <div class="page-footer">
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูคำถามซักค้านและข้อกฎหมายที่หน้าขวาถัดไป →</span>
            <span>หน้า {p_left} / {total_pages_est} | {code} (๑/๒)</span>
          </div>
        </section>

        <!-- ==================== SPREAD {code}: RIGHT PAGE ==================== -->
        <section class="a4-page">
          <div class="page-header" style="margin-bottom:6px; padding-bottom:4px;">
            <div class="ph-left">แผ่นซักค้านและข้อกฎหมาย — {code} ({html.escape(item['title'])})</div>
            <div class="ph-right">{amt_str}</div>
          </div>
          <div class="page-body" style="gap:6px;">

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๒. ข้อมูลบริบทและข้อเท็จจริงแห่งหลักฐาน (Agent 2)</span>
                <span class="tag-pill">{html.escape(mode_badge(item['evidence_mode']))}</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:12.2px; line-height:1.38;">
                <table class="court-table">
                  <tr>
                    <th style="width:16%;">วัน/เวลา</th>
                    <td style="width:34%;">{html.escape(prof['thai_datetime'])}</td>
                    <th style="width:16%;">ยอดสลิปใหม่</th>
                    <td style="width:34%;"><strong>0.00 บาท (ประกอบสำนวน จ.1–จ.114)</strong></td>
                  </tr>
                  <tr>
                    <th>ความเชื่อมโยง</th>
                    <td>{html.escape(item['receiver'])}</td>
                    <th>สาระสำคัญ</th>
                    <td>{html.escape(prof['slip_summary'])}</td>
                  </tr>
                </table>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๓. ถ้อยคำจำเลยคำต่อคำ &amp; จุดตายพิสูจน์เจตนา (Agent 3)</span>
                <span class="tag-pill">{html.escape(prof['typology'])}</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:12.2px; line-height:1.38;">
                <div class="quote-box" style="padding:5px 9px; margin-bottom:3px;">“{html.escape(prof['verbatim_quote'].strip('“”"'))}”</div>
                <div style="margin-top:2px; font-size:12px; line-height:1.36;"><strong>กลอุบาย/พฤติการณ์จิตวิทยา:</strong> {html.escape(prof['psy_analysis'])}</div>
                <div class="smoking-box" style="margin-top:3px; padding:4px 8px; font-size:12px; line-height:1.35;">
                  <span class="smoking-tag">จุดตาย (Smoking Gun):</span> {html.escape(prof['smoking_gun'])}
                </div>
              </div>
            </div>

            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๔. ฐานความผิด ไทม์ไลน์ และคำขอศาล (Agent 4–5)</span>
                <span class="tag-pill">{code} (หน้า {pgs_str} | SOT PDF: {html.escape(sot_str)})</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:11.8px; line-height:1.35;">
                <div><strong>ฐานความผิดประกอบ:</strong> <strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง) &nbsp;|&nbsp; <strong style="color:#1d4ed8;">[ไซเบอร์]</strong> พ.ร.บ.คอมฯ ม.๑๔(๑) &nbsp;|&nbsp; <strong style="color:#92400e;">[พฤติการณ์]</strong> เจตนาประวิง/ไม่สำนึกผิด &nbsp;|&nbsp; <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๑๙๓/๑๔</div>
                <div style="margin-top:2px;"><strong>วิเคราะห์องค์ประกอบ:</strong> {html.escape(prof['legal_analysis'])}</div>
                <div style="margin-top:2px;"><strong>ไทม์ไลน์เชื่อมโยง:</strong> {html.escape(prof['timeline_summary'])}</div>
                <div style="margin-top:2px;"><strong>แนวทางดำเนินคดี/หมายเรียก:</strong> {html.escape(prof['motion_summary'])}</div>
              </div>
            </div>

            <div class="sec-block" style="flex:1; display:flex; flex-direction:column;">
              <div class="sec-head dark" style="padding:4px 9px; font-size:13px;">
                <span>ข้อ ๕. ชุดคำถามซักค้านฉีกหน้าจำเลย Step-by-Step (Agent 6)</span>
                <span>ใช้ซักค้านคู่ {code}</span>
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
            <span>หน้า {p_right} / {total_pages_est} | {code} (๒/๒)</span>
          </div>
        </section>
        """)

    jump_options.append('<option value="#appendix-audit">ภาคผนวก: สรุปสะสม V.1–V.4 &amp; การคัดกรองข้อมูล V.4</option>')

    vol_rows_html = "".join(
        f'<tr><td><strong>{html.escape(r["volume"])}</strong></td>'
        f'<td class="num-col">{html.escape(r["exhibit_range"])}</td>'
        f'<td class="num-col">{r["dicut_pages"]:,}</td>'
        f'<td class="num-col">{r["verified_counts"]}</td>'
        f'<td class="amt-col">{r["gross_loss_thb"]:,.2f}</td>'
        f'<td class="num-col">{r["refund_counts"]}</td>'
        f'<td class="amt-col">{r["refund_thb"]:,.2f}</td></tr>'
        for r in cum["volumes"]
    )
    vol_rows_html += (
        f'<tr style="background:#fef3c7;font-weight:700;">'
        f'<td>รวมสะสมทั้ง ๔ ชุด (V.1 + V.2 + V.3 + V.4)</td>'
        f'<td class="num-col">จ.1–จ.{cum["total_verified_counts"]}</td>'
        f'<td class="num-col">{cum["total_dicut_pages"]:,}</td>'
        f'<td class="num-col">{cum["total_verified_counts"]}</td>'
        f'<td class="amt-col">{cum["total_gross_loss_thb"]:,.2f}</td>'
        f'<td class="num-col">{cum["total_refund_counts"]}</td>'
        f'<td class="amt-col">{cum["total_refund_thb"]:,.2f}</td></tr>'
    )

    excluded_rows = "".join(
        f'<tr><td>{html.escape(e["category"])}</td>'
        f'<td><code>{html.escape(e["file_name"])}</code></td>'
        f'<td class="num-col">{html.escape(e["date"])}</td>'
        f'<td class="amt-col">{html.escape(e["amount"])}</td>'
        f'<td>{html.escape(e["reason"])}</td></tr>'
        for e in audit.get("excluded_audit", [])
    )

    full_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>แฟ้มพยานหลักฐาน V.4 แชทที่ 4 (SOT: Conversation_evidenceV.4.pdf)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">V.4 แชทที่ 4 (SOT: Conversation_evidenceV.4.pdf): 0 กระทงใหม่ | หลักฐานรับสภาพหนี้ 700,000 + ท้าให้ฟ้องศาล | {m['total_dicut_pages']} หน้า</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {"".join(jump_options)}
      </select>
      <a class="tb-btn" href="V4_Chat4_A4_CANVAS.pdf" target="_blank">PDF แชท {m['total_dicut_pages']} หน้า</a>
      <button class="tb-btn primary" onclick="window.print()">พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  <!-- ==================== COVER PAGE ==================== -->
  <section class="a4-page" id="cover">
    <div class="page-header">
      <div class="ph-left">แฟ้มตรวจสอบและพยานหลักฐานประกอบ — V.4 แชทที่ 4 (SOT GROUNDED)</div>
      <div class="ph-right">รหัสชุด: V4-CHAT-04 (SOT {data['sot_pdf_total_pages']} หน้า)</div>
    </div>
    <div class="page-body">
      <div class="cover-box">
        <div class="cover-kicker">สำนวนพยานหลักฐานดิจิทัล • อ้างอิง Conversation_evidenceV.4.pdf เป็น SOT สูงสุด</div>
        <h1 class="cover-h1">V.4 แชทที่ 4 : นางสาว จิณห์นิภา ประสาทเขตรการ</h1>
        <div class="cover-sub">ช่วงเวลาตาม SOT: อังคารที่ 16 ธันวาคม 2568 เวลา 16:50 – 17:12 น. (เจรจาเซ็นรับสภาพหนี้)</div>
        <table class="court-table">
          <tr>
            <th style="width:32%;">แหล่งความจริงต้นทาง (SOT)</th>
            <td><code>Conversation_evidenceV.4.pdf</code> ({data['sot_pdf_total_pages']} หน้า: หน้า 1–4 ภาพแชทจริง, หน้า 5–7 หน้าขาวเปล่าคัดออก 100%)</td>
          </tr>
          <tr>
            <th>จำนวนหน้าแชทต่อเนื่อง (Dicut_Chat)</th>
            <td><strong>{m['total_dicut_pages']} หน้า</strong> (ต่อภาพซ้อนทับ <code>78 / 394 / 672 px</code> และตัดปุ่มเลื่อนออก จัดวางบนแคนวาส <code>807×1115 px</code>)</td>
          </tr>
          <tr>
            <th>ธุรกรรมโอนเงินใหม่ใน V.4</th>
            <td><strong>0 รายการ (0.00 บาท)</strong> — ไม่มีสลิปโอนเงินในแชท V.4 (คงเลขหมายพยานสะสมตลอดคดีที่ <strong>จ.1–จ.114 = {cum['total_gross_loss_thb']:,.2f} บ.</strong> / หักโอนคืน 15 ครั้ง {cum['total_refund_thb']:,.2f} บ. เหลือสุทธิ <strong>{cum['net_after_refunds_thb']:,.2f} บ.</strong>)</td>
          </tr>
          <tr>
            <th>คุณค่าเชิงนิติวิทยาศาสตร์ (Smoking Gun)</th>
            <td>เป็นหลักฐาน <strong>รับสภาพหนี้</strong> ('ส่งมาจะเซ็นให้ / ใส่ยอดมาให้เรียบร้อย' + ไม่โต้แย้งยอด <strong>700,000 บ.</strong>) และพิสูจน์ <strong>เจตนาท้าทายบิดผันเป็นคดีแพ่ง</strong> ('ถ้าไม่พอใจอย่างไงก็ไปฟ้องกผ้ได้ / เดี๋ยวไปปรานอมในศาลเอา')</td>
          </tr>
          <tr>
            <th>ผลตรวจซ้ำข้ามคลังข้อมูล (Audit Guard)</th>
            <td>ตรวจพบว่าภาพหน้า 1–4 ตรงกับ <code>LINE_capture_800685770.061982.jpg</code> ที่คัดออกจาก V.3 แล้ว และตรวจคัดกรองสลิป ธ.ค. 68 ใน <code>Done/</code> (5 ไฟล์) กับ Excel (2 แถว) ออก 100% เพื่อความบริสุทธิ์ของสำนวน</td>
          </tr>
        </table>
      </div>
      <div class="sec-block">
        <div class="sec-head dark"><span>สาระสำคัญประจำชุด V.4 (ฉบับปิดสำนวนครบ ๔ ชุด V.1–V.4)</span><span>ISO/IEC 27037</span></div>
        <div class="sec-content">
          <p style="margin:0 0 5px;">1. <strong>ยึด SOT 100% &amp; ต่อภาพไร้รอยต่อ:</strong> <code>Conversation_evidenceV.4.pdf</code> มีภาพแชท 4 หน้า (<code>xref 9, 12, 15, 18</code>) และหน้าขาว 3 หน้า (P5–P7) ต่อรวมได้ 3 หน้าต่อเนื่องสมบูรณ์ครบทุกถ้อยคำตั้งแต่ <code>16:50</code> ถึง <code>17:12 น.</code></p>
          <p style="margin:0 0 5px;">2. <strong>V4-REF-01 (รับสภาพหนี้ 700,000 บ.):</strong> จำเลยไม่ปฏิเสธยอด 700,000 บ. ที่โจทก์ทวง ทั้งยังขอให้โจทก์ 'ใส่ยอดมาให้เรียบร้อย / ส่งมาจะเซ็นให้' แต่บีบมัดมือชกขอผ่อนเดือนละ 3,000 บ. (เท่ากับ 25 ปี) ทั้งที่อ้างว่ามีรายได้ 15,000 บ./เดือน</p>
          <p style="margin:0;">3. <strong>V4-REF-02 (ท้าฟ้องประนีประนอม):</strong> เมื่อโจทก์แย้งเรื่องยอดผ่อน จำเลยท้าให้ฟ้อง 'เดี๋ยวไปปรานอมในศาลเอา / แจ้งมาเพื่อบอกเท่านั้น' สะท้อนเจตนาประวิงการชดใช้และขาดความสำนึกผิดหลังกระทำความผิดอย่างชัดเจน</p>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>แฟ้มตรวจสอบ V.4 แชทที่ 4 (SOT Grounded) — Clean Court Edition</span>
      <span>หน้า 1 / {total_pages_est}</span>
    </div>
  </section>

  {"".join(spread_sections)}

  <!-- ==================== APPENDIX ==================== -->
  <section class="a4-page" id="appendix-audit">
    <div class="page-header" style="margin-bottom:4px; padding-bottom:2px;">
      <div class="ph-left">ภาคผนวก: สรุปยอดรวมสะสมทั้ง ๔ ชุด (V.1–V.4) &amp; การคัดกรองข้อมูล V.4</div>
      <div class="ph-right">Zero Double-Counting</div>
    </div>
    <div class="page-body" style="gap:5px;">
      <div class="sec-block">
        <div class="sec-head dark" style="padding:3px 8px; font-size:12.5px;"><span>๑. ตารางสรุปพยานหลักฐานและยอดความเสียหายสะสมครบทั้ง ๔ ชุด (V.1 + V.2 + V.3 + V.4)</span><span>Grand Summary</span></div>
        <div class="sec-content" style="padding:4px 7px; font-size:10.6px; line-height:1.26;">
          <table class="court-table">
            <thead><tr><th>ชุดสำนวน</th><th>ช่วงหมายพยาน</th><th style="text-align:right;">หน้า Dicut</th><th style="text-align:right;">กระทงโอน</th><th style="text-align:right;">ยอดโจทก์โอน (บาท)</th><th style="text-align:right;">ครั้งคืน</th><th style="text-align:right;">จำเลยโอนคืน (บาท)</th></tr></thead>
            <tbody>{vol_rows_html}</tbody>
          </table>
          <div style="margin-top:3px; font-size:10.4px; color:#334155; line-height:1.25;">
            <strong>สรุปยอดสุทธิเพื่อนำเสนอศาล (Reconciled Net Loss):</strong> ยอดโอนตามสลิปยืนยันในแชท 114 กระทง = <strong>{cum['total_gross_loss_thb']:,.2f} บาท</strong> ลบ ยอดจำเลยโอนคืนในแชท 15 รายการ = <strong>{cum['total_refund_thb']:,.2f} บาท</strong> → <strong>ยอดความเสียหายสุทธิตามสลิปแชทคงเหลือ = {cum['net_after_refunds_thb']:,.2f} บาท</strong> (อนึ่ง ยอดหนี้รวมที่โจทก์ทวงจำเลยในแชท V.4 คือ 700,000.00 บาท ซึ่งรวมส่วนต่าง/ยอดนอกสลิปแชทที่จำเลยไม่ได้โต้แย้ง)
          </div>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head" style="padding:3px 8px; font-size:12.5px;"><span>๒. รายการที่ตรวจสอบและคัดกรองออกในชุด V.4 (หน้าขาว / ภาพซ้ำข้ามโฟลเดอร์ / สลิป ธ.ค. 68 นอกแชท)</span><span>V.4 SOT Guard</span></div>
        <div class="sec-content" style="padding:4px 7px; font-size:10.4px; line-height:1.26;">
          <table class="court-table">
            <thead><tr><th>หมวดคัดออก</th><th>ไฟล์/จุดอ้างอิง</th><th>วันที่</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลการคัดออก</th></tr></thead>
            <tbody>{excluded_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    <div class="page-footer" style="margin-top:4px; padding-top:2px;">
      <span>ภาคผนวกสรุปสำนวนครบ ๔ ชุด (V.1–V.4) และตรวจสอบความซ้ำซ้อน V.4 — Clean Court Edition</span>
      <span>หน้า {total_pages_est} / {total_pages_est}</span>
    </div>
  </section>
</body>
</html>"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"[HTML OK] Built {OUT_HTML} ({total_pages_est} printable A4 pages).", flush=True)


if __name__ == "__main__":
    main()
