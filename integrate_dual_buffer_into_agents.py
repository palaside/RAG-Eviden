# -*- coding: utf-8 -*-
import os

# 1. Update Agent 2: BENEFICIARY_NETWORK_DASHBOARD.html
a2_path = 'EDOK_NUI/BENEFICIARY_NETWORK_DASHBOARD.html'
with open(a2_path, 'r', encoding='utf-8') as f:
    a2_content = f.read()

# Update tabs in Agent 2
target_tabs = """    <!-- CENTERED TABS FOR AGENT 1 & 2 -->
    <div class="tabs-bar">
      <a href="TARGET_FOCUS_SELECTOR.html" class="tab-btn">🎯 Agent 1: คลังสารบบรายชื่อบุคคล</a>
      <a href="BENEFICIARY_NETWORK_DASHBOARD.html" class="tab-btn active">🕸️ Agent 2: สารบบบัญชีผู้รับโอนเงิน</a>
    </div>"""

replacement_tabs = """    <!-- CENTERED TABS FOR AGENT 1 & 2 -->
    <div class="tabs-bar">
      <a href="TARGET_FOCUS_SELECTOR.html" class="tab-btn">🎯 Agent 1: คลังสารบบรายชื่อบุคคล</a>
      <a href="BENEFICIARY_NETWORK_DASHBOARD.html" class="tab-btn active">🕸️ Agent 2: สารบบบัญชีผู้รับโอนเงิน</a>
      <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html" class="tab-btn" style="border: 1.5px solid #f59e0b; color: #fbbf24; background: rgba(245, 158, 11, 0.15); box-shadow: 0 0 10px rgba(245, 158, 11, 0.2);">
        🎛️ บัฟเฟอร์สลิป ๒ ระบบ (Dual-Mode Buffer: 212 สลิป)
      </a>
    </div>"""

# Update titlebar buttons
target_titlebar = """      <div>
        <span style="font-size: 12.5px; color: #94a3b8;">สกัดเส้นทางการเงิน ๖ ช่องข้อมูล ปลอดข้อมูลบุคคลอื่น ๑๐๐%</span>
      </div>"""

replacement_titlebar = """      <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
        <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?mode=1" class="btn-action" style="background:#b45309; border-color:#f59e0b; color:#fff; font-size:13px; padding:6px 12px;">
          🔴 สลิปนอกแชท ๒๑๒ ฉบับ (กู้สิทธิ์)
        </a>
        <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?mode=2" class="btn-action" style="background:#0284c7; border-color:#38bdf8; color:#fff; font-size:13px; padding:6px 12px;">
          🟢 สลิปในแชท ๓๐ กรรม
        </a>
      </div>"""

# Insert Hero Banner right above Section 1
banner_html = """  <main class="container">
    <!-- DUAL-MODE SLIP STAGING BUFFER HERO BANNER (AGENT 2 INTAKE & STAGING) -->
    <section class="section-card" style="background: linear-gradient(135deg, rgba(15, 23, 42, 0.96) 0%, rgba(30, 25, 10, 0.7) 50%, rgba(15, 23, 42, 0.96) 100%); border: 2px solid #f59e0b; box-shadow: 0 0 25px rgba(245, 158, 11, 0.2);">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px; border-bottom: 1px solid rgba(245, 158, 11, 0.3); padding-bottom:14px; margin-bottom:14px;">
        <div>
          <div style="font-size:12px; font-weight:800; color:#fbbf24; letter-spacing:1px; font-family:'JetBrains Mono', monospace;">
            🎛️ DUAL-MODE STAGING BUFFER ENGINE (จุดรับสลิป &amp; กู้สิทธิ์ลูกความ)
          </div>
          <div style="font-size:20px; font-weight:800; color:#fff; margin-top:2px;">
            ระบบบริหารจัดการสลิป ๒ โหมด: แยกสลิปในแชท ๓๐ กรรม vs สลิปนอกแชท ๒๑๒ ฉบับ
          </div>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
          <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html" class="btn-action" style="background:#0284c7; color:#fff; border-color:#38bdf8; font-size:14px; padding:8px 18px;">
            🔍 เปิดสตูดิโอสลิปเต็มจอ (Full-Screen Studio) ➔
          </a>
        </div>
      </div>
      <div style="display:grid; grid-template-columns: 1fr 1fr; gap:16px;">
        <div style="background:rgba(2, 132, 199, 0.1); border:1.5px solid #0284c7; border-radius:8px; padding:14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <span style="font-weight:700; color:#38bdf8; font-size:16px;">🟢 ระบบที่ ๒: สลิปที่ผูกกับเนื้อหา (๓๐ กรรมแห่งคดี)</span>
            <span style="background:#0284c7; color:#fff; font-size:12px; font-weight:800; padding:2px 8px; border-radius:4px;">30 กรรม</span>
          </div>
          <p style="font-size:13.5px; color:#cbd5e1; line-height:1.5;">
            สลิปที่แนบในแชทและมีบทสนทนาตรง เชื่อมโยงสู่สำนวนฟ้องอาญา ๒๖ กรรม (จำเลยที่ ๑) + ๔ กรรม (ผู้ร่วมกระทำผิด/บัญชีม้า) พร้อมสปอตไลต์จุดตายคดี เช่น อ้างเดินชนน้ำหอมแตก (กรรมที่ ๔)
          </p>
          <div style="margin-top:10px;">
            <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?mode=2&count=4" style="color:#38bdf8; font-size:13px; font-weight:700; text-decoration:none;">
              ➔ เปิดตรวจสลิป ๓๐ กรรม (เริ่มต้นที่ประเด็นเด่นน้ำหอมแตก)
            </a>
          </div>
        </div>
        <div style="background:rgba(245, 158, 11, 0.1); border:1.5px solid #f59e0b; border-radius:8px; padding:14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <span style="font-weight:700; color:#fbbf24; font-size:16px;">🔴 ระบบที่ ๑: สลิปที่ไม่เกี่ยวกับเนื้อหา (๒๑๒ ฉบับนอกแชท)</span>
            <span style="background:#b45309; color:#fff; font-size:12px; font-weight:800; padding:2px 8px; border-radius:4px;">212 สลิป</span>
          </div>
          <p style="font-size:13.5px; color:#cbd5e1; line-height:1.5;">
            รองรับสลิปทั้งหมดที่ลูกค้าโอนเงินจริงแต่ไม่ได้แปะในแชท ป้องกันลูกความเสียผลประโยชน์ ด้วยระบบจับคู่กรอบเวลาแชท (Time-Window Matcher ±30 นาที) เพื่อพลิกสิทธิ์กลับมาเป็นพยานมัดตัวจำเลย
          </p>
          <div style="margin-top:10px;">
            <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?mode=1" style="color:#fbbf24; font-size:13px; font-weight:700; text-decoration:none;">
              ➔ เข้าสู่คลังสลิป ๒๑๒ ฉบับเพื่อเริ่มกระบวนการกู้สิทธิ์ (Time-Window Matcher)
            </a>
          </div>
        </div>
      </div>
    </section>"""

target_main = '<main class="container">'

# Normalize line endings for replacement
a2_content = a2_content.replace('\r\n', '\n')
if target_tabs in a2_content:
    a2_content = a2_content.replace(target_tabs, replacement_tabs)
    print("Agent 2 tabs replaced successfully!")
else:
    print("Warning: target_tabs not found in Agent 2")

if target_titlebar in a2_content:
    a2_content = a2_content.replace(target_titlebar, replacement_titlebar)
    print("Agent 2 titlebar replaced successfully!")
else:
    print("Warning: target_titlebar not found in Agent 2")

if target_main in a2_content:
    a2_content = a2_content.replace(target_main, banner_html, 1)
    print("Agent 2 banner added successfully!")
else:
    print("Warning: target_main not found in Agent 2")

with open(a2_path, 'w', encoding='utf-8') as f:
    f.write(a2_content)

# Copy to clone_3333
with open('clone_3333/EDOK_NUI/BENEFICIARY_NETWORK_DASHBOARD.html', 'w', encoding='utf-8') as f:
    f.write(a2_content)

print("Agent 2 integration completed!")
