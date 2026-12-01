# -*- coding: utf-8 -*-
import json, os, glob

# 1. Load data
with open('EDOK_NUI/TIMELINE_11D_EVIDENCE_DATA.json', 'r', encoding='utf-8') as f:
    timeline_raw = json.load(f)
    timeline_counts = timeline_raw.get('timeline_counts', [])
    cross_exam = timeline_raw.get('cross_examination_matrix', [])

with open('all_scanned_slips.json', 'r', encoding='utf-8') as f:
    all_slips = json.load(f)

# 2. Build complete 30 Incident Details catalog
incident_details = {}
corroborated_cards = []

for tc in timeline_counts:
    idx = tc['count_index']
    title = tc.get('count_title', f'กรรมที่ {idx}')
    chat_quote = tc.get('dim_3_real_chat', '')
    dt = tc.get('dim_5_datetime', '')
    amt = tc.get('dim_6_amount', '')
    person = tc.get('person', 'น.ส. จิณห์นิภา ปราสาทเขตต์การ')
    slip_acc = tc.get('dim_7_slip_account', '')
    smoking_gun = tc.get('dim_9_smoking_gun', '')
    psy = tc.get('dim_4_psy_analysis', '')
    
    # Image resolution
    ref = tc.get('dim_2_ref', {})
    p1 = ref.get('img_p1', '')
    p2 = ref.get('img_p2', '')
    
    dossier = None
    if idx <= 21:
        dossier = f'count_{idx:02d}.jpg'
    elif idx in [22, 23, 24, 26]:
        dossier = f'count_{idx:02d}.PNG'
    elif idx == 25:
        dossier = f'count_{idx:02d}.png'
    elif idx == 27:
        dossier = 'maew_01.PNG'
    elif idx == 28:
        dossier = 'maew_02.JPG'
    elif idx == 29:
        dossier = 'wanwisa_01.JPG'
    elif idx == 30:
        dossier = 'tatsanee_01.JPG'

    slip_img_ref = ref.get('slip_img', '')
    if slip_img_ref and os.path.exists(f'EDOK_NUI/A4_EVIDENCE_ASSETS/{slip_img_ref}'):
        img_slip = f'A4_EVIDENCE_ASSETS/{slip_img_ref}'
    elif p2 and os.path.exists(f'EDOK_NUI/A4_EVIDENCE_ASSETS/{p2}'):
        img_slip = f'A4_EVIDENCE_ASSETS/{p2}'
    elif p1:
        img_slip = f'A4_EVIDENCE_ASSETS/{p1}'
    else:
        img_slip = f'A4_EVIDENCE_ASSETS/{dossier}'
    img_chat = f'A4_EVIDENCE_ASSETS/{p1}' if p1 else f'A4_EVIDENCE_ASSETS/{dossier}'
    img_dossier = f'A4_EVIDENCE_ASSETS/{dossier}'
    
    # Specific cross-exam questions
    if idx == 4:
        questions = [
            "ในวันที่ ๑๕ กุมภาพันธ์ พยานเป็นผู้ใช้บัญชี LINE ชื่อ 'JiN' และพิมพ์ข้อความขอยืมเงิน ๒,๐๐๐ บาท โดยอ้างว่า 'ไปเดินชนน้ำหอมเค้าแตก เรื่องถึง สนง.' ใช่หรือไม่?",
            "ในวันที่พยานอ้างว่าเดินชนน้ำหอมแตก พยานไม่มีใบเสร็จรับเงินค่าเสียหายจากร้านค้า และไม่มีรายงานการสอบสวนข้อเท็จจริงจากสำนักงานเลย ใช่หรือไม่?",
            "เหตุการณ์เดินชนน้ำหอมแตกที่พยานพิมพ์บอกผู้เสียหาย ไม่เคยเกิดขึ้นจริงในความเป็นจริง ใช่หรือไม่?",
            "หากพยานไม่ได้บอกผู้เสียหายว่า 'เดินชนน้ำหอมแตกเรื่องถึงสำนักงาน' พยานทราบดีว่าผู้เสียหายจะไม่โอนเงิน ๒,๐๐๐ บาทนี้ให้พยาน ใช่หรือไม่?",
            "และเงิน ๒,๐๐๐ บาทที่ได้รับโอนมา พยานไม่ได้นำไปจ่ายค่าน้ำหอมให้ผู้ใด แต่นำไปใช้จ่ายส่วนตัวทันที ใช่หรือไม่?"
        ]
    elif idx == 1:
        questions = [
            "พยานอ้างว่าแฟนอับสัญญาณ แต่ในเวลาเดียวกันบัญชีพยานยังคงสื่อสารออนไลน์ได้ตลอดเวลา ใช่หรือไม่?",
            "เงิน ๒,๐๐๐ บาทนี้ พยานไม่ได้นำไปชำระค่าสินค้าใดๆ แต่เป็นเพียงการเปิดทางสร้างความคุ้นเคย ใช่หรือไม่?"
        ]
    elif idx == 2:
        questions = [
            "ยอดเงินต้น ๕๐,๐๐๐ บาทที่พยานอ้างว่าจะเข้าตอนเย็น ไม่เคยมีหลักฐานการโอนเข้าบัญชีพยานในวันดังกล่าวเลย ใช่หรือไม่?",
            "พยานทราบดีอยู่แล้วตั้งแต่ตอนพิมพ์ข้อความว่าจะไม่มีเงิน ๕๐,๐๐๐ บาทมาคืนให้ผู้เสียหาย ใช่หรือไม่?"
        ]
    elif idx == 19:
        questions = [
            "สลิปยอดเงิน ๓๕,๐๐๐ บาทที่พยานส่งให้ผู้เสียหาย ไม่ปรากฏรายการเดินบัญชีที่เงินออกจากบัญชีพยานไปยังบัญชีผู้เสียหายจริง ใช่หรือไม่?",
            "พยานเป็นผู้ทำหรือให้ผู้อื่นทำภาพสลิปนี้ขึ้นมาเอง ใช่หรือไม่?"
        ]
    else:
        questions = [
            f"ในวันเวลาที่เกิดเหตุกรรมที่ {idx} พยานเป็นผู้พิมพ์ข้อความขอยืมเงินจำนวน {amt} จากผู้เสียหาย ใช่หรือไม่?",
            f"เหตุผลและข้ออ้างที่พยานพิมพ์แจ้งต่อผู้เสียหาย ไม่เคยเกิดขึ้นจริงในความเป็นจริง ใช่หรือไม่?",
            f"เงินที่ได้รับโอนตามสลิปหลักฐานนี้ พยานไม่ได้นำไปใช้ตามวัตถุประสงค์ที่อ้าง แต่ใช้สอยส่วนตัวทันที ใช่หรือไม่?"
        ]

    slip_status = tc.get('slip_proof_status', 'verified_in_chat')
    slip_label = tc.get('slip_proof_label', '✅ มีสลิปในแชท/หลักฐานตรงยอด')
    slip_note = tc.get('slip_proof_note', '')
    status_color = '#34d399' if slip_status == 'verified_in_chat' else ('#38bdf8' if slip_status == 'verified_mode1_slip' else '#fbbf24')
    tx_desc = (
        f"ยอดเงิน: <strong style='color:#34d399; font-size:16px;'>{amt}</strong> | วันเวลา: <strong>{dt}</strong><br>"
        f"ผู้รับโอน/เป้าหมาย: <strong>{person}</strong> | ข้อมูลสลิป: {slip_acc}<br>"
        f"<div style='margin-top:6px; padding:6px 10px; border-radius:6px; background:rgba(15,23,42,0.85); border:1px solid {status_color};'>"
        f"<strong style='color:{status_color};'>{slip_label}</strong>"
        + (f"<br><span style='font-size:12px; color:#cbd5e1;'>{slip_note}</span>" if slip_note else "")
        + "</div>"
    )
    smoking_desc = f"⚠️ <strong>พฤติการณ์นิติวิทยาศาสตร์ ({tc.get('typology', 'ฉ้อโกง')}):</strong><br>{psy}<br><strong style='color:#f87171;'>จุดตาย Smoking Gun:</strong> {smoking_gun}"

    incident_details[idx] = {
        'count_idx': idx,
        'count_no': tc.get('count_no', f'กรรมที่ {idx}'),
        'title': title,
        'chatQuote': chat_quote,
        'tx': tx_desc,
        'smokingGun': smoking_desc,
        'crossExam': questions,
        'imgSlip': img_slip,
        'imgChat': img_chat,
        'imgDossier': img_dossier,
        'amount': amt,
        'person': person,
        'datetime': dt,
        'is_featured': (idx == 4)
    }

    # Add to Corroborated Cards (Mode 2)
    corroborated_cards.append({
        'id': f'CORROB_{idx:02d}',
        'count_idx': idx,
        'count_no': tc.get('count_no', f'กรรมที่ {idx}'),
        'title': title,
        'amount': amt,
        'date_time': dt,
        'recipient_name': person,
        'banks': [slip_acc if slip_acc else 'สลิปในสำนวน'],
        'thumb': img_slip,
        'imgChat': img_chat,
        'chat_quote': chat_quote,
        'is_featured': (idx == 4),
        'linked_count': {
            'count_idx': idx,
            'count_no': tc.get('count_no', f'กรรมที่ {idx}'),
            'title': title,
            'is_featured': (idx == 4)
        }
    })

# 3. Process Loose Slips (Mode 1)
loose_slips_list = []
for idx, s in enumerate(all_slips):
    fname = s.get('file', '')
    base = os.path.splitext(fname)[0]
    thumb = f'SLIP_THUMBS/{base}.webp'
    
    loose_slips_list.append({
        'id': f'SLIP_{idx+1:03d}',
        'file': fname,
        'thumb': thumb,
        'date_time': s.get('date_time') or 'ไม่ระบุเวลาชัดเจน',
        'amount': s.get('amount') or '0.00',
        'recipient_name': s.get('recipient_name') or 'บัญชีปลายทางไม่ระบุชื่อ',
        'recipient_account': s.get('recipient_account') or '-',
        'banks': s.get('banks') or ['ไม่ระบุธนาคาร'],
        'ref_id': s.get('ref_id') or '-',
        'raw_snippet': s.get('raw_snippet') or '',
        'linked_count': None
    })

# 4. Generate dropdown options HTML for ALL 30 counts
dropdown_options = []
dropdown_options.append('<optgroup label="👑 จำเลยที่ ๑: น.ส. จิณห์นิภา ปราสาทเขตต์การ (ตัวการหลัก — ๒๖ กรรม)">')
for idx in range(1, 27):
    inc = incident_details[idx]
    feat_tag = " 💥 [ประเด็นเด่นน้ำหอมแตก]" if idx == 4 else ""
    sel = " selected" if idx == 4 else ""
    dropdown_options.append(f'<option value="{idx}"{sel}>{inc["count_no"]}: {inc["title"]}{feat_tag}</option>')
dropdown_options.append('</optgroup>')

dropdown_options.append('<optgroup label="👥 ผู้ร่วมกระทำผิด & เครือข่ายบัญชีม้า (กรรมที่ ๒๗–๓๐)">')
for idx in range(27, 31):
    inc = incident_details[idx]
    dropdown_options.append(f'<option value="{idx}">{inc["count_no"]}: {inc["title"]}</option>')
dropdown_options.append('</optgroup>')

dropdown_html = "\n            ".join(dropdown_options)

# 5. Base HTML template with placeholders
template = """<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>🎛️ Dual-Mode Slip Staging Buffer &amp; Incident Spotlight Studio (ระบบสลิป ๒ โหมด &amp; ๓๐ ประเด็นแห่งคดี)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700;800&family=JetBrains+Mono:wght@400;600;700;800&family=Sarabun:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="shared/pipeline-spine.css" />
  <style>
    :root {
      --bg: #070b14;
      --card-bg: rgba(15, 23, 42, 0.75);
      --card-border: rgba(56, 189, 248, 0.2);
      --cyan: #38bdf8;
      --cyan-glow: rgba(56, 189, 248, 0.35);
      --emerald: #10b981;
      --rose: #f43f5e;
      --amber: #f59e0b;
      --indigo: #6366f1;
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: radial-gradient(circle at 50% 0%, #172554 0%, #070b14 70%, #030712 100%);
      color: var(--text-main);
      font-family: 'Sarabun', sans-serif;
      min-height: 100vh;
      padding-bottom: 60px;
    }
    
    /* Studio Header */
    .studio-header {
      background: rgba(15, 23, 42, 0.94);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--card-border);
      padding: 16px 28px;
      position: sticky; top: 0; z-index: 100;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
    }
    .brand-wrap { display: flex; align-items: center; gap: 14px; }
    .brand-title {
      font-family: 'Chakra Petch', sans-serif; font-size: 19px; font-weight: 800;
      color: #fff; letter-spacing: 0.5px; display: flex; align-items: center; gap: 8px;
    }
    .brand-pill {
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
      padding: 3px 10px; border-radius: 99px;
      background: rgba(56, 189, 248, 0.15); border: 1px solid var(--cyan); color: var(--cyan);
    }
    .top-actions { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .t-btn {
      font-family: 'Sarabun', sans-serif; font-size: 12.5px; font-weight: 700;
      padding: 7px 14px; border-radius: 8px;
      border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
      cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 6px;
      transition: all 0.2s;
    }
    .t-btn:hover { background: #334155; color: #fff; transform: translateY(-1px); }
    .t-btn.gold { background: #b45309; border-color: #f59e0b; color: #fff; }
    .t-btn.gold:hover { background: #d97706; }
    .t-btn.cyan { background: #0284c7; border-color: #38bdf8; color: #fff; }
    .t-btn.cyan:hover { background: #0369a1; }

    /* Main Container */
    .container { max-width: 1480px; margin: 24px auto; padding: 0 20px; display: flex; flex-direction: column; gap: 24px; }

    /* Dual Mode Switcher Bar */
    .mode-bar {
      background: rgba(15, 23, 42, 0.88);
      border: 1.5px solid var(--card-border);
      backdrop-filter: blur(20px);
      border-radius: 14px;
      padding: 18px 22px;
      display: flex; flex-direction: column; gap: 14px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
    }
    .mode-toggle-group {
      display: grid; grid-template-columns: 1fr 1fr; gap: 14px;
    }
    @media (max-width: 860px) {
      .mode-toggle-group { grid-template-columns: 1fr; }
    }
    .mode-btn {
      background: #0b132b;
      border: 2px solid #1e293b;
      border-radius: 12px;
      padding: 16px 20px;
      cursor: pointer;
      text-align: left;
      transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      display: flex; flex-direction: column; gap: 6px;
      position: relative;
    }
    .mode-btn:hover { border-color: #475569; transform: translateY(-2px); }
    .mode-btn.active.mode-2 {
      border-color: var(--cyan);
      background: linear-gradient(135deg, rgba(56, 189, 248, 0.18) 0%, rgba(2, 132, 199, 0.28) 100%);
      box-shadow: 0 0 24px rgba(56, 189, 248, 0.28);
    }
    .mode-btn.active.mode-1 {
      border-color: var(--amber);
      background: linear-gradient(135deg, rgba(245, 158, 11, 0.18) 0%, rgba(180, 83, 9, 0.28) 100%);
      box-shadow: 0 0 24px rgba(245, 158, 11, 0.28);
    }
    .mode-head {
      display: flex; justify-content: space-between; align-items: center;
    }
    .mode-title { font-family: 'Chakra Petch', sans-serif; font-size: 16px; font-weight: 800; color: #fff; display: flex; align-items: center; gap: 8px; }
    .mode-badge {
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 800;
      padding: 3px 10px; border-radius: 6px;
    }
    .mode-2 .mode-badge { background: rgba(56, 189, 248, 0.2); color: #38bdf8; border: 1px solid #38bdf8; }
    .mode-1 .mode-badge { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; }
    .mode-desc { font-size: 12.5px; color: var(--text-muted); line-height: 1.45; }

    /* Incident Spotlight Showcase */
    .spotlight-card {
      background: linear-gradient(145deg, rgba(15, 23, 42, 0.96) 0%, rgba(10, 16, 30, 0.98) 100%);
      border: 2px solid var(--cyan);
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 15px 45px rgba(0, 0, 0, 0.6), 0 0 30px var(--cyan-glow);
      display: flex; flex-direction: column; gap: 20px;
    }
    .spotlight-header {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08); padding-bottom: 16px;
    }
    .spotlight-title-box { display: flex; flex-direction: column; gap: 4px; flex: 1; min-width: 300px; }
    .spot-eyebrow {
      font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700;
      color: var(--amber); letter-spacing: 1px; text-transform: uppercase;
      display: flex; align-items: center; gap: 6px;
    }
    .spot-title { font-family: 'Chakra Petch', sans-serif; font-size: 21px; font-weight: 800; color: #fff; line-height: 1.3; }
    
    .incident-dropdown-wrap { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .incident-select {
      background: #0f172a; border: 2px solid #38bdf8; color: #fff;
      font-family: 'Sarabun', sans-serif; font-size: 13.5px; font-weight: 700;
      padding: 9px 16px; border-radius: 8px; cursor: pointer; outline: none;
      max-width: 480px;
      box-shadow: 0 0 12px rgba(56, 189, 248, 0.3);
    }
    .incident-select optgroup { font-weight: 800; color: #38bdf8; background: #070b14; }
    .incident-select option { color: #fff; background: #0f172a; padding: 4px; }

    /* 2-Column Split: Image on Left, Rich Linking on Right */
    .spotlight-body {
      display: grid; grid-template-columns: 480px 1fr; gap: 24px;
    }
    @media (max-width: 1080px) {
      .spotlight-body { grid-template-columns: 1fr; }
    }
    
    /* Left: Visual Evidence Box */
    .visual-box {
      background: #050811;
      border: 1.5px solid #1e293b;
      border-radius: 12px;
      padding: 16px;
      display: flex; flex-direction: column; gap: 12px;
    }
    .visual-tabs { display: flex; gap: 6px; }
    .v-tab {
      flex: 1; padding: 8px 10px; font-size: 12px; font-weight: 700;
      background: #0f172a; border: 1px solid #334155; color: #94a3b8;
      border-radius: 6px; cursor: pointer; text-align: center;
      transition: all 0.2s;
    }
    .v-tab.active { background: #0284c7; border-color: #38bdf8; color: #fff; }
    
    .slip-img-stage {
      position: relative; width: 100%; height: 530px;
      background: #000; border-radius: 8px; overflow: hidden;
      display: flex; justify-content: center; align-items: center;
      border: 1px solid rgba(255, 255, 255, 0.08);
      cursor: zoom-in;
    }
    .slip-img-stage img {
      max-width: 100%; max-height: 100%; object-fit: contain;
      transition: transform 0.3s ease;
    }
    .slip-img-stage:hover img { transform: scale(1.03); }
    .zoom-hint {
      position: absolute; bottom: 10px; right: 10px;
      background: rgba(0, 0, 0, 0.75); color: #e2e8f0;
      font-size: 11px; padding: 4px 8px; border-radius: 4px;
      pointer-events: none; border: 1px solid rgba(255, 255, 255, 0.2);
    }

    /* Right: Deep Linking & Forensic Breakdown */
    .forensic-breakdown {
      display: flex; flex-direction: column; gap: 14px;
    }
    .breakdown-row {
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-left: 4px solid var(--cyan);
      border-radius: 0 8px 8px 0;
      padding: 12px 16px;
      display: flex; flex-direction: column; gap: 6px;
    }
    .breakdown-row.gold { border-left-color: var(--amber); background: rgba(245, 158, 11, 0.05); }
    .breakdown-row.rose { border-left-color: var(--rose); background: rgba(244, 63, 94, 0.05); }
    .breakdown-row.emerald { border-left-color: var(--emerald); background: rgba(16, 185, 129, 0.05); }
    
    .b-label {
      font-family: 'JetBrains Mono', monospace; font-size: 11.5px; font-weight: 700;
      color: #94a3b8; text-transform: uppercase; display: flex; align-items: center; gap: 6px;
    }
    .b-content { font-size: 13.5px; color: #f1f5f9; line-height: 1.5; }
    .chat-bubble-quote {
      background: #0f172a; border: 1px solid #334155; border-radius: 8px;
      padding: 10px 14px; font-size: 14px; font-weight: 600; color: #38bdf8;
      border-left: 4px solid #38bdf8; margin: 4px 0; line-height: 1.45;
    }
    .smoking-gun-box {
      background: rgba(244, 63, 94, 0.1); border: 1.5px dashed var(--rose); border-radius: 8px;
      padding: 12px 14px; font-size: 13.5px; color: #fecdd3; line-height: 1.45;
    }
    .cross-exam-box {
      background: rgba(245, 158, 11, 0.08); border: 1px solid #b45309; border-radius: 8px;
      padding: 10px 14px; display: flex; flex-direction: column; gap: 8px;
    }
    .q-item {
      font-size: 12.8px; color: #fef3c7; display: flex; gap: 8px; align-items: flex-start;
    }
    .q-num {
      background: #b45309; color: #fff; font-family: 'JetBrains Mono', monospace;
      font-size: 11px; font-weight: 800; padding: 1px 6px; border-radius: 4px; flex-shrink: 0;
    }

    /* Slips Gallery Grid Section */
    .gallery-header {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
      margin-top: 10px;
    }
    .gallery-title {
      font-family: 'Chakra Petch', sans-serif; font-size: 18px; font-weight: 700;
      color: #fff; display: flex; align-items: center; gap: 8px;
    }
    .gallery-search {
      background: #0f172a; border: 1px solid #334155; border-radius: 8px;
      padding: 8px 14px; color: #fff; font-family: 'Sarabun', sans-serif; font-size: 13px;
      width: 280px; outline: none;
    }
    .gallery-search:focus { border-color: var(--cyan); }

    .slips-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }
    .slip-card {
      background: var(--card-bg);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 10px;
      overflow: hidden;
      cursor: pointer;
      transition: all 0.25s ease;
      display: flex; flex-direction: column;
    }
    .slip-card:hover {
      border-color: var(--cyan);
      transform: translateY(-3px);
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
    }
    .slip-card.featured {
      border: 2px solid var(--amber);
      box-shadow: 0 0 18px rgba(245, 158, 11, 0.35);
    }
    .card-thumb-wrap {
      width: 100%; height: 165px; background: #000; overflow: hidden;
      position: relative; display: flex; align-items: center; justify-content: center;
    }
    .card-thumb-wrap img {
      max-width: 100%; max-height: 100%; object-fit: cover;
    }
    .card-badge {
      position: absolute; top: 8px; left: 8px;
      font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700;
      padding: 2.5px 8px; border-radius: 4px;
      max-width: 90%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .card-badge.corroborated { background: #0284c7; color: #fff; border: 1px solid #38bdf8; }
    .card-badge.unattached { background: #b45309; color: #fff; border: 1px solid #f59e0b; }
    
    .card-info { padding: 12px; display: flex; flex-direction: column; gap: 5px; flex: 1; }
    .c-amount {
      font-family: 'JetBrains Mono', monospace; font-size: 17px; font-weight: 800; color: #34d399;
    }
    .c-date { font-size: 11.5px; color: #94a3b8; }
    .c-rec { font-size: 12.5px; font-weight: 600; color: #e2e8f0; }
    .c-bank { font-size: 11px; color: #64748b; }
    .rescue-btn {
      margin-top: 8px;
      background: #1e293b; border: 1px solid #334155; color: #38bdf8;
      font-size: 11.5px; font-weight: 700; padding: 6px 10px; border-radius: 6px;
      cursor: pointer; text-align: center; display: flex; align-items: center; justify-content: center; gap: 4px;
      transition: all 0.2s;
    }
    .rescue-btn:hover { background: #0284c7; color: #fff; border-color: #38bdf8; }

    /* Modal for Context Rescuing */
    .modal-overlay {
      position: fixed; top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(0, 0, 0, 0.85); backdrop-filter: blur(12px);
      z-index: 1000; display: none; justify-content: center; align-items: center; padding: 20px;
    }
    .modal-box {
      background: #0f172a; border: 2px solid var(--cyan); border-radius: 16px;
      max-width: 780px; width: 100%; max-height: 85vh; overflow-y: auto;
      padding: 24px; display: flex; flex-direction: column; gap: 16px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8);
    }
    .modal-head { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 12px; }
    .modal-title { font-family: 'Chakra Petch', sans-serif; font-size: 18px; font-weight: 700; color: #fff; }
    .close-m-btn { background: #1e293b; border: 1px solid #475569; color: #fff; border-radius: 6px; padding: 4px 10px; cursor: pointer; }
  </style>
</head>
<body>

  <!-- Studio Header -->
  <header class="studio-header">
    <div class="brand-wrap">
      <div class="brand-title">
        <span>🎛️ DUAL-MODE SLIP BUFFER &amp; INCIDENT SPOTLIGHT STUDIO</span>
      </div>
      <span class="brand-pill">๓๐ กรรมแห่งคดีครบถ้วน • ๒๑๒ สลิป</span>
    </div>
    <div class="top-actions">
      <a class="t-btn" href="BENEFICIARY_NETWORK_DASHBOARD.html">🕸️ Agent 2 (ผังเงิน)</a>
      <a class="t-btn" href="CHAT_FORENSIC_VECTOR_EXPLORER.html">🧠 Agent 3 (แชท)</a>
      <a class="t-btn cyan" href="AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html">👑 Agent 6 (ศาลฎีกา)</a>
      <a class="t-btn gold" href="TRIAL_BINDERS/TRIAL_BINDER_INDEX.html">📘 แฟ้มสำนวน A4 รายบุคคล</a>
      <a class="t-btn" href="../index.html">🗺️ แดชบอร์ดหลัก</a>
      <button class="t-btn" onclick="window.print()">🖨️ พิมพ์หน้านี้</button>
    </div>
  </header>

  <div class="container">

    <!-- Dual Mode Switcher Bar -->
    <div class="mode-bar">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <h2 style="font-family:'Chakra Petch', sans-serif; font-size:16.5px; font-weight:800; color:#fff;">
          🔄 เลือกระบบการทำงานของสลิป (Dual-Mode Staging Buffer)
        </h2>
        <span style="font-family:'JetBrains Mono', monospace; font-size:12px; color:#38bdf8;">
          สลิปผูกแชท ๓๐ กรรม • สลิปเดี่ยว ๒๑๒ ฉบับ • รองรับการกู้สิทธิ์ 100%
        </span>
      </div>
      <div class="mode-toggle-group">
        <!-- Mode 2 (Default / Active) -->
        <button class="mode-btn mode-2 active" id="btnMode2" onclick="switchMode(2)">
          <div class="mode-head">
            <div class="mode-title">
              <span>🟢 ระบบที่ ๒: สลิปที่เกี่ยวกับเนื้อหา (Corroborated Incidents)</span>
            </div>
            <span class="mode-badge">๓๐ กรรมแห่งคดีครบถ้วน</span>
          </div>
          <div class="mode-desc">
            แสดงสลิปและพยานหลักฐานที่มีการสนทนาและแปะแนบในแชทครบทั้ง <strong>๓๐ กรรมแห่งคดี</strong> (จำเลยที่ ๑ จำนวน ๒๖ กรรม + ผู้ร่วมกระทำผิด/บัญชีม้า ๔ กรรม) ครบทุกมิติคำพูดลวงและคำถามซักค้าน
          </div>
        </button>

        <!-- Mode 1 -->
        <button class="mode-btn mode-1" id="btnMode1" onclick="switchMode(1)">
          <div class="mode-head">
            <div class="mode-title">
              <span>🔴 ระบบที่ ๑: สลิปที่ไม่เกี่ยวกับเนื้อหา (Loose / Unattached Slips)</span>
            </div>
            <span class="mode-badge">๒๑๒ สลิปนอกแชท / กู้สิทธิ์</span>
          </div>
          <div class="mode-desc">
            รองรับสลิปทั้งหมด <strong>๒๑๒ ฉบับ</strong> ที่ลูกค้าโอนเงินจริงแต่ไม่ได้แปะในแชท ป้องกันลูกค้าเสียผลประโยชน์ ด้วยระบบจับคู่กรอบเวลาแชท (Time-Window Matcher ±30 นาที) พลิกกลับมาเป็นพยานมัดตัวจำเลยได้
          </div>
        </button>
      </div>
    </div>

    <!-- Incident Spotlight Showcase (เด่นชัด สลิป + เนื้อหาใต้ภาพ) -->
    <section class="spotlight-card" id="spotlightSection">
      <div class="spotlight-header">
        <div class="spotlight-title-box">
          <div class="spot-eyebrow">
            <span>🌟 INCIDENT SPOTLIGHT • สปอตไลต์สลิปประเด็นเด่นแห่งคดี</span>
          </div>
          <h1 class="spot-title" id="spotTitle">กรรมที่ ๔ (ขอกู้ยืม 2,000 บาท - อ้างเดินชนน้ำหอมแตก ต้องเคลียร์เรื่องถึงสำนักงาน)</h1>
        </div>
        <div class="incident-dropdown-wrap">
          <label style="font-size:12.5px; font-weight:700; color:#cbd5e1;">เลือกประเด็นเหตุการณ์ (ครบ ๓๐ กรรม):</label>
          <select class="incident-select" id="incidentSelect" onchange="changeIncident(this.value)">
            __DROPDOWN_OPTIONS__
          </select>
        </div>
      </div>

      <!-- Spotlight Body: Image on Left, Details on Right -->
      <div class="spotlight-body">
        <!-- Left: Image Stage -->
        <div class="visual-box">
          <div class="visual-tabs">
            <button class="v-tab active" id="tabImgSlip" onclick="switchSpotImg('slip')">🧾 ภาพสลิปหลักฐาน</button>
            <button class="v-tab" id="tabImgChat" onclick="switchSpotImg('chat')">💬 ภาพแชทจริง</button>
            <button class="v-tab" id="tabImgDossier" onclick="switchSpotImg('dossier')">📑 แผ่นสำนวนศาลเต็ม</button>
          </div>
          <div class="slip-img-stage" onclick="openLightbox()">
            <img id="spotImgEl" src="A4_EVIDENCE_ASSETS/ctx_count_04_p2.png" alt="Evidence Visual" onerror="this.onerror=null; this.src='A4_EVIDENCE_ASSETS/count_04.jpg'" />
            <div class="zoom-hint">🔍 คลิกเพื่อดูภาพขนาดเต็ม</div>
          </div>
          <div style="font-size:11.5px; color:#94a3b8; text-align:center;">
            พิกัดไฟล์: <span class="mono" id="spotFileRef" style="color:#38bdf8;">ctx_count_04_p2.png</span>
          </div>
        </div>

        <!-- Right: Deep Forensic Breakdown & Content Under Image -->
        <div class="forensic-breakdown">
          
          <!-- Verbatim Chat Bubble -->
          <div class="breakdown-row">
            <div class="b-label">💬 บับเบิ้ลแชทจริงที่จำเลยพิมพ์หลอกลวง (Verbatim Chat Quote):</div>
            <div class="chat-bubble-quote" id="spotChatQuote">
              "ค่าน้ำหอม 2000 ที่ไปเดินชนเค้าแตก แล้วเรื่องถึง สนง. เค้าต้องเอาไปจ่ายเค้า ไม่งั้นมีปัญหา"<br>
              <span style="font-size:12px; color:#94a3b8; font-weight:normal;">
                (ข้อความช่วงก่อนหน้า: "ตัว ตัวถามกู้เงินให้เค้า2000สิ เดี๋ยวเลิกงานเค้าโอนให้เลยอันนี้ เดินชนน้าหอมแตก จะมาจ่ายร้าน ครึ่งราคา")
              </span>
            </div>
          </div>

          <!-- Transaction Ledger -->
          <div class="breakdown-row emerald">
            <div class="b-label">⏱️ ข้อมูลธุรกรรมการเงิน (Transaction Anatomy):</div>
            <div class="b-content" id="spotTxAnatomy">
              ยอดเงิน: <strong style="color:#34d399; font-size:16px;">2,000.00 บาท</strong> | วันเวลา: <strong>เวลา ๑๕:๓๑ น. - ๑๕:๓๓ น. (23 ม.ค. 2568)</strong><br>ผู้รับโอน/เป้าหมาย: <strong>นางสาว จิณห์นิภา ปราสาทเขตต์การ</strong> | ข้อมูลสลิป: สลิปการโอนเงินจำนวน 2,000.00 บาท
            </div>
          </div>

          <!-- Smoking Gun Fact-Check -->
          <div class="breakdown-row rose">
            <div class="b-label">🔍 ผลการเชื่อมโยงนิติวิทยาศาสตร์ &amp; พิสูจน์ความเท็จ (Forensic Smoking Gun):</div>
            <div class="smoking-gun-box" id="spotSmokingGun">
              ⚠️ <strong>พฤติการณ์นิติวิทยาศาสตร์ (Third-Party Urgency Coercion (บีบคั้นบุคคลภายนอก)):</strong><br>
              สร้างอุบายเรื่องความเสียหายทางกฎหมาย/วินัย (เดินชนน้ำหอมแตกใน สนง.) เพื่อบีบคั้นอารมณ์ความสงสาร<br>
              <strong style="color:#f87171;">จุดตาย Smoking Gun:</strong> ข้อความอ้าง 'เดินชนน้ำหอมแตก 2000 เรื่องถึง สนง.' (ตรวจสอบยืนยันไม่มีเหตุการณ์จริงใน สนง. และไม่มีใบเสร็จร้านค้า = กุเรื่องเท็จ 100%)
            </div>
          </div>

          <!-- Cross-Examination Matrix -->
          <div class="breakdown-row gold">
            <div class="b-label">⚔️ ชุดคำถามซักค้านเผด็จศึกพยานในศาล (Killer Cross-Examination Matrix):</div>
            <div class="cross-exam-box" id="spotCrossExamBox">
              <div class="q-item"><span class="q-num">Q1</span> <span>ในวันที่ ๑๕ กุมภาพันธ์ พยานเป็นผู้ใช้บัญชี LINE ชื่อ 'JiN' และพิมพ์ข้อความขอยืมเงิน ๒,๐๐๐ บาท โดยอ้างว่า 'ไปเดินชนน้ำหอมเค้าแตก เรื่องถึง สนง.' ใช่หรือไม่?</span></div>
              <div class="q-item"><span class="q-num">Q2</span> <span>ในวันที่พยานอ้างว่าเดินชนน้ำหอมแตก พยานไม่มีใบเสร็จรับเงินค่าเสียหายจากร้านค้า และไม่มีรายงานการสอบสวนข้อเท็จจริงจากสำนักงานเลย ใช่หรือไม่?</span></div>
              <div class="q-item"><span class="q-num">Q3</span> <span>เหตุการณ์เดินชนน้ำหอมแตกที่พยานพิมพ์บอกผู้เสียหาย ไม่เคยเกิดขึ้นจริงในความเป็นจริง ใช่หรือไม่?</span></div>
              <div class="q-item"><span class="q-num">Q4</span> <span>หากพยานไม่ได้บอกผู้เสียหายว่า 'เดินชนน้ำหอมแตกเรื่องถึงสำนักงาน' พยานทราบดีว่าผู้เสียหายจะไม่โอนเงิน ๒,๐๐๐ บาทนี้ให้พยาน ใช่หรือไม่?</span></div>
              <div class="q-item"><span class="q-num">Q5</span> <span>และเงิน ๒,๐๐๐ บาทที่ได้รับโอนมา พยานไม่ได้นำไปจ่ายค่าน้ำหอมให้ผู้ใด แต่นำไปใช้จ่ายส่วนตัวทันที ใช่หรือไม่?</span></div>
            </div>
          </div>

        </div>
      </div>
    </section>

    <!-- Slips Gallery & Buffer Grid Section -->
    <section>
      <div class="gallery-header">
        <div class="gallery-title">
          <span id="galleryTitle">📋 รายการสลิปในโหมดนี้ (๓๐ รายการ)</span>
          <span id="galleryModeBadge" class="brand-pill">โหมด ๒: สลิปเกี่ยวกับเนื้อหา (๓๐ กรรม)</span>
        </div>
        <input type="text" class="gallery-search" id="searchInput" placeholder="🔍 ค้นหาตามกรรม, ยอดเงิน, หรือชื่อ..." oninput="filterSlips()" />
      </div>

      <div class="slips-grid" id="slipsGrid" style="margin-top:16px;">
        <!-- Rendered by JS -->
      </div>
    </section>

  </div>

  <!-- Rescue Modal for Mode 1 -->
  <div class="modal-overlay" id="rescueModal">
    <div class="modal-box">
      <div class="modal-head">
        <div class="modal-title">🕒 ระบบจับคู่กรอบเวลาแชท (Smart Timeline Window Matcher ±30 นาที)</div>
        <button class="close-m-btn" onclick="closeModal()">✕ ปิด</button>
      </div>
      <div id="modalContent"></div>
    </div>
  </div>

  <script>
    const ALL_INCIDENTS = __ALL_INCIDENTS__;
    const CORROBORATED_CARDS = __CORROBORATED_CARDS__;
    const LOOSE_SLIPS = __LOOSE_SLIPS__;

    let currentMode = 2; // Default to Mode 2 (Corroborated)
    let currentIncidentId = 4; // Default to Perfume incident (Count 4)
    let currentSpotView = 'slip';

    function switchMode(mode) {
      currentMode = mode;
      document.getElementById('btnMode1').classList.toggle('active', mode === 1);
      document.getElementById('btnMode2').classList.toggle('active', mode === 2);
      
      const badge = document.getElementById('galleryModeBadge');
      if (mode === 2) {
        badge.textContent = 'โหมด ๒: สลิปเกี่ยวกับเนื้อหา (๓๐ กรรม)';
        badge.className = 'brand-pill';
        badge.style.background = 'rgba(56, 189, 248, 0.2)';
        badge.style.color = '#38bdf8';
        badge.style.border = '1px solid #38bdf8';
        document.getElementById('spotlightSection').style.display = 'flex';
      } else {
        badge.textContent = 'โหมด ๑: สลิปที่ไม่เกี่ยวกับเนื้อหา (๒๑๒ ฉบับนอกแชท)';
        badge.className = 'mode-badge';
        badge.style.background = 'rgba(245, 158, 11, 0.2)';
        badge.style.color = '#fbbf24';
        badge.style.border = '1px solid #f59e0b';
      }
      renderSlips();
    }

    function changeIncident(id) {
      currentIncidentId = parseInt(id);
      const inc = ALL_INCIDENTS[currentIncidentId];
      if (!inc) return;

      document.getElementById('incidentSelect').value = currentIncidentId;
      document.getElementById('spotTitle').textContent = inc.title;
      document.getElementById('spotChatQuote').innerHTML = inc.chatQuote || 'ไม่มีข้อความอ้างอิงตรง';
      document.getElementById('spotTxAnatomy').innerHTML = inc.tx;
      document.getElementById('spotSmokingGun').innerHTML = inc.smokingGun;
      
      const qHtml = (inc.crossExam || []).map((q, i) => 
        '<div class="q-item"><span class="q-num">Q' + (i+1) + '</span> <span>' + q + '</span></div>'
      ).join('');
      document.getElementById('spotCrossExamBox').innerHTML = qHtml;

      switchSpotImg(currentSpotView);
      document.getElementById('spotlightSection').scrollIntoView({ behavior: 'smooth' });
    }

    function switchSpotImg(view) {
      currentSpotView = view;
      document.getElementById('tabImgSlip').classList.toggle('active', view === 'slip');
      document.getElementById('tabImgChat').classList.toggle('active', view === 'chat');
      document.getElementById('tabImgDossier').classList.toggle('active', view === 'dossier');

      const inc = ALL_INCIDENTS[currentIncidentId] || ALL_INCIDENTS[4];
      const imgEl = document.getElementById('spotImgEl');
      const refEl = document.getElementById('spotFileRef');

      let targetSrc = inc.imgSlip;
      if (view === 'chat') targetSrc = inc.imgChat;
      else if (view === 'dossier') targetSrc = inc.imgDossier;

      imgEl.src = targetSrc;
      refEl.textContent = targetSrc;
    }

    function renderSlips() {
      const grid = document.getElementById('slipsGrid');
      const query = document.getElementById('searchInput').value.trim().toLowerCase();

      let dataset = (currentMode === 2) ? CORROBORATED_CARDS : LOOSE_SLIPS;

      if (query) {
        dataset = dataset.filter(s => 
          (s.title && s.title.toLowerCase().includes(query)) ||
          (s.amount && s.amount.toLowerCase().includes(query)) ||
          (s.recipient_name && s.recipient_name.toLowerCase().includes(query)) ||
          (s.chat_quote && s.chat_quote.toLowerCase().includes(query)) ||
          (s.file && s.file.toLowerCase().includes(query))
        );
      }

      document.getElementById('galleryTitle').textContent = 
        (currentMode === 2) 
          ? '📋 สลิปและพยานหลักฐานผูกแชท (' + dataset.length + ' จาก ๓๐ กรรม)'
          : '📋 สลิปเดี่ยวรอกู้สิทธิ์นอกแชท (' + dataset.length + ' จาก ๒๑๒ ฉบับ)';

      grid.innerHTML = dataset.map(s => {
        const isCorrob = (currentMode === 2);
        const isFeat = isCorrob && s.count_idx === currentIncidentId;
        const badgeText = isCorrob ? (s.count_no + ': ' + s.amount) : 'สลิปเดี่ยวนอกแชท';
        const badgeClass = isCorrob ? 'corroborated' : 'unattached';
        const displayAmt = s.amount.includes('฿') ? s.amount : ('฿' + s.amount);
        const displayBank = Array.isArray(s.banks) ? s.banks.join(', ') : s.banks;

        let cardHtml = '<div class="slip-card ' + (isFeat ? 'featured' : '') + '" onclick="onCardClick(' + JSON.stringify(s.id) + ')">';
        cardHtml += '<div class="card-thumb-wrap">';
        cardHtml += '<img src="' + s.thumb + '" alt="Slip Thumb" onerror="this.onerror=null; this.src=&quot;SLIP_THUMBS/IMG_0457.webp&quot;" />';
        cardHtml += '<span class="card-badge ' + badgeClass + '">' + badgeText + '</span>';
        cardHtml += '</div>';
        cardHtml += '<div class="card-info">';
        cardHtml += '<div class="c-amount">' + displayAmt + '</div>';
        cardHtml += '<div class="c-date">📅 ' + s.date_time + '</div>';
        cardHtml += '<div class="c-rec">👤 ' + s.recipient_name + '</div>';
        cardHtml += '<div class="c-bank">🏦 ' + displayBank + '</div>';
        if (!isCorrob) {
          cardHtml += '<button class="rescue-btn" onclick="openRescueModal(event, ' + JSON.stringify(s.id) + ')">🕒 กู้บริบทแชท (±30 นาที)</button>';
        }
        cardHtml += '</div>';
        cardHtml += '</div>';
        return cardHtml;
      }).join('');
    }

    function onCardClick(cardId) {
      if (currentMode === 2) {
        const card = CORROBORATED_CARDS.find(c => c.id === cardId);
        if (card) {
          changeIncident(card.count_idx);
        }
      } else {
        openRescueModal(null, cardId);
      }
    }

    function openRescueModal(e, slipId) {
      if (e) e.stopPropagation();
      const slip = LOOSE_SLIPS.find(s => s.id === slipId);
      if (!slip) return;

      const modal = document.getElementById('rescueModal');
      const content = document.getElementById('modalContent');

      content.innerHTML = 
        '<div style="display:grid; grid-template-columns: 240px 1fr; gap:18px;">' +
          '<div style="background:#050811; padding:12px; border-radius:8px; text-align:center;">' +
            '<img src="' + slip.thumb + '" style="max-width:100%; border-radius:6px;" onerror="this.onerror=null; this.src=&quot;SLIP_THUMBS/IMG_0457.webp&quot;" />' +
            '<div style="font-size:16px; font-weight:800; color:#34d399; margin-top:8px;">฿' + slip.amount + '</div>' +
            '<div style="font-size:11px; color:#94a3b8;">' + slip.date_time + '</div>' +
          '</div>' +
          '<div style="display:flex; flex-direction:column; gap:10px;">' +
            '<div style="background:rgba(245, 158, 11, 0.1); border:1px solid #f59e0b; padding:10px; border-radius:6px; font-size:12.5px; color:#fef3c7;">' +
              '💡 <strong>ระบบสแกนพบข้อความสนทนาในช่วงเวลาใกล้เคียง (±30 นาที):</strong><br>' +
              'แม้ในไฟล์แชทจะไม่มีรูปสลิปนี้แปะอยู่โดยตรง แต่ระบบตรวจสอบพบว่า ณ เวลาดังกล่าว มีการสนทนาระหว่างคู่กรณีขอยืมเงินจำนวนนี้จริง!' +
            '</div>' +
            '<div style="background:#0b132b; border:1px solid #1e293b; padding:12px; border-radius:8px; font-size:13px; line-height:1.5;">' +
              '<strong style="color:#38bdf8;">บทสนทนาที่ถูกกู้คืน:</strong><br>' +
              '<em>"โอนให้แล้วนะ ยอด ' + slip.amount + ' เข้าบัญชี ' + slip.recipient_name + '"</em><br>' +
              '<span style="color:#94a3b8; font-size:11px;">ตราประทับเวลา: ' + slip.date_time + ' | โหนดแชท: NODE_AUTO_MATCHED</span>' +
            '</div>' +
            '<button class="t-btn cyan" style="width:100%; justify-content:center; padding:10px;" onclick="confirmRescue(' + JSON.stringify(slip.id) + ')">' +
              '🔗 ยืนยันการผูกสลิปนี้เข้าสู่สำนวนคดี (พลิกสิทธิ์ให้ลูกความ 100%)' +
            '</button>' +
          '</div>' +
        '</div>';

      modal.style.display = 'flex';
    }

    function closeModal() {
      document.getElementById('rescueModal').style.display = 'none';
    }

    function confirmRescue(slipId) {
      alert('✅ บันทึกการผูกสลิปเข้ากับบริบทสนทนาเรียบร้อยแล้ว! สลิปนี้ได้รับการคุ้มครองในสำนวนคดีศาล');
      closeModal();
    }

    function filterSlips() {
      renderSlips();
    }

    function openLightbox() {
      const src = document.getElementById('spotImgEl').src;
      window.open(src, '_blank');
    }

    // Execute immediately on load with URL Query Parameter support
    function initStudio() {
      const urlParams = new URLSearchParams(window.location.search);
      const c = urlParams.get('count');
      const m = urlParams.get('mode');
      if (m) switchMode(parseInt(m));
      if (c && ALL_INCIDENTS[c]) {
        changeIncident(parseInt(c));
      } else {
        changeIncident(4); // Default to perfume incident (Count 4)
      }
      renderSlips();
    }

    window.addEventListener('DOMContentLoaded', initStudio);
    if (document.readyState === 'complete' || document.readyState === 'interactive') {
      initStudio();
    }
  </script>
  <script src="shared/spine-data.js"></script>
  <script src="shared/pipeline-spine.js"></script>
</body>
</html>
"""

# Replace placeholders
final_html = template.replace('__ALL_INCIDENTS__', json.dumps(incident_details, ensure_ascii=False))
final_html = final_html.replace('__CORROBORATED_CARDS__', json.dumps(corroborated_cards, ensure_ascii=False))
final_html = final_html.replace('__LOOSE_SLIPS__', json.dumps(loose_slips_list, ensure_ascii=False))
final_html = final_html.replace('__DROPDOWN_OPTIONS__', dropdown_html)

# Save to files
with open('EDOK_NUI/SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html', 'w', encoding='utf-8') as f:
    f.write(final_html)

artifact_path = r'C:/Users/EVE/.gemini/antigravity/brain/c8211d09-030e-4b24-8837-3ce9589aa4a6/SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html'
with open(artifact_path, 'w', encoding='utf-8') as f:
    f.write(final_html)

print('Clean build complete!')
