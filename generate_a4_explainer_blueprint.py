#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deep-Dive Deconstructed Explainer Blueprint — Print-Ready A4 PNG Suite (9 Sheets)
- Paper Canvas: A4 Portrait 794 x 1123 px (2x Retina PNG = 1588 x 2246 px)
- Centered Printable Safe Area: 645 x 890 px (X margin = 74.5px, Y margin = 116.5px)
- Deconstructs Tier 2 (Contextual Sub-tabs) & Tier 3 (Tool/Boss Tabs) into Explainer Sections
  with explicit Data Flow Arrows & Legal Impact Badges
- Splits Agent 6 into 3 Deep-Dive Sheets (6A, 6B, 6C)
- Upgrades PRINT_A4_PREVIEW_STUDIO.html with Live Deck Switcher & Side-by-Side Comparison
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(r"d:\Project\ชวกม.2")
EDOK_DIR = ROOT_DIR / "EDOK_NUI"
EXEC_DIR = EDOK_DIR / "PRINT_A4_PNG"
EXP_DIR = EDOK_DIR / "PRINT_A4_EXPLAINER_PNG"
HTML_TMP_DIR = EXP_DIR / "templates"
PREVIEW_HTML = EDOK_DIR / "PRINT_A4_PREVIEW_STUDIO.html"

EXP_DIR.mkdir(parents=True, exist_ok=True)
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


BLUEPRINT_CSS = """
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Sarabun:wght@300;400;500;600;700;800&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

html, body {
  width: 794px;
  height: 1123px;
  overflow: hidden;
  background: #ffffff;
  font-family: 'Sarabun', 'Segoe UI', Tahoma, sans-serif;
  color: #0f172a;
  -webkit-font-smoothing: antialiased;
}

.a4-sheet {
  position: relative;
  width: 794px;
  height: 1123px;
  background: #ffffff;
  overflow: hidden;
}

/* Registration & Crop Marks around exact 645x890 centered frame */
.crop-mark { position: absolute; pointer-events: none; }
.cm-tl-h { left: 48px; top: 116.5px; width: 20px; height: 1px; background: #94a3b8; }
.cm-tl-v { left: 74.5px; top: 90px; width: 1px; height: 20px; background: #94a3b8; }
.cm-tr-h { left: 726px; top: 116.5px; width: 20px; height: 1px; background: #94a3b8; }
.cm-tr-v { left: 719.5px; top: 90px; width: 1px; height: 20px; background: #94a3b8; }
.cm-bl-h { left: 48px; top: 1006.5px; width: 20px; height: 1px; background: #94a3b8; }
.cm-bl-v { left: 74.5px; top: 1013px; width: 1px; height: 20px; background: #94a3b8; }
.cm-br-h { left: 726px; top: 1006.5px; width: 20px; height: 1px; background: #94a3b8; }
.cm-br-v { left: 719.5px; top: 1013px; width: 1px; height: 20px; background: #94a3b8; }

.margin-top-meta {
  position: absolute; top: 76px; left: 74.5px; width: 645px;
  display: flex; justify-content: space-between;
  font-family: 'JetBrains Mono', monospace; font-size: 8.2px; color: #64748b;
}
.margin-bottom-meta {
  position: absolute; top: 1022px; left: 74.5px; width: 645px;
  display: flex; justify-content: space-between;
  font-family: 'JetBrains Mono', monospace; font-size: 8.2px; color: #64748b;
}

/* EXACT CENTERED 645x890 SAFE AREA */
.safe-frame {
  position: absolute;
  left: 74.5px;
  top: 116.5px;
  width: 645px;
  height: 890px;
  border: 1.5px solid #0f172a;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ZONE A: Header (Architecture Blueprint Style) */
.bp-header {
  background: linear-gradient(135deg, #0b132b 0%, #1e293b 100%);
  color: #ffffff;
  padding: 11px 14px 9px;
  border-bottom: 3px solid #0284c7;
  flex-shrink: 0;
}
.bp-header.gold-accent { border-bottom-color: #d97706; }

.bp-header-top {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;
}
.bp-eyebrow {
  font-family: 'JetBrains Mono', monospace;
  font-size: 7.5px;
  font-weight: 700;
  color: #38bdf8;
  letter-spacing: 0.7px;
  text-transform: uppercase;
  margin-bottom: 2px;
}
.bp-header.gold-accent .bp-eyebrow { color: #fbbf24; }
.bp-title {
  font-size: 14px; font-weight: 800; color: #ffffff; line-height: 1.22;
}
.bp-sub {
  font-size: 9.2px; color: #cbd5e1; margin-top: 2px; line-height: 1.3;
}
.bp-badge {
  font-family: 'JetBrains Mono', monospace;
  font-size: 8px; font-weight: 700;
  padding: 3px 8px; border-radius: 4px;
  background: rgba(56, 189, 248, 0.16);
  border: 1px solid #38bdf8;
  color: #e0f2fe;
  white-space: nowrap;
}
.bp-header.gold-accent .bp-badge {
  background: rgba(245, 158, 11, 0.18);
  border-color: #f59e0b;
  color: #fef3c7;
}

/* Pipeline Breadcrumb */
.pipe-strip {
  display: grid; grid-template-columns: repeat(9, 1fr); gap: 3px; margin-top: 7px;
}
.pipe-node {
  text-align: center; font-size: 7px; font-weight: 700; padding: 2.5px 2px;
  border-radius: 3px; background: rgba(255,255,255,0.08); color: #94a3b8;
  border: 1px solid rgba(255,255,255,0.12); white-space: nowrap;
}
.pipe-node.active {
  background: #0284c7; color: #fff; border-color: #7dd3fc;
}
.bp-header.gold-accent .pipe-node.active {
  background: #d97706; color: #fff; border-color: #fde68a;
}

/* Body with subtle Blueprint Grid */
.bp-body {
  flex: 1;
  padding: 9px 12px;
  display: flex;
  flex-direction: column;
  gap: 7px;
  overflow: hidden;
  background-color: #f8fafc;
  background-image:
    linear-gradient(to right, rgba(148,163,184,0.08) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148,163,184,0.08) 1px, transparent 1px);
  background-size: 16px 16px;
}

/* Data Flow Ribbon */
.flow-ribbon {
  background: #ffffff;
  border: 1px solid #bae6fd;
  border-left: 4px solid #0284c7;
  border-radius: 5px;
  padding: 6px 8px;
}
.flow-ribbon.gold { border-color: #fde68a; border-left-color: #d97706; }
.flow-title {
  font-family: 'JetBrains Mono', monospace;
  font-size: 7.5px; font-weight: 700; color: #0369a1;
  text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 4px;
}
.flow-ribbon.gold .flow-title { color: #b45309; }
.flow-steps {
  display: flex; align-items: center; justify-content: space-between; gap: 4px;
}
.flow-box {
  flex: 1;
  background: #f0f9ff;
  border: 1px solid #7dd3fc;
  border-radius: 4px;
  padding: 4px 5px;
  text-align: center;
}
.flow-ribbon.gold .flow-box { background: #fffbeb; border-color: #fcd34d; }
.flow-box strong {
  display: block; font-size: 8.2px; color: #0f172a; line-height: 1.2;
}
.flow-box span {
  display: block; font-size: 7.2px; color: #475569; line-height: 1.2; margin-top: 1px;
}
.flow-arrow {
  font-size: 11px; font-weight: 800; color: #0284c7; flex-shrink: 0;
}
.flow-ribbon.gold .flow-arrow { color: #d97706; }

/* Tier Label Divider */
.tier-banner {
  display: flex; justify-content: space-between; align-items: center;
  background: #0f172a; color: #ffffff;
  padding: 3.5px 8px; border-radius: 4px;
  font-size: 8.5px; font-weight: 800;
}
.tier-banner span.code {
  font-family: 'JetBrains Mono', monospace; font-size: 7.5px; color: #38bdf8;
}
.tier-banner.gold span.code { color: #fde68a; }

/* Explainer Card (Deconstructed UI Module) */
.exp-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-top: 3px solid #0284c7;
  border-radius: 6px;
  padding: 7px 9px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.exp-card.red { border-top-color: #dc2626; }
.exp-card.green { border-top-color: #059669; }
.exp-card.gold { border-top-color: #d97706; }
.exp-card.purple { border-top-color: #7c3aed; }

.exp-head {
  display: flex; justify-content: space-between; align-items: center;
  border-bottom: 1px solid #e2e8f0; padding-bottom: 3.5px;
}
.exp-name {
  font-size: 9.8px; font-weight: 800; color: #0f172a;
}
.exp-trigger {
  font-family: 'JetBrains Mono', monospace;
  font-size: 7.2px; font-weight: 700;
  padding: 1.5px 5px; border-radius: 3px;
  background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1;
}
.exp-row {
  font-size: 8px; line-height: 1.35; color: #1e293b;
}
.exp-row strong { color: #0f172a; }
.exp-kv {
  display: grid; grid-template-columns: 78px 1fr; gap: 4px;
  font-size: 7.8px; line-height: 1.32;
  padding: 2.5px 5px; background: #f8fafc; border-radius: 3px;
  border-left: 2px solid #94a3b8;
}
.exp-kv.blue { border-left-color: #0284c7; background: #f0f9ff; }
.exp-kv.green { border-left-color: #059669; background: #ecfdf5; }
.exp-kv.red { border-left-color: #dc2626; background: #fef2f2; }
.exp-kv.gold { border-left-color: #d97706; background: #fffbeb; }
.exp-kv .k { font-weight: 800; color: #334155; }
.exp-kv .v { color: #0f172a; }

/* Grid Helpers */
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }
.grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 6px; }
.grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }

/* Compact Tables */
table.bp-table {
  width: 100%; border-collapse: collapse; font-size: 7.8px;
}
table.bp-table th {
  background: #e2e8f0; color: #0f172a; font-weight: 800;
  text-align: left; padding: 3.5px 5px; border: 1px solid #cbd5e1;
}
table.bp-table td {
  padding: 3px 5px; border: 1px solid #e2e8f0; color: #1e293b;
  vertical-align: middle; line-height: 1.25;
}
table.bp-table tr:nth-child(even) td { background: #f8fafc; }

.tag {
  display: inline-block; font-size: 7px; font-weight: 700;
  padding: 1px 5px; border-radius: 3px;
  background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1;
}
.tag.red { background: #fef2f2; color: #b91c1c; border-color: #fecaca; }
.tag.green { background: #ecfdf5; color: #047857; border-color: #a7f3d0; }
.tag.gold { background: #fffbeb; color: #b45309; border-color: #fde68a; }
.tag.blue { background: #f0f9ff; color: #0369a1; border-color: #bae6fd; }
.mono { font-family: 'JetBrains Mono', monospace; }
.bold { font-weight: 700; }
.text-center { text-align: center; }

/* Footer */
.bp-footer {
  background: #0b132b; color: #cbd5e1;
  padding: 6px 12px; display: flex; justify-content: space-between; align-items: center;
  font-size: 7.6px; flex-shrink: 0; border-top: 2px solid #0284c7;
}
.bp-footer.gold-accent { border-top-color: #d97706; }
.bp-footer strong { color: #fde68a; }
"""


PIPE_NODES = [
    ("ssot", "01 SSOT"),
    ("agent1", "02 A1"),
    ("agent2", "03 A2"),
    ("agent3", "04 A3"),
    ("agent4", "05 A4"),
    ("agent5", "06 A5"),
    ("agent6a", "07 A6-A"),
    ("agent6b", "08 A6-B"),
    ("agent6c", "09 A6-C"),
]


def render_blueprint_sheet(idx: int, total: int, sheet: dict) -> str:
    is_gold = sheet["key"].startswith("agent6")
    accent_cls = "gold-accent" if is_gold else ""
    pills = "".join(
        f'<div class="pipe-node {"active" if k == sheet["key"] else ""}">{lbl}</div>'
        for k, lbl in PIPE_NODES
    )
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>Deep-Dive Explainer Blueprint — {sheet['title']}</title>
  <style>{BLUEPRINT_CSS}</style>
</head>
<body>
  <div class="a4-sheet">
    <div class="crop-mark cm-tl-h"></div><div class="crop-mark cm-tl-v"></div>
    <div class="crop-mark cm-tr-h"></div><div class="crop-mark cm-tr-v"></div>
    <div class="crop-mark cm-bl-h"></div><div class="crop-mark cm-bl-v"></div>
    <div class="crop-mark cm-br-h"></div><div class="crop-mark cm-br-v"></div>

    <div class="margin-top-meta">
      <span>DEEP-DIVE EXPLAINER BLUEPRINT • A4 (794×1123px) • SAFE AREA 645×890px CENTERED (X:74.5, Y:116.5)</span>
      <span>BLUEPRINT {idx:02d}/{total:02d}</span>
    </div>

    <div class="safe-frame">
      <header class="bp-header {accent_cls}">
        <div class="bp-header-top">
          <div>
            <div class="bp-eyebrow">{sheet['eyebrow']}</div>
            <div class="bp-title">{sheet['icon']} {sheet['title']}</div>
            <div class="bp-sub">{sheet['subtitle']}</div>
          </div>
          <span class="bp-badge">{sheet['badge']}</span>
        </div>
        <div class="pipe-strip">{pills}</div>
      </header>

      <main class="bp-body">
        {sheet['body']}
      </main>

      <footer class="bp-footer {accent_cls}">
        <span><strong>ชวกม.2 • ARCHITECTURE EXPLAINER</strong> | Deconstructed Tier 2 &amp; Tier 3 Specification</span>
        <span class="mono">645×890px CENTERED | SHEET {idx:02d}/{total:02d}</span>
      </footer>
    </div>

    <div class="margin-bottom-meta">
      <span>SPEC: PROJECT_PIPELINE_AND_NAVIGATION_SPEC.md • ZERO LEADING-SLASH</span>
      <span>CENTER ORIGIN: (397.0, 561.5) px • 2x RETINA PRINT PNG</span>
    </div>
  </div>
</body>
</html>"""


SHEETS = [
    # -------------------------------------------------------------------------
    # SHEET 01: SSOT STREAM (DECONSTRUCTED TIER 2)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_01_SSOT_BLUEPRINT.png",
        "key": "ssot",
        "label": "[1] SSOT Blueprint",
        "icon": "🏛️",
        "eyebrow": "BLUEPRINT 01/09 • TIER 2 DECONSTRUCTED EXPLAINER • ENTRY VIEW (#ssot)",
        "title": "[1] SSOT Stream — Single-Line Stream Audit Blueprint",
        "badge": "ISO/IEC 27037",
        "subtitle": "ย่อยเมนู Tier 2 ของ MASTER_SSOT_STITCH_VIEWER.html เป็นสถาปัตยกรรมสายพานภาพแชท 577 โหนดสู่แกนเวลาเดียว",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">⚡ DATA FLOW PIPELINE: RAW INTAKE ➔ DEDUP 4 ชั้น ➔ SINGLE-LINE SSOT STREAM</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>1. ภาพดิบตั้งต้น</strong><span>771 ไฟล์ต้นฉบับ</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>2. คัดกรองซ้ำ 4 ชั้น</strong><span>ตัดออก 194 ภาพซ้ำ</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>3. ร้อยเรียงแกนเวลา</strong><span>577 โหนด Y_cumulative</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>4. สกัดสลิป &amp; OCR</strong><span>290 สลิป / 162 หลักฐานเด่น</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>5. ส่งต่อ Agent 1–6</strong><span>SHA-256 Sealed SSOT</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: ย่อยแถบเมนูย่อย (Contextual Sub-Tabs) ออกเป็นกล่องคำอธิบาย</span>
          <span class="code">frame_ssot • switchPage1Tab()</span>
        </div>

        <div class="grid-2">
          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">⚡ เมนูย่อยที่ ๑: แถบลื่นไหลพิเศษ</div>
              <span class="exp-trigger">action: page1_page</span>
            </div>
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">โหมดแบ่งหน้าลื่นไหล (Infinite/Paginated Stream) ลดภาระหน่วยความจำขณะเปิดตรวจภาพแชท 577 ภาพแบบออฟไลน์</span></div>
            <div class="exp-kv"><span class="k">กลไกเบื้องหลัง</span><span class="v">หั่นบล็อกด้วย Quiet Zone Slicing (807×1115px) ห้ามผ่ากลางบับเบิ้ลข้อความหรือสลิปธนาคารเด็ดขาด</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">ผู้พิพากษาและทนายเลื่อนตรวจลำดับเหตุการณ์ได้ลื่น 0ms โดยไม่หลุดบริบทบทสนทนา</span></div>
          </div>

          <div class="exp-card purple">
            <div class="exp-head">
              <div class="exp-name">📜 เมนูย่อยที่ ๒: แถบแสดงทั้งหมด</div>
              <span class="exp-trigger">action: page1_all</span>
            </div>
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">แสดงภาพแชททั้งหมด 577 โหนดเรียงต่อกันเป็นม้วนเดียว (Continuous Master Strip) สำหรับการ Audit ภาพรวม</span></div>
            <div class="exp-kv"><span class="k">กลไกเบื้องหลัง</span><span class="v">ใช้พิกัดสะสมแนวตั้ง Y_cumulative + Dual-Layer WebP/SVG ค้นหาคำจาก OCR ได้ภายใน 5ms</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">พิสูจน์ความต่อเนื่องไร้รอยต่อ (Zero-Gap Continuity) ป้องกันข้อโต้แย้งเรื่องการตัดต่อแชท</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🎯 QUICK JUMP CONTROLS &amp; FORENSIC INTEGRITY GATES (ปุ่มลัด ๕ กรรมสำคัญ &amp; เกณฑ์ตรวจสอบ)</span>
          <span class="code">5 QUICK JUMPS • 6 KPI SENSORS</span>
        </div>

        <div class="exp-card gold" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">📌 กลไกปุ่มลัดจุดเกิดเหตุ (Quick Jump Anchors) และตารางสรุปตัวชี้วัด SSOT</div>
            <span class="exp-trigger">ZERO DOUBLE-COUNTING</span>
          </div>
          <table class="bp-table" style="margin-top:2px;">
            <thead>
              <tr>
                <th style="width:125px;">ปุ่มลัด / ตัวชี้วัดใน UI</th>
                <th style="width:72px;" class="text-center">ค่าจริง SSOT</th>
                <th>คำอธิบายเชิงสถาปัตยกรรมและบทบาทในคดี</th>
                <th style="width:88px;" class="text-center">ปลายทางส่งต่อ</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="bold">กรรมที่ ๑ (ขอยืม 2,000)</td>
                <td class="text-center mono">โหนด #001</td>
                <td>จุดเริ่มต้นความผิด (Inception) อ้างสั่งครีมเงินขาดและแฟนอยู่ในพื้นที่อับสัญญาณ</td>
                <td class="text-center"><span class="tag blue">Agent 3 &amp; 5</span></td>
              </tr>
              <tr>
                <td class="bold">กรรมที่ ๒ (ขยายยอด 3,000)</td>
                <td class="text-center mono">โหนด #014</td>
                <td>อ้างมีเงินต้น 50,000 บาท สัญญาคืนก่อน 1 ทุ่ม (Phantom Capital Lure)</td>
                <td class="text-center"><span class="tag blue">Agent 5 &amp; 6</span></td>
              </tr>
              <tr>
                <td class="bold">กรรมที่ ๓–๕ (จุดเจรจา)</td>
                <td class="text-center mono">1,429 / 1,030+</td>
                <td>จุดเร่งเร้าความเร่งด่วน (Urgency) และเริ่มขยายวงเงินพร้อมคำรับรองในแชท</td>
                <td class="text-center"><span class="tag blue">Agent 3 &amp; 4</span></td>
              </tr>
              <tr>
                <td class="bold">คัดกรองซ้ำ 4 ชั้น (Dedup)</td>
                <td class="text-center mono" style="color:#b91c1c;">194 ภาพ</td>
                <td>ตัดภาพแคปซ้ำ/คาบเกี่ยวข้ามหน้าออก ป้องกันการนับยอดเงินความเสียหายซ้ำซ้อน</td>
                <td class="text-center"><span class="tag green">NET_Detail</span></td>
              </tr>
              <tr>
                <td class="bold">จุดตรวจพบสลิป / หลักฐานเด่น</td>
                <td class="text-center mono">290 / 162</td>
                <td>สกัดข้อมูลสลิปด้วย OpenTyphoon OCR แคชถาวร SHA-256 พร้อมแยกสลิปปลอม 35,000 บ.</td>
                <td class="text-center"><span class="tag gold">Agent 2</span></td>
              </tr>
            </tbody>
          </table>
          <div class="exp-kv green" style="margin-top:auto;">
            <span class="k">กฎ Spec ล็อก</span>
            <span class="v"><strong>Axiom 3:</strong> เมื่อกดปุ่ม Timeline จากหน้า <code>index.html</code> ระบบต้องเปิดเข้าที่ <code>#ssot</code> เป็นหน้าแรกเสมอเพื่อให้เริ่มตรวจจากหลักฐานต้นน้ำ 100%</span>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 02: AGENT 1 — TARGET FOCUS (DECONSTRUCTED TIER 2)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_02_AGENT1_BLUEPRINT.png",
        "key": "agent1",
        "label": "Agent 1 Blueprint",
        "icon": "🎯",
        "eyebrow": "BLUEPRINT 02/09 • TIER 2 DECONSTRUCTED EXPLAINER • ENTITY DISCOVERY (#agent1)",
        "title": "Agent 1: Target Focus & Chrono-Story Weaver Blueprint",
        "badge": "59 ENTITIES",
        "subtitle": "ย่อยเมนู Tier 2 และแถบคัดกรองของ TARGET_FOCUS_SELECTOR.html สู่กลไกคัดแยกตัวการหลัก-บัญชีม้า-Proxy",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">🎯 DATA FLOW PIPELINE: SSOT OCR ➔ NAME NORMALIZATION ➔ TARGET LOCK ➔ AGENT 2</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>1. สกัดรายชื่อทั้งหมด</strong><span>59 บุคคลในแชท/สลิป</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>2. ตัดคำนำหน้า 100%</strong><span>ชื่อตรง นามสกุลตรง</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>3. คัดแยก Proxy</strong><span>ตัดบัญชีโอนแทน 53 ราย</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>4. ล็อก 6 ผู้ต้องหา</strong><span>ตัวการหลัก + บัญชีม้า</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>5. ส่งสู่ผังเงิน</strong><span>Agent 2 (4-Lane)</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: ย่อยคลังสารบบรายชื่อบุคคลและชุดปุ่มควบคุมการคัดกรอง</span>
          <span class="code">frame_agent1 • action: agent1_targets</span>
        </div>

        <div class="grid-2">
          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">🎯 แถบคลังสารบบรายชื่อบุคคล (59 ราย)</div>
              <span class="exp-trigger">PRIMARY TIER 2</span>
            </div>
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">รวมศูนย์รายชื่อบุคคลทุกตัวละครที่ปรากฏในสลิปโอนเงินและแชท LINE โดยไม่ให้มีข้อมูลหลอกตา (Zero State Clean)</span></div>
            <div class="exp-kv"><span class="k">กฎคัดกรอง</span><span class="v">ตัดคำนำหน้า (นาย/นาง/นางสาว/ยศ) ออกทั้งหมด เทียบจับคู่ด้วยหลัก <strong>"ชื่อตรง นามสกุลตรง นั้นคือถูก"</strong></span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ที่ได้</span><span class="v">แยก 6 ผู้ต้องหาเป้าหมายหลักออกจาก 53 บุคคลอ้างอิง/Proxy เพื่อไม่ให้ฟ้องผิดตัว</span></div>
          </div>

          <div class="exp-card gold">
            <div class="exp-head">
              <div class="exp-name">🎛️ แถบเครื่องมือจัดเรียง &amp; ยืนยันเป้าหมาย</div>
              <span class="exp-trigger">6 CONTROL TRIGGERS</span>
            </div>
            <div class="exp-kv gold"><span class="k">💰 ยอดเงินสูงสุด</span><span class="v">จัดอันดับบุคคลตามมูลค่าความเสียหายสุทธิ ชี้เป้า "Whale Target" (น.ส. จิณห์นิภาฯ) ทันที</span></div>
            <div class="exp-kv"><span class="k">🧾 จำนวนสลิป / ก-ฮ</span><span class="v">เรียงตามความถี่การรับโอน (พิสูจน์ปกติธุระ ป.อ. ๓๔๓) หรือค้นหาตามลำดับอักษรไทย ก-ฮ</span></div>
            <div class="exp-kv blue"><span class="k">🚀 ยืนยันเป้าหมาย</span><span class="v">ส่งรายชื่อที่ติ๊กเลือกผ่าน Context Tunnel ไปเปิดขยายรายละเอียดใน Agent 2 และ Agent 5</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>👥 ENTITY CLASSIFICATION MATRIX (การจำแนกกลุ่มบุคคลจาก Agent 1 สู่สำนวนคดี)</span>
          <span class="code">6 DEFENDANTS + 53 FILTERED</span>
        </div>

        <div class="exp-card red" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">📊 โครงสร้างการคัดแยกบทบาทบุคคลเป้าหมาย (Target Roles &amp; Downstream Mapping)</div>
            <span class="exp-trigger">STRICT TARGET FOCUS</span>
          </div>
          <table class="bp-table" style="margin-top:2px;">
            <thead>
              <tr>
                <th style="width:140px;">กลุ่มบุคคลเป้าหมาย</th>
                <th style="width:135px;">รายชื่อสำคัญในคดี</th>
                <th>เกณฑ์การตรวจจับของ Agent 1</th>
                <th style="width:95px;" class="text-center">ส่งต่อสู่โมดูล</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="bold">๑. ตัวการหลัก (Whale)</td>
                <td class="bold">จิณห์นิภา ประสาทเขตต์การ</td>
                <td>ผู้พิมพ์แชท LINE 'JiN' สั่งโอน 26+ กระทง และรับโอนเข้าบัญชีตนเองโดยตรง</td>
                <td class="text-center"><span class="tag red">Agent 2, 4, 5, 6</span></td>
              </tr>
              <tr>
                <td class="bold">๒. ตัวการร่วม/บัญชีม้า</td>
                <td class="bold">ปรียาฉัตร รัตนพันธุ์ (พี่แมว)</td>
                <td>รับโอน 9,000 บ. เข้า KBANK พร้อมบันทึกช่วยจำ "ยืมปิดกสิกร" (กรรมที่ ๒๗)</td>
                <td class="text-center"><span class="tag gold">Agent 2 &amp; 4</span></td>
              </tr>
              <tr>
                <td class="bold">๓. เครือข่ายรับโอนร่วม</td>
                <td class="bold">วันวิสาข์ / ทัศนีย์ / รายที่ ๕–๖</td>
                <td>ตรวจพบชื่อบัญชีในบทสนทนาสั่งโอนและสลิปปลายทาง เชื่อมโยงใน Agent 3</td>
                <td class="text-center"><span class="tag gold">Agent 2, 3, 4</span></td>
              </tr>
              <tr>
                <td class="bold">๔. บัญชีคัดกรอง (Proxy)</td>
                <td>บุคคลภายนอก 53 รายชื่อ</td>
                <td>ร้านค้า/บุคคลที่ถูกกล่าวอ้างหรือสั่งโอนแทน ถูกกันออกจากยอดฟ้องอาญาเพื่อความบริสุทธิ์ของสำนวน</td>
                <td class="text-center"><span class="tag">EXCLUDED</span></td>
              </tr>
            </tbody>
          </table>
          <div class="exp-kv green" style="margin-top:auto;">
            <span class="k">Chrono-Story</span>
            <span class="v">ปุ่มเชื่อมไทม์ไลน์ใน Agent 1 สามารถสลับตรงไปยัง <code>Agent 5 (#agent5)</code> เพื่อดูเรื่องราวจุดเกิดเหตุรายบุคคลได้ทันที</span>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 03: AGENT 2 — BENEFICIARY NETWORK (DECONSTRUCTED TIER 2)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_03_AGENT2_BLUEPRINT.png",
        "key": "agent2",
        "label": "Agent 2 Blueprint",
        "icon": "🕸️",
        "eyebrow": "BLUEPRINT 03/09 • TIER 2 DECONSTRUCTED EXPLAINER • FINANCIAL GRAPH (#agent2)",
        "title": "Agent 2: Beneficiary Network & 4-Lane Money Trail Blueprint",
        "badge": "4-LANE FLOW",
        "subtitle": "ย่อยสถาปัตยกรรม BENEFICIARY_NETWORK_DASHBOARD.html — แผนผังเส้นทางเงิน 4 เลน & สารบบสลิป 6 ช่องเจาะลึก",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">🕸️ 4-LANE FORENSIC MONEY TRAIL ARCHITECTURE (เส้นทางไหลเวียนเงิน 539,239.25 บาท)</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>LANE 1: ต้นทาง</strong><span>บัญชีผู้เสียหาย (โจทก์)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>LANE 2: ตัวการหลัก</strong><span>จิณห์นิภาฯ (จำเลย ๑)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>LANE 3: บัญชีม้า/ร่วม</strong><span>10 บัญชี / 6 ธนาคาร</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>LANE 4: คัดกรองสุทธิ</strong><span>หัก Ponzi &amp; สลิปปลอม</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>NET LOSS SEALED</strong><span>539,239.25 บาท</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: ย่อยแถบสารบบบัญชีผู้รับโอนเงินและองค์ประกอบแดชบอร์ดการเงิน</span>
          <span class="code">frame_agent2 • action: agent2_beneficiary</span>
        </div>

        <div class="grid-2">
          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">🕸️ ส่วนที่ ๑: Interactive 4-Lane Fraud Graph</div>
              <span class="exp-trigger">VISUAL TOPOLOGY</span>
            </div>
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">วาดกราฟเชื่อมเส้นทางโอนเงินจากผู้เสียหายไปยัง 10 บัญชีเป้าหมาย แยกสีตามระดับความรับผิด (ตัวการหลัก / บัญชีม้า)</span></div>
            <div class="exp-kv"><span class="k">การโต้ตอบ</span><span class="v">คลิกที่โหนดบัญชีใดก็ได้เพื่อกรองดูเฉพาะสลิปของบัญชีนั้น พร้อมคำนวณยอดรวมและจำนวนครั้งที่รับโอนแบบ Real-Time</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">ทำให้ศาลเห็นภาพเครือข่าย "แบ่งหน้าที่กันทำ" ในพริบตา สนับสนุนข้อหาตัวการร่วม ป.อ. ๘๓</span></div>
          </div>

          <div class="exp-card red">
            <div class="exp-head">
              <div class="exp-name">🛡️ ส่วนที่ ๒: Net Loss &amp; 3D Duplicate Guard</div>
              <span class="exp-trigger">NET_Detail + Duplicate</span>
            </div>
            <div class="exp-kv red"><span class="k">ตรวจซ้ำ 3 มิติ</span><span class="v">เช็กเลขที่อ้างอิงธนาคาร (Ref ID) + วันเวลาระดับวินาที + ยอดเงิน ป้องกันสลิปใบเดียวที่ถูกส่งซ้ำในแชท</span></div>
            <div class="exp-kv gold"><span class="k">แยกสลิปเท็จ</span><span class="v">กันสลิปปลอม 35,000 บาท (กรรมที่ ๑๙) ออกจากยอดโอนออกจริง แต่คงสถานะหลักฐาน พ.ร.บ.คอมฯ ม.๑๔</span></div>
            <div class="exp-kv green"><span class="k">ยอดรับรองสุทธิ</span><span class="v">รับรองทุนทรัพย์ความเสียหายแท้จริง <strong>539,239.25 บาท</strong> ปราศจากข้อคัดค้านเรื่องนับยอดซ้ำ</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧾 6-COLUMN SLIP LEDGER ANATOMY (โครงสร้างสารบบสลิป ๖ ช่องข้อมูลเจาะลึกเฉพาะเป้าหมาย)</span>
          <span class="code">SLIP MODAL • BANK SUBPOENA FEED</span>
        </div>

        <div class="exp-card gold" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">📋 คำอธิบาย ๖ คอลัมน์บังคับในตารางสารบบสลิปและการส่งต่อหมายเรียกธนาคาร</div>
            <span class="exp-trigger">6-COLUMN SCHEMA</span>
          </div>
          <table class="bp-table" style="margin-top:2px;">
            <thead>
              <tr>
                <th style="width:92px;">ช่องข้อมูลที่</th>
                <th style="width:130px;">ฟิลด์ข้อมูล (Field)</th>
                <th>ความหมายเชิงนิติบัญชีและประโยชน์ในการสืบพยาน</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="bold">ช่องที่ ๑</td>
                <td class="mono">วัน/เดือน/ปี &amp; เวลา</td>
                <td>ตรึงเวลาโอนเงินระดับนาที เพื่อเทียบกับเวลาบับเบิ้ลแชทสั่งโอนใน Agent 3 และ Agent 5</td>
              </tr>
              <tr>
                <td class="bold">ช่องที่ ๒</td>
                <td class="mono">บัญชีผู้โอน (Sender)</td>
                <td>ยืนยันตัวตนผู้เสียหายและต้นทางเงินที่ออกจากบัญชีจริง</td>
              </tr>
              <tr>
                <td class="bold">ช่องที่ ๓</td>
                <td class="mono">บัญชีผู้รับโอน (Target)</td>
                <td>ระบุชื่อ-นามสกุลผู้รับเงินทั้ง 10 บัญชี (ตัวการหลักและบัญชีม้า ปรียาฉัตร / วันวิสาข์ / ทัศนีย์)</td>
              </tr>
              <tr>
                <td class="bold">ช่องที่ ๔</td>
                <td class="mono">ธนาคาร &amp; เลขที่บัญชี</td>
                <td>รวบรวมรายชื่อ 6 ธนาคารและเลขบัญชี (เช่น KBANK XXX-X-XX458-1) ส่งตรงสู่ Agent 4 ออกหมายเรียก</td>
              </tr>
              <tr>
                <td class="bold">ช่องที่ ๕</td>
                <td class="mono">ยอดเงินสุทธิ (THB)</td>
                <td>ตัวเลขทศนิยม 2 ตำแหน่ง ผ่านการตรวจสอบ OCR คู่สลิปต้นฉบับ รวมสุทธิ 539,239.25 บาท</td>
              </tr>
              <tr>
                <td class="bold">ช่องที่ ๖</td>
                <td class="mono">บันทึกช่วยจำ &amp; หลักฐาน</td>
                <td>สกัด Memo สำคัญ (เช่น "ยืมปิดกสิกร") + ปุ่มคลิกเปิด Modal ดูภาพสลิปต้นฉบับเต็มจอ</td>
              </tr>
            </tbody>
          </table>
          <div class="exp-kv blue" style="margin-top:auto;">
            <span class="k">Pipeline Feed</span>
            <span class="v">ข้อมูล 10 บัญชี + 6 ธนาคารจาก Agent 2 ถูกส่งอัตโนมัติไปยัง <strong>Agent 4 (หมายเรียก Statement &amp; คำร้อง ปปง. ม.๔๘)</strong></span>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 04: AGENT 3 — FORENSIC LINGUISTICS (DECONSTRUCTED TIER 2)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_04_AGENT3_BLUEPRINT.png",
        "key": "agent3",
        "label": "Agent 3 Blueprint",
        "icon": "🧠",
        "eyebrow": "BLUEPRINT 04/09 • TIER 2 DECONSTRUCTED EXPLAINER • VECTOR RAG (#agent3)",
        "title": "Agent 3: Forensic Linguistics & Vector RAG Blueprint",
        "badge": "6,319 LINES • 300 DPI",
        "subtitle": "ย่อยเมนู Tier 2 ทั้ง ๒ แถบของ CHAT_FORENSIC_VECTOR_EXPLORER.html สู่กลไกขุดจุดตาย 1:1 คู่สลิป",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">🧠 VECTOR RAG PIPELINE: 6,319 CHAT LINES ➔ SEMANTIC EMBEDDINGS ➔ 24 SMOKING GUN PAIRS</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>1. คลังข้อความแชท</strong><span>6,319 บรรทัดจริง</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>2. Vector Indexing</strong><span>ค้นหาเชิงความหมาย</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>3. สกัดคำลวง 4 กลุ่ม</strong><span>22 จุดเชื่อมโยง</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>4. จับคู่สลิป 1:1</strong><span>24 ชุดเหตุการณ์</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>5. Vector SVG</strong><span>คมชัด 300 DPI</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: ย่อย ๒ แถบหลักของ Agent 3 เป็นกล่องคำอธิบายเชิงสถาปัตยกรรม</span>
          <span class="code">frame_agent3 • switchP3Tab('matrix' | 'incidents')</span>
        </div>

        <div class="grid-2">
          <div class="exp-card purple">
            <div class="exp-head">
              <div class="exp-name">🕸️ เมนูที่ ๑: ผังความเชื่อมโยงบุคคลฯ</div>
              <span class="exp-trigger">action: p3_matrix</span>
            </div>
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">สร้าง Inter-Entity Forensic Relationship Matrix แสดงความสัมพันธ์ระหว่างผู้พิมพ์แชทกับบุคคลที่ถูกอ้างถึงและเจ้าของบัญชีรับโอน</span></div>
            <div class="exp-kv"><span class="k">ข้อมูลที่สกัด</span><span class="v">เชื่อมตัวการหลัก (จิณห์นิภาฯ) เข้ากับ ปรียาฉัตร, วันวิสาข์, ทัศนีย์ ผ่าน 22 จุดเชื่อมโยงในบทสนทนาจริง</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">ทำลายข้ออ้าง "ไม่รู้จักกัน / ไม่เกี่ยวข้อง" ของผู้ร่วมกระทำผิดและเจ้าของบัญชีม้า</span></div>
          </div>

          <div class="exp-card red">
            <div class="exp-head">
              <div class="exp-name">📑 เมนูที่ ๒: แฟ้ม ๒๔ ชุดเหตุการณ์สมบูรณ์</div>
              <span class="exp-trigger">action: p3_incidents</span>
            </div>
            <div class="exp-kv red"><span class="k">หน้าที่หลัก</span><span class="v">คัดกรองเฉพาะบทสนทนาที่มีการหลอกลวงและสั่งโอนเงิน (Only-Corroborated) ร้อยเรียงเป็น 24 ชุดเหตุการณ์หลัก</span></div>
            <div class="exp-kv"><span class="k">การจับคู่ 1:1</span><span class="v">วางบับเบิ้ลคำพูดจริง (Verbatim) เคียงข้างสลิปโอนเงินและรหัสภาพต้นฉบับทุกจุดตายคดี (Smoking Gun)</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">พิสูจน์ "เจตนาทุจริตก่อนรับเงิน" (Inception Fraud) และรับสภาพหนี้ตาม ป.พ.พ. ๑๙๓/๑๔</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🔍 FORENSIC VIEWER CONTROLS &amp; LINGUISTIC PATTERNS (เครื่องมือซูม 300 DPI &amp; ๔ หมวดนิติภาษา)</span>
          <span class="code">SVG 300 DPI • ZOOM 1:1 • ป.พ.พ. ๑๙๓/๑๔</span>
        </div>

        <div class="exp-card" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">🔬 เครื่องมือตรวจสอบภาพหลักฐานและหมวดหมู่คำลวงทางนิติภาษาศาสตร์</div>
            <span class="exp-trigger">4 LINGUISTIC SIGNATURES</span>
          </div>
          <div class="grid-2" style="margin-bottom:5px;">
            <div class="exp-kv blue"><span class="k">🎯 300 DPI SVG</span><span class="v">แสดงหลักฐานเวกเตอร์คมชัดไม่แตกเมื่อขยายดูบนจอศาลหรือพิมพ์ลง A4</span></div>
            <div class="exp-kv gold"><span class="k">📜 ซูม 1:1 / รีเซ็ต</span><span class="v">สลับดูภาพแชทเต็มต้นฉบับพร้อมปุ่ม ➕/➖/🔄 เพื่อตรวจตราประทับเวลา</span></div>
          </div>
          <table class="bp-table">
            <thead>
              <tr>
                <th style="width:128px;">หมวดนิติภาษา (Pattern)</th>
                <th>ตัวอย่างข้อความจริงที่ขุดพบ (Verbatim Evidence)</th>
                <th style="width:105px;" class="text-center">ผลทางกฎหมาย</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="bold">๑. Crisis Fabrication</td>
                <td>"เดินชนน้ำหอมเค้าแตก เรื่องถึงสำนักงาน" (กรรมที่ ๔) / "ถอดเหล็กดัดฟัน" (กรรมที่ ๕)</td>
                <td class="text-center"><span class="tag red">ป.อ. ๓๔๑ (หลอกลวง)</span></td>
              </tr>
              <tr>
                <td class="bold">๒. Phantom Capital</td>
                <td>"มีต้น 50,000 บาท เกิน 1 ทุ่มโอนคืนให้หมด" (กรรมที่ ๒)</td>
                <td class="text-center"><span class="tag red">Inception Fraud</span></td>
              </tr>
              <tr>
                <td class="bold">๓. Debt Admission</td>
                <td>ข้อความยอมรับยอดหนี้และขอผัดผ่อนในแชท LINE ต่อเนื่อง 8 เดือน</td>
                <td class="text-center"><span class="tag blue">ป.พ.พ. ๑๙๓/๑๔</span></td>
              </tr>
              <tr>
                <td class="bold">๔. Third-Party Routing</td>
                <td>การส่งเลขบัญชีบุคคลที่สาม + บันทึกช่วยจำ "ยืมปิดกสิกร" (9,000 บ.)</td>
                <td class="text-center"><span class="tag gold">ป.อ. ๘๓ / บัญชีม้า</span></td>
              </tr>
            </tbody>
          </table>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 05: AGENT 4 — COURT INDICTMENT (DECONSTRUCTED TIER 2 — 4 QUADRANTS)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_05_AGENT4_BLUEPRINT.png",
        "key": "agent4",
        "label": "Agent 4 Blueprint",
        "icon": "⚖️",
        "eyebrow": "BLUEPRINT 05/09 • TIER 2 DECONSTRUCTED EXPLAINER • 4-QUADRANT LEGAL SUITE (#agent4)",
        "title": "Agent 4: Individual Court Indictment Engine Blueprint",
        "badge": "6 DEFENDANTS • 26 COUNTS",
        "subtitle": "ย่อยครบทั้ง ๔ แถบย่อยของ INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html เป็น 4-Quadrant Legal Explainer",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">⚖️ LEGAL FORMULATION PIPELINE: EVIDENCE (A1–A3) ➔ 6 INDICTMENTS ➔ SUBPOENA &amp; AMLC FREEZE</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>1. ข้อเท็จจริง A1–A3</strong><span>บุคคล + เงิน + คำลวง</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>2. แยกฟ้อง 6 ราย</strong><span>ตัวการ / ร่วม / บัญชีม้า</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>3. นับ 26+ กระทง</strong><span>ต่างกรรมฯ ป.อ. ๙๑</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>4. หมายเรียก 6 ธนาคาร</strong><span>KYC + Statement</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>5. อายัดทรัพย์ ปปง.</strong><span>ฟอกเงิน ม.๔๘</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: 4-QUADRANT LEGAL EXPLAINER (คลี่ ๔ แถบย่อยของ Agent 4 ครบทุกแท็บ)</span>
          <span class="code">frame_agent4 • switchTab('defendants'|'counts'|'subpoena'|'amlc')</span>
        </div>

        <div class="grid-2" style="flex:1;">
          <!-- Q1 -->
          <div class="exp-card red">
            <div class="exp-head">
              <div class="exp-name">📁 Q1: แถบสำนวนฟ้องร้องแยกบุคคล</div>
              <span class="exp-trigger">p4_defendants</span>
            </div>
            <div class="exp-kv red"><span class="k">ขอบเขตฟ้อง</span><span class="v">แยกแฟ้มสำนวน <strong>6 ผู้ต้องหา</strong> ชัดเจนตามบทบาท: จำเลยที่ ๑ ตัวการหลัก (จิณห์นิภาฯ) และจำเลยที่ ๒–๖ ตัวการร่วม/บัญชีม้า</span></div>
            <div class="exp-kv"><span class="k">ฐานความผิด</span><span class="v">ป.อ. ๓๔๑, ๓๔๓ (ฉ้อโกงปกติธุระ), ป.อ. ๘๓, พ.ร.บ.คอมฯ ม.๑๔ (สลิปปลอม), ป.อ. ๒๖๕/๒๖๘, พ.ร.ก.บัญชีม้า ๒๕๖๖ ม.๙</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์พิมพ์</span><span class="v">โครงร่างคำฟ้องรายบุคคลพร้อมระบุพยานเอกสารอ้างอิงและคำขอชดใช้ค่าสินไหม ป.วิ.อ. ๔๔/๑</span></div>
          </div>

          <!-- Q2 -->
          <div class="exp-card gold">
            <div class="exp-head">
              <div class="exp-name">⚖️ Q2: บัญชีกระทงความผิด (26 กระทง)</div>
              <span class="exp-trigger">p4_counts</span>
            </div>
            <div class="exp-kv gold"><span class="k">หลักกฎหมาย</span><span class="v"><strong>ป.อ. มาตรา ๙๑</strong> (ต่างกรรมต่างวาระ) — แยกการหลอกลวงแต่ละครั้งเป็น 1 กระทงอิสระ ไม่ใช่ความผิดกรรมเดียว</span></div>
            <div class="exp-kv"><span class="k">ทุนทรัพย์รวม</span><span class="v">ยอดสุทธิ <strong>539,239.25 บาท</strong> แจกแจงวันเวลา ข้ออ้างเท็จ และยอดเงินรายกระทงครบ 26+ กระทง</span></div>
            <div class="exp-kv red"><span class="k">อัตราโทษ</span><span class="v">ฉ้อโกงปกติธุระโทษสูงสุดกระทงละ 5 ปี เมื่อรวมทุกกระทงจำคุกสูงสุดถึง <strong>20 ปี</strong></span></div>
          </div>

          <!-- Q3 -->
          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">📜 Q3: คำขอออกหมายเรียก Statement</div>
              <span class="exp-trigger">p4_subpoena</span>
            </div>
            <div class="exp-kv blue"><span class="k">เป้าหมาย</span><span class="v"><strong>6 ธนาคาร</strong> ครอบคลุม 10 บัญชีรับโอน (อาทิ KBANK เลขที่ XXX-X-XX458-1 ของ ปรียาฉัตรฯ)</span></div>
            <div class="exp-kv"><span class="k">เอกสารที่ขอ</span><span class="v">รายการเดินบัญชีย้อนหลัง 8 เดือน, คำขอเปิดบัญชี (KYC), สำเนาบัตร ปชช., และ IP/Device Log</span></div>
            <div class="exp-kv green"><span class="k">ฟังก์ชันพิมพ์</span><span class="v">ปุ่ม <em>🖨️ พิมพ์คำร้องขอออกหมายเรียกต่อศาล</em> เพื่อพิสูจน์ว่าไม่มีธุรกิจค้าขายจริง (หักล้าง XC_03)</span></div>
          </div>

          <!-- Q4 -->
          <div class="exp-card purple">
            <div class="exp-head">
              <div class="exp-name">🛡️ Q4: หนังสือคำร้องขออายัดทรัพย์ ปปง.</div>
              <span class="exp-trigger">p4_amlc</span>
            </div>
            <div class="exp-kv blue"><span class="k">ความผิดมูลฐาน</span><span class="v"><strong>พ.ร.บ.ฟอกเงิน ม.๓ (๑๘)</strong> — ฉ้อโกงอันมีลักษณะเป็นปกติธุระ เข้าเงื่อนไขส่งเรื่อง ปปง. ทันที</span></div>
            <div class="exp-kv"><span class="k">มาตรการเร่งด่วน</span><span class="v">ขออายัดทรัพย์สินและบัญชีม้าทั้งเครือข่ายตาม <strong>ปปง. ม.๔๘</strong> ประกอบ พ.ร.ก.อาชญากรรมทางเทคโนโลยี ๒๕๖๖</span></div>
            <div class="exp-kv green"><span class="k">ฟังก์ชันพิมพ์</span><span class="v">ปุ่ม <em>🖨️ พิมพ์หนังสือคำร้อง ปปง.</em> เพื่อยึดทรัพย์คืนผู้เสียหายควบคู่คดีอาญา</span></div>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 06: AGENT 5 — TIMELINE 11D (DECONSTRUCTED TIER 2 + TIER 3)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_06_AGENT5_BLUEPRINT.png",
        "key": "agent5",
        "label": "Agent 5 Blueprint",
        "icon": "⏱️",
        "eyebrow": "BLUEPRINT 06/09 • TIER 2 + TIER 3 DECONSTRUCTED EXPLAINER • DUAL-HUB (#agent5)",
        "title": "Agent 5: Chronological 11-Dimension Timeline Blueprint",
        "badge": "30 COUNTS • 35 SHEETS",
        "subtitle": "ย่อยสถาปัตยกรรม Dual-Hub ของ Agent 5: Tier 2 (2 แถบหลัก) เชื่อมลงสู่ Tier 3 (3 เครื่องมือเจาะลึก)",
        "body": """
        <div class="flow-ribbon">
          <div class="flow-title">⏱️ DUAL-HUB ARCHITECTURE: TIER 2 SWITCHER ➔ VECTOR EVIDENCE (35 แผ่น) / 11D TIMELINE + TIER 3 TOOLS</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>Tier 2.1: แฟ้มพยาน</strong><span>VECTOR_EVIDENCE (35 แผ่น)</span></div>
            <div class="flow-arrow">⇄</div>
            <div class="flow-box"><strong>Tier 2.2: 11D Timeline</strong><span>TIMELINE_11D (30 กรรม)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>Tier 3.1: 11 มิติ</strong><span>เรียงเวลาเป๊ะระดับนาที</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>Tier 3.2: ซักค้าน</strong><span>Killer Matrix 5 กับดัก</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>Tier 3.3: บทบาท</strong><span>ความรับผิด 6 ผู้ต้องหา</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>🧩 TIER 2 DECONSTRUCTION: ๒ แถบหลักสลับ Frame อัตโนมัติ (Zero-Lag Dual Frame Pool)</span>
          <span class="code">frame_agent5_evidence | frame_agent5</span>
        </div>

        <div class="grid-2">
          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">📑 Tier 2.1: แถบแฟ้มสารบบพยานหลักฐาน</div>
              <span class="exp-trigger">action: p5_evidence</span>
            </div>
            <div class="exp-kv blue"><span class="k">ไฟล์เป้าหมาย</span><span class="v"><code>VECTOR_EVIDENCE/VECTOR_EVIDENCE_DASHBOARD.html</code> (35 แผ่นเวกเตอร์แท้ 100% CODEX Certified)</span></div>
            <div class="exp-kv"><span class="k">ตัวกรอง 3 โหมด</span><span class="v">(1) ตัวการหลัก จิณห์นิภาฯ 26 กรรม • (2) ผู้ร่วมกระทำผิด ปรียาฉัตร/วันวิสาข์/ทัศนีย์ • (3) สารบบทั้งหมด 35 แผ่น</span></div>
            <div class="exp-kv gold"><span class="k">พฤติกรรม UI</span><span class="v">ซ่อน Tier 3 อัตโนมัติเมื่อดูแฟ้มพยาน เพื่อให้พื้นที่จอเต็ม 100% สำหรับตรวจแผ่นศาล</span></div>
          </div>

          <div class="exp-card purple">
            <div class="exp-head">
              <div class="exp-name">⏱️ Tier 2.2: แถบสารบบไทม์ไลน์ 11 มิติ</div>
              <span class="exp-trigger">action: p5_timeline</span>
            </div>
            <div class="exp-kv blue"><span class="k">ไฟล์เป้าหมาย</span><span class="v"><code>TIMELINE_11D_DASHBOARD.html</code> (30 กรรม เรียงลำดับเวลาเป๊ะระดับนาที + สคริปต์ซักค้าน)</span></div>
            <div class="exp-kv"><span class="k">พฤติกรรม UI</span><span class="v">ปลดล็อกและแสดงแถบเครื่องมือ <strong>Tier 3 (`#tier3Agent5Tabs`)</strong> ทั้ง 3 ปุ่มด้านล่างทันที</span></div>
            <div class="exp-kv green"><span class="k">ผลลัพธ์ต่อศาล</span><span class="v">พลิกคดีแพ่งเป็นอาญาด้วยการพิสูจน์พฤติการณ์ต่อเนื่องครบ 11 มิติทุกกระทง</span></div>
          </div>
        </div>

        <div class="tier-banner">
          <span>⚙️ TIER 3 DECONSTRUCTION: ๓ เครื่องมือเจาะลึกเฉพาะทางของ Agent 5 (`#tier3Agent5Tabs`)</span>
          <span class="code">switchTab('timeline' | 'crossexam' | 'defendants')</span>
        </div>

        <div class="grid-3">
          <div class="exp-card gold">
            <div class="exp-head">
              <div class="exp-name">⏱️ Tool 1: 11 มิติ (30 กรรม)</div>
              <span class="exp-trigger">t11d</span>
            </div>
            <div class="exp-row">บังคับครบ <strong>11 องค์ประกอบ/กรรม</strong>: ลำดับกรรม, วันเวลา, บุคคล, ยอดเงิน, ข้ออ้างเท็จ, กลจิตวิทยา, ไฟล์ภาพ, สลิป 1:1, ฐานความผิด, ข้อต่อสู้, และคำถามชี้นำ</div>
          </div>

          <div class="exp-card red">
            <div class="exp-head">
              <div class="exp-name">⚔️ Tool 2: Killer Matrix</div>
              <span class="exp-trigger">killer</span>
            </div>
            <div class="exp-row">ตารางคำถามซักค้านชี้นำ (Leading Questions) <strong>5 กับดักเผด็จศึก</strong> ต้อนจำเลยในคอกพยานให้ต้องตอบ "ใช่" หรือ "ไม่มี" จนมุมต่อหน้าสเตทเมนต์และแชท</div>
          </div>

          <div class="exp-card">
            <div class="exp-head">
              <div class="exp-name">🏛️ Tool 3: 6 ผู้ต้องหา</div>
              <span class="exp-trigger">roles</span>
            </div>
            <div class="exp-row">สารบบจำแนกเขตอำนาจและความรับผิด (Jurisdiction &amp; Liability) ของผู้ต้องหาทั้ง 6 ราย เชื่อมตรงกับคำฟ้องใน Agent 4</div>
          </div>
        </div>

        <div class="exp-card green" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">🧩 ผังสรุป ๑๑ มิติบังคับต่อเหตุการณ์ (11-Dimension Mandatory Court Schema)</div>
            <span class="exp-trigger">ZERO MISSING FIELDS</span>
          </div>
          <div class="grid-4" style="font-size:7.6px; margin-top:2px;">
            <div class="exp-kv blue" style="grid-template-columns:1fr;"><span class="k">มิติ ๑–๓: พิกัด &amp; ตัวบุคคล</span><span class="v">เลขหมาย จ.๑-จ.๓๐ • เวลาเป๊ะนาที • ผู้สั่งโอน/ผู้รับโอน</span></div>
            <div class="exp-kv gold" style="grid-template-columns:1fr;"><span class="k">มิติ ๔–๖: เงิน &amp; คำลวง</span><span class="v">ยอดเงิน/ธนาคาร • บับเบิ้ลแชทจริง • คลื่นจิตวิทยา</span></div>
            <div class="exp-kv green" style="grid-template-columns:1fr;"><span class="k">มิติ ๗–๘: หลักฐาน 1:1</span><span class="v">รหัสไฟล์ภาพต้นฉบับ • แผ่นศาลเวกเตอร์คู่สลิป</span></div>
            <div class="exp-kv red" style="grid-template-columns:1fr;"><span class="k">มิติ ๙–๑๑: กฎหมาย &amp; ซักค้าน</span><span class="v">มาตรา ป.อ. • ข้อต่อสู้จำเลย • คำถามซักค้านชี้นำ</span></div>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 07: AGENT 6A — DEEP-DIVE BOSS TAB 1 & 2 (TRIAL STRATEGY)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_07_AGENT6A_TRIAL_STRATEGY.png",
        "key": "agent6a",
        "label": "Agent 6A: Trial Strategy",
        "icon": "👑",
        "eyebrow": "BLUEPRINT 07/09 • AGENT 6 DEEP-DIVE (PART A) • TIER 2 KPI + BOSS TABS 1 & 2",
        "title": "Agent 6A: Cross-Exam Simulator & Civil-to-Criminal Flip",
        "badge": "BOSS TABS 1–2 / 6",
        "subtitle": "เจาะลึก Tier 2 KPI 4 กล่อง + ย่อย Boss Tab 1 (ห้องจำลองซักค้าน 3 สเต็ป) และ Boss Tab 2 (เอนจินพลิกแพ่งเป็นอาญา)",
        "body": """
        <div class="flow-ribbon gold">
          <div class="flow-title">👑 TIER 2 EXECUTIVE KPI BAR (แสดงเฉพาะหน้า Agent 6 แทนแถบ Contextual Sub-Tabs)</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>5 เอเจนต์</strong><span>สายพานใต้บังคับบัญชา</span></div>
            <div class="flow-arrow">•</div>
            <div class="flow-box"><strong>30 กรรม</strong><span>สารบบหมาย จ.๑–จ.๓๐</span></div>
            <div class="flow-arrow">•</div>
            <div class="flow-box"><strong>100% Inception</strong><span>พลิกแพ่งเป็นอาญา</span></div>
            <div class="flow-arrow">•</div>
            <div class="flow-box"><strong>3 สเต็ป</strong><span>Simulator ต้อนสารภาพ</span></div>
          </div>
        </div>

        <div class="tier-banner gold">
          <span>🎭 TIER 3 — BOSS TAB 1 DECONSTRUCTION: KILLER CROSS-EXAMINATION SIMULATOR</span>
          <span class="code">btab-simulator • switchBossTab('simulator')</span>
        </div>

        <div class="exp-card gold">
          <div class="exp-head">
            <div class="exp-name">🎭 กลไกห้องจำลองซักค้านพยาน ๓ สเต็ป (3-Step Leading Trap Engine)</div>
            <span class="exp-trigger">COURTROOM TRIAL READY</span>
          </div>
          <div class="grid-3">
            <div class="exp-kv blue" style="grid-template-columns:1fr;">
              <span class="k">STEP 1: ตรึงฐานราก (Premise Lock)</span>
              <span class="v">บังคับจำเลยรับว่าเป็นเจ้าของ LINE 'JiN', พิมพ์ข้อความเอง, และรับเงินเข้าบัญชีจริง</span>
            </div>
            <div class="exp-kv gold" style="grid-template-columns:1fr;">
              <span class="k">STEP 2: ดักจับคำรับรอง (Capture)</span>
              <span class="v">วางบับเบิ้ลแชทจริง "ชนน้ำหอมแตกเรื่องถึง สนง." หรือ "ต้น 50,000 คืนก่อน 1 ทุ่ม" ตรงหน้า</span>
            </div>
            <div class="exp-kv red" style="grid-template-columns:1fr;">
              <span class="k">STEP 3: เผด็จศึกสารภาพ (Checkmate)</span>
              <span class="v">เปิดโปงความว่างเปล่า (ไม่มีใบเสร็จ/ไม่มีรายงาน สนง.) บีบให้ยอมรับว่ากุเรื่องเท็จตั้งแต่แรก</span>
            </div>
          </div>
          <div class="exp-kv green" style="margin-top:3px;">
            <span class="k">คำบันทึกศาล</span>
            <span class="v"><em>"พยานเบิกความรับว่าพิมพ์อ้างน้ำหอมแตกจริง ไม่มีเหตุการณ์เกิดขึ้นจริง รับโอน 2,000 บ. ใช้ส่วนตัว"</em> ➔ เข้าองค์ประกอบ <strong>ป.อ. ๓๔๑</strong> สมบูรณ์</span>
          </div>
        </div>

        <div class="tier-banner gold">
          <span>🔄 TIER 3 — BOSS TAB 2 DECONSTRUCTION: CIVIL-TO-CRIMINAL FLIP ENGINE</span>
          <span class="code">btab-flipengine • ฎีกา ๕๘๕/๒๕๖๑ &amp; ๑๒๓๔/๒๕๕๐</span>
        </div>

        <div class="grid-2" style="flex:1;">
          <div class="exp-card red">
            <div class="exp-head">
              <div class="exp-name">❌ ฝั่งจำเลย: ดึงเป็น "ผิดสัญญาทางแพ่ง"</div>
              <span class="exp-trigger">DEFENSE TRAP</span>
            </div>
            <div class="exp-kv red"><span class="k">ข้ออ้าง ๑</span><span class="v">อ้างว่ายืมเงินกันธรรมดาตามความคุ้นเคยและไว้วางใจ</span></div>
            <div class="exp-kv red"><span class="k">ข้ออ้าง ๒</span><span class="v">อ้างว่าตั้งใจจะคืนแต่หมุนเงินไม่ทัน ขาดเจตนาทุจริต</span></div>
            <div class="exp-kv red"><span class="k">ข้ออ้าง ๓</span><span class="v">อ้างไม่มีสัญญากู้ยืมเป็นหนังสือตาม ป.พ.พ. ๖๕๓ ฟ้องไม่ได้</span></div>
            <div class="exp-kv"><span class="k">เป้าหมายจำเลย</span><span class="v">หวังให้ศาลยกฟ้องคดีอาญา ให้เหยื่อไปฟ้องแพ่งที่ไม่มีทรัพย์ให้ยึด</span></div>
          </div>

          <div class="exp-card green">
            <div class="exp-head">
              <div class="exp-name">⚡ ฝั่งโจทก์: พลิกเป็น "อาญาฉ้อโกงปกติธุระ"</div>
              <span class="exp-trigger">ป.อ. ๓๔๓ + ๙๑</span>
            </div>
            <div class="exp-kv green"><span class="k">Inception Fraud</span><span class="v">กุเรื่องเท็จตั้งแต่ก่อนรับเงิน (น้ำหอมแตก / แฟนอับสัญญาณ / ต้น 50,000)</span></div>
            <div class="exp-kv green"><span class="k">เครื่องมือก่อเหตุ</span><span class="v">สัญญาเงินกู้เป็นเพียง Instrument of Crime ที่ใช้หลอกลวงเอาทรัพย์</span></div>
            <div class="exp-kv blue"><span class="k">ต่างกรรมต่างวาระ</span><span class="v">26+ กระทง (ป.อ. ๙๑) โทษสูงสุดกระทงละ 5 ปี รวมสูงสุด 20 ปี</span></div>
            <div class="exp-kv gold"><span class="k">ปิดเกมยึดทรัพย์</span><span class="v">ส่ง ปปง. ยึดทรัพย์ พ.ร.บ.ฟอกเงิน ม.๔๘ + ชดใช้เงิน ป.วิ.อ. ๔๔/๑</span></div>
          </div>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 08: AGENT 6B — DEEP-DIVE BOSS TAB 3 & 4 (PSYCHOLOGY & DEFENSE BUSTER)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_08_AGENT6B_DEFENSE_BUSTER.png",
        "key": "agent6b",
        "label": "Agent 6B: Defense Buster",
        "icon": "🛡️",
        "eyebrow": "BLUEPRINT 08/09 • AGENT 6 DEEP-DIVE (PART B) • BOSS TABS 3 & 4",
        "title": "Agent 6B: Urgency Heatmap & Defense-Buster Matrix 5/5",
        "badge": "BOSS TABS 3–4 / 6",
        "subtitle": "เจาะลึก Boss Tab 3 (คลื่นจิตวิทยาล่อลวง 4 ระลอก) เชื่อมตรงสู่ Boss Tab 4 (ตารางทำลาย 5 ข้อต่อสู้อมตะ XC_01–XC_05)",
        "body": """
        <div class="tier-banner gold">
          <span>🌊 TIER 3 — BOSS TAB 3 DECONSTRUCTION: PSYCHOLOGICAL MANIPULATION &amp; URGENCY HEATMAP</span>
          <span class="code">btab-heatmap • 4 WAVES OVER 8 MONTHS</span>
        </div>

        <div class="flow-ribbon gold">
          <div class="flow-title">🌊 ลำดับคลื่นจิตวิทยาล่อลวง ๔ ระลอก (ESCALATION TIMELINE 8 เดือน)</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>ระลอก ๑: เปิดทาง</strong><span>Foot-in-the-door<br>2–3 พัน บ. (ก.๑)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>ระลอก ๒: ล่อก้อนโต</strong><span>Phantom Capital<br>อ้างต้น 50,000 (ก.๒)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>ระลอก ๓: บีบวิกฤต</strong><span>Crisis Extortion<br>น้ำหอมแตก/ดัดฟัน (ก.๔-๕)</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>ระลอก ๔: สลิปปลอม</strong><span>Ponzi Bleeding<br>สลิปเท็จ 35,000 (ก.๑๙)</span></div>
          </div>
        </div>

        <div class="grid-4">
          <div class="exp-card">
            <div class="exp-head"><div class="exp-name">🚪 ระลอก ๑</div><span class="tag blue">ก.๑</span></div>
            <div class="exp-row"><strong>เปิดทางด้วยยอดเล็ก:</strong> ยืม 2,000–3,000 บ. อ้างสั่งครีมเงินขาด แฟนไปที่อับสัญญาณ สร้างความสงสารไม่ให้เหยื่อระแวง</div>
          </div>
          <div class="exp-card purple">
            <div class="exp-head"><div class="exp-name">💰 ระลอก ๒</div><span class="tag">ก.๒</span></div>
            <div class="exp-row"><strong>เหยื่อล่อก้อนโต:</strong> อ้างมีเงินต้น 50,000 บ. ในอากาศ เกิน 1 ทุ่มโอนคืนหมด เพื่อสร้างเครดิตเท็จให้เหยื่อมั่นใจ</div>
          </div>
          <div class="exp-card red">
            <div class="exp-head"><div class="exp-name">🎭 ระลอก ๓</div><span class="tag red">ก.๔-๕</span></div>
            <div class="exp-row"><strong>บีบคั้นวิกฤตคอขาดบาดตาย:</strong> เดินชนน้ำหอมแตกเรื่องถึง สนง. (2,000 บ.) / ถอดเหล็กดัดฟัน (4,000 บ.)</div>
          </div>
          <div class="exp-card gold">
            <div class="exp-head"><div class="exp-name">💸 ระลอก ๔</div><span class="tag gold">ก.๑๙</span></div>
            <div class="exp-row"><strong>สลิปปลอม &amp; สูบซ้ำ:</strong> ส่งสลิปเท็จ 35,000 บ. สลับโอนคืนเศษ 1,000 บ. เพื่อยืมก้อนใหม่ 15,000–25,000 บ.</div>
          </div>
        </div>

        <div class="tier-banner gold">
          <span>🛡️ TIER 3 — BOSS TAB 4 DECONSTRUCTION: DEFENSE-BUSTER MATRIX 5/5 (XC_01 ถึง XC_05)</span>
          <span class="code">btab-defensebuster • 5 IMMORTAL DEFENSES DESTROYED</span>
        </div>

        <div class="exp-card red" style="flex:1;">
          <div class="exp-head">
            <div class="exp-name">⚔️ ตารางขุดรากถอนโคน ๕ ข้อต่อสู้ยอดนิยมของจำเลยด้วยพยานนิติวิทยาศาสตร์</div>
            <span class="exp-trigger">ANSWER LOCK: ใช่ / ไม่มี</span>
          </div>
          <table class="bp-table" style="margin-top:2px;">
            <thead>
              <tr>
                <th style="width:44px;" class="text-center">รหัส</th>
                <th style="width:142px;">ข้ออ้างของฝ่ายจำเลย</th>
                <th style="width:108px;">หลักฐานมัดตัว</th>
                <th>จุดตายทางกฎหมาย &amp; สคริปต์คำถามชี้นำปิดเกม</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_01</td>
                <td>ผิดสัญญาทางแพ่ง ยืมกันตามความคุ้นเคย หมุนไม่ทัน</td>
                <td>ก.๑, ๒, ๔, ๕, ๖ (แชทน้ำหอม/ต้น 50k)</td>
                <td><strong>ฎีกา ๕๘๕/๒๕๖๑:</strong> กุเหตุฉุกเฉินเท็จก่อนรับเงิน = เจตนาทุจริตแต่แรก ➔ ถามชี้นำ "พยานพิมพ์อ้างน้ำหอมแตกเองใช่หรือไม่?" (<strong>ใช่</strong>)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_02</td>
                <td>เป็นแค่คนกลาง/บัญชีม้าไม่รู้เรื่อง ให้ยืมบัญชีผ่านเฉยๆ</td>
                <td>ก.๒๗ (ปรียาฉัตร 9,000 บ. KBANK)</td>
                <td><strong>พ.ร.ก. ๒๕๖๖ ม.๙</strong> (โทษคุก 3 ปี) + บันทึกช่วยจำ "ยืมปิดกสิกร" พิสูจน์ว่ารู้เห็นนิติกรรม ➔ "บัญชีนี้พยานเปิดเองใช่หรือไม่?" (<strong>ใช่</strong>)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_03</td>
                <td>ตั้งใจทำธุรกิจ/ปล่อยกู้จริง แต่ลูกหนี้เบี้ยวจึงเจ๊ง</td>
                <td>ก.๒, ๑๙, ๒๐ + Bank Statement</td>
                <td>ไม่มีทะเบียนพาณิชย์/ใบเสร็จ/สัญญากู้ลูกหนี้ ตรวจ Statement ใช้ส่วนตัวทั้งหมด ➔ "มีสัญญาลูกหนี้มาแสดงแม้แต่ฉบับเดียวหรือไม่?" (<strong>ไม่มี</strong>)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_04</td>
                <td>ส่งสลิป 35,000 บ. แค่ให้สบายใจ / ระบบขัดข้อง</td>
                <td>ก.๑๙ (SCENE_079 สลิปเท็จ 35,000)</td>
                <td><strong>พ.ร.บ.คอมฯ ม.๑๔ (๑)</strong> + ปลอมเอกสารสิทธิ <strong>ป.อ. ๒๖๕, ๒๖๘</strong> ➔ "พยานทราบดีว่าเงิน 35,000 ไม่ถูกตัดจริงใช่หรือไม่?" (<strong>ใช่</strong>)</td>
              </tr>
              <tr>
                <td class="text-center mono bold" style="color:#b91c1c;">XC_05</td>
                <td>ทยอยคืนเงินบางส่วนแล้ว แสดงว่าบริสุทธิ์ใจ</td>
                <td>ก.๓, ๑๑, ๑๖ (คืนเศษเพื่อยืมก้อนใหญ่)</td>
                <td><strong>Ponzi Deception:</strong> คืนเศษเล็กน้อยเป็นกลอุบายหลอกให้ตายใจ ไม่ลบล้างความผิดฉ้อโกงที่สำเร็จแล้ว ➔ "คืนแล้วขอยืมก้อนใหญ่กว่าใช่หรือไม่?" (<strong>ใช่</strong>)</td>
              </tr>
            </tbody>
          </table>
        </div>
        """
    },

    # -------------------------------------------------------------------------
    # SHEET 09: AGENT 6C — DEEP-DIVE BOSS TAB 5 & 6 (EXHIBITS & LOCKED PIPELINE)
    # -------------------------------------------------------------------------
    {
        "filename": "EXP_09_AGENT6C_EXHIBITS_PIPELINE.png",
        "key": "agent6c",
        "label": "Agent 6C: Exhibits & Task4",
        "icon": "📑",
        "eyebrow": "BLUEPRINT 09/09 • AGENT 6 DEEP-DIVE (PART C) • TIER 5 EXHIBIT + BOSS TAB 6 (TASK 4 ➔ 9)",
        "title": "Agent 6C: Court Exhibit Gen & 6-Agent Locked Pipeline",
        "badge": "BOSS TABS 5–6 / 6",
        "subtitle": "เจาะลึก Tier 5 (สารบบพยานศาล จ.๑–จ.๓๐) และ Boss Tab 6 (Task 4 Workflow Locked เชื่อมสู่ Task 5, 8, 9 Vault)",
        "body": """
        <div class="tier-banner gold">
          <span>📑 TIER 5 VIEWPORT — BOSS TAB 5 DECONSTRUCTION: 1-CLICK COURT EXHIBIT GENERATOR</span>
          <span class="code">tier5ExhibitViewport • btab-exhibitgen • ป.วิ.อ. ๒๒๖</span>
        </div>

        <div class="exp-card">
          <div class="exp-head">
            <div class="exp-name">📑 ระบบรันหมายเลขพยานเอกสารศาลอัตโนมัติ (หมาย จ.๑ ถึง จ.๓๐ — Print/PDF Ready)</div>
            <span class="exp-trigger">🖨️ window.print()</span>
          </div>
          <div class="grid-2" style="margin-bottom:4px;">
            <div class="exp-kv blue"><span class="k">หน้าที่หลัก</span><span class="v">สร้างตารางสารบบพยานเอกสาร 6 คอลัมน์ (หมายเอกสาร, รายละเอียดกรรม, ผู้ต้องหา, ยอดเงิน, เวลาตราประทับ, ลิงก์แผ่นศาล)</span></div>
            <div class="exp-kv green"><span class="k">ผลทางกฎหมาย</span><span class="v">พร้อมยื่นบัญชีพยานเอกสารตาม <strong>ป.วิ.อ. มาตรา ๒๒๖</strong> และเปิดตรวจไฟล์ <code>COUNT_XX_RESPONSIVE.html</code> ทีละแผ่น</span></div>
          </div>
          <table class="bp-table">
            <thead>
              <tr>
                <th style="width:46px;" class="text-center">หมาย</th>
                <th>กรรมที่ &amp; รายละเอียดพยานหลักฐาน</th>
                <th style="width:128px;">ไฟล์อ้างอิง &amp; แผ่นศาล</th>
                <th style="width:68px;" class="text-center">ยอดเงิน (บ.)</th>
                <th style="width:74px;" class="text-center">เวลาตราประทับ</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td class="text-center bold"><span class="tag gold">จ.1</span></td>
                <td>กรรมที่ ๑ — ขอยืมค่าครีมและอ้างแฟนอับสัญญาณ</td>
                <td class="mono">COUNT_01 (แผ่น 1)</td>
                <td class="text-center mono bold">2,000.00</td>
                <td class="text-center mono">13:46 น.</td>
              </tr>
              <tr>
                <td class="text-center bold"><span class="tag gold">จ.2</span></td>
                <td>กรรมที่ ๒ — อ้างยอดต้น 50,000 คืนก่อน 1 ทุ่ม</td>
                <td class="mono">COUNT_02 (แผ่น 2)</td>
                <td class="text-center mono bold">3,000.00</td>
                <td class="text-center mono">09:21–11:00</td>
              </tr>
              <tr>
                <td class="text-center bold"><span class="tag gold">จ.4</span></td>
                <td>กรรมที่ ๔ — อ้างเดินชนน้ำหอมแตกเรื่องถึงสำนักงาน</td>
                <td class="mono">COUNT_04_P1 (แผ่น 4)</td>
                <td class="text-center mono bold">2,000.00</td>
                <td class="text-center mono">15:31–15:33</td>
              </tr>
              <tr>
                <td class="text-center bold"><span class="tag gold">จ.5</span></td>
                <td>กรรมที่ ๕ — อ้างไปถอดเหล็กดัดฟันมาเมื่อวาน</td>
                <td class="mono">COUNT_05 (แผ่น 5)</td>
                <td class="text-center mono bold">4,000.00</td>
                <td class="text-center mono">17:06 น.</td>
              </tr>
              <tr>
                <td class="text-center bold"><span class="tag gold">จ.6–จ.30</span></td>
                <td>ต่อเนื่องจนครบ 30 กรรม (35 แผ่น) รวมคดีเครือข่ายและสลิปเท็จ</td>
                <td class="mono">COUNT_06 – COUNT_30</td>
                <td class="text-center mono bold">539,239.25</td>
                <td class="text-center mono">ครบทุกกรรม</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="tier-banner gold">
          <span>🔒 TIER 4 VIEWPORT — BOSS TAB 6 DECONSTRUCTION: TASK 4 ➔ TASK 9 MASTER LOCKED PIPELINE</span>
          <span class="code">btab-task4 • task4_six_agents_dashboard.html</span>
        </div>

        <div class="flow-ribbon gold">
          <div class="flow-title">🔒 END-TO-END INVARIANT LOCKED PIPELINE (ควบคุมด้วยสกิล Lock 5 Invariant Gates 100%)</div>
          <div class="flow-steps">
            <div class="flow-box"><strong>TASK 1–3</strong><span>Normalize &amp; POI</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>TASK 4 (Boss 6)</strong><span>6-Agent Deep Suite</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>TASK 5 &amp; 7</strong><span>Pure Slip SOT &amp; Table</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>TASK 8</strong><span>Court Dossier PDF</span></div>
            <div class="flow-arrow">➔</div>
            <div class="flow-box"><strong>TASK 9 (Vault)</strong><span>AES-256 SFX .exe</span></div>
          </div>
        </div>

        <div class="grid-2" style="flex:1;">
          <div class="exp-card green">
            <div class="exp-head">
              <div class="exp-name">🛡️ 5 Invariant Gates (สกิล Lock)</div>
              <span class="exp-trigger">ZERO DRIFT</span>
            </div>
            <div class="exp-kv green"><span class="k">Gate 1–2</span><span class="v"><strong>Pre-Flight Assertion</strong> ตรวจความพร้อมข้อมูล + <strong>Stateless Isolation</strong> กำจัด Memory Leak</span></div>
            <div class="exp-kv blue"><span class="k">Gate 3–4</span><span class="v"><strong>Immutable Config</strong> แช่แข็งพารามิเตอร์ + <strong>Sequential Enforcement</strong> ห้ามลัดขั้นตอนเด็ดขาด</span></div>
            <div class="exp-kv gold"><span class="k">Gate 5</span><span class="v"><strong>Post-Flight Circuit Breaker</strong> ตรวจขนาดไบต์และแฮช SHA-256 (64 ตัวอักษร) ก่อนส่งมอบศาล</span></div>
          </div>

          <div class="exp-card purple">
            <div class="exp-head">
              <div class="exp-name">🔐 ปลายทาง Task 9: Encrypted Vault</div>
              <span class="exp-trigger">task9_vault_exporter.py</span>
            </div>
            <div class="exp-kv blue"><span class="k">Derivative PDF</span><span class="v">สร้างแผ่นตรวจพยานอนุพันธ์โดยไม่แตะต้องพิกเซลต้นฉบับ</span></div>
            <div class="exp-kv gold"><span class="k">Master PDF</span><span class="v">รวมเล่มสำนวนคดีจาก Task 8 พร้อมตัวเลือกล็อกรหัสผ่าน AES-256</span></div>
            <div class="exp-kv green"><span class="k">SFX Vault (.exe)</span><span class="v">แพ็กเกจคลังนิรภัยบรรจุ Master PDF + <code>manifest.json</code> + <code>README.txt</code> + <code>raw_evidence/</code> ครบมาตรฐานศาล</span></div>
          </div>
        </div>
        """
    },
]


EXEC_MANIFEST = [
    {"filename": "PAGE_01_SSOT_STREAM.png", "label": "[1] SSOT Stream", "title": "[1] SSOT Stream — Master Stitch Viewer", "icon": "🏛️"},
    {"filename": "PAGE_02_AGENT1_TARGET_FOCUS.png", "label": "Agent 1: คลังบุคคล", "title": "Agent 1: Target Focus & Chrono-Story Weaver", "icon": "🎯"},
    {"filename": "PAGE_03_AGENT2_MONEY_TRAIL.png", "label": "Agent 2: ผังเงิน 4 เลน", "title": "Agent 2: Beneficiary Network & Forensic Flow", "icon": "🕸️"},
    {"filename": "PAGE_04_AGENT3_FORENSIC_LINGUISTICS.png", "label": "Agent 3: นิติภาษา", "title": "Agent 3: Forensic Linguistics & Vector RAG", "icon": "🧠"},
    {"filename": "PAGE_05_AGENT4_COURT_INDICTMENT.png", "label": "Agent 4: สำนวนฟ้อง", "title": "Agent 4: Individual Court Indictment Engine", "icon": "⚖️"},
    {"filename": "PAGE_06_AGENT5_TIMELINE_11D.png", "label": "Agent 5: ไทม์ไลน์ 11 มิติ", "title": "Agent 5: Chronological 11-Dimension Timeline", "icon": "⏱️"},
    {"filename": "PAGE_07_AGENT6_SUPREME_COURT.png", "label": "Agent 6: ประธานศาลฎีกา", "title": "Agent 6: President of the Supreme Court", "icon": "👑"},
]


def build_unified_preview_studio(exp_items):
    exec_items = []
    for it in EXEC_MANIFEST:
        p = EXEC_DIR / it["filename"]
        kb = (p.stat().st_size / 1024.0) if p.exists() else 0.0
        exec_items.append({**it, "folder": "PRINT_A4_PNG", "kb": kb})

    exp_list = [{**it, "folder": "PRINT_A4_EXPLAINER_PNG"} for it in exp_items]

    import json
    exec_json = json.dumps(exec_items, ensure_ascii=False)
    exp_json = json.dumps(exp_list, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>🖨️ Live Print-Ready A4 Studio — Executive (7) vs Deep-Dive Explainer (9)</title>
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
      position: sticky; top: 0; z-index: 60;
      background: rgba(15, 23, 42, 0.96);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid #1e293b;
      padding: 10px 18px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .brand h1 {{ font-size: 15.5px; font-weight: 800; color: #fff; }}
    .spec-pill {{
      font-family: 'JetBrains Mono', monospace; font-size: 10.5px;
      padding: 3px 8px; border-radius: 99px;
      background: rgba(2, 132, 199, 0.2); border: 1px solid #38bdf8; color: #bae6fd;
    }}
    .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 7px; }}
    .ctrl-btn {{
      font-family: 'Sarabun', sans-serif; font-size: 12px; font-weight: 700;
      padding: 5.5px 11px; border-radius: 7px;
      border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
      cursor: pointer; transition: all 0.15s; text-decoration: none;
      display: inline-flex; align-items: center; gap: 5px;
    }}
    .ctrl-btn:hover {{ background: #334155; color: #fff; }}
    .ctrl-btn.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; }}
    .ctrl-btn.gold {{ background: #b45309; border-color: #f59e0b; color: #fff; }}
    .ctrl-btn.gold:hover {{ background: #d97706; }}
    .ctrl-btn.purple.active {{ background: #7c3aed; border-color: #a78bfa; color: #fff; }}

    /* Deck Switcher Bar */
    .deck-bar {{
      background: #0f172a;
      border-bottom: 1px solid #1e293b;
      padding: 8px 18px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    }}
    .deck-tabs {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .deck-btn {{
      font-family: 'Sarabun', sans-serif; font-size: 13px; font-weight: 800;
      padding: 7px 14px; border-radius: 8px;
      border: 1px solid #334155; background: #111827; color: #94a3b8; cursor: pointer;
    }}
    .deck-btn.active-exp {{
      background: linear-gradient(135deg, #0369a1, #0284c7); border-color: #7dd3fc; color: #fff;
    }}
    .deck-btn.active-exec {{
      background: linear-gradient(135deg, #b45309, #d97706); border-color: #fde68a; color: #fff;
    }}
    .deck-btn.active-cmp {{
      background: linear-gradient(135deg, #6d28d9, #7c3aed); border-color: #c4b5fd; color: #fff;
    }}

    .page-nav {{
      background: #111827;
      border-bottom: 1px solid #1e293b;
      padding: 8px 18px;
      display: flex; gap: 6px; overflow-x: auto;
    }}
    .nav-btn {{
      font-family: 'Sarabun', sans-serif; font-size: 12px; font-weight: 600;
      padding: 5.5px 11px; border-radius: 6px;
      border: 1px solid #1e293b; background: #0f172a; color: #94a3b8;
      cursor: pointer; white-space: nowrap;
    }}
    .nav-btn:hover {{ border-color: #475569; color: #fff; }}
    .nav-btn.active {{
      background: #0284c7; border-color: #7dd3fc; color: #fff; font-weight: 800;
    }}
    .nav-btn.active.gold-mode {{
      background: #d97706; border-color: #fde68a;
    }}

    .stage {{
      flex: 1; padding: 18px;
      display: flex; flex-direction: column; align-items: center;
    }}
    .info-strip {{
      width: 100%; max-width: 1120px;
      background: #111827; border: 1px solid #1e293b; border-radius: 8px;
      padding: 8px 14px; margin-bottom: 14px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px;
      font-size: 12.5px; color: #cbd5e1;
    }}
    .info-strip code {{
      font-family: 'JetBrains Mono', monospace; background: #1e293b;
      color: #38bdf8; padding: 2px 6px; border-radius: 4px; font-size: 11px;
    }}

    /* Single Preview */
    .preview-canvas-wrap {{
      position: relative; background: #fff;
      box-shadow: 0 25px 60px rgba(0,0,0,0.65);
      border-radius: 3px; overflow: hidden; transition: width 0.2s ease;
    }}
    .preview-canvas-wrap img {{ display: block; width: 100%; height: auto; }}

    /* Side-by-Side Compare */
    .compare-grid {{
      display: none; width: 100%; max-width: 1360px;
      grid-template-columns: 1fr 1fr; gap: 18px;
    }}
    .compare-grid.active {{ display: grid; }}
    .cmp-col {{
      background: #111827; border: 1px solid #1e293b; border-radius: 10px;
      padding: 12px; display: flex; flex-direction: column; align-items: center; gap: 10px;
    }}
    .cmp-head {{
      width: 100%; display: flex; justify-content: space-between; align-items: center;
      font-size: 13px; font-weight: 800; color: #f8fafc;
    }}
    .cmp-badge {{
      font-family: 'JetBrains Mono', monospace; font-size: 10.5px;
      padding: 2px 8px; border-radius: 99px;
    }}
    .cmp-badge.exec {{ background: rgba(217,119,6,0.2); border: 1px solid #f59e0b; color: #fde68a; }}
    .cmp-badge.exp {{ background: rgba(2,132,199,0.2); border: 1px solid #38bdf8; color: #bae6fd; }}
    .cmp-frame {{ position: relative; width: 100%; max-width: 580px; background: #fff; border-radius: 3px; overflow: hidden; }}
    .cmp-frame img {{ width: 100%; display: block; }}

    /* Guide Overlay */
    .guide-overlay {{ position: absolute; inset: 0; pointer-events: none; display: none; }}
    .guide-overlay.visible {{ display: block; }}
    .guide-safe-box {{
      position: absolute;
      left: 9.38287%; top: 10.37399%;
      width: 81.23426%; height: 79.25200%;
      border: 2px dashed #ef4444; background: rgba(239, 68, 68, 0.03);
    }}
    .guide-center-x {{ position: absolute; left: 50%; top: 0; bottom: 0; width: 1px; border-left: 1px dashed rgba(14, 165, 233, 0.85); }}
    .guide-center-y {{ position: absolute; top: 50%; left: 0; right: 0; height: 1px; border-top: 1px dashed rgba(14, 165, 233, 0.85); }}
    .guide-label {{
      position: absolute; left: 9.38287%; top: 6.2%;
      background: #ef4444; color: #fff; font-family: 'JetBrains Mono', monospace;
      font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 4px;
    }}

    /* Gallery */
    .gallery-grid {{
      display: none; width: 100%; max-width: 1420px;
      grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px;
    }}
    .gallery-grid.active {{ display: grid; }}
    .gallery-card {{
      background: #111827; border: 1px solid #1e293b; border-radius: 10px;
      overflow: hidden; cursor: pointer; transition: transform 0.15s, border-color 0.15s;
    }}
    .gallery-card:hover {{ transform: translateY(-3px); border-color: #38bdf8; }}
    .g-thumb-wrap {{ position: relative; background: #fff; aspect-ratio: 794 / 1123; overflow: hidden; }}
    .g-thumb-wrap img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
    .safe-overlay-mini {{
      position: absolute; left: 9.38287%; top: 10.37399%;
      width: 81.23426%; height: 79.25200%;
      border: 1px dashed rgba(239, 68, 68, 0.55); pointer-events: none;
    }}
    .g-meta {{ padding: 9px 11px; }}
    .g-title {{ font-size: 13px; font-weight: 700; color: #f8fafc; }}
    .g-sub {{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #94a3b8; margin-top: 2px; }}
  </style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      <h1>🖨️ Print-Ready A4 PNG Studio (ชวกม.2)</h1>
      <span class="spec-pill">A4: 794×1123px • Safe Area: 645×890px (Center X/Y) • 2x Retina PNG</span>
    </div>
    <div class="controls">
      <button class="ctrl-btn active" id="btnViewSingle" onclick="setViewMode('single')">📄 ดูทีละแผ่น</button>
      <button class="ctrl-btn" id="btnViewGallery" onclick="setViewMode('gallery')">🗂️ ดูทั้งหมด</button>
      <button class="ctrl-btn active" id="btnToggleGuides" onclick="toggleGuides()">📐 เส้นไกด์ 645×890 &amp; แกนกลาง X/Y</button>
      <button class="ctrl-btn" onclick="setZoom(580)">พอดีจอ</button>
      <button class="ctrl-btn" onclick="setZoom(794)">100% (794px)</button>
      <a class="ctrl-btn gold" id="btnDownloadPng" href="#" download>⬇️ ดาวน์โหลด PNG</a>
      <a class="ctrl-btn" href="AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html">👑 กลับหน้า Agent 6</a>
    </div>
  </div>

  <div class="deck-bar">
    <div class="deck-tabs">
      <button class="deck-btn active-exp" id="deckExpBtn" onclick="switchDeck('explainer')">🧩 ชุดที่ ๒: Deep-Dive Explainer Blueprint (9 แผ่น — ย่อย Tier 2 &amp; Tier 3)</button>
      <button class="deck-btn" id="deckExecBtn" onclick="switchDeck('executive')">📄 ชุดที่ ๑: Executive Summary (7 แผ่น — ภาพรวม SSOT–Agent 6)</button>
      <button class="deck-btn" id="deckCmpBtn" onclick="switchDeck('compare')">⚖️ โหมดเทียบเคียงข้างกัน (ชุดที่ ๑ vs ชุดที่ ๒)</button>
    </div>
  </div>

  <div class="page-nav" id="pageNavBar"></div>

  <div class="stage">
    <div class="info-strip" id="infoStrip">
      <span id="infoTitle"></span>
      <span>ไฟล์ PNG จริง: <code id="infoFile"></code> • ขอบซ้าย/ขวา <code>74.5px</code> • ขอบบน/ล่าง <code>116.5px</code> • กรอบ <code>645×890px</code></span>
    </div>

    <!-- Single View -->
    <div class="preview-canvas-wrap" id="singleViewWrap" style="width: 620px;">
      <img id="mainPreviewImg" src="" alt="A4 Print Preview" />
      <div class="guide-overlay visible" id="guideOverlay">
        <div class="guide-center-x"></div>
        <div class="guide-center-y"></div>
        <div class="guide-safe-box"></div>
        <div class="guide-label">SAFE AREA: 645×890 px (CENTER X=397, Y=561.5)</div>
      </div>
    </div>

    <!-- Side-by-Side Compare View -->
    <div class="compare-grid" id="compareGrid">
      <div class="cmp-col">
        <div class="cmp-head">
          <span id="cmpLeftTitle">ชุดที่ ๑: Executive Summary</span>
          <span class="cmp-badge exec">EXECUTIVE (7 แผ่น)</span>
        </div>
        <div class="cmp-frame">
          <img id="cmpLeftImg" src="" alt="Executive Sheet" />
          <div class="guide-overlay visible cmp-guide">
            <div class="guide-center-x"></div><div class="guide-center-y"></div><div class="guide-safe-box"></div>
          </div>
        </div>
      </div>
      <div class="cmp-col">
        <div class="cmp-head">
          <span id="cmpRightTitle">ชุดที่ ๒: Deep-Dive Explainer Blueprint</span>
          <span class="cmp-badge exp">DEEP-DIVE EXPLAINER (9 แผ่น)</span>
        </div>
        <div class="cmp-frame">
          <img id="cmpRightImg" src="" alt="Explainer Sheet" />
          <div class="guide-overlay visible cmp-guide">
            <div class="guide-center-x"></div><div class="guide-center-y"></div><div class="guide-safe-box"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- Gallery View -->
    <div class="gallery-grid" id="galleryGrid"></div>
  </div>

  <script>
    const EXEC_PAGES = {exec_json};
    const EXP_PAGES = {exp_json};
    // Mapping compare pairs (9 slots; Agent 6 maps to 6A, 6B, 6C)
    const CMP_PAIRS = [
      {{ label: "01. SSOT Stream", left: 0, right: 0 }},
      {{ label: "02. Agent 1: คลังบุคคล", left: 1, right: 1 }},
      {{ label: "03. Agent 2: ผังเงิน 4 เลน", left: 2, right: 2 }},
      {{ label: "04. Agent 3: นิติภาษา", left: 3, right: 3 }},
      {{ label: "05. Agent 4: สำนวนฟ้อง", left: 4, right: 4 }},
      {{ label: "06. Agent 5: ไทม์ไลน์ 11 มิติ", left: 5, right: 5 }},
      {{ label: "07. Agent 6 vs 6A (Simulator & Flip)", left: 6, right: 6 }},
      {{ label: "08. Agent 6 vs 6B (Heatmap & Defense-Buster)", left: 6, right: 7 }},
      {{ label: "09. Agent 6 vs 6C (Exhibits & Task 4–9)", left: 6, right: 8 }}
    ];

    let activeDeck = 'explainer'; // 'explainer' | 'executive' | 'compare'
    let viewMode = 'single';      // 'single' | 'gallery'
    let currentIdx = 0;
    let guidesOn = true;

    function getDeckPages() {{
      return activeDeck === 'executive' ? EXEC_PAGES : EXP_PAGES;
    }}

    function renderNavBar() {{
      const bar = document.getElementById('pageNavBar');
      bar.innerHTML = '';
      if (activeDeck === 'compare') {{
        CMP_PAIRS.forEach((p, idx) => {{
          const btn = document.createElement('button');
          btn.className = 'nav-btn' + (idx === currentIdx ? ' active' : '');
          btn.innerText = p.label;
          btn.onclick = () => selectPage(idx);
          bar.appendChild(btn);
        }});
      }} else {{
        const list = getDeckPages();
        list.forEach((p, idx) => {{
          const btn = document.createElement('button');
          btn.className = 'nav-btn' + (idx === currentIdx ? ' active' + (activeDeck === 'executive' ? ' gold-mode' : '') : '');
          btn.innerText = `${{String(idx+1).padStart(2,'0')}}. ${{p.icon}} ${{p.label}}`;
          btn.onclick = () => selectPage(idx);
          bar.appendChild(btn);
        }});
      }}
    }}

    function renderGallery() {{
      const grid = document.getElementById('galleryGrid');
      grid.innerHTML = '';
      const list = getDeckPages();
      list.forEach((p, idx) => {{
        const card = document.createElement('div');
        card.className = 'gallery-card';
        card.onclick = () => {{ selectPage(idx); setViewMode('single'); }};
        card.innerHTML = `
          <div class="g-thumb-wrap">
            <img src="${{p.folder}}/${{p.filename}}" alt="${{p.title}}" />
            <div class="safe-overlay-mini"></div>
          </div>
          <div class="g-meta">
            <div class="g-title">${{String(idx+1).padStart(2,'0')}}. ${{p.icon}} ${{p.label}}</div>
            <div class="g-sub">${{p.filename}} • ${{p.kb.toFixed(0)}} KB</div>
          </div>
        `;
        grid.appendChild(card);
      }});
    }}

    function selectPage(idx) {{
      currentIdx = idx;
      renderNavBar();
      if (activeDeck === 'compare') {{
        const pair = CMP_PAIRS[idx] || CMP_PAIRS[0];
        const L = EXEC_PAGES[pair.left];
        const R = EXP_PAGES[pair.right];
        document.getElementById('cmpLeftTitle').innerText = `${{L.icon}} ${{L.label}} (${{L.filename}})`;
        document.getElementById('cmpRightTitle').innerText = `${{R.icon}} ${{R.label}} (${{R.filename}})`;
        document.getElementById('cmpLeftImg').src = `${{L.folder}}/${{L.filename}}`;
        document.getElementById('cmpRightImg').src = `${{R.folder}}/${{R.filename}}`;
        document.getElementById('infoTitle').innerHTML = `<strong>⚖️ เทียบเคียง: ${{pair.label}}</strong>`;
        document.getElementById('infoFile').innerText = `${{L.filename}}  vs  ${{R.filename}}`;
        document.getElementById('btnDownloadPng').href = `${{R.folder}}/${{R.filename}}`;
        document.getElementById('btnDownloadPng').setAttribute('download', R.filename);
      }} else {{
        const list = getDeckPages();
        const p = list[idx] || list[0];
        document.getElementById('mainPreviewImg').src = `${{p.folder}}/${{p.filename}}`;
        document.getElementById('infoTitle').innerHTML = `<strong>${{String(idx+1).padStart(2,'0')}}. ${{p.icon}} ${{p.title}}</strong>`;
        document.getElementById('infoFile').innerText = `${{p.filename}} (${{p.kb.toFixed(0)}} KB)`;
        document.getElementById('btnDownloadPng').href = `${{p.folder}}/${{p.filename}}`;
        document.getElementById('btnDownloadPng').setAttribute('download', p.filename);
      }}
    }}

    function updateStageVisibility() {{
      const isCmp = (activeDeck === 'compare');
      const isGal = (!isCmp && viewMode === 'gallery');
      document.getElementById('singleViewWrap').style.display = (!isCmp && !isGal) ? 'block' : 'none';
      document.getElementById('compareGrid').classList.toggle('active', isCmp);
      document.getElementById('galleryGrid').classList.toggle('active', isGal);
      document.getElementById('infoStrip').style.display = isGal ? 'none' : 'flex';

      document.getElementById('btnViewSingle').classList.toggle('active', !isGal);
      document.getElementById('btnViewGallery').classList.toggle('active', isGal);
    }}

    function switchDeck(deck) {{
      activeDeck = deck;
      currentIdx = 0;
      document.getElementById('deckExpBtn').className = 'deck-btn' + (deck === 'explainer' ? ' active-exp' : '');
      document.getElementById('deckExecBtn').className = 'deck-btn' + (deck === 'executive' ? ' active-exec' : '');
      document.getElementById('deckCmpBtn').className = 'deck-btn' + (deck === 'compare' ? ' active-cmp' : '');
      if (deck !== 'compare') renderGallery();
      selectPage(0);
      updateStageVisibility();
    }}

    function setViewMode(mode) {{
      if (activeDeck === 'compare') {{
        switchDeck('explainer');
      }}
      viewMode = mode;
      updateStageVisibility();
    }}

    function toggleGuides() {{
      guidesOn = !guidesOn;
      document.getElementById('guideOverlay').classList.toggle('visible', guidesOn);
      document.querySelectorAll('.cmp-guide').forEach(el => el.classList.toggle('visible', guidesOn));
      document.getElementById('btnToggleGuides').classList.toggle('active', guidesOn);
    }}

    function setZoom(pxWidth) {{
      if (activeDeck === 'compare') switchDeck('explainer');
      viewMode = 'single';
      updateStageVisibility();
      document.getElementById('singleViewWrap').style.width = pxWidth + 'px';
    }}

    // Init on Deep-Dive Explainer Deck
    switchDeck('explainer');
  </script>
</body>
</html>
"""
    PREVIEW_HTML.write_text(html, encoding="utf-8")


def main():
    browser = find_browser()
    print(f"[INFO] Rendering 9 Deep-Dive Explainer Blueprints via: {browser}")
    total = len(SHEETS)
    rendered = []

    for idx, sheet in enumerate(SHEETS, start=1):
        html_path = HTML_TMP_DIR / sheet["filename"].replace(".png", ".html")
        png_path = EXP_DIR / sheet["filename"]

        html_content = render_blueprint_sheet(idx, total, sheet)
        html_path.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            "--window-size=794,1123",
            f"--screenshot={str(png_path)}",
            html_path.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not png_path.exists():
            print(f"[ERROR] Failed rendering {sheet['filename']}: {res.stderr}")
            sys.exit(1)

        kb = png_path.stat().st_size / 1024.0
        print(f"[OK] Rendered {sheet['filename']} ({kb:.1f} KB)")
        rendered.append({
            "filename": sheet["filename"],
            "label": sheet["label"],
            "title": sheet["title"],
            "icon": sheet["icon"],
            "kb": kb,
        })

    build_unified_preview_studio(rendered)
    print(f"[DONE] Unified Live Preview Studio updated: {PREVIEW_HTML}")


if __name__ == "__main__":
    main()
