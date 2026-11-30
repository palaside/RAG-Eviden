#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Print-Ready A4 UI Template & PNG Generator (SSOT -> Agent 6)
- Paper Canvas: A4 Portrait 794 x 1123 px (96 DPI, 210mm x 297mm)
- Centered Printable Content Frame: 645 x 890 px
  - Horizontal Margin (X): (794 - 645) / 2 = 74.5 px
  - Vertical Margin   (Y): (1123 - 890) / 2 = 116.5 px
- Renders crisp 2x Retina PNGs (1588 x 2246 px) via Chrome/Edge Headless
- Generates Live Preview Studio HTML displaying all rendered PNGs with X/Y center guides
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(r"d:\Project\ชวกม.2")
EDOK_DIR = ROOT_DIR / "EDOK_NUI"
OUT_DIR = EDOK_DIR / "PRINT_A4_PNG"
HTML_TMP_DIR = OUT_DIR / "templates"
PREVIEW_HTML = EDOK_DIR / "PRINT_A4_PREVIEW_STUDIO.html"

OUT_DIR.mkdir(parents=True, exist_ok=True)
HTML_TMP_DIR.mkdir(parents=True, exist_ok=True)

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in BROWSER_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("ไม่พบ Chrome หรือ Microsoft Edge สำหรับเรนเดอร์ PNG")


COMMON_CSS = """
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Sarabun:wght@300;400;500;600;700;800&display=swap');

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html, body {
  width: 794px;
  height: 1123px;
  overflow: hidden;
  background: #ffffff;
  font-family: 'Sarabun', 'Segoe UI', Tahoma, sans-serif;
  color: #0f172a;
  -webkit-font-smoothing: antialiased;
}

/* A4 Paper Surface */
.a4-sheet {
  position: relative;
  width: 794px;
  height: 1123px;
  background: #ffffff;
  overflow: hidden;
}

/* Subtle Print Registration & Crop Marks OUTSIDE 645x890 Safe Area */
.crop-mark {
  position: absolute;
  pointer-events: none;
}
/* Top-Left corner of 645x890 at (74.5, 116.5) */
.cm-tl-h { left: 48px; top: 116.5px; width: 20px; height: 1px; background: #cbd5e1; }
.cm-tl-v { left: 74.5px; top: 90px; width: 1px; height: 20px; background: #cbd5e1; }
/* Top-Right corner at (719.5, 116.5) */
.cm-tr-h { left: 726px; top: 116.5px; width: 20px; height: 1px; background: #cbd5e1; }
.cm-tr-v { left: 719.5px; top: 90px; width: 1px; height: 20px; background: #cbd5e1; }
/* Bottom-Left corner at (74.5, 1006.5) */
.cm-bl-h { left: 48px; top: 1006.5px; width: 20px; height: 1px; background: #cbd5e1; }
.cm-bl-v { left: 74.5px; top: 1013px; width: 1px; height: 20px; background: #cbd5e1; }
/* Bottom-Right corner at (719.5, 1006.5) */
.cm-br-h { left: 726px; top: 1006.5px; width: 20px; height: 1px; background: #cbd5e1; }
.cm-br-v { left: 719.5px; top: 1013px; width: 1px; height: 20px; background: #cbd5e1; }

/* Subtle outer margin metadata (outside 645x890) */
.margin-top-meta {
  position: absolute;
  top: 76px;
  left: 74.5px;
  width: 645px;
  display: flex;
  justify-content: space-between;
  font-family: 'JetBrains Mono', monospace;
  font-size: 8.5px;
  color: #94a3b8;
  letter-spacing: 0.4px;
}
.margin-bottom-meta {
  position: absolute;
  top: 1022px;
  left: 74.5px;
  width: 645px;
  display: flex;
  justify-content: space-between;
  font-family: 'JetBrains Mono', monospace;
  font-size: 8.5px;
  color: #94a3b8;
  letter-spacing: 0.4px;
}

/* EXACT CENTERED 645x890 PX DESIGN-TO-PRINT SAFE AREA */
.safe-frame {
  position: absolute;
  left: 74.5px;   /* (794 - 645) / 2 */
  top: 116.5px;   /* (1123 - 890) / 2 */
  width: 645px;
  height: 890px;
  border: 1.5px solid #1e293b;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Header Band */
.doc-header {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  color: #ffffff;
  padding: 12px 14px 10px;
  border-bottom: 3px solid #d97706;
  flex-shrink: 0;
}
.doc-header-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
}
.doc-title-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}
.doc-icon {
  font-size: 20px;
  line-height: 1;
  background: rgba(255,255,255,0.1);
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 6px;
  padding: 4px 6px;
}
.doc-title {
  font-size: 14.5px;
  font-weight: 800;
  letter-spacing: 0.2px;
  color: #ffffff;
  line-height: 1.25;
}
.doc-sub {
  font-size: 9.5px;
  color: #cbd5e1;
  margin-top: 2px;
  line-height: 1.3;
}
.doc-badge {
  font-size: 8.5px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 99px;
  background: rgba(217, 119, 6, 0.22);
  border: 1px solid #f59e0b;
  color: #fde68a;
  white-space: nowrap;
}
.doc-badge.blue {
  background: rgba(56, 189, 248, 0.18);
  border-color: #38bdf8;
  color: #bae6fd;
}

/* 7-Agent Breadcrumb Bar */
.agent-strip {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 3px;
  margin-top: 8px;
}
.agent-pill {
  text-align: center;
  font-size: 7.5px;
  font-weight: 600;
  padding: 3px 2px;
  border-radius: 4px;
  background: rgba(255,255,255,0.08);
  color: #94a3b8;
  border: 1px solid rgba(255,255,255,0.12);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.agent-pill.active {
  background: #d97706;
  color: #ffffff;
  border-color: #fbbf24;
  font-weight: 800;
}

/* Body Container inside 645x890 */
.doc-body {
  flex: 1;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow: hidden;
  background: #f8fafc;
}

/* KPI Grid */
.kpi-grid {
  display: grid;
  gap: 6px;
}
.kpi-grid.cols-4 { grid-template-columns: repeat(4, 1fr); }
.kpi-grid.cols-5 { grid-template-columns: repeat(5, 1fr); }
.kpi-grid.cols-6 { grid-template-columns: repeat(6, 1fr); }

.kpi-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-top: 2.5px solid #1e293b;
  border-radius: 5px;
  padding: 5px 6px;
  text-align: center;
}
.kpi-card.gold { border-top-color: #d97706; }
.kpi-card.blue { border-top-color: #0284c7; }
.kpi-card.green { border-top-color: #059669; }
.kpi-card.red { border-top-color: #dc2626; }
.kpi-card.purple { border-top-color: #7c3aed; }

.kpi-num {
  font-family: 'JetBrains Mono', 'Sarabun', monospace;
  font-size: 13px;
  font-weight: 800;
  color: #0f172a;
  line-height: 1.2;
}
.kpi-card.gold .kpi-num { color: #b45309; }
.kpi-card.blue .kpi-num { color: #0369a1; }
.kpi-card.green .kpi-num { color: #047857; }
.kpi-card.red .kpi-num { color: #b91c1c; }
.kpi-card.purple .kpi-num { color: #6d28d9; }

.kpi-lbl {
  font-size: 7.8px;
  color: #475569;
  font-weight: 600;
  margin-top: 1px;
  line-height: 1.2;
}

/* Section Card */
.sec-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 7px 9px;
}
.sec-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 4px;
  margin-bottom: 6px;
}
.sec-title {
  font-size: 10.5px;
  font-weight: 800;
  color: #0f172a;
  display: flex;
  align-items: center;
  gap: 5px;
}
.sec-tag {
  font-size: 7.5px;
  font-weight: 700;
  padding: 1.5px 6px;
  border-radius: 4px;
  background: #f1f5f9;
  color: #334155;
  border: 1px solid #cbd5e1;
}
.sec-tag.red { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }
.sec-tag.green { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
.sec-tag.gold { background: #fffbeb; color: #b45309; border-color: #fde68a; }
.sec-tag.blue { background: #f0f9ff; color: #0369a1; border-color: #bae6fd; }

/* Sub-tabs pills */
.subtab-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.subtab-pill {
  font-size: 8px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 4px;
  background: #f1f5f9;
  color: #1e293b;
  border: 1px solid #cbd5e1;
}
.subtab-pill.active {
  background: #0f172a;
  color: #ffffff;
  border-color: #0f172a;
}

/* Tables */
table.print-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.3px;
}
table.print-table th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 700;
  text-align: left;
  padding: 4px 5px;
  border: 1px solid #cbd5e1;
  line-height: 1.2;
}
table.print-table td {
  padding: 3.5px 5px;
  border: 1px solid #e2e8f0;
  color: #1e293b;
  vertical-align: middle;
  line-height: 1.25;
}
table.print-table tr:nth-child(even) td {
  background: #f8fafc;
}

.mono {
  font-family: 'JetBrains Mono', monospace;
}
.text-right { text-align: right; }
.text-center { text-align: center; }
.bold { font-weight: 700; }

/* Grids */
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; }
.grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }

.mini-box {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  padding: 5px 7px;
}
.mini-box h4 {
  font-size: 8.8px;
  font-weight: 800;
  color: #0f172a;
  margin-bottom: 2px;
}
.mini-box p, .mini-box li {
  font-size: 7.9px;
  color: #334155;
  line-height: 1.3;
}
.mini-box ul {
  padding-left: 12px;
}

/* Callout / Quote */
.quote-box {
  background: #fffbeb;
  border-left: 3px solid #d97706;
  border-top: 1px solid #fde68a;
  border-right: 1px solid #fde68a;
  border-bottom: 1px solid #fde68a;
  border-radius: 0 5px 5px 0;
  padding: 5px 8px;
  font-size: 8.2px;
  color: #78350f;
  line-height: 1.35;
}
.quote-box.red {
  background: #fef2f2;
  border-color: #fecaca;
  border-left-color: #dc2626;
  color: #7f1d1d;
}
.quote-box.green {
  background: #ecfdf5;
  border-color: #a7f3d0;
  border-left-color: #059669;
  color: #064e3b;
}

/* Footer Band inside 645x890 */
.doc-footer {
  background: #0f172a;
  color: #cbd5e1;
  padding: 6px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 7.8px;
  flex-shrink: 0;
  border-top: 2px solid #d97706;
}
.doc-footer strong { color: #fde68a; }
"""


AGENT_PILLS = [
    ("ssot", "1. SSOT"),
    ("agent1", "2. Agent 1"),
    ("agent2", "3. Agent 2"),
    ("agent3", "4. Agent 3"),
    ("agent4", "5. Agent 4"),
    ("agent5", "6. Agent 5"),
    ("agent6", "7. Agent 6"),
]


def render_shell(page_num: int, total_pages: int, active_key: str, icon: str, title: str, badge: str, badge_cls: str, subtitle: str, body_html: str) -> str:
    pills_html = "".join(
        f'<div class="agent-pill {"active" if k == active_key else ""}">{lbl}</div>'
        for k, lbl in AGENT_PILLS
    )
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>A4 Print-Ready — {title}</title>
  <style>{COMMON_CSS}</style>
</head>
<body>
  <div class="a4-sheet">
    <!-- Print Registration Marks around exact 645x890 centered frame -->
    <div class="crop-mark cm-tl-h"></div><div class="crop-mark cm-tl-v"></div>
    <div class="crop-mark cm-tr-h"></div><div class="crop-mark cm-tr-v"></div>
    <div class="crop-mark cm-bl-h"></div><div class="crop-mark cm-bl-v"></div>
    <div class="crop-mark cm-br-h"></div><div class="crop-mark cm-br-v"></div>

    <div class="margin-top-meta">
      <span>PRINT-READY A4 (794×1123 px) • SAFE AREA: 645×890 px CENTERED (X:74.5px, Y:116.5px)</span>
      <span>SHEET {page_num:02d}/{total_pages:02d}</span>
    </div>

    <!-- EXACT 645x890 CONTENT FRAME -->
    <div class="safe-frame">
      <header class="doc-header">
        <div class="doc-header-top">
          <div class="doc-title-wrap">
            <div class="doc-icon">{icon}</div>
            <div>
              <div class="doc-title">{title}</div>
              <div class="doc-sub">{subtitle}</div>
            </div>
          </div>
          <span class="doc-badge {badge_cls}">{badge}</span>
        </div>
        <div class="agent-strip">{pills_html}</div>
      </header>

      <main class="doc-body">
        {body_html}
      </main>

      <footer class="doc-footer">
        <span><strong>DIGITAL EVIDENCE REV.02</strong> • มาตรฐานศาล ISO/IEC 27037 &amp; พ.ร.บ.ธุรกรรมฯ พ.ศ. ๒๕๔๔</span>
        <span class="mono">FRAME 645×890px | PAGE {page_num:02d}/{total_pages:02d}</span>
      </footer>
    </div>

    <div class="margin-bottom-meta">
      <span>SOURCE: AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html</span>
      <span>CENTER ORIGIN: (397.0, 561.5) px • 100% PRINT LOCKED</span>
    </div>
  </div>
</body>
</html>"""


PAGES = [
    # =========================================================================
    # PAGE 01: SSOT STREAM
    # =========================================================================
    {
        "filename": "PAGE_01_SSOT_STREAM.png",
        "key": "ssot",
        "label": "[1] SSOT Stream",
        "icon": "🏛️",
        "title": "[1] SSOT Stream — Master Stitch Viewer",
        "badge": "ความสมบูรณ์ ๑๐๐% • ISO/IEC 27037",
        "badge_cls": "blue",
        "subtitle": "ร้อยเรียงภาพแชท ๕๗๗ ภาพ สู่แกนเวลาเดียว • ไร้รอยต่อ • แดชบอร์ดตรวจสอบ Single Line Stream Audit",
        "body": """
        <div class="kpi-grid cols-6">
          <div class="kpi-card blue"><div class="kpi-num">771</div><div class="kpi-lbl">ไฟล์ภาพตั้งต้นทั้งหมด</div></div>
          <div class="kpi-card green"><div class="kpi-num">577</div><div class="kpi-lbl">โหนดแชท SSOT สุทธิ</div></div>
          <div class="kpi-card red"><div class="kpi-num">194</div><div class="kpi-lbl">คัดกรองซ้ำ/ซ้อนทับ</div></div>
          <div class="kpi-card gold"><div class="kpi-num">290</div><div class="kpi-lbl">จุดตรวจพบสลิป/โอน</div></div>
          <div class="kpi-card purple"><div class="kpi-num">124</div><div class="kpi-lbl">โหนดเชื่อมโยงคดี</div></div>
          <div class="kpi-card"><div class="kpi-num">162</div><div class="kpi-lbl">พยานหลักฐานเด่น</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🧭 โครงสร้างแถบมุมมองและการควบคุมแกนเวลา (Contextual Sub-Tabs &amp; Quick Jumps)</div>
            <span class="sec-tag blue">2 SUB-TABS • 5 QUICK JUMPS</span>
          </div>
          <div class="subtab-bar" style="margin-bottom:6px;">
            <span class="subtab-pill active">⚡ แถบลื่นไหลพิเศษ (Infinite Stream Mode)</span>
            <span class="subtab-pill">📜 แถบแสดงทั้งหมด (All 577 Nodes View)</span>
            <span class="subtab-pill">🔍 ค้นหาข้อความ OCR / SHA-256</span>
          </div>
          <div class="subtab-bar">
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">กรรมที่ ๑ (ขอยืม 2,000)</span>
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">กรรมที่ ๒ (ขยายยอด 3,000)</span>
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">กรรมที่ ๓ (1,429 บาท)</span>
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">กรรมที่ ๔ (1,030 บาท)</span>
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">กรรมที่ ๕ (จุดเจรจา)</span>
          </div>
        </div>

        <div class="sec-card" style="flex:1; display:flex; flex-direction:column;">
          <div class="sec-head">
            <div class="sec-title">📜 สารบบแกนเวลาเดียว (Single-Line Stream Audit — Y_cumulative &amp; Quiet Zone Slicing)</div>
            <span class="sec-tag green">ZERO-GAP CONTINUITY</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:46px;" class="text-center">โหนด</th>
                <th style="width:130px;">ไฟล์ต้นฉบับ (Raw Source)</th>
                <th style="width:74px;" class="text-center">ประเภทภาพ</th>
                <th>สาระสำคัญที่ถอดรหัสจากแกนเวลา (OCR &amp; Forensic Context)</th>
                <th style="width:68px;" class="text-center">สถานะ SSOT</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center mono bold">#001</td>
                <td class="mono">LINE_800252756.jpg</td>
                <td class="text-center"><span class="sec-tag blue">CHAT+SLIP</span></td>
                <td>จุดเริ่มต้นกรรมที่ ๑ — ข้อความขอยืมเงิน 2,000 บาท อ้างค่าครีมและแฟนอยู่ในพื้นที่อับสัญญาณ</td>
                <td class="text-center"><span class="sec-tag green">VERIFIED</span></td>
              </tr>
              <tr>
                <td class="text-center mono bold">#014</td>
                <td class="mono">LINE_800252921.jpg</td>
                <td class="text-center"><span class="sec-tag blue">CHAT+SLIP</span></td>
                <td>กรรมที่ ๒ — ขยายยอดขอยืม 3,000 บาท อ้างยอดต้น 50,000 บาท สัญญาโอนคืนก่อน 1 ทุ่ม</td>
                <td class="text-center"><span class="sec-tag green">VERIFIED</span></td>
              </tr>
              <tr>
                <td class="text-center mono bold">#032</td>
                <td class="mono">LINE_800253185.jpg</td>
                <td class="text-center"><span class="sec-tag red">SMOKING GUN</span></td>
                <td>กรรมที่ ๔-๕ — อ้างเดินชนน้ำหอมแตกเรื่องถึงสำนักงาน (2,000 บ.) และถอดเหล็กดัดฟัน (4,000 บ.)</td>
                <td class="text-center"><span class="sec-tag green">VERIFIED</span></td>
              </tr>
              <tr>
                <td class="text-center mono bold">#188</td>
                <td class="mono">LINE_800254102.jpg</td>
                <td class="text-center"><span class="sec-tag gold">SLIP SOLO</span></td>
                <td>หลักฐานโอนเงินผ่านบัญชีบุคคลที่สาม (บัญชีม้า/ผู้ร่วมกระทำผิด) พร้อมบันทึกช่วยจำ</td>
                <td class="text-center"><span class="sec-tag green">VERIFIED</span></td>
              </tr>
              <tr>
                <td class="text-center mono bold">#342</td>
                <td class="mono">SCENE_079_FAKE.jpg</td>
                <td class="text-center"><span class="sec-tag red">FAKE SLIP</span></td>
                <td>กรรมที่ ๑๙ — ตรวจพบภาพสลิปเท็จยอด 35,000 บาท ไม่มีเงินเข้าบัญชีจริง (พ.ร.บ.คอมฯ ม.๑๔)</td>
                <td class="text-center"><span class="sec-tag red">FLAGGED</span></td>
              </tr>
              <tr>
                <td class="text-center mono bold">#577</td>
                <td class="mono">LINE_800259991.jpg</td>
                <td class="text-center"><span class="sec-tag blue">CHAT END</span></td>
                <td>สิ้นสุดแกนเวลาแชท — สรุปยอดความเสียหายสุทธิ 539,239.25 บาท ส่งต่อ Agent 1–6</td>
                <td class="text-center"><span class="sec-tag green">SEALED</span></td>
              </tr>
            </tbody>
          </table>

          <div class="grid-3" style="margin-top:8px;">
            <div class="mini-box">
              <h4>1. Dual-Layer WebP/SVG</h4>
              <p>คงสภาพพิกเซลต้นฉบับ 100% ควบคู่เลเยอร์ข้อความ OCR ที่ค้นหาได้ทันทีภายใน 5ms</p>
            </div>
            <div class="mini-box">
              <h4>2. Dedup 4 ชั้น &amp; SHA-256</h4>
              <p>คัดกรองภาพซ้ำ 194 รายการ ป้องกันการนับยอดความเสียหายซ้ำซ้อน (Double-Counting)</p>
            </div>
            <div class="mini-box">
              <h4>3. Quiet Zone A4 Slicing</h4>
              <p>หั่นภาพตามช่องว่างพื้นหลัง ห้ามผ่ากลางบับเบิ้ลแชทหรือสลิปเด็ดขาด พร้อมส่งศาล</p>
            </div>
          </div>
        </div>

        <div class="quote-box green">
          <strong>การรับรองความสมบูรณ์ (Chain of Custody):</strong> ทุกโหนดใน SSOT Stream ถูกคำนวณค่าแฮช SHA-256 และจัดเรียงลำดับเวลาแบบเส้นเดียว (Y_cumulative) เพื่อใช้เป็นฐานข้อมูลกลาง (Single Source of Truth) ให้กับ Agent 1 ถึง Agent 6 โดยไม่มีข้อมูลหลอกตา
        </div>
        """
    },

    # =========================================================================
    # PAGE 02: AGENT 1 — TARGET FOCUS
    # =========================================================================
    {
        "filename": "PAGE_02_AGENT1_TARGET_FOCUS.png",
        "key": "agent1",
        "label": "Agent 1: คลังบุคคล",
        "icon": "🎯",
        "title": "Agent 1: Target Focus & Chrono-Story Weaver",
        "badge": "คลังสารบบบุคคลแห่งคดี",
        "badge_cls": "blue",
        "subtitle": "คลังสารบบ ๕๙ รายชื่อบุคคลแห่งคดี • ไทม์ไลน์เรื่องราวจุดเกิดเหตุ • หลักการ 'ชื่อตรง นามสกุลตรง นั้นคือถูก'",
        "body": """
        <div class="kpi-grid cols-4">
          <div class="kpi-card blue"><div class="kpi-num">59 ราย</div><div class="kpi-lbl">รายชื่อบุคคลที่ตรวจพบทั้งหมด</div></div>
          <div class="kpi-card red"><div class="kpi-num">6 ราย</div><div class="kpi-lbl">ผู้ต้องหาเป้าหมายหลัก/ร่วม</div></div>
          <div class="kpi-card gold"><div class="kpi-num">10 บัญชี</div><div class="kpi-lbl">บัญชีรับโอนเชื่อมโยงเครือข่าย</div></div>
          <div class="kpi-card green"><div class="kpi-num">100%</div><div class="kpi-lbl">กรองคำนำหน้า &amp; ปลอดข้อมูลเท็จ</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🎛️ แถบเครื่องมือคัดกรองและจัดเรียงเป้าหมาย (Target Discovery Controls)</div>
            <span class="sec-tag blue">SUB-TAB: คลังสารบบรายชื่อบุคคล</span>
          </div>
          <div class="subtab-bar">
            <span class="subtab-pill active">🎯 แถบคลังสารบบรายชื่อบุคคล</span>
            <span class="subtab-pill">💰 เรียงตามยอดเงินสูงสุด</span>
            <span class="subtab-pill">🧾 เรียงตามจำนวนสลิป</span>
            <span class="subtab-pill">🔤 เรียงตามชื่อ ก-ฮ</span>
            <span class="subtab-pill">✅ เลือกทั้งหมด / ยกเลิก</span>
            <span class="subtab-pill" style="background:#0284c7;color:#fff;border-color:#0284c7;">🚀 ยืนยันเป้าหมาย ➔ ผังเงิน</span>
          </div>
        </div>

        <div class="sec-card" style="flex:1; display:flex; flex-direction:column;">
          <div class="sec-head">
            <div class="sec-title">👥 สารบบบุคคลเป้าหมายหลักและผู้ร่วมขบวนการที่ตรวจพบในคดี (Priority Entities)</div>
            <span class="sec-tag red">STRICT NAME MATCHING</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:32px;" class="text-center">#</th>
                <th style="width:160px;">ชื่อ-นามสกุล (ตัดคำนำหน้า 100%)</th>
                <th style="width:105px;">สถานะทางคดี</th>
                <th>บทบาทและพฤติการณ์เชื่อมโยงในแชท / สลิป</th>
                <th style="width:76px;" class="text-center">ระดับความเสี่ยง</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center bold">1</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td><span class="sec-tag red">ตัวการหลัก (จำเลย ๑)</span></td>
                <td>ผู้ใช้ LINE 'JiN' สั่งโอน-กุเรื่องเท็จ 26+ กระทง รับโอนตรงและสั่งโอนเข้าบัญชีเครือข่าย</td>
                <td class="text-center"><span class="sec-tag red">CRITICAL</span></td>
              </tr>
              <tr>
                <td class="text-center bold">2</td>
                <td class="bold">ปรียาฉัตร รัตนพันธุ์ (พี่แมว)</td>
                <td><span class="sec-tag gold">ตัวการร่วม/บัญชีม้า</span></td>
                <td>รับโอน 9,000 บาท บัญชีกสิกรไทย (XXX-X-XX458-1) บันทึกช่วยจำ 'ยืมปิดกสิกร' (กรรมที่ ๒๗)</td>
                <td class="text-center"><span class="sec-tag red">HIGH</span></td>
              </tr>
              <tr>
                <td class="text-center bold">3</td>
                <td class="bold">วันวิสาข์ (เครือข่ายรับโอน)</td>
                <td><span class="sec-tag gold">ผู้ร่วมกระทำผิด</span></td>
                <td>ตรวจพบความเชื่อมโยงรับโอนเงินตามคำสั่งในห้องแชท เชื่อมโยง Agent 3 และ Agent 5</td>
                <td class="text-center"><span class="sec-tag gold">HIGH</span></td>
              </tr>
              <tr>
                <td class="text-center bold">4</td>
                <td class="bold">ทัศนีย์ (เครือข่ายรับโอน)</td>
                <td><span class="sec-tag gold">ผู้ร่วมกระทำผิด</span></td>
                <td>รับโอนเงินจากการหลอกลวงโดยมีหลักฐานการแจ้งเลขบัญชีในบทสนทนา LINE</td>
                <td class="text-center"><span class="sec-tag gold">HIGH</span></td>
              </tr>
              <tr>
                <td class="text-center bold">5-6</td>
                <td class="bold">ผู้ต้องหาร่วมรายที่ ๕ และ ๖</td>
                <td><span class="sec-tag blue">บัญชีรับโอนร่วม</span></td>
                <td>กลุ่มบัญชีธนาคารปลายทางที่รับโอนเงินหมุนเวียนและเข้าข่าย พ.ร.ก.บัญชีม้า พ.ศ. ๒๕๖๖</td>
                <td class="text-center"><span class="sec-tag blue">MEDIUM</span></td>
              </tr>
              <tr>
                <td class="text-center bold">7-59</td>
                <td>บุคคลอ้างอิง / บัญชีคัดกรอง (53 ราย)</td>
                <td><span class="sec-tag">Proxy / Witness</span></td>
                <td>คัดแยกบัญชีสั่งโอนแทน (Proxy Beneficiaries) และบุคคลที่ถูกกล่าวอ้างในแชทออกจากยอดฟ้อง</td>
                <td class="text-center"><span class="sec-tag">FILTERED</span></td>
              </tr>
            </tbody>
          </table>

          <div class="grid-2" style="margin-top:8px;">
            <div class="mini-box">
              <h4>📖 Chrono-Story Weaver (ร้อยเรียงเรื่องราวจุดเกิดเหตุ)</h4>
              <ul>
                <li>ผูกชื่อบุคคลเข้ากับพิกัดแชทต้นฉบับและสลิปทุกใบแบบ 1:1</li>
                <li>แยกชัดเจนระหว่าง "ผู้เสียหาย", "ตัวการหลัก", "บัญชีม้า" และ "บัญชีสั่งโอนแทน"</li>
                <li>รองรับการส่งออกรายชื่อเป้าหมายตรงสู่ Agent 2 (ผังเส้นทางเงิน 4 เลน)</li>
              </ul>
            </div>
            <div class="mini-box">
              <h4>🛡️ กฎเหล็ก Target Name Matcher</h4>
              <ul>
                <li>ตัดคำนำหน้าชื่อ (นาย/นาง/นางสาว/ยศ) ออกทั้งหมดก่อนเทียบฐานข้อมูล</li>
                <li>ยืนยันตัวตนด้วยหลัก <strong>"ชื่อตรง นามสกุลตรง นั้นคือถูก"</strong></li>
                <li>เชื่อมโยงตรงไปยังไทม์ไลน์ 11 มิติ (Agent 5) เพื่อตรวจจุดเกิดเหตุรายคน</li>
              </ul>
            </div>
          </div>
        </div>

        <div class="quote-box">
          <strong>ทางส่งต่อข้อมูล (Pipeline Handoff):</strong> เมื่อคัดกรอง 59 รายชื่อแล้ว ระบบจะล็อกกลุ่มเป้าหมาย 6 ผู้ต้องหาหลักเพื่อนำไปวาดผังเส้นทางเงิน 4 เลนใน Agent 2 และร่างคำฟ้องรายบุคคลใน Agent 4
        </div>
        """
    },

    # =========================================================================
    # PAGE 03: AGENT 2 — BENEFICIARY NETWORK (4-LANE MONEY TRAIL)
    # =========================================================================
    {
        "filename": "PAGE_03_AGENT2_MONEY_TRAIL.png",
        "key": "agent2",
        "label": "Agent 2: ผังเงิน 4 เลน",
        "icon": "🕸️",
        "title": "Agent 2: Beneficiary Network & Forensic Flow",
        "badge": "ผังเส้นทางการเงิน ๔ เลน",
        "badge_cls": "blue",
        "subtitle": "ผังเส้นทางเงิน ๔ เลน • ๑๐ บัญชีผู้รับโอน • สารบบสลิป ๖ ช่องข้อมูลเจาะลึกเฉพาะเป้าหมาย",
        "body": """
        <div class="kpi-grid cols-4">
          <div class="kpi-card red"><div class="kpi-num">539,239.25</div><div class="kpi-lbl">ยอดความเสียหายสุทธิ (บาท)</div></div>
          <div class="kpi-card gold"><div class="kpi-num">10 บัญชี</div><div class="kpi-lbl">บัญชีผู้รับโอนเงินเป้าหมาย</div></div>
          <div class="kpi-card blue"><div class="kpi-num">4 เลน</div><div class="kpi-lbl">โครงสร้างผังไหลเวียนเงิน</div></div>
          <div class="kpi-card green"><div class="kpi-num">6 ช่อง</div><div class="kpi-lbl">สารบบข้อมูลสลิปเจาะลึก</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🕸️ แผนผังเส้นทางการเงิน ๔ เลน (4-Lane Forensic Money Trail Architecture)</div>
            <span class="sec-tag blue">SUB-TAB: สารบบบัญชีผู้รับโอนเงิน</span>
          </div>
          <div class="grid-4">
            <div class="mini-box" style="border-top:3px solid #0284c7;">
              <h4 style="color:#0369a1;">LANE 1: ต้นทางเงิน</h4>
              <p><strong>บัญชีผู้เสียหาย (โจทก์)</strong></p>
              <p style="margin-top:3px;">โอนออกตามคำหลอกลวงผ่านแอปธนาคาร พร้อมสลิปยืนยันและตราประทับเวลา</p>
            </div>
            <div class="mini-box" style="border-top:3px solid #dc2626;">
              <h4 style="color:#b91c1c;">LANE 2: ตัวการหลัก</h4>
              <p><strong>น.ส. จิณห์นิภาฯ (จำเลย ๑)</strong></p>
              <p style="margin-top:3px;">รับโอนเข้าบัญชีตนเองโดยตรง และเป็นผู้สั่งการให้โอนกระจายไปยังบัญชีเครือข่าย</p>
            </div>
            <div class="mini-box" style="border-top:3px solid #d97706;">
              <h4 style="color:#b45309;">LANE 3: บัญชีม้า/ร่วม</h4>
              <p><strong>เครือข่าย 10 บัญชีผู้รับโอน</strong></p>
              <p style="margin-top:3px;">ปรียาฉัตร (พี่แมว), วันวิสาข์, ทัศนีย์ และบัญชีรับช่วงต่อ เข้าข่าย พ.ร.ก.บัญชีม้า ม.๙</p>
            </div>
            <div class="mini-box" style="border-top:3px solid #059669;">
              <h4 style="color:#047857;">LANE 4: คัดกรองสุทธิ</h4>
              <p><strong>ตัด Proxy / คำนวณ Net Loss</strong></p>
              <p style="margin-top:3px;">คัดแยกยอดโอนคืนเศษเงิน (Ponzi) และบัญชีสั่งโอนแทนออก ป้องกันนับยอดซ้ำ 100%</p>
            </div>
          </div>
        </div>

        <div class="sec-card" style="flex:1; display:flex; flex-direction:column;">
          <div class="sec-head">
            <div class="sec-title">🧾 สารบบสลิป ๖ ช่องข้อมูลเจาะลึกเฉพาะเป้าหมาย (6-Column Forensic Slip Ledger)</div>
            <span class="sec-tag gold">NO DOUBLE-COUNTING</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:62px;">๑. วัน/เวลา</th>
                <th style="width:76px;">๒. ผู้โอน</th>
                <th style="width:128px;">๓. ผู้รับโอน (เป้าหมาย)</th>
                <th style="width:94px;">๔. ธนาคาร/เลขบัญชี</th>
                <th style="width:68px;" class="text-right">๕. ยอดเงิน (บ.)</th>
                <th>๖. บันทึกช่วยจำ / หลักฐานอ้างอิง</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="mono">กรรมที่ ๑<br>13:46 น.</td>
                <td>ผู้เสียหาย</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td class="mono">บัญชีตัวการหลัก</td>
                <td class="text-right mono bold">2,000.00</td>
                <td>อ้างสั่งครีมเงินขาด แฟนอับสัญญาณ</td>
              </tr>
              <tr>
                <td class="mono">กรรมที่ ๒<br>09:21 น.</td>
                <td>ผู้เสียหาย</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td class="mono">บัญชีตัวการหลัก</td>
                <td class="text-right mono bold">3,000.00</td>
                <td>อ้างมีต้น 50,000 คืนก่อน 1 ทุ่ม</td>
              </tr>
              <tr>
                <td class="mono">กรรมที่ ๔<br>15:31 น.</td>
                <td>ผู้เสียหาย</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td class="mono">บัญชีตัวการหลัก</td>
                <td class="text-right mono bold">2,000.00</td>
                <td>อ้างเดินชนน้ำหอมแตก เรื่องถึง สนง.</td>
              </tr>
              <tr>
                <td class="mono">กรรมที่ ๕<br>17:06 น.</td>
                <td>ผู้เสียหาย</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td class="mono">บัญชีตัวการหลัก</td>
                <td class="text-right mono bold">4,000.00</td>
                <td>อ้างไปถอดเหล็กดัดฟันเมื่อวาน</td>
              </tr>
              <tr>
                <td class="mono">กรรมที่ ๒๗<br>หน้า ๑-๒</td>
                <td>ผู้เสียหาย</td>
                <td class="bold">ปรียาฉัตร รัตนพันธุ์</td>
                <td class="mono">KBANK<br>XXX-X-XX458-1</td>
                <td class="text-right mono bold">9,000.00</td>
                <td>บันทึกช่วยจำ: "ยืมปิดกสิกร" สัญญาคืน 10,000</td>
              </tr>
              <tr>
                <td class="mono">กรรมที่ ๑๙<br>SCENE_079</td>
                <td>จำเลย (เท็จ)</td>
                <td class="bold" style="color:#b91c1c;">สลิปปลอม (ไม่เข้าบัญชี)</td>
                <td class="mono">FABRICATED</td>
                <td class="text-right mono bold" style="color:#b91c1c;">35,000.00*</td>
                <td>หลักฐาน พ.ร.บ.คอมฯ ม.๑๔ (ไม่นับรวมยอดโอนออก)</td>
              </tr>
            </tbody>
          </table>

          <div class="grid-2" style="margin-top:8px;">
            <div class="mini-box">
              <h4>🔍 การตรวจสอบรายละเอียดสลิป (Slip Inspection Modal)</h4>
              <p>คลิกตรวจภาพสลิปต้นฉบับเทียบข้อความ OCR, รหัสอ้างอิงธนาคาร (Ref ID), และตรวจจับสลิปซ้ำ 3 มิติ (Ref ID + เวลา + ยอดเงิน)</p>
            </div>
            <div class="mini-box">
              <h4>🏛️ การส่งต่อเพื่ออายัดทรัพย์ (AMLC / Subpoena Feed)</h4>
              <p>เลขบัญชีทั้ง 10 บัญชีใน 6 ธนาคาร ถูกส่งตรงสู่ Agent 4 เพื่อออกหมายเรียก Statement และคำร้อง ปปง. ม.๔๘</p>
            </div>
          </div>
        </div>

        <div class="quote-box red">
          <strong>ข้อสรุปนิติบัญชี (Net Loss Reconciliation):</strong> ยอดความเสียหายแท้จริงแห่งคดีหลังหักรายการซ้ำและสลิปลวงเท่ากับ <strong>539,239.25 บาท</strong> กระจายผ่าน 6 ธนาคาร 10 บัญชีผู้รับโอน
        </div>
        """
    },

    # =========================================================================
    # PAGE 04: AGENT 3 — FORENSIC LINGUISTICS & VECTOR RAG
    # =========================================================================
    {
        "filename": "PAGE_04_AGENT3_FORENSIC_LINGUISTICS.png",
        "key": "agent3",
        "label": "Agent 3: นิติภาษา",
        "icon": "🧠",
        "title": "Agent 3: Forensic Linguistics & Vector RAG",
        "badge": "นิติวิทยาศาสตร์ทางภาษา",
        "badge_cls": "blue",
        "subtitle": "ขุดค้นเวกเตอร์แชท ๖,๓๑๙ บรรทัด • ป.พ.พ. ๑๙๓/๑๔ • จุดตาย 1:1 คู่สลิป 300 DPI (Vector SVG)",
        "body": """
        <div class="kpi-grid cols-5">
          <div class="kpi-card blue"><div class="kpi-num">6,319</div><div class="kpi-lbl">บรรทัดแชทเวกเตอร์</div></div>
          <div class="kpi-card gold"><div class="kpi-num">24</div><div class="kpi-lbl">ชุดเหตุการณ์ร้อยเรียง</div></div>
          <div class="kpi-card purple"><div class="kpi-num">22</div><div class="kpi-lbl">จุดเชื่อมโยงบุคคล</div></div>
          <div class="kpi-card red"><div class="kpi-num">8</div><div class="kpi-lbl">คำรับรองจุดตายคดี</div></div>
          <div class="kpi-card green"><div class="kpi-num">300 DPI</div><div class="kpi-lbl">Vector SVG คู่สลิป</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🧠 โครงสร้างแถบวิเคราะห์นิติภาษาศาสตร์ (Agent 3 Sub-Tabs &amp; Forensic Viewer Tools)</div>
            <span class="sec-tag blue">2 SUB-TABS • VECTOR RAG</span>
          </div>
          <div class="subtab-bar">
            <span class="subtab-pill active">🕸️ ๑. แถบผังความเชื่อมโยงบุคคลและความสัมพันธ์แห่งคดี (Relationship Matrix)</span>
            <span class="subtab-pill">📑 ๒. แถบแฟ้มชุดเหตุการณ์พยานหลักฐานแบบร้อยเรียงสมบูรณ์ (24 Incidents)</span>
            <span class="subtab-pill">🎯 หลักฐานคมชัด 300 DPI (Vector SVG)</span>
            <span class="subtab-pill">📜 ภาพแชทเต็มต้นฉบับ (ซูม 1:1)</span>
          </div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🕸️ ผังความเชื่อมโยงบุคคลและความสัมพันธ์แห่งคดี (Inter-Entity Forensic Relationship Matrix)</div>
            <span class="sec-tag purple">VECTOR EMBEDDINGS</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:120px;">กลุ่มพฤติการณ์ / คำสำคัญ</th>
                <th style="width:130px;">บุคคลที่เชื่อมโยง</th>
                <th>บับเบิ้ลคำพูดจริงที่สกัดได้ (Smoking Gun Utterances)</th>
                <th style="width:92px;">ผลทางกฎหมาย</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="bold">๑. สร้างวิกฤตเท็จเร่งด่วน</td>
                <td>จิณห์นิภา (LINE 'JiN')</td>
                <td>"ไปเดินชนน้ำหอมเค้าแตก เรื่องถึงสำนักงาน ขอยืม 2,000 ด่วน"</td>
                <td><span class="sec-tag red">ป.อ. ๓๔๑ (ฉ้อโกง)</span></td>
              </tr>
              <tr>
                <td class="bold">๒. อ้างทุนลวงก้อนโต</td>
                <td>จิณห์นิภา (LINE 'JiN')</td>
                <td>"ยืม 3,000 มีต้น 50,000 บาท เกิน 1 ทุ่มโอนคืนให้หมด"</td>
                <td><span class="sec-tag red">Inception Fraud</span></td>
              </tr>
              <tr>
                <td class="bold">๓. รับสภาพหนี้/ยืดอายุความ</td>
                <td>จิณห์นิภา &amp; เครือข่าย</td>
                <td>ข้อความยอมรับยอดหนี้และการทยอยคืนเศษเงินเพื่อยืดเวลา</td>
                <td><span class="sec-tag blue">ป.พ.พ. ๑๙๓/๑๔</span></td>
              </tr>
              <tr>
                <td class="bold">๔. เชื่อมโยงบัญชีม้าร่วม</td>
                <td>ปรียาฉัตร / วันวิสาข์ / ทัศนีย์</td>
                <td>แจ้งเลขบัญชีบุคคลที่สาม + บันทึกช่วยจำ "ยืมปิดกสิกร" 9,000 บ.</td>
                <td><span class="sec-tag gold">ป.อ. ๘๓ / พ.ร.ก.ม.๙</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="sec-card" style="flex:1; display:flex; flex-direction:column;">
          <div class="sec-head">
            <div class="sec-title">📑 แฟ้มชุดเหตุการณ์พยานหลักฐานแบบร้อยเรียงสมบูรณ์ (24 Consolidated Incidents — 1:1 Chat + Slip)</div>
            <span class="sec-tag green">SMOKING GUN PAIRING</span>
          </div>
          <div class="grid-2" style="flex:1;">
            <div class="mini-box" style="display:flex; flex-direction:column; justify-content:space-between;">
              <div>
                <h4>💬 ฝั่งซ้าย: บับเบิ้ลแชทจริง + เวลาตราประทับ</h4>
                <ul style="margin-top:4px;">
                  <li>สกัดคำพูดบับเบิ้ลจริงทุกคำโดยไม่ตัดทอน (Strict Grounding)</li>
                  <li>ระบุรหัสภาพต้นฉบับ (LINE_capture_*.jpg) และตำแหน่งบรรทัดในคลัง 6,319 บรรทัด</li>
                  <li>เน้นสีคำลวง (Urgency / Phantom Capital / Crisis Extortion)</li>
                </ul>
              </div>
              <div class="quote-box" style="margin-top:6px;">
                <strong>ตัวอย่างจุดตาย (กรรมที่ ๔):</strong> พิมพ์ 15:31 น. อ้างชนน้ำหอมแตก ➔ รับโอน 15:33 น. ห่างกันเพียง 2 นาที พิสูจน์เจตนาลวงทันที
              </div>
            </div>
            <div class="mini-box" style="display:flex; flex-direction:column; justify-content:space-between;">
              <div>
                <h4>🧾 ฝั่งขวา: สลิปโอนเงินคู่ขนาน 300 DPI (Vector SVG)</h4>
                <ul style="margin-top:4px;">
                  <li>จับคู่สลิปธนาคาร 1:1 เคียงข้างบทสนทนาที่สั่งโอน (Corroborated Pair)</li>
                  <li>รองรับโหมดซูม 1:1 / ซูมเข้า-ออก เพื่อตรวจตัวเลขและบันทึกช่วยจำในห้องพิจารณา</li>
                  <li>ชี้เป้าสลิปปลอม 35,000 บาท (กรรมที่ ๑๙) แยกออกจากสลิปจริงชัดเจน</li>
                </ul>
              </div>
              <div class="quote-box green" style="margin-top:6px;">
                <strong>รับรองผล ป.พ.พ. ๑๙๓/๑๔:</strong> ข้อความรับสภาพหนี้ในแชท LINE ถือเป็นหลักฐานการสื่อสารอิเล็กทรอนิกส์ที่ทำให้อายุความสะดุดหยุดลง
              </div>
            </div>
          </div>
        </div>
        """
    },

    # =========================================================================
    # PAGE 05: AGENT 4 — INDIVIDUAL COURT INDICTMENT
    # =========================================================================
    {
        "filename": "PAGE_05_AGENT4_COURT_INDICTMENT.png",
        "key": "agent4",
        "label": "Agent 4: สำนวนฟ้อง",
        "icon": "⚖️",
        "title": "Agent 4: Individual Court Indictment Engine",
        "badge": "สำนวนฟ้อง ป.อ.",
        "badge_cls": "blue",
        "subtitle": "แฟ้มสารบบคดีและสำนวนฟ้องร้องรายบุคคล ๖ ผู้ต้องหา ๒๖+ กระทง • ต่างกรรมต่างวาระ ป.อ. ๙๑ • หมายเรียก &amp; ปปง.",
        "body": """
        <div class="kpi-grid cols-5">
          <div class="kpi-card red"><div class="kpi-num">6 ราย</div><div class="kpi-lbl">ผู้ต้องหา/จำเลยในสำนวน</div></div>
          <div class="kpi-card gold"><div class="kpi-num">26 กระทง</div><div class="kpi-lbl">ต่างกรรมต่างวาระ ป.อ. ๙๑</div></div>
          <div class="kpi-card green"><div class="kpi-num">539,239.25</div><div class="kpi-lbl">ทุนทรัพย์ฟ้อง (บาท)</div></div>
          <div class="kpi-card blue"><div class="kpi-num">6 แห่ง</div><div class="kpi-lbl">ธนาคารเป้าหมายออกหมายเรียก</div></div>
          <div class="kpi-card purple"><div class="kpi-num">ปปง. ม.๔๘</div><div class="kpi-lbl">มาตรการยึดอายัดทรัพย์</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">📁 โครงสร้าง ๔ แฟ้มเอกสารบังคับใน Agent 4 (4 Legal Indictment Modules)</div>
            <span class="sec-tag blue">4 SUB-TABS READY TO PRINT</span>
          </div>
          <div class="subtab-bar">
            <span class="subtab-pill active">๑. แถบสำนวนฟ้องร้องแยกบุคคล (6 จำเลย)</span>
            <span class="subtab-pill">๒. บัญชีกระทงความผิด (26 กระทง ป.อ. ๙๑)</span>
            <span class="subtab-pill">๓. คำขอออกหมายเรียก Statement ธนาคาร</span>
            <span class="subtab-pill">๔. หนังสือคำร้องขออายัดทรัพย์ ปปง.</span>
          </div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">⚖️ ตารางจำแนกฐานความผิดและสำนวนฟ้องรายบุคคล (6 Defendants Liability Matrix)</div>
            <span class="sec-tag red">CRIMINAL INDICTMENT</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:44px;" class="text-center">จำเลย</th>
                <th style="width:142px;">ชื่อ-นามสกุลผู้ต้องหา</th>
                <th style="width:88px;">ฐานะในคดี</th>
                <th>ฐานความผิดตามกฎหมายที่ตั้งฟ้อง</th>
                <th style="width:74px;" class="text-center">อัตราโทษสูงสุด</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center bold">ที่ ๑</td>
                <td class="bold">น.ส. จิณห์นิภา ประสาทเขตต์การ</td>
                <td><span class="sec-tag red">ตัวการหลัก</span></td>
                <td>ฉ้อโกงปกติธุระ ป.อ. ๓๔๑, ๓๔๓ • ต่างกรรมต่างวาระ ป.อ. ๙๑ (๒๖+ กระทง) • พ.ร.บ.คอมฯ ม.๑๔ (สลิปปลอม) • ปลอมเอกสาร ป.อ. ๒๖๕, ๒๖๘ • ฟอกเงิน</td>
                <td class="text-center bold" style="color:#b91c1c;">จำคุก ๒๐ ปี<br>(รวมกระทง)</td>
              </tr>
              <tr>
                <td class="text-center bold">ที่ ๒</td>
                <td class="bold">น.ส. ปรียาฉัตร รัตนพันธุ์</td>
                <td><span class="sec-tag gold">ตัวการร่วม/ม้า</span></td>
                <td>ร่วมกันฉ้อโกง ป.อ. ๓๔๑ ประกอบ ๘๓ • พ.ร.ก.อาชญากรรมทางเทคโนโลยี ๒๕๖๖ ม.๙ (ยินยอมให้ใช้บัญชี)</td>
                <td class="text-center bold">จำคุก ๓-๕ ปี</td>
              </tr>
              <tr>
                <td class="text-center bold">ที่ ๓-๔</td>
                <td class="bold">น.ส. วันวิสาข์ / น.ส. ทัศนีย์</td>
                <td><span class="sec-tag gold">ผู้ร่วมกระทำผิด</span></td>
                <td>ตัวการร่วม/ผู้สนับสนุนฉ้อโกง ป.อ. ๓๔๑, ๘๓, ๘๖ • รับโอนเงินจากเครือข่ายและ พ.ร.ก.บัญชีม้า ม.๙</td>
                <td class="text-center bold">จำคุก ๓-๕ ปี</td>
              </tr>
              <tr>
                <td class="text-center bold">ที่ ๕-๖</td>
                <td class="bold">เจ้าของบัญชีรับโอนร่วมรายที่ ๕-๖</td>
                <td><span class="sec-tag blue">บัญชีเครือข่าย</span></td>
                <td>พ.ร.ก.มาตรการป้องกันฯ ๒๕๖๖ ม.๙ • สนับสนุนการฟอกเงิน พ.ร.บ.ป้องกันและปราบปรามการฟอกเงิน</td>
                <td class="text-center bold">จำคุก ๓ ปี</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="grid-2" style="flex:1;">
          <div class="sec-card" style="display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <div class="sec-head">
                <div class="sec-title">📜 ๓. คำขอออกหมายเรียกพยานเอกสารธนาคาร</div>
                <span class="sec-tag blue">6 ธนาคาร</span>
              </div>
              <ul style="font-size:8px; color:#334155; padding-left:14px; line-height:1.45;">
                <li>ขอศาลออกหมายเรียก <strong>รายการเดินบัญชี (Bank Statement)</strong> ย้อนหลังตลอดช่วงเกิดเหตุ 8 เดือน</li>
                <li>ขอสำเนาคำขอเปิดบัญชี (KYC), ภาพถ่ายบัตรประชาชน, และข้อมูล IP/Device ที่ทำธุรกรรม</li>
                <li>พิสูจน์ว่าไม่มีธุรกรรมค้าขายจริงตามคำอ้างจำเลย (ทำลายข้ออ้างธุรกิจเจ๊ง XC_03)</li>
                <li>พร้อมปุ่ม <em>🖨️ พิมพ์คำร้องขอออกหมายเรียกต่อศาล</em></li>
              </ul>
            </div>
            <div class="quote-box" style="margin-top:6px;">
              <strong>คำขอส่วนแพ่ง (ป.วิ.อ. ม.๔๔/๑):</strong> ขอศาลสั่งจำเลยทั้ง ๖ ร่วมกันชดใช้คืนเงินต้น 539,239.25 บาท พร้อมดอกเบี้ยตามกฎหมาย
            </div>
          </div>

          <div class="sec-card" style="display:flex; flex-direction:column; justify-content:space-between;">
            <div>
              <div class="sec-head">
                <div class="sec-title">🛡️ ๔. หนังสือคำร้องขออายัดทรัพย์ ปปง.</div>
                <span class="sec-tag purple">ปปง. ม.๔๘</span>
              </div>
              <ul style="font-size:8px; color:#334155; padding-left:14px; line-height:1.45;">
                <li>ความผิดมูลฐาน: <strong>ฉ้อโกงอันมีลักษณะเป็นปกติธุระ</strong> (พ.ร.บ.ป้องกันและปราบปรามการฟอกเงิน ม.๓ (๑๘))</li>
                <li>ขอให้อายัดบัญชีเงินฝากทุกธนาคาร 10 บัญชี และตรวจสอบเส้นทางเงินต่อไปยังผู้รับผลประโยชน์สุดท้าย</li>
                <li>อ้างอิง พ.ร.ก.อาชญากรรมทางเทคโนโลยี พ.ศ. ๒๕๖๖ เพื่อระงับธุรกรรมเร่งด่วน</li>
                <li>พร้อมปุ่ม <em>🖨️ พิมพ์หนังสือคำร้อง ปปง.</em></li>
              </ul>
            </div>
            <div class="quote-box red" style="margin-top:6px;">
              <strong>ยุทธศาสตร์ปิดเกม:</strong> ล็อกทั้งโทษจำคุกอาญา (ป.อ. ๙๑) และติดตามยึดทรัพย์คืนผู้เสียหายผ่าน ปปง. ม.๔๘ พร้อมกัน
            </div>
          </div>
        </div>
        """
    },

    # =========================================================================
    # PAGE 06: AGENT 5 — CHRONOLOGICAL 11D TIMELINE & VECTOR EVIDENCE
    # =========================================================================
    {
        "filename": "PAGE_06_AGENT5_TIMELINE_11D.png",
        "key": "agent5",
        "label": "Agent 5: ไทม์ไลน์ 11 มิติ",
        "icon": "⏱️",
        "title": "Agent 5: Chronological 11-Dimension Timeline",
        "badge": "ไทม์ไลน์ ๑๑ มิติ & ซักค้าน",
        "badge_cls": "blue",
        "subtitle": "ระบบวิเคราะห์พยานหลักฐานรายกระทง ๓๐ กรรม (๓๕ แผ่น) • ตรึงเวลาเป๊ะระดับนาที • ตารางคำถามซักค้าน Killer Matrix",
        "body": """
        <div class="kpi-grid cols-4">
          <div class="kpi-card blue"><div class="kpi-num">30 กรรม</div><div class="kpi-lbl">เรียงลำดับเหตุการณ์เป๊ะ</div></div>
          <div class="kpi-card gold"><div class="kpi-num">35 แผ่น</div><div class="kpi-lbl">แฟ้มสารบบพยานเวกเตอร์</div></div>
          <div class="kpi-card purple"><div class="kpi-num">11 มิติ</div><div class="kpi-lbl">องค์ประกอบบังคับต่อเหตุการณ์</div></div>
          <div class="kpi-card red"><div class="kpi-num">5 กับดัก</div><div class="kpi-lbl">Killer Cross-Exam Matrix</div></div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🧭 โครงสร้าง ๒ แถบหลัก (Tier 2) และ ๓ แถบเครื่องมือเจาะลึก (Tier 3)</div>
            <span class="sec-tag blue">DUAL-HUB ARCHITECTURE</span>
          </div>
          <div class="subtab-bar" style="margin-bottom:5px;">
            <span class="subtab-pill active">📑 Tier 2.1: แถบแฟ้มสารบบพยานหลักฐาน (VECTOR_EVIDENCE — 35 แผ่น)</span>
            <span class="subtab-pill">⏱️ Tier 2.2: แถบสารบบไทม์ไลน์ 11 มิติ (TIMELINE_11D)</span>
          </div>
          <div class="subtab-bar">
            <span class="subtab-pill" style="background:#fffbeb;border-color:#fde68a;color:#92400e;">⏱️ Tool 1: ไทม์ไลน์ ๑๑ มิติเรียงเวลา (30 กรรม)</span>
            <span class="subtab-pill" style="background:#fef2f2;border-color:#fecaca;color:#991b1b;">⚔️ Tool 2: ตารางคำถามซักค้าน (Killer Matrix)</span>
            <span class="subtab-pill" style="background:#f0f9ff;border-color:#bae6fd;color:#075985;">🏛️ Tool 3: บทบาทและข้อหา ๖ ผู้ต้องหา</span>
          </div>
        </div>

        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🧩 องค์ประกอบบังคับ ๑๑ มิติต่อเหตุการณ์ (11-Dimension Forensic Schema)</div>
            <span class="sec-tag purple">100% COMPLETE PER COUNT</span>
          </div>
          <div class="grid-3" style="font-size:8px; color:#1e293b; line-height:1.4;">
            <div class="mini-box">
              <strong>มิติที่ ๑-๔ (พิกัดเหตุการณ์)</strong>
              <ul>
                <li>๑. ลำดับกรรม &amp; หมายเลขเอกสารศาล (จ.๑-จ.๓๐)</li>
                <li>๒. วัน-เดือน-ปี และเวลาเป๊ะระดับนาที</li>
                <li>๓. บุคคลผู้สั่งโอน / ผู้รับโอนปลายทาง</li>
                <li>๔. ยอดเงินโอนจริง &amp; ธนาคาร/เลขบัญชี</li>
              </ul>
            </div>
            <div class="mini-box">
              <strong>มิติที่ ๕-๘ (นิติภาษา &amp; หลักฐาน)</strong>
              <ul>
                <li>๕. ข้ออ้างเท็จ/บับเบิ้ลแชทต้นฉบับ (Verbatim)</li>
                <li>๖. กลวิธีจิตวิทยาล่อลวง (Urgency Pattern)</li>
                <li>๗. รหัสไฟล์ภาพต้นฉบับ + แผ่นศาลเวกเตอร์</li>
                <li>๘. ความเชื่อมโยงสลิป 1:1 (Corroboration)</li>
              </ul>
            </div>
            <div class="mini-box">
              <strong>มิติที่ ๙-๑๑ (กฎหมาย &amp; ซักค้าน)</strong>
              <ul>
                <li>๙. ฐานความผิด ป.อ. / พ.ร.บ.คอมฯ / พ.ร.ก.ฯ</li>
                <li>๑๐. ข้อต่อสู้ที่คาดการณ์ของจำเลย</li>
                <li>๑๑. คำถามซักค้านชี้นำต้อนจนมุม (Leading Q)</li>
              </ul>
            </div>
          </div>
        </div>

        <div class="sec-card" style="flex:1; display:flex; flex-direction:column;">
          <div class="sec-head">
            <div class="sec-title">📑 ตัวอย่างสารบบพยานหลักฐาน ๓๕ แผ่น &amp; ไทม์ไลน์ ๑๑ มิติ (ตัวการหลัก ๒๖ กรรม + ผู้ร่วมกระทำผิด)</div>
            <span class="sec-tag green">CODEX CERTIFIED</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:48px;" class="text-center">แผ่น/กรรม</th>
                <th style="width:74px;">เวลาตราประทับ</th>
                <th style="width:118px;">ผู้ต้องหาเป้าหมาย</th>
                <th style="width:66px;" class="text-right">ยอดเงิน (บ.)</th>
                <th>กลอุบายล่อลวง &amp; จุดตายซักค้านในคอกพยาน</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center mono bold">จ.1 / ก.1</td>
                <td class="mono">13:46 น.</td>
                <td>จิณห์นิภาฯ (ตัวการหลัก)</td>
                <td class="text-right mono bold">2,000.00</td>
                <td>อ้างสั่งครีมเงินขาด แฟนไปที่อับสัญญาณ ➔ ปูทาง Foot-in-the-door</td>
              </tr>
              <tr>
                <td class="text-center mono bold">จ.2 / ก.2</td>
                <td class="mono">09:21-11:00</td>
                <td>จิณห์นิภาฯ (ตัวการหลัก)</td>
                <td class="text-right mono bold">3,000.00</td>
                <td>อ้างมีต้น 50,000 คืนก่อน 1 ทุ่ม ➔ ตรวจ Statement ไม่มีเงินต้นจริง</td>
              </tr>
              <tr>
                <td class="text-center mono bold">จ.4 / ก.4</td>
                <td class="mono">15:31-15:33</td>
                <td>จิณห์นิภาฯ (ตัวการหลัก)</td>
                <td class="text-right mono bold">2,000.00</td>
                <td>อ้างเดินชนน้ำหอมแตกเรื่องถึง สนง. ➔ ไม่มีใบเสร็จ/ไม่มีรายงาน สนง.</td>
              </tr>
              <tr>
                <td class="text-center mono bold">จ.19 / ก.19</td>
                <td class="mono">SCENE_079</td>
                <td>จิณห์นิภาฯ (ตัวการหลัก)</td>
                <td class="text-right mono bold" style="color:#b91c1c;">35,000.00*</td>
                <td>ส่งภาพสลิปเท็จ 35,000 บาท ➔ มัดตัว พ.ร.บ.คอมฯ ม.๑๔ &amp; ปลอมเอกสาร</td>
              </tr>
              <tr>
                <td class="text-center mono bold">จ.27 / 2แผ่น</td>
                <td class="mono">หน้า ๑-๒</td>
                <td>ปรียาฉัตร รัตนพันธุ์</td>
                <td class="text-right mono bold">9,000.00</td>
                <td>รับโอนเข้า KBANK บันทึก "ยืมปิดกสิกร" ➔ ทำลายข้ออ้างไม่รู้เรื่อง</td>
              </tr>
            </tbody>
          </table>

          <div class="quote-box" style="margin-top:auto;">
            <strong>ตัวกรองสารบบใน Agent 5:</strong> แยกแสดงผลได้ 3 โหมด — (1) ตัวการหลัก น.ส. จิณห์นิภาฯ (26 กรรม), (2) ผู้ร่วมกระทำผิด (ปรียาฉัตร / วันวิสาข์ / ทัศนีย์), และ (3) แสดงสารบบทั้งหมด 35 แผ่นเต็ม
          </div>
        </div>
        """
    },

    # =========================================================================
    # PAGE 07: AGENT 6 — PRESIDENT OF THE SUPREME COURT (ALL 6 BOSS TABS)
    # =========================================================================
    {
        "filename": "PAGE_07_AGENT6_SUPREME_COURT.png",
        "key": "agent6",
        "label": "Agent 6: ประธานศาลฎีกา",
        "icon": "👑",
        "title": "Agent 6: President of the Supreme Court",
        "badge": "จอมทัพประธานศาลฎีกา",
        "badge_cls": "",
        "subtitle": "ศูนย์บัญชาการสูงสุดคุม ๕ เอเจนต์ • ๖ อาวุธกลยุทธ์ Game-Changer • The Ultimate Blueprint &amp; Task 4 Locked Suite",
        "body": """
        <div class="kpi-grid cols-4">
          <div class="kpi-card gold"><div class="kpi-num">5 เอเจนต์</div><div class="kpi-lbl">สายพานใต้บังคับบัญชา</div></div>
          <div class="kpi-card blue"><div class="kpi-num">30 กรรม</div><div class="kpi-lbl">สารบบพยานศาล จ.๑ - จ.๓๐</div></div>
          <div class="kpi-card green"><div class="kpi-num">100%</div><div class="kpi-lbl">Inception Fraud พลิกอาญา</div></div>
          <div class="kpi-card red"><div class="kpi-num">3 สเต็ป</div><div class="kpi-lbl">Simulator ต้อนจำเลยสารภาพ</div></div>
        </div>

        <!-- BOSS TAB 1 & 2 -->
        <div class="grid-2">
          <div class="sec-card">
            <div class="sec-head">
              <div class="sec-title">🎭 ๑. Cross-Exam Simulator</div>
              <span class="sec-tag gold">3 สเต็ปเผด็จศึก</span>
            </div>
            <div style="font-size:7.8px; line-height:1.35; color:#1e293b;">
              <p><strong>STEP 1 ตรึงฐานราก:</strong> บังคับรับว่าเป็นเจ้าของ LINE 'JiN' และรับโอนเงินจริง</p>
              <p><strong>STEP 2 ดักจับคำรับรอง:</strong> วางบับเบิ้ลแชท "ชนน้ำหอมแตก / ต้น 50,000" ตรงหน้า</p>
              <p><strong>STEP 3 เผด็จศึกสารภาพ:</strong> ไม่มีใบเสร็จ ไม่มีเหตุการณ์จริง ➔ ศาลบันทึกคำรับสารภาพ ป.อ. ๓๔๑</p>
            </div>
          </div>

          <div class="sec-card">
            <div class="sec-head">
              <div class="sec-title">🔄 ๒. Civil-to-Criminal Flip</div>
              <span class="sec-tag green">ฎีกา ๕๘๕/๒๕๖๑</span>
            </div>
            <div style="font-size:7.8px; line-height:1.35; color:#1e293b;">
              <p><strong style="color:#b91c1c;">❌ จำเลยดึงแพ่ง:</strong> อ้างยืมกันธรรมดา หมุนเงินไม่ทัน ไม่มีสัญญากู้ ป.พ.พ. ๖๕๓</p>
              <p><strong style="color:#047857;">⚡ พลิกอาญา ป.อ. ๓๔๓:</strong> กุเรื่องเท็จก่อนรับเงิน (Inception Fraud) + 26+ กระทง ป.อ. ๙๑ โทษสูงสุด ๒๐ ปี + ยึดทรัพย์ ปปง. ม.๔๘</p>
            </div>
          </div>
        </div>

        <!-- BOSS TAB 3: URGENCY HEATMAP (4 WAVES) -->
        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🌊 ๓. Psychological Manipulation &amp; Urgency Heatmap (คลื่นจิตวิทยาล่อลวง ๔ ระลอก — ๘ เดือน)</div>
            <span class="sec-tag red">4 PSYCHOLOGICAL WAVES</span>
          </div>
          <div class="grid-4">
            <div class="mini-box" style="border-top:2.5px solid #0284c7;">
              <h4>ระลอก ๑: เปิดทาง</h4>
              <p>Foot-in-the-door ยอดเล็ก 2-3 พัน (อ้างค่าครีม/อับสัญญาณ)</p>
            </div>
            <div class="mini-box" style="border-top:2.5px solid #7c3aed;">
              <h4>ระลอก ๒: ล่อก้อนโต</h4>
              <p>Phantom Capital อ้างมีต้น 50,000 คืนก่อน 1 ทุ่ม (กรรมที่ ๒)</p>
            </div>
            <div class="mini-box" style="border-top:2.5px solid #dc2626;">
              <h4>ระลอก ๓: บีบวิกฤต</h4>
              <p>Crisis Extortion ชนน้ำหอมแตกถึง สนง. / ถอดเหล็กฟัน (ก.๔-๕)</p>
            </div>
            <div class="mini-box" style="border-top:2.5px solid #e11d48;">
              <h4>ระลอก ๔: สลิปปลอม</h4>
              <p>ส่งสลิปเท็จ 35,000 บ. (ก.๑๙) คืนเศษ 1,000 เพื่อยืม 15-25k</p>
            </div>
          </div>
        </div>

        <!-- BOSS TAB 4: DEFENSE-BUSTER MATRIX 5/5 -->
        <div class="sec-card">
          <div class="sec-head">
            <div class="sec-title">🛡️ ๔. Defense-Buster Matrix 5/5 (ตารางทำลาย ๕ ข้อต่อสู้อมตะของจำเลย)</div>
            <span class="sec-tag red">XC_01 — XC_05</span>
          </div>
          <table class="print-table">
            <thead>
              <tr>
                <th style="width:46px;" class="text-center">รหัส</th>
                <th style="width:175px;">ข้อต่อสู้ที่จำเลยอ้าง</th>
                <th>จุดตายทางกฎหมาย &amp; พยานหลักฐานมัดตัว (คำตอบจำเลย: ใช่ / ไม่มี)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_01</td>
                <td>ผิดสัญญาทางแพ่ง ยืมกันธรรมดา</td>
                <td>ฎีกา ๕๘๕/๒๕๖๑: กุเรื่องน้ำหอมแตก/อับสัญญาณ/ต้น 50,000 ตั้งแต่แรก (ก.๑, ๒, ๔, ๕, ๖)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_02</td>
                <td>เป็นแค่บัญชีม้า/คนกลางไม่รู้เรื่อง</td>
                <td>พ.ร.ก. ๒๕๖๖ ม.๙ + สลิปโอน ปรียาฉัตร 9,000 บ. บันทึก "ยืมปิดกสิกร" (ก.๒๗)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_03</td>
                <td>ตั้งใจทำธุรกิจจริงแต่เจ๊งขาดทุน</td>
                <td>ไม่มีทะเบียนพาณิชย์/ใบเสร็จ/สัญญาลูกหนี้ ตรวจ Statement ใช้ส่วนตัวทั้งหมด (ก.๒, ๑๙, ๒๐)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_04</td>
                <td>ส่งสลิป 35,000 แค่ให้ดูสบายใจ</td>
                <td>พ.ร.บ.คอมฯ ม.๑๔ (๑) + ปลอมเอกสารสิทธิ ป.อ. ๒๖๕, ๒๖๘ (SCENE_079 ก.๑๙)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_05</td>
                <td>ทยอยคืนเงินบางส่วนแสดงว่าบริสุทธิ์ใจ</td>
                <td>Ponzi Deception คืนเศษเล็กน้อยเพื่อหลอกยืมก้อนใหญ่กว่า ไม่ล้างผิดที่สำเร็จแล้ว (ก.๓, ๑๑, ๑๖)</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- BOSS TAB 5 & 6 -->
        <div class="grid-2" style="flex:1;">
          <div class="sec-card">
            <div class="sec-head">
              <div class="sec-title">📑 ๕. Court Exhibit Gen</div>
              <span class="sec-tag blue">หมาย จ.๑ - จ.๓๐</span>
            </div>
            <p style="font-size:7.8px; color:#334155; line-height:1.38;">
              สารบบรันหมายเลขพยานเอกสารศาลอัตโนมัติ <strong>จ.๑ ถึง จ.๓๐</strong> (เช่น จ.1 กรรมที่ ๑ ยอด 2,000 บ. • จ.2 กรรมที่ ๒ ยอด 3,000 บ. • จ.4 น้ำหอมแตก 2,000 บ. • จ.5 ถอดเหล็ก 4,000 บ. จนถึง จ.30) พร้อมลิงก์แผ่นศาลเวกเตอร์และรับรอง ป.วิ.อ. ๒๒๖
            </p>
          </div>
          <div class="sec-card">
            <div class="sec-head">
              <div class="sec-title">🔒 ๖. Task 4: 6-Agent Forensic</div>
              <span class="sec-tag green">WORKFLOW LOCKED</span>
            </div>
            <p style="font-size:7.8px; color:#334155; line-height:1.38;">
              การขยายงานเชิงลึก ๖ มิติ (รับงานต่อจากงานที่ ๒ เท่านั้น) ภายใต้ <strong>5 Invariant Gates</strong> เชื่อมสายพานข้อมูล 6 เอเจนต์สู่ Task 5 (Pure Slip SOT) ➔ Task 8 (Court Dossier) ➔ Task 9 (Encrypted AES-256 SFX Vault)
            </p>
          </div>
        </div>
        """
    },
]


def build_preview_studio(rendered_items):
    cards_html = []
    nav_btns = []
    for idx, item in enumerate(rendered_items):
        active_cls = "active" if idx == 0 else ""
        nav_btns.append(
            f'<button class="nav-btn {active_cls}" data-idx="{idx}" onclick="selectPage({idx})">'
            f'<span class="n-idx">{idx+1:02d}</span> {item["icon"]} {item["label"]}</button>'
        )
        cards_html.append(f"""
        <div class="gallery-card" onclick="selectPage({idx}); setMode('single');">
          <div class="g-thumb-wrap">
            <img src="PRINT_A4_PNG/{item['filename']}" alt="{item['title']}" />
            <div class="safe-overlay-mini"></div>
          </div>
          <div class="g-meta">
            <div class="g-title">{idx+1:02d}. {item['icon']} {item['label']}</div>
            <div class="g-sub">{item['filename']} • {item['kb']:.0f} KB</div>
          </div>
        </div>
        """)

    items_js = ",\n      ".join(
        f'{{ idx: {i}, filename: "{it["filename"]}", label: "{it["label"]}", title: "{it["title"]}", icon: "{it["icon"]}", kb: {it["kb"]:.1f} }}'
        for i, it in enumerate(rendered_items)
    )

    html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>🖨️ Live Print-Ready A4 PNG Studio (SSOT ➔ Agent 6 | 645×890 px Centered)</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Sarabun:wght@300;400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Sarabun', sans-serif;
      background: #0b1120;
      color: #f8fafc;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(15, 23, 42, 0.95);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid #1e293b;
      padding: 10px 18px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .brand h1 {{
      font-size: 16px;
      font-weight: 800;
      color: #ffffff;
    }}
    .brand .spec-pill {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px;
      padding: 3px 8px;
      border-radius: 99px;
      background: rgba(217, 119, 6, 0.2);
      border: 1px solid #f59e0b;
      color: #fde68a;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}
    .ctrl-btn {{
      font-family: 'Sarabun', sans-serif;
      font-size: 12.5px;
      font-weight: 700;
      padding: 6px 12px;
      border-radius: 7px;
      border: 1px solid #334155;
      background: #1e293b;
      color: #e2e8f0;
      cursor: pointer;
      transition: all 0.15s;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }}
    .ctrl-btn:hover {{ background: #334155; color: #fff; }}
    .ctrl-btn.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; }}
    .ctrl-btn.gold {{ background: #b45309; border-color: #f59e0b; color: #fff; }}
    .ctrl-btn.gold:hover {{ background: #d97706; }}

    .page-nav {{
      background: #0f172a;
      border-bottom: 1px solid #1e293b;
      padding: 8px 18px;
      display: flex;
      gap: 6px;
      overflow-x: auto;
    }}
    .nav-btn {{
      font-family: 'Sarabun', sans-serif;
      font-size: 12.5px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 6px;
      border: 1px solid #1e293b;
      background: #111827;
      color: #94a3b8;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.15s;
    }}
    .nav-btn:hover {{ border-color: #475569; color: #f8fafc; }}
    .nav-btn.active {{
      background: linear-gradient(135deg, #b45309, #d97706);
      border-color: #fbbf24;
      color: #ffffff;
      font-weight: 800;
    }}
    .n-idx {{
      font-family: 'JetBrains Mono', monospace;
      opacity: 0.75;
      margin-right: 3px;
    }}

    /* Main Stage */
    .stage {{
      flex: 1;
      padding: 20px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    .info-strip {{
      width: 100%;
      max-width: 960px;
      background: #111827;
      border: 1px solid #1e293b;
      border-radius: 8px;
      padding: 8px 14px;
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      font-size: 12.5px;
      color: #cbd5e1;
    }}
    .info-strip code {{
      font-family: 'JetBrains Mono', monospace;
      background: #1e293b;
      color: #38bdf8;
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 11.5px;
    }}

    /* Single A4 Preview Container */
    .preview-canvas-wrap {{
      position: relative;
      background: #ffffff;
      box-shadow: 0 25px 60px rgba(0,0,0,0.65);
      border-radius: 3px;
      overflow: hidden;
      transition: width 0.2s ease;
    }}
    .preview-canvas-wrap img {{
      display: block;
      width: 100%;
      height: auto;
    }}

    /* Exact X/Y Center & 645x890 Safe Area Guide Overlay */
    .guide-overlay {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      display: none;
    }}
    .guide-overlay.visible {{ display: block; }}
    .guide-safe-box {{
      position: absolute;
      left: 9.38287%;    /* 74.5 / 794 */
      top: 10.37399%;    /* 116.5 / 1123 */
      width: 81.23426%;  /* 645 / 794 */
      height: 79.25200%; /* 890 / 1123 */
      border: 2px dashed #ef4444;
      background: rgba(239, 68, 68, 0.04);
    }}
    .guide-center-x {{
      position: absolute;
      left: 50%;
      top: 0;
      bottom: 0;
      width: 1px;
      border-left: 1px dashed rgba(14, 165, 233, 0.85);
    }}
    .guide-center-y {{
      position: absolute;
      top: 50%;
      left: 0;
      right: 0;
      height: 1px;
      border-top: 1px dashed rgba(14, 165, 233, 0.85);
    }}
    .guide-label {{
      position: absolute;
      left: 9.38287%;
      top: 6.5%;
      background: #ef4444;
      color: #fff;
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 4px;
    }}

    /* Gallery Mode */
    .gallery-grid {{
      display: none;
      width: 100%;
      max-width: 1400px;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 18px;
    }}
    .gallery-grid.active {{ display: grid; }}
    .gallery-card {{
      background: #111827;
      border: 1px solid #1e293b;
      border-radius: 10px;
      overflow: hidden;
      cursor: pointer;
      transition: transform 0.15s, border-color 0.15s;
    }}
    .gallery-card:hover {{
      transform: translateY(-3px);
      border-color: #f59e0b;
    }}
    .g-thumb-wrap {{
      position: relative;
      background: #fff;
      aspect-ratio: 794 / 1123;
      overflow: hidden;
    }}
    .g-thumb-wrap img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: block;
    }}
    .safe-overlay-mini {{
      position: absolute;
      left: 9.38287%;
      top: 10.37399%;
      width: 81.23426%;
      height: 79.25200%;
      border: 1px dashed rgba(239, 68, 68, 0.55);
      pointer-events: none;
    }}
    .g-meta {{
      padding: 10px 12px;
    }}
    .g-title {{
      font-size: 13.5px;
      font-weight: 700;
      color: #f8fafc;
    }}
    .g-sub {{
      font-family: 'JetBrains Mono', monospace;
      font-size: 10.5px;
      color: #94a3b8;
      margin-top: 2px;
    }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1>🖨️ Print-Ready A4 PNG Studio (SSOT ➔ Agent 6)</h1>
      <span class="spec-pill">A4: 794×1123 px • Safe Area: 645×890 px (Center X/Y) • PNG 2x (1588×2246)</span>
    </div>
    <div class="controls">
      <button class="ctrl-btn active" id="btnModeSingle" onclick="setMode('single')">📄 ดูทีละแผ่น</button>
      <button class="ctrl-btn" id="btnModeGallery" onclick="setMode('gallery')">🗂️ ดูทั้งหมด 7 แผ่น</button>
      <button class="ctrl-btn active" id="btnToggleGuides" onclick="toggleGuides()">📐 เส้นไกด์ 645×890 &amp; แกนกลาง X/Y</button>
      <button class="ctrl-btn" onclick="setZoom(560)">พอดีจอ</button>
      <button class="ctrl-btn" onclick="setZoom(794)">100% (794px)</button>
      <a class="ctrl-btn gold" id="btnDownloadPng" href="PRINT_A4_PNG/{rendered_items[0]['filename']}" download>⬇️ ดาวน์โหลด PNG แผ่นนี้</a>
      <a class="ctrl-btn" href="AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html">👑 กลับหน้า Agent 6</a>
    </div>
  </div>

  <div class="page-nav" id="pageNavBar">
    {"".join(nav_btns)}
  </div>

  <div class="stage">
    <div class="info-strip" id="infoStrip">
      <span id="infoTitle"><strong>01. 🏛️ [1] SSOT Stream</strong></span>
      <span>ไฟล์ PNG จริง: <code id="infoFile">{rendered_items[0]['filename']}</code> • ขอบซ้าย/ขวา <code>74.5px</code> • ขอบบน/ล่าง <code>116.5px</code> • กรอบเนื้อหา <code>645×890px</code></span>
    </div>

    <!-- Single View -->
    <div class="preview-canvas-wrap" id="singleViewWrap" style="width: 620px;">
      <img id="mainPreviewImg" src="PRINT_A4_PNG/{rendered_items[0]['filename']}" alt="A4 Print Preview" />
      <div class="guide-overlay visible" id="guideOverlay">
        <div class="guide-center-x"></div>
        <div class="guide-center-y"></div>
        <div class="guide-safe-box"></div>
        <div class="guide-label">SAFE AREA: 645×890 px (CENTER X=397, Y=561.5)</div>
      </div>
    </div>

    <!-- Gallery View -->
    <div class="gallery-grid" id="galleryGrid">
      {"".join(cards_html)}
    </div>
  </div>

  <script>
    const PAGES = [
      {items_js}
    ];
    let currentIdx = 0;

    function selectPage(idx) {{
      currentIdx = idx;
      const p = PAGES[idx];
      document.getElementById('mainPreviewImg').src = 'PRINT_A4_PNG/' + p.filename;
      document.getElementById('infoTitle').innerHTML = `<strong>${{String(idx+1).padStart(2,'0')}}. ${{p.icon}} ${{p.title}}</strong>`;
      document.getElementById('infoFile').innerText = p.filename + ` (${{p.kb.toFixed(0)}} KB)`;
      document.getElementById('btnDownloadPng').href = 'PRINT_A4_PNG/' + p.filename;
      document.getElementById('btnDownloadPng').setAttribute('download', p.filename);

      document.querySelectorAll('.nav-btn').forEach((b, i) => b.classList.toggle('active', i === idx));
    }}

    function setMode(mode) {{
      const isGallery = (mode === 'gallery');
      document.getElementById('singleViewWrap').style.display = isGallery ? 'none' : 'block';
      document.getElementById('infoStrip').style.display = isGallery ? 'none' : 'flex';
      document.getElementById('galleryGrid').classList.toggle('active', isGallery);
      document.getElementById('btnModeSingle').classList.toggle('active', !isGallery);
      document.getElementById('btnModeGallery').classList.toggle('active', isGallery);
    }}

    function toggleGuides() {{
      const ov = document.getElementById('guideOverlay');
      const btn = document.getElementById('btnToggleGuides');
      const show = !ov.classList.contains('visible');
      ov.classList.toggle('visible', show);
      btn.classList.toggle('active', show);
    }}

    function setZoom(pxWidth) {{
      setMode('single');
      document.getElementById('singleViewWrap').style.width = pxWidth + 'px';
    }}
  </script>
</body>
</html>
"""
    PREVIEW_HTML.write_text(html, encoding="utf-8")


def main():
    browser = find_browser()
    print(f"[INFO] Using headless renderer: {browser}")
    total = len(PAGES)
    rendered_items = []

    for idx, page in enumerate(PAGES, start=1):
        html_path = HTML_TMP_DIR / page["filename"].replace(".png", ".html")
        png_path = OUT_DIR / page["filename"]

        html_content = render_shell(
            page_num=idx,
            total_pages=total,
            active_key=page["key"],
            icon=page["icon"],
            title=page["title"],
            badge=page["badge"],
            badge_cls=page["badge_cls"],
            subtitle=page["subtitle"],
            body_html=page["body"],
        )
        html_path.write_text(html_content, encoding="utf-8")

        file_url = html_path.resolve().as_uri()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            "--window-size=794,1123",
            f"--screenshot={str(png_path)}",
            file_url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not png_path.exists():
            print(f"[ERROR] Failed rendering {page['filename']}: {res.stderr}")
            sys.exit(1)

        kb = png_path.stat().st_size / 1024.0
        print(f"[OK] Rendered {page['filename']} ({kb:.1f} KB)")
        rendered_items.append({**page, "kb": kb})

    build_preview_studio(rendered_items)
    print(f"[DONE] Live Preview Studio created at: {PREVIEW_HTML}")


if __name__ == "__main__":
    main()
