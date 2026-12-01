# -*- coding: utf-8 -*-
"""Sync verified Count 11 (NODE_436 + IMG_9098) into Exhibit JSON, Agent 6, and COUNT_11_RESPONSIVE.html."""
import json
import re

# 1. Update EXHIBIT_GENERATOR_DATA.json
ex_path = "EDOK_NUI/EXHIBIT_GENERATOR_DATA.json"
with open(ex_path, "r", encoding="utf-8") as f:
    exhibits = json.load(f)

for ex in exhibits:
    if ex.get("exhibit_no") == "จ.11":
        ex["count_title"] = "กรรมที่ ๑๑ (ขอยืม 4,100 บาท อ้างไถ่แหวนร้านทองชั่วคราว)"
        ex["datetime"] = "04 ก.พ. 2568 เวลา 16:26 - 16:29 น."
        ex["original_ref"] = "LINE_capture_800253657.471656.jpg (NODE_436) + สลิป IMG_9098.PNG"

with open(ex_path, "w", encoding="utf-8") as f:
    json.dump(exhibits, f, ensure_ascii=False, indent=2)
print("Updated EXHIBIT_GENERATOR_DATA.json (จ.11)")

# 2. Update AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html (Count 11 row)
a6_path = "EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html"
with open(a6_path, "r", encoding="utf-8") as f:
    a6 = f.read()

old_a6_block = """        <td>
          <strong>กรรมที่ ๑๑</strong>: กรรมที่ ๑๑ (ขอยืมระยะสั้น 4,100 บาท)
          <div style="font-size:12px; color:#64748b; margin-top:2px;">
            ไฟล์อ้างอิง: แคปหน้า Ori/LINE_capture_800253553.588898.jpg • แผ่นศาลหน้าที่ 11
          </div>
        </td>
        <td><span style="color:#38bdf8; font-weight:600;">นางสาว จิณห์นิภา ปราสาทเขตต์การ</span></td>
        <td><span style="color:#22c55e; font-weight:700; font-family:monospace;">4,100.00 บาท</span></td>
        <td><span style="font-size:12.5px; color:#94a3b8;">เวลา ๑๙:๔๖ น.</span></td>"""

new_a6_block = """        <td>
          <strong>กรรมที่ ๑๑</strong>: กรรมที่ ๑๑ (ขอยืม 4,100 บาท อ้างไถ่แหวนร้านทองชั่วคราว)
          <div style="font-size:12px; color:#64748b; margin-top:2px;">
            ไฟล์อ้างอิง: LINE_capture_800253657.471656.jpg (NODE_436) + สลิป IMG_9098.PNG • แผ่นศาลหน้าที่ 11
          </div>
        </td>
        <td><span style="color:#38bdf8; font-weight:600;">นางสาว จิณห์นิภา ปราสาทเขตต์การ</span></td>
        <td><span style="color:#22c55e; font-weight:700; font-family:monospace;">4,100.00 บาท</span></td>
        <td><span style="font-size:12.5px; color:#94a3b8;">04 ก.พ. 2568 เวลา 16:26 - 16:29 น.</span></td>"""

if old_a6_block in a6:
    a6 = a6.replace(old_a6_block, new_a6_block, 1)
    with open(a6_path, "w", encoding="utf-8") as f:
        f.write(a6)
    print("Updated AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html (จ.11)")
else:
    print("Warning: old_a6_block not found in Agent 6")

# 3. Update EDOK_NUI/VECTOR_EVIDENCE/COUNT_11_RESPONSIVE.html
c11_path = "EDOK_NUI/VECTOR_EVIDENCE/COUNT_11_RESPONSIVE.html"
with open(c11_path, "r", encoding="utf-8") as f:
    c11 = f.read()

c11 = c11.replace(
    "แคปหน้า Ori/LINE_capture_800253553.588898.jpg",
    "LINE_capture_800253657.471656.jpg (NODE_436) + สลิป IMG_9098.PNG",
)
c11 = c11.replace(
    '"ขอยืม 4100 เดี๋ยวโอนคืนให้เลย"',
    '"ตัวมีเงินใน บ.ถึง 4100 ปะ ยืมแปปนึง เดี๋ยวเค้าจะไถ่แหวนแปปนึง... ยืมแปปเดียว ไม่ถึง ชม."',
)
c11 = c11.replace(
    "../A4_EVIDENCE_ASSETS/count_11.jpg",
    "../A4_EVIDENCE_ASSETS/ctx_count_11_verified.jpg",
)
# Replace the old wrong base64 png inside viewFocusCrop_11 with verified slip + chat pair
c11 = re.sub(
    r'<img src="data:image/png;base64,[^"]+"([^>]*)>',
    '<div style="display:grid; grid-template-columns:1fr 1fr; gap:12px; align-items:start;">'
    '<img src="../A4_EVIDENCE_ASSETS/ctx_count_11_verified.jpg" style="max-width:100%; border-radius:6px;" alt="แชทขอยืม 4,100 บาท (NODE_436)">'
    '<img src="../A4_EVIDENCE_ASSETS/slip_count_11_4100.webp" style="max-width:100%; border-radius:6px;" alt="สลิปกรุงไทย 4,100.00 บาท (IMG_9098)">'
    '</div>',
    c11,
    count=1,
)

with open(c11_path, "w", encoding="utf-8") as f:
    f.write(c11)
print("Updated EDOK_NUI/VECTOR_EVIDENCE/COUNT_11_RESPONSIVE.html")
