# -*- coding: utf-8 -*-
import os

a6_path = 'EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html'
with open(a6_path, 'r', encoding='utf-8') as f:
    a6_content = f.read()

a6_content = a6_content.replace('\r\n', '\n')

# 1. Add 7th tab button in boss-tabs
target_boss_tabs = """        <button class="btab-btn" onclick="switchBossTab('task4', this)" id="btnTabTask4">
          <span class="btab-main">🛡️ ๖. 6-Agent Deep Forensic</span>
          <span class="btab-sub">[WORKFLOW LOCKED] ๖ มิติ</span>
        </button>
      </div>"""

replacement_boss_tabs = """        <button class="btab-btn" onclick="switchBossTab('task4', this)" id="btnTabTask4">
          <span class="btab-main">🛡️ ๖. 6-Agent Deep Forensic</span>
          <span class="btab-sub">[WORKFLOW LOCKED] ๖ มิติ</span>
        </button>
        <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html" class="btab-btn" style="border-color:#38bdf8; background:rgba(56,189,248,0.12); text-decoration:none;">
          <span class="btab-main" style="color:#38bdf8;">🎛️ ๗. Dual-Buffer &amp; Spotlight</span>
          <span class="btab-sub" style="color:#93c5fd;">สลิป ๒ ระบบ &amp; ๓๐ ประเด็น</span>
        </a>
      </div>"""

if target_boss_tabs in a6_content:
    a6_content = a6_content.replace(target_boss_tabs, replacement_boss_tabs)
    print("Agent 6 boss tabs updated successfully!")
else:
    print("Warning: target_boss_tabs not found in Agent 6")

# 2. Add Incident Spotlight Companion Box inside Boss Tab 1 (Simulator)
target_sim_dialogue = """        <!-- Interactive Dialogue Simulation -->
        <div class="court-dialogue-box">"""

replacement_sim_dialogue = """        <!-- INCIDENT SPOTLIGHT LIVE COMPANION -->
        <div style="background: linear-gradient(135deg, rgba(2, 132, 199, 0.15) 0%, rgba(15, 23, 42, 0.95) 100%); border: 1.5px solid #38bdf8; border-radius: 12px; padding: 16px 20px; margin: 18px 0; box-shadow: 0 0 20px rgba(56, 189, 248, 0.2); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px;">
          <div style="display:flex; align-items:center; gap:16px;">
            <div style="width:58px; height:58px; border-radius:8px; overflow:hidden; background:#000; border:1px solid #38bdf8; flex-shrink:0; display:flex; align-items:center; justify-content:center;">
              <img src="A4_EVIDENCE_ASSETS/ctx_count_04_p2.png" style="max-width:100%; max-height:100%; object-fit:contain;" alt="Slip Thumb" onerror="this.src='A4_EVIDENCE_ASSETS/count_04.jpg'">
            </div>
            <div>
              <div style="font-size:11.5px; font-weight:800; color:#fbbf24; font-family:'JetBrains Mono', monospace; text-transform:uppercase; letter-spacing:0.5px;">
                🌟 INCIDENT SPOTLIGHT • สปอตไลต์สลิป &amp; พยานหลักฐานมัดตัว (กรรมที่ ๔)
              </div>
              <div style="font-size:16px; font-weight:800; color:#fff; margin-top:2px;">
                อ้างเดินชนน้ำหอมแตก 2,000 บาท (23 ม.ค. 68) • ธนาคารกรุงศรีอยุธยา XXX-X-XX385-0
              </div>
              <div style="font-size:12.5px; color:#cbd5e1; margin-top:2px;">
                บับเบิ้ลแชทจริง: <span style="color:#38bdf8;">"ค่าน้ำหอม 2000 ที่ไปเดินชนเค้าแตก แล้วเรื่องถึง สนง."</span> | พิสูจน์เท็จ 100%
              </div>
            </div>
          </div>
          <div style="display:flex; gap:8px;">
            <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?count=4" class="t-btn" style="background:#0284c7; color:#fff; border-color:#38bdf8; font-size:13px; padding:8px 16px; text-decoration:none; border-radius:6px; font-weight:700; display:inline-flex; align-items:center; gap:6px;">
              🔍 ตรวจสลิปประเด็นนี้ในสตูดิโอ ➔
            </a>
          </div>
        </div>

        <!-- Interactive Dialogue Simulation -->
        <div class="court-dialogue-box">"""

if target_sim_dialogue in a6_content:
    a6_content = a6_content.replace(target_sim_dialogue, replacement_sim_dialogue)
    print("Agent 6 simulator dialogue updated successfully!")
else:
    print("Warning: target_sim_dialogue not found in Agent 6")

with open(a6_path, 'w', encoding='utf-8') as f:
    f.write(a6_content)

with open('clone_3333/EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html', 'w', encoding='utf-8') as f:
    f.write(a6_content)

print("Agent 6 integration completed!")
