# -*- coding: utf-8 -*-
"""
Rebuild V2_Chat2_COURT_DOCUMENT.html (Step 4: Self-Contained Clean Court A4 Edition).
Follows the LOCKED Reference Template from V.1:
  - Clarifies ZERO new Plaintiff transfers (exhibit numbering remains sequentially locked at จ.59;
    ready for V.3 to continue seamlessly at จ.60).
  - Presents 2 Reference Forensic Spreads (V2-REF-01: 5,000 THB Refund 4 Mar 68, V2-REF-02: Written
    Debt Admission + Nui Left Chat 2 Oct 68) + Forensic Cross-File Audit Appendix (6 A4 pages total).
  - Pure CSS badges, ZERO Type3 Color Emoji.
"""
import html
import json
import os
import shutil

from v2_forensic_profiles import V2_PROFILES

OUT_ROOT = "Knowledge/V2_Chat2"
CSS_SRC = "Knowledge/V1_Set1_1-100/binder.css"
CSS_DST = os.path.join(OUT_ROOT, "binder.css")
DATA_JSON = os.path.join(OUT_ROOT, "V2_Chat2_6AGENTS_DATA.json")
OUT_HTML = os.path.join(OUT_ROOT, "V2_Chat2_COURT_DOCUMENT.html")


def mode_badge(mode):
    if mode == "DEFENDANT_REFUND_INCHAT":
        return "สลิปจำเลยโอนคืน (หักยอดสุจริต)"
    return "หลักฐานพฤติการณ์และรับสภาพหนี้ SOT"


def main():
    if os.path.exists(CSS_SRC):
        shutil.copy2(CSS_SRC, CSS_DST)

    with open(DATA_JSON, encoding="utf-8") as f:
        data = json.load(f)

    items = data["ref_items"]
    m = data["metrics"]
    audit = data["audit"]

    total_pages_est = 1 + len(items) * 2 + 1  # Cover + 2*2 spreads + Appendix = 6 pages

    jump_options = [
        '<option value="#cover">📄 หน้าปก &amp; สรุปคดี V.2 ไลน์ที่ 2 (SOT)</option>',
    ]
    spread_sections = []

    for pos, item in enumerate(items, start=1):
        code = item["ref_code"]
        amt_str = f"{item['amount']:,.2f} บาท" if item["amount"] > 0 else "หลักฐานข้อความ & พฤติการณ์ (0.00 บาท)"
        jump_options.append(f'<option value="#ref-{pos}">{code}: {html.escape(item["title"])}</option>')

        slip_rel = item.get("slip_crop")
        strip_rel = item["issue_strip_rel"]
        sot_str = ", ".join(str(p) for p in (item.get("sot_pdf_pages") or [])[:8]) or "-"
        pgs_str = ", ".join(str(p) for p in item["selected_strip_pages"])

        if slip_rel:
            left_col = (
                f'<div class="evidence-col">'
                f'<div class="evidence-col-label">หลักฐานสลิปโอนคืน (จำเลย → ผู้เสียหาย)</div>'
                f'<div style="font-size:10.5pt;font-weight:700;color:#1e293b;margin-bottom:2px;">สลิปที่ดูดตรงจากแชท V.2 SOT</div>'
                f'<img class="evidence-img dual" style="max-height:195mm;" src="{html.escape(slip_rel)}" alt="{code} Slip" />'
                f'</div>'
            )
            right_col = (
                f'<div class="evidence-col">'
                f'<div class="evidence-col-label">บริบทแชทไล่ประเด็น (V.2 หน้า {pgs_str})</div>'
                f'<img class="evidence-img dual" style="max-height:195mm;" src="{html.escape(strip_rel)}" alt="{code} Strip" />'
                f'</div>'
            )
            exhibit_html = f'<div class="evidence-grid-2">{left_col}{right_col}</div>'
        else:
            exhibit_html = (
                f'<div class="evidence-grid-2">'
                f'<div class="evidence-col" style="grid-column: 1 / -1;">'
                f'<div class="evidence-col-label">ภาพแชทประกอบหลักฐานสำคัญจาก V.2 SOT (หน้า {pgs_str} — คำรับสภาพหนี้ → ทวงเงิน → Nui ออกจากแชท)</div>'
                f'<img class="evidence-img" style="max-height:198mm; width:auto; margin:0 auto;" src="{html.escape(strip_rel)}" alt="{code} Strip" />'
                f'</div></div>'
            )

        prof = V2_PROFILES[code]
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
              <span><strong>ผู้เกี่ยวข้อง:</strong> {html.escape(item['sender'])}</span>
              <span><strong>ที่มา:</strong> {html.escape(mode_badge(item['evidence_mode']))}</span>
              <span><strong>มูลค่า:</strong> {amt_str}</span>
            </div>

            {exhibit_html}

            <div class="meta-strip" style="font-size:11pt;">
              <span><strong>หน้า V.2:</strong> หน้า {pgs_str} (PDF SOT: {html.escape(sot_str)})</span>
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
                <span>ข้อ ๒. ข้อมูลธุรกรรม &amp; บริบทหลักฐาน (Agent 2)</span>
                <span class="tag-pill">{html.escape(mode_badge(item['evidence_mode']))}</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:12.2px; line-height:1.38;">
                <table class="court-table">
                  <tr>
                    <th style="width:16%;">วัน/เวลา</th>
                    <td style="width:34%;">{html.escape(prof['thai_datetime'])}</td>
                    <th style="width:16%;">มูลค่าอ้างอิง</th>
                    <td style="width:34%;"><strong>{amt_str}</strong></td>
                  </tr>
                  <tr>
                    <th>ผู้เกี่ยวข้อง</th>
                    <td>{html.escape(item['receiver'])}</td>
                    <th>ข้อมูลสลิป/แชท</th>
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
                <span class="tag-pill">{code} (หน้า {pgs_str} | SOT PDF: {html.escape(sot_str)})</span>
              </div>
              <div class="sec-content" style="padding:6px 10px; font-size:11.8px; line-height:1.35;">
                <div><strong>ฐานความผิดประกอบ:</strong> <strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง) &nbsp;|&nbsp; <strong style="color:#1d4ed8;">[ไซเบอร์]</strong> พ.ร.บ.คอมฯ ม.๑๔(๑) &nbsp;|&nbsp; <strong style="color:#92400e;">[พฤติการณ์]</strong> เจตนาหลบหนี/รับสภาพหนี้ &nbsp;|&nbsp; <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๑๙๓/๑๔</div>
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

    jump_options.append('<option value="#appendix-audit">📎 ภาคผนวก: ยอดโอนคืน V.2 &amp; การคัดกรองซ้ำข้ามไฟล์</option>')

    refund_rows = "".join(
        f'<tr><td class="num-col">{html.escape(str(r["date"]))}</td>'
        f'<td class="num-col">{html.escape(str(r["time"]))}</td>'
        f'<td class="amt-col">{(r["amount"] or 0):,.2f}</td>'
        f'<td>{html.escape(str(r.get("sender") or ""))}</td>'
        f'<td class="num-col">{html.escape(str(r["page"]))}</td>'
        f'<td><code>{html.escape(str(r["ref_id"]))}</code></td></tr>'
        for r in audit.get("defendant_refunds", [])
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
  <title>แฟ้มพยานหลักฐาน V.2 ไลน์ที่ 2 (SOT: Conversation_evidenceV.2.pdf)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <div class="screen-toolbar">
    <div class="toolbar-left">
      <span class="toolbar-title">📘 V.2 ไลน์ที่ 2 (SOT: Conversation_evidenceV.2.pdf): 0 กระทงใหม่ | คืน 5,000.00 บ. + หลักฐานออกจากแชท | {m['total_dicut_pages']} หน้า</span>
    </div>
    <div class="toolbar-actions">
      <select class="tb-jump" onchange="if(this.value) location.hash=this.value;">
        {"".join(jump_options)}
      </select>
      <a class="tb-btn" href="V2_Chat2_A4_CANVAS.pdf" target="_blank">📄 PDF แชท {m['total_dicut_pages']} หน้า</a>
      <button class="tb-btn primary" onclick="window.print()">🖨️ พิมพ์ / บันทึก PDF (A4)</button>
    </div>
  </div>

  <!-- ==================== COVER PAGE ==================== -->
  <section class="a4-page" id="cover">
    <div class="page-header">
      <div class="ph-left">แฟ้มตรวจสอบและพยานหลักฐานประกอบ — V.2 ไลน์ที่ 2 (SOT GROUNDED)</div>
      <div class="ph-right">รหัสชุด: V2-CHAT-02 (SOT {data['sot_pdf_total_pages']} หน้า)</div>
    </div>
    <div class="page-body">
      <div class="cover-box">
        <div class="cover-kicker">สำนวนพยานหลักฐานดิจิทัล • อ้างอิง Conversation_evidenceV.2.pdf เป็น SOT สูงสุด</div>
        <h1 class="cover-h1">V.2 ไลน์ที่ 2 (แชทที่ 2) : นางสาว จิณห์นิภา ประสาทเขตรการ</h1>
        <div class="cover-sub">ช่วงเวลาตาม SOT: 4 มีนาคม 2568 – 16 มีนาคม 2568 (ต่อเนื่องเหตุการณ์ถึง Nui ออกจากแชท 2 ตุลาคม 2568)</div>
        <table class="court-table">
          <tr>
            <th style="width:32%;">แหล่งความจริงต้นทาง (SOT)</th>
            <td><code>Conversation_evidenceV.2.pdf</code> ({data['sot_pdf_total_pages']} หน้า) เทียบพิกเซลกับภาพดิบใน <code>แชทที่ 2</code> (5 ไฟล์) + กู้ไฟล์ที่ขาด <code>chat2 (3).jpg</code> จาก SOT PDF หน้า 13–19 ครบ 6/6</td>
          </tr>
          <tr>
            <th>จำนวนหน้าแชทต่อเนื่อง (Dicut_Chat)</th>
            <td><strong>{m['total_dicut_pages']} หน้า</strong> (เรียงลำดับบนแคนวาส <code>807×1115 px</code>)</td>
          </tr>
          <tr>
            <th>ธุรกรรมผู้เสียหายโอนออกใหม่ใน V.2</th>
            <td><strong>0 รายการ (0.00 บาท)</strong> — ไม่พบสลิปผู้เสียหายโอนเข้าจำเลยรายการใหม่ในห้อง V.2 (เลขหมายพยานสะสมคงที่ <strong>จ.1–จ.59 | 266,053.00 บ.</strong> พร้อมส่งต่อ <strong>จ.60</strong> ให้ชุด V.3)</td>
          </tr>
          <tr>
            <th>สลิปจำเลยโอนคืนที่พบใน V.2</th>
            <td><strong>1 รายการ (5,000.00 บาท)</strong> — วันที่ <strong>4 มี.ค. 2568 เวลา 14:24 น.</strong> (หน้า 20, Ref <code>202503041402087818</code>)</td>
          </tr>
          <tr>
            <th>ผลตรวจซ้ำข้ามห้องแชท (Zero-Overlap)</th>
            <td>ตรวจพบว่าข้อความใน <code>V.2</code> สอดคล้องทับซ้อนกับช่วงท้ายของ <code>V.1 แชท 3 (หน้า 777–808)</code> จึงคัดแยกสลิปและแชทซ้ำออก 100% คงเหลือเฉพาะพยานหลักฐานประกอบสำคัญ 2 ชุด (<code>V2-REF-01, V2-REF-02</code>)</td>
          </tr>
        </table>
      </div>
      <div class="sec-block">
        <div class="sec-head dark"><span>หลักการประมวลผลชุด V.2 (Zero-Duplication &amp; Cross-Chat Verification)</span><span>ISO/IEC 27037</span></div>
        <div class="sec-content">
          <p style="margin:0 0 5px;">1. <strong>ยึด SOT 100% &amp; กู้ไฟล์ที่ขาด:</strong> เทียบพิกเซลทุกหน้าของ <code>Conversation_evidenceV.2.pdf</code> กลับภาพดิบและกู้ <code>chat2 (3).jpg</code> (หน้า 13–19) ครบ 6 ช่วง</p>
          <p style="margin:0 0 5px;">2. <strong>ห้ามสร้างเลขหมายพยานซ้ำ:</strong> แม้ช่วงเวลา 4–16 มี.ค. 68 จะทับกับ <code>V.1 แชท 2</code> แต่ผู้เสียหายโอนจริงอยู่ในห้อง <code>V.1 (จ.27–จ.31)</code> หมดแล้ว จึงไม่นำสลิปเหล่านั้นมานับเบิ้ลใน <code>V.2</code></p>
          <p style="margin:0;">3. <strong>ดึงเฉพาะหลักฐานที่เพิ่มคุณค่าทางคดี:</strong> ได้แก่ สลิปจำเลยคืน 5,000 บ. (<code>V2-REF-01</code>) คำรับสภาพหนี้หน้า 1 และเหตุการณ์ทวงบัญชี <code>ttb 922-9-87558-9</code> แล้ว <code>Nui ออกจากแชท</code> วันที่ 2 ต.ค. 68 (<code>V2-REF-02</code>)</p>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>แฟ้มตรวจสอบ V.2 ไลน์ที่ 2 (SOT Grounded) — Clean Court Edition</span>
      <span>หน้า 1 / {total_pages_est}</span>
    </div>
  </section>

  {"".join(spread_sections)}

  <!-- ==================== APPENDIX ==================== -->
  <section class="a4-page" id="appendix-audit">
    <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
      <div class="ph-left">ภาคผนวก: การตรวจสอบยอดโอนคืนและการคัดกรองความซ้ำซ้อน (V.2 Audit)</div>
      <div class="ph-right">Zero Double-Counting</div>
    </div>
    <div class="page-body" style="gap:7px;">
      <div class="sec-block">
        <div class="sec-head dark"><span>๑. รายการจำเลยโอนคืนในแชท V.2 (แสดงเพื่อความสุจริตสองด้าน)</span><span>Reconciliation</span></div>
        <div class="sec-content" style="padding:5px 8px; font-size:11.5px;">
          <table class="court-table">
            <thead><tr><th>วันที่</th><th>เวลา</th><th style="text-align:right;">จำนวนเงิน</th><th>ผู้โอน</th><th>หน้าแชท</th><th>รหัสอ้างอิง</th></tr></thead>
            <tbody>{refund_rows}</tbody>
          </table>
        </div>
      </div>

      <div class="sec-block">
        <div class="sec-head"><span>๒. รายการที่คัดกรองออกเพื่อป้องกันการนับสลิปซ้ำข้ามไฟล์ V.1–V.2</span><span>Cross-Chat Guard</span></div>
        <div class="sec-content" style="padding:5px 8px; font-size:11.2px;">
          <table class="court-table">
            <thead><tr><th>หมวดคัดออก</th><th>ไฟล์/จุดอ้างอิง</th><th>วันที่</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลการคัดออก</th></tr></thead>
            <tbody>{excluded_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    <div class="page-footer">
      <span>ภาคผนวกตรวจสอบความซ้ำซ้อนระหว่างไลน์ V.1 และ V.2 — Clean Court Edition</span>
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
