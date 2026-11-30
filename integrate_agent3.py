# -*- coding: utf-8 -*-
import os

a3_path = 'EDOK_NUI/CHAT_FORENSIC_VECTOR_EXPLORER.html'
with open(a3_path, 'r', encoding='utf-8') as f:
    a3_content = f.read()

a3_content = a3_content.replace('\r\n', '\n')

# 1. Update centered tabs
target_tabs = """  <!-- CENTERED TABS FOR PAGE 3 -->
  <div class="tabs-bar">
    <button class="tab-btn active" id="tabP3Matrix" onclick="switchP3Tab('matrix')">🕸️ แถบผังความเชื่อมโยงบุคคลและความสัมพันธ์แห่งคดี</button>
    <button class="tab-btn" id="tabP3Incidents" onclick="switchP3Tab('incidents')">📑 แถบแฟ้มชุดเหตุการณ์พยานหลักฐานแบบร้อยเรียงสมบูรณ์</button>
  </div>"""

replacement_tabs = """  <!-- CENTERED TABS FOR PAGE 3 -->
  <div class="tabs-bar">
    <button class="tab-btn active" id="tabP3Matrix" onclick="switchP3Tab('matrix')">🕸️ แถบผังความเชื่อมโยงบุคคลและความสัมพันธ์แห่งคดี</button>
    <button class="tab-btn" id="tabP3Incidents" onclick="switchP3Tab('incidents')">📑 แถบแฟ้มชุดเหตุการณ์พยานหลักฐานแบบร้อยเรียงสมบูรณ์</button>
    <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?count=4" class="tab-btn" style="border: 1.5px solid #38bdf8; color: #38bdf8; background: rgba(56, 189, 248, 0.15); box-shadow: 0 0 10px rgba(56, 189, 248, 0.25);">
      🌟 สปอตไลต์สลิปประเด็นเด่น (Incident Spotlight ๓๐ กรรม &amp; น้ำหอมแตก)
    </a>
  </div>"""

if target_tabs in a3_content:
    a3_content = a3_content.replace(target_tabs, replacement_tabs)
    print("Agent 3 tabs updated successfully!")
else:
    print("Warning: target_tabs not found in Agent 3")

# 2. Add spotlight button in smoking gun cards
target_smoking_btn = """                  <button class="btn-ctrl" onclick="openLightbox('${sg.cropped_img}', '${sg.full_scroll}', '${sg.title}')" style="font-size:12px; padding:4px 10px;">🔍 ดูหลักฐาน 300 DPI Vector (Lossless)</button>
                </div>"""

replacement_smoking_btn = """                  <button class="btn-ctrl" onclick="openLightbox('${sg.cropped_img}', '${sg.full_scroll}', '${sg.title}')" style="font-size:12px; padding:4px 10px;">🔍 ดูหลักฐาน 300 DPI Vector (Lossless)</button>
                  <a href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?count=${sg.id === 'SG-05' ? 4 : (sg.id === 'SG-01' ? 29 : (sg.id === 'SG-02' ? 27 : 4))}" class="btn-ctrl" style="font-size:12px; padding:4px 10px; background:rgba(56,189,248,0.2); border-color:#38bdf8; color:#38bdf8; text-decoration:none;">🌟 สปอตไลต์สลิป &amp; ซักค้าน ➔</a>
                </div>"""

if target_smoking_btn in a3_content:
    a3_content = a3_content.replace(target_smoking_btn, replacement_smoking_btn)
    print("Agent 3 smoking gun cards button added successfully!")
else:
    print("Warning: target_smoking_btn not found in Agent 3")

with open(a3_path, 'w', encoding='utf-8') as f:
    f.write(a3_content)

with open('clone_3333/EDOK_NUI/CHAT_FORENSIC_VECTOR_EXPLORER.html', 'w', encoding='utf-8') as f:
    f.write(a3_content)

print("Agent 3 integration completed!")
