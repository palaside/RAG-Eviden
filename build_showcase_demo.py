#!/usr/bin/env python3
"""
Builds 100% PDPA-safe public showcase assets inside showcase_demo/ for /contract:
1. a4_canvas_sample.webp: Real Count-1 LINE capture mosaic-blurred (avatars + casual chat)
   with crystal-clear Smoking Gun quote + mock slip overlay using approved pseudonyms.
2. court_document_{starter,standard,forensic_pro}.html: Full 12-chapter (หมวด 0-12) Court Dossier samples.
3. individual_binder_sample.html: 1:1 Forensic Pro Individual Binder sample (DEF-01..04 + นัช กสิกรรม).
4. lawyer_mindmap_demo.html: Interactive Offline Zinc Accordion matching User Request #17 / Photo 3.
5. knowledge_sample.json: Clean MarkItDown (.md) + legal_triggers.json preview.

Zero real defendant names, zero real account numbers, zero real bank Refs, zero _REDACTED files.
"""

import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT_DIR, "showcase_demo")
SRC_CAPTURE = os.path.join(ROOT_DIR, "COMPATIBILITY_HANDOFF", "samples", "LINE_capture_800252756.687906.jpg")

PLAINTIFF = "นายณัฐชัย รักษาวงษ์"
PSEUDONYMS = [
    ("น.ส.จิณห์ เขตการ", "ตัวการหลัก (ผู้ต้องหาที่ ๑)", "26 กรรม", "183,300.00 บาท", "บัญชีหลัก: ธ.กรุงศรี (xxx-x-xx889-x) / ธ.ไทยพาณิชย์ (xxx-x-xx412-x)"),
    ("นางสาวปรี พลี", "ผู้ร่วมกระทำผิด / บัญชีรับโอน (พี่สาวคนสนิท)", "2 กรรม", "9,000.00 บาท", "บัญชีรับโอน: ธ.กสิกรไทย (xxx-x-xx301-x)"),
    ("น.ส.วัน เขตการ", "ผู้ร่วมกระทำผิด / เครือข่ายพี่น้อง", "1 กรรม", "ตามยอดสลิป", "บัญชีรับโอน: ธ.ออมสิน (xxx-x-xx514-x)"),
    ("น.ส.ทัศ เขตการ", "ผู้ร่วมกระทำผิด / เครือข่ายพี่น้อง", "1 กรรม", "ตามยอดสลิป", "พร้อมเพย์: 08x-xxx-x772"),
    ("ณัช กสิกรรม", "ผู้มีส่วนร่วมในการรับ–โยกเงิน", "ตรวจเทียบเส้นทาง", "ตามหลักฐานสลิป", "บัญชีปลายทางรอตรวจ Statement"),
]


def load_thai_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\tahomabd.ttf" if bold else r"C:\Windows\Fonts\tahoma.ttf",
        r"C:\Windows\Fonts\leelawdb.ttf" if bold else r"C:\Windows\Fonts\leelawad.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def mosaic_rect(img, box, block=13):
    x1, y1, x2, y2 = [max(0, int(v)) for v in box]
    x2 = min(img.width, x2)
    y2 = min(img.height, y2)
    if x2 <= x1 + 2 or y2 <= y1 + 2:
        return
    region = img.crop((x1, y1, x2, y2))
    rw = max(1, (x2 - x1) // block)
    rh = max(1, (y2 - y1) // block)
    small = region.resize((rw, rh), Image.Resampling.BILINEAR)
    pixelated = small.resize((x2 - x1, y2 - y1), Image.Resampling.NEAREST)
    img.paste(pixelated, (x1, y1))


def build_a4_canvas_demo():
    """Create 807x1115 px A4_CANVAS demo image from real LINE capture with PDPA mosaic + mock slip."""
    canvas = Image.new("RGB", (807, 1115), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    f_hdr_b = load_thai_font(15, bold=True)
    f_hdr = load_thai_font(13, bold=False)
    f_lbl_b = load_thai_font(14, bold=True)
    f_sm = load_thai_font(12, bold=False)
    f_slip_b = load_thai_font(16, bold=True)
    f_slip_amt = load_thai_font(22, bold=True)

    # ISO A4 Top Header (clean spacing, zero overlap)
    draw.rectangle((18, 14, 789, 54), fill=(15, 23, 42))
    draw.text((28, 25), "ตัวอย่าง A4_CANVAS 1:1 (Dicut_Chat) — กรรมที่ ๑ (จ.1) | คัดกรอง PDPA", fill=(255, 255, 255), font=f_hdr_b)
    draw.text((665, 26), "ISO/IEC 27037", fill=(125, 211, 252), font=f_hdr)

    # Left panel: Real chat slice (y=1700..2650 on 636x6274 source) mosaic-redacted except Smoking Gun (y=2332..2506)
    src = Image.open(SRC_CAPTURE).convert("RGB")
    slice_y1, slice_y2 = 1720, 2655
    chat_crop = src.crop((0, slice_y1, src.width, slice_y2)).copy()

    # Mosaic ALL non-issue lines above Smoking Gun (rel y: 0..610) & below (rel y: 786..last)
    sm_y1 = 2332 - slice_y1  # 612
    sm_y2 = 2506 - slice_y1  # 786
    mosaic_rect(chat_crop, (0, 0, chat_crop.width, sm_y1 - 4), block=12)
    mosaic_rect(chat_crop, (0, sm_y2 + 4, chat_crop.width, chat_crop.height), block=12)
    # Mosaic profile avatar even on the Smoking Gun row (x=8..86)
    mosaic_rect(chat_crop, (8, sm_y1 - 4, 86, sm_y2 + 4), block=11)

    # Scale cleanly into left column (width=428 px, height<=920 px) preserving aspect ratio
    target_w = 428
    scale = target_w / chat_crop.width
    target_h = int(chat_crop.height * scale)
    if target_h > 920:
        scale = 920 / chat_crop.height
        target_w = int(chat_crop.width * scale)
        target_h = 920
    chat_scaled = chat_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)

    cx, cy = 22, 84
    draw.text((cx, 63), "ภาพแชทต้นฉบับ 1:1 (เบลอโมเสกข้อความทั่วไป/โปรไฟล์):", fill=(15, 23, 42), font=f_lbl_b)
    canvas.paste(chat_scaled, (cx, cy))
    draw.rectangle((cx, cy, cx + target_w, cy + target_h), outline=(100, 116, 139), width=2)

    # Highlight Smoking Gun box on scaled image
    hl_y1 = cy + int(sm_y1 * scale) - 2
    hl_y2 = cy + int(sm_y2 * scale) + 2
    draw.rectangle((cx + int(86 * scale), hl_y1, cx + target_w - 6, hl_y2), outline=(220, 38, 38), width=3)
    draw.rectangle((cx + 8, hl_y1 + 4, cx + int(84 * scale), hl_y1 + 26), fill=(15, 23, 42))
    draw.text((cx + 12, hl_y1 + 7), "PDPA", fill=(255, 255, 255), font=f_sm)

    # Callout tag for Smoking Gun (no missing emoji glyph)
    draw.rectangle((cx, cy + target_h + 10, cx + target_w, cy + target_h + 92), fill=(254, 242, 242), outline=(220, 38, 38), width=2)
    draw.text((cx + 10, cy + target_h + 16), "[!] จุดตาย (Smoking Gun — ไม่เบลอ):", fill=(185, 28, 28), font=f_lbl_b)
    draw.text((cx + 10, cy + target_h + 38), "“เค้าสั่งครีมไปไง เงินมันขาด 2000 แฟนเค้ามันไปในที่อับสัญญาณ", fill=(15, 23, 42), font=f_sm)
    draw.text((cx + 10, cy + target_h + 58), "โอนให้เค้าได้ก็ค่ำๆ แค่ทักไปยืมมัน ค่ำๆ คืนให้” (หลอกลวงให้โอนทันที)", fill=(15, 23, 42), font=f_sm)

    # Right panel: PDPA-safe Simulated Bank Transfer Slip + Dicut Pipeline Badge
    rx = 468
    rw = 318
    draw.text((rx, 63), "สลิปประกอบแชท (จำลองชื่อกัน PDPA):", fill=(15, 23, 42), font=f_lbl_b)

    # Simulated Thai Bank Slip Card
    draw.rounded_rectangle((rx, 84, rx + rw, 540), radius=12, fill=(248, 250, 252), outline=(14, 165, 233), width=2)
    draw.rectangle((rx, 84, rx + rw, 134), fill=(2, 132, 199))
    draw.text((rx + 18, 97), "โอนเงินสำเร็จ (E-SLIP DEMO)", fill=(255, 255, 255), font=f_slip_b)

    draw.text((rx + 18, 148), "วันที่–เวลา: 23 ม.ค. 2568 • 14:05 น.", fill=(51, 65, 85), font=f_sm)
    draw.text((rx + 18, 174), "จำนวนเงินโอนจริง:", fill=(71, 85, 105), font=f_sm)
    draw.text((rx + 18, 195), "2,000.00 บาท", fill=(185, 28, 28), font=f_slip_amt)
    draw.line((rx + 16, 232, rx + rw - 16, 232), fill=(203, 213, 225), width=1)

    draw.text((rx + 18, 244), "จากบัญชี (ผู้ร้องเรียน — คงชื่อจริง):", fill=(100, 116, 139), font=f_sm)
    draw.text((rx + 18, 265), PLAINTIFF, fill=(15, 23, 42), font=f_slip_b)
    draw.text((rx + 18, 289), "ธ.กสิกรไทย • xxx-x-xx110-x (ปิดเพื่อ PDPA)", fill=(71, 85, 105), font=f_sm)

    draw.line((rx + 16, 316, rx + rw - 16, 316), fill=(203, 213, 225), width=1)

    draw.text((rx + 18, 328), "ไปยังบัญชี (ชื่อจำลองกัน PDPA):", fill=(100, 116, 139), font=f_sm)
    draw.text((rx + 18, 349), "น.ส.จิณห์ เขตการ", fill=(3, 105, 161), font=f_slip_b)
    draw.text((rx + 18, 373), "ธ.กรุงศรีอยุธยา • xxx-x-xx889-x (จำลอง)", fill=(71, 85, 105), font=f_sm)

    draw.line((rx + 16, 400, rx + rw - 16, 400), fill=(203, 213, 225), width=1)
    draw.text((rx + 18, 412), "เลขที่อ้างอิง: DEMO-REF-001 (ปิด Ref จริง)", fill=(51, 65, 85), font=f_sm)

    # Masked QR box
    draw.rectangle((rx + 98, 440, rx + 220, 524), fill=(30, 41, 59), outline=(148, 163, 184), width=1)
    draw.text((rx + 114, 466), "QR PROTECTED", fill=(226, 232, 240), font=f_sm)
    draw.text((rx + 125, 486), "(กัน PDPA)", fill=(148, 163, 184), font=f_sm)

    # Process & Hash metadata card under slip (no missing emoji boxes)
    draw.rounded_rectangle((rx, 558, rx + rw, 1002), radius=10, fill=(241, 245, 249), outline=(148, 163, 184), width=1)
    draw.text((rx + 14, 572), "[SSOT] ข้อมูลพิสูจน์พยานหลักฐาน:", fill=(15, 23, 42), font=f_lbl_b)
    info_lines = [
        "• หมายพยานศาล: จ.1 (กรรมที่ ๑)",
        "• ชุดแชท: V1_Set1_1-100 (1 ใน 609 หน้า A4)",
        "• Dicut_Chat Quiet Zone: ไม่ผ่ากลางข้อความ",
        "• คู่สนทนา: นายณัฐชัย <-> น.ส.จิณห์ เขตการ",
        "• คำสำคัญกฎหมาย: 'เงินมันขาด', 'ยืม', 'คืนให้'",
        "• ฐานความผิด: ป.อ. ม.341 + พ.ร.บ.คอมฯ ม.14(1)",
        "",
        "[PDPA] มาตรฐานความปลอดภัยชุดตัวอย่าง:",
        "1. เบลอโมเสกข้อความสนทนาทั่วไปทั้งหมด",
        "2. ปิดทึบรูปโปรไฟล์ / หัวแชท / QR / เลขบัญชี",
        "3. แทนที่ชื่อผู้รับโอนบนสลิปด้วยชื่อจำลอง",
        "4. คงไว้เฉพาะจุดตาย + คำพูดลวงคำต่อคำ",
        "   เพื่อให้ลูกค้าตรวจสอบคุณภาพจริงก่อนจ้าง",
    ]
    yy = 602
    for ln in info_lines:
        draw.text((rx + 14, yy), ln, fill=(30, 41, 59), font=f_sm)
        yy += 26

    # Footer
    draw.line((20, 1068, 787, 1068), fill=(148, 163, 184), width=1)
    draw.text((24, 1078), "DIGITAL EVIDENCE SUITE • ตัวอย่าง A4_CANVAS 1:1 (จำลองชื่อกัน PDPA)", fill=(71, 85, 105), font=f_sm)
    draw.text((645, 1078), "หน้าตัวอย่าง 1 / 2,630", fill=(15, 23, 42), font=f_lbl_b)

    out_webp = os.path.join(OUT_DIR, "a4_canvas_sample.webp")
    canvas.save(out_webp, "WEBP", quality=90)
    return out_webp


ALL_12_CHAPTERS = [
    ("หมวด 0", "แผนผังลำดับคดีสำหรับทนาย (Lawyer Case Mind Map Overview + HTML Offline)", "starter"),
    ("หมวด 1", "รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล (หน้าปกคดี + ยอดความเสียหายสุทธิ)", "starter"),
    ("หมวด 2", "สารบัญสืบค้นเร็ว — ธุรกรรมที่สอดคล้องกับ SOT (จ.1–จ.114 ค้นเจอใน 2 วิ)", "starter"),
    ("หมวด 3", "แฟ้มสำนวนสืบพยานและซักค้าน (สรุปข้อกฎหมายประกอบสำนวน)", "starter"),
    ("หมวด 4", "รายการธุรกรรม 2 หน้าคู่ ซ้าย–ขวา (ภาพสลิป+แชท เคียงคู่ประเด็นคำให้การ)", "starter"),
    ("หมวด 5", "ใบสรุปข้อมูลและเส้นทางการเงินที่ตรวจพบ (Executive Summary แยกผู้รับโอน)", "standard"),
    ("หมวด 6", "บัญชีคุมพยานหลักฐานดิจิทัล (Forensic Hash Manifest — SHA-256 ครบทุกไฟล์)", "standard"),
    ("หมวด 7", "[SSOT Stream] สายพานคัดกรองความซ้ำซ้อนและล็อกข้อมูลกลางคดี", "standard"),
    ("หมวด 8", "[Agent 1 & 2] คลังบุคคลเป้าหมาย + ผังเส้นทางการเงิน 4 เลน + ยอดสุทธิ Net Loss", "standard"),
    ("หมวด 9", "[Agent 3] นิติวิทยาศาสตร์ภาษา คำพูดลวงคำต่อคำ & จุดตาย (Smoking Gun)", "forensic_pro"),
    ("หมวด 10", "[Agent 4] แฟ้มฟ้องแยกรายบุคคล (Individual Dossiers 5 เล่ม) + หมายเรียก Statement + ปปง.", "forensic_pro"),
    ("หมวด 11", "[Agent 5] Pure Slip SOT (4 การ์ด 6 มิติ — Net Loss, Whale Index, Velocity, Tamper Guard)", "forensic_pro"),
    ("หมวด 12", "[Agent 6] Cross-Exam Simulator 4 จังหวะ + Flip แพ่งเป็นอาญา + ดัชนีพิรุธข้ามไฟล์ (.json/.md)", "forensic_pro"),
]


def pkg_rank(pkg_id):
    return {"starter": 1, "standard": 2, "forensic_pro": 3}[pkg_id]


def render_chapter_card(ch_idx, ch_no, ch_title, min_pkg, pkg_id, body_html, header_badge="", is_dark=True):
    rank = pkg_rank(pkg_id)
    req_rank = pkg_rank(min_pkg)
    unlocked = rank >= req_rank
    min_label = {"starter": "Starter (3,900 บ.)", "standard": "Standard (7,900 บ.)", "forensic_pro": "Forensic Pro (14,900 บ.)"}[min_pkg]
    pkg_label = {"starter": "STARTER", "standard": "STANDARD", "forensic_pro": "FORENSIC PRO"}[pkg_id]

    status_chip = (
        f"<span class='chip-ok'>✅ รวมในแพ็กเกจนี้</span>"
        if unlocked else
        f"<span class='chip-lock'>🔒 ปลดล็อกใน {min_label}</span>"
    )

    lock_banner = ""
    if not unlocked:
        lock_banner = f"""
      <div class="lock-overlay-bar">
        <div>
          <strong>🔒 หมวดนี้สงวนสิทธิ์สำหรับแพ็กเกจ {min_label} ขึ้นไป</strong>
          <div style="font-size:8.6pt;color:#78350f;margin-top:2px;">ตัวอย่างด้านล่างแสดงโครงสร้างเอกสารจริงที่ท่านจะได้รับทันทีเมื่ออัปเกรดเป็น {min_label}</div>
        </div>
        <a href="#toc-top" onclick="window.parent && window.parent.switchShowcasePackage && window.parent.switchShowcasePackage('{min_pkg}'); return false;" class="btn-upgrade-mini">⚡ ลองสลับดูมุมมอง {min_label}</a>
      </div>"""

    return f"""
  <section id="ch-{ch_idx}" class="a4-page {'ch-locked' if not unlocked else ''}">
    <div class="page-header">
      <div class="ph-left">{ch_no} — {ch_title}</div>
      <div class="ph-right">{status_chip}</div>
    </div>
    {lock_banner}
    <div class="ch-body-wrap {'dimmed-preview' if not unlocked else ''}">
      {body_html}
    </div>
    <div class="page-footer">
      <span>ตัวอย่างหน้าตาเอกสารจริง: {ch_no} ({pkg_label} • PDPA Protected — ใช้ชื่อจำลอง 5 ราย)</span>
      <span>{header_badge or ch_no} • <a href="#toc-top" style="color:#0284c7;text-decoration:none;font-weight:700;">↑ กลับสารบัญ</a></span>
    </div>
  </section>"""


def build_court_document_sample(pkg_id):
    rank = pkg_rank(pkg_id)
    pkg_title = {
        "starter": "Starter (คดีขนาดเล็ก • 3,900 บ.)",
        "standard": "Standard (สำนวนมาตรฐาน • 7,900 บ.)",
        "forensic_pro": "Forensic Pro (คดีใหญ่ / แยกฟ้องหลายราย • 14,900 บ.)",
    }[pkg_id]

    toc_rows = []
    nav_pills = ["<a href='#toc-top' class='nav-pill active'>📑 สารบัญรวม</a>"]
    for idx, (ch_no, ch_desc, min_pkg) in enumerate(ALL_12_CHAPTERS):
        unlocked = rank >= pkg_rank(min_pkg)
        req_lbl = {"starter": "Starter", "standard": "Standard", "forensic_pro": "Forensic Pro"}[min_pkg]
        badge = (
            "<span class='chip-ok'>✅ รวมในแพ็กเกจนี้</span>"
            if unlocked else
            f"<span class='chip-lock'>🔒 {req_lbl}</span>"
        )
        toc_rows.append(
            f"<tr class='toc-row' style='{'opacity:0.75;background:#fffbeb;' if not unlocked else ''}'>"
            f"<td style='font-weight:800;white-space:nowrap;'>{ch_no}</td>"
            f"<td>{ch_desc}</td>"
            f"<td style='text-align:center;white-space:nowrap;'>{badge}</td>"
            f"<td style='text-align:center;white-space:nowrap;'><a href='#ch-{idx}' class='btn-jump'>👁️ ดูหน้าตาเอกสาร</a></td>"
            f"</tr>"
        )
        nav_pills.append(
            f"<a href='#ch-{idx}' class='nav-pill {'pill-lock' if not unlocked else 'pill-ok'}'>"
            f"{'✓' if unlocked else '🔒'} {ch_no}</a>"
        )

    recipients_rows = "".join(
        f"<tr><td style='font-weight:700;'>{name}</td><td>{role}</td><td style='text-align:center;'>{cnt}</td><td style='text-align:right;font-weight:700;'>{amt}</td><td style='font-size:8.3pt;'>{acct}</td></tr>"
        for name, role, cnt, amt, acct in PSEUDONYMS
    )

    # ---- Individual 1:1 visual page bodies for ALL 13 chapters (หมวด 0 .. หมวด 12) ----
    ch0_body = f"""
      <div class="cover-box" style="background:#18181b;color:#f4f4f5;border-color:#3f3f46;">
        <div style="font-size:8.5pt;color:#7dd3fc;font-weight:800;">OFFLINE INTERACTIVE MIND MAP • แผนผังลำดับคดีสำหรับทนาย</div>
        <h2 style="margin:4px 0 6px 0;font-size:13pt;color:#fafafa;">LAWYER_CASE_MINDMAP.html (เปิดดูได้โดยไม่ใช้อินเทอร์เน็ต)</h2>
        <div style="font-size:9pt;color:#d4d4d8;">แยกไทม์ไลน์การคุย 2 ช่วงเวลา (3 โปรไฟล์ไลน์) + แยกบุคคลเป้าหมาย 5 รายชื่อ พร้อมปุ่มเปิดดูภาพแชท WebP A4 และสรุปคำฟ้องในคลิกเดียว</div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px;">
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">การคุยครั้งที่ 1 (V1–V3)</div><div style="font-weight:800;color:#fbbf24;">19 ม.ค.–20 พ.ย. 68</div><div style="font-size:8pt;color:#e4e4e7;">2,627 หน้า A4 • 114 กระทง</div></div>
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">การคุยครั้งที่ 2 (V4)</div><div style="font-weight:800;color:#fbbf24;">16 ธ.ค. 68 (วันเดียว)</div><div style="font-size:8pt;color:#e4e4e7;">รับสภาพหนี้ 700,000 บ.</div></div>
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">บุคคลเป้าหมาย (PDPA)</div><div style="font-weight:800;color:#34d399;">5 รายชื่อจำลอง</div><div style="font-size:8pt;color:#e4e4e7;">สุทธิ 577,653.00 บ.</div></div>
        </div>
      </div>"""

    ch1_body = f"""
      <div class="cover-box">
        <div class="cover-kicker">1. รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล • MASTER COURT BOOKLET</div>
        <h1 class="cover-h1">หนังสือรับรองความสมบูรณ์ &amp; รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล</h1>
        <div class="cover-sub"><strong>เลขเรื่องควบคุม:</strong> DE-DEMO-001 • <strong>ผู้แจ้งข้อมูล:</strong> {PLAINTIFF} • <strong>คู่กรณีหลัก (จำลอง):</strong> น.ส.จิณห์ เขตการ กับพวก</div>
        <table class="court-table">
          <tr><th style="width:32%;">ยอดความเสียหายสุทธิ (Net Loss)</th><td><strong style="color:#047857;font-size:11pt;">577,653.00 บาท</strong> (ยอดโอนรวม 610,063.00 บ. หักโอนคืน 32,410.00 บ.)</td></tr>
          <tr><th>ปริมาณหลักฐานที่จัดหน้าแล้ว</th><td>ภาพดิบ <strong>1,261 ไฟล์</strong> ➔ แปลงเป็น <strong>2,630 หน้า A4_CANVAS</strong> + สลิปยืนยัน <strong>จ.1–จ.114</strong></td></tr>
          <tr><th>ประมาณการหน้ากระดาษทั้งเล่ม</th><td>ชุดหลักฐานและคำรับรองมาตรฐานศาล (รองรับพิมพ์ A4 และเลขหน้าคู่ซ้าย–ขวา)</td></tr>
          <tr><th>คำรับรองมาตรฐาน ISO/IEC 27037</th><td>ไม่ได้ดัดแปลง แก้ไข เพิ่ม–ลบเนื้อหาจากต้นฉบับของผู้ว่าจ้าง ตรวจเทียบค่าแฮช SHA-256 ครบทุกไฟล์</td></tr>
        </table>
      </div>"""

    ch2_body = """
      <div style="font-size:9pt;color:#334155;margin-bottom:6px;">ตารางตรึงลายนิ้วมือดิจิทัล (SHA-256 Checksum) ของไฟล์ต้นฉบับทุกไฟล์ เพื่อพิสูจน์ในชั้นศาลว่าไฟล์หลักฐานไม่เคยถูกแก้ไขหลังส่งเข้าระบบ</div>
      <table class="court-table">
        <thead><tr><th style="width:42px;text-align:center;">ลำดับ</th><th>ชื่อไฟล์พยานหลักฐาน (ตัวอย่าง PDPA)</th><th style="width:76px;text-align:center;">หมวดหมู่</th><th style="width:74px;text-align:right;">ขนาด</th><th>SHA-256 Digital Fingerprint</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;">1</td><td><code>LINE_capture_demo_01.jpg</code></td><td style="text-align:center;">CHAT</td><td style="text-align:right;">412 KB</td><td style="font-family:monospace;font-size:8pt;">9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08</td></tr>
          <tr><td style="text-align:center;">2</td><td><code>SLIP_DEMO_01_2000THB.jpg</code></td><td style="text-align:center;">SLIP</td><td style="text-align:right;">186 KB</td><td style="font-family:monospace;font-size:8pt;">4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a</td></tr>
          <tr><td style="text-align:center;">3</td><td><code>LINE_capture_demo_02.jpg</code></td><td style="text-align:center;">CHAT</td><td style="text-align:right;">388 KB</td><td style="font-family:monospace;font-size:8pt;">e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855</td></tr>
          <tr><td style="text-align:center;">4</td><td><code>SLIP_DEMO_04_PERFUME_2000THB.jpg</code></td><td style="text-align:center;">SLIP</td><td style="text-align:right;">194 KB</td><td style="font-family:monospace;font-size:8pt;">ef2d127de37b942baad06145e54b0c619a1f22327b2ebbcfbec78f5564afe39d</td></tr>
        </tbody>
      </table>"""

    ch3_body = f"""
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:8px;">
        <div style="padding:8px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#065f46;font-weight:700;">ยอดความเสียหายสุทธิ</div><div style="font-size:13pt;font-weight:900;color:#047857;">฿577,653.00</div></div>
        <div style="padding:8px;background:#f0f9ff;border:1px solid #7dd3fc;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#075985;font-weight:700;">สลิปยืนยันเข้าบัญชี</div><div style="font-size:13pt;font-weight:900;color:#0369a1;">114 รายการ</div></div>
        <div style="padding:8px;background:#faf5ff;border:1px solid #d8b4fe;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#6b21a8;font-weight:700;">บัญชีผู้รับปลายทาง (จำลอง)</div><div style="font-size:13pt;font-weight:900;color:#7e22ce;">5 รายชื่อ</div></div>
      </div>
      <table class="court-table">
        <thead><tr><th>ผู้รับโอน (จำลอง PDPA)</th><th style="text-align:center;">จำนวนสลิป</th><th style="text-align:right;">ยอดเงินรวม</th><th>กลุ่มหมายพยานหลักฐาน</th></tr></thead>
        <tbody>
          <tr><td><strong>น.ส.จิณห์ เขตการ</strong> (ตัวการหลัก)</td><td style="text-align:center;">26+ รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">183,300.00+ บ.</td><td>จ.1–จ.26, สลิป Mode 1</td></tr>
          <tr><td><strong>นางสาวปรี พลี</strong> (บัญชีร่วม)</td><td style="text-align:center;">2 รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">9,000.00 บ.</td><td>จ.55, จ.58</td></tr>
          <tr><td><strong>น.ส.วัน เขตการ / น.ส.ทัศ เขตการ / ณัช กสิกรรม</strong></td><td style="text-align:center;">3 รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">ตามสลิปจริง</td><td>จ.71, จ.89, จ.104</td></tr>
        </tbody>
      </table>"""

    ch4_body = """
      <div style="font-size:9pt;color:#334155;margin-bottom:6px;">สารบัญคลิกข้ามไปตรวจสลิปและแชทแต่ละกระทงได้ใน 2 วินาที (แสดงตัวอย่าง 4 รายการแรกจากทั้งหมด จ.1–จ.114):</div>
      <table class="court-table">
        <thead><tr><th style="width:55px;text-align:center;">หมาย</th><th>วัน / เวลาโอน</th><th>ผู้รับโอน (จำลอง)</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลประกอบแชทที่ตรวจพบ</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.1</td><td>23 ม.ค. 68 • 14:05</td><td>น.ส.จิณห์ เขตการ</td><td style="text-align:right;font-weight:800;">2,000.00 บ.</td><td>อ้างสั่งครีมเงินขาด แฟนอยู่อับสัญญาณ ค่ำๆ คืน</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.2</td><td>24 ม.ค. 68 • 11:22</td><td>น.ส.จิณห์ เขตการ</td><td style="text-align:right;font-weight:800;">3,000.00 บ.</td><td>อ้างขอยืมหมุนเร่งด่วนแล้วไม่คืนตามกำหนด</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.4</td><td>23 ม.ค. 68 • 16:40</td><td>น.ส.จิณห์ เขตการ</td><td style="text-align:right;font-weight:800;">2,000.00 บ.</td><td>อ้างเดินชนน้ำหอมแตกใน สนง. ต้องจ่ายด่วน</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.55</td><td>14 ก.ค. 68 • 19:12</td><td>นางสาวปรี พลี</td><td style="text-align:right;font-weight:800;">4,500.00 บ.</td><td>สั่งโอนเข้าบัญชีพี่สาวคนสนิท (เครือข่ายรับโอน)</td></tr>
        </tbody>
      </table>"""

    laws_count = "2 ฐานหลัก (Starter)" if rank == 1 else "ครบ 9 ฐานความผิดอัตโนมัติ (อาญา + แพ่ง + ฟอกเงิน)"
    extra_laws_html = (
        """
        <tr><td><strong>๓. พ.ร.ก.บัญชีม้า / ป.อ. ม.๓๔๓ / ฟอกเงิน</strong></td><td>รับโอนหมุนเวียนหลายบัญชี (5 รายชื่อจำลอง) และฉ้อโกงเป็นปกติธุระเกิน 114 กระทง <span class="badge-inline">[Standard / Forensic Pro]</span></td></tr>
        <tr><td><strong>๔. พ.ร.ก.กู้ยืมเงินฯ &amp; ป.พ.พ. ม.๔๒๐, ๔๑๒</strong></td><td>เรียกดอกเบี้ย/ค่าเสียหายคืนเต็มจำนวน พร้อมขอหมายเรียก Statement &amp; ปปง.</td></tr>"""
        if rank >= 2 else
        """<tr><td colspan="2" style="background:#fffbeb;color:#92400e;"><em>* ในแพ็กเกจ Starter แสดงฐานกฎหมายหลัก 2–3 มาตรา • หากต้องการวิเคราะห์ครบทั้ง 9 ฐานกฎหมาย (บัญชีม้า/ฟอกเงิน/ฉ้อโกงปกติธุระ) เลือกแพ็กเกจ Standard ขึ้นไป</em></td></tr>"""
    )
    ch5_body = f"""
      <div style="font-size:9pt;margin-bottom:6px;"><strong>ขอบเขตข้อกฎหมายในแพ็กเกจนี้:</strong> <span style="color:#0369a1;font-weight:800;">{laws_count}</span> • รองรับการยื่นพยานอิเล็กทรอนิกส์ตาม ป.วิ.อ. ม.๒๒๖</div>
      <table class="court-table">
        <thead><tr><th style="width:34%;">ฐานความผิด / มาตรา</th><th>พฤติการณ์แห่งคดีที่ปรับเข้าข้อกฎหมาย</th></tr></thead>
        <tbody>
          <tr><td><strong>๑. ป.อ. ม.๓๔๑ &amp; ม.๙๑ (เรียงกระทง)</strong></td><td>แสดงข้อความอันเป็นเท็จ (ค่าครีม / น้ำหอมแตก / ปัญหาเร่งด่วน) ให้หลงเชื่อโอนเงินต่างกรรมต่างวาระ</td></tr>
          <tr><td><strong>๒. พ.ร.บ.คอมพิวเตอร์ฯ ม.๑๔(๑)</strong></td><td>นำเข้าสู่ระบบคอมพิวเตอร์ (LINE Chat) ซึ่งข้อมูลอันเป็นเท็จโดยทุจริต</td></tr>
          {extra_laws_html}
        </tbody>
      </table>"""

    ch6_body = f"""
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">แบบฟอร์มพิมพ์ <strong>2 หน้าคู่ (ซ้าย: ภาพหลักฐานสลิป+แชท 1:1 / ขวา: ประเด็นซักค้านคำต่อคำ)</strong> เพื่อให้ศาลและทนายเปิดอ่านเทียบกันได้ทันที:</div>
      <div style="display:grid;grid-template-columns:1fr 1.15fr;gap:10px;align-items:start;">
        <div style="border:1.5px solid #0f172a;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;font-size:8.8pt;border-bottom:1px solid #cbd5e1;padding-bottom:4px;margin-bottom:6px;">[หน้าซ้าย] หลักฐานภาพ จ.1 — น.ส.จิณห์ เขตการ (2,000 บ.)</div>
          <img src="/showcase_demo/a4_canvas_sample.webp" alt="A4 Spread Left" style="width:100%;border-radius:4px;border:1px solid #94a3b8;" />
        </div>
        <div style="border:1.5px solid #0f172a;border-radius:6px;padding:8px;background:#ffffff;font-size:8.6pt;line-height:1.45;">
          <div style="font-weight:800;font-size:8.8pt;border-bottom:1px solid #cbd5e1;padding-bottom:4px;margin-bottom:6px;">[หน้าขวา] คำให้การ &amp; ประเด็นซักค้าน กรรมที่ ๑ (จ.1)</div>
          <div><strong>ผู้โอน:</strong> {PLAINTIFF} ➔ <strong>ผู้รับ (จำลอง):</strong> น.ส.จิณห์ เขตการ</div>
          <div><strong>วันที่/ยอดเงิน:</strong> 23 ม.ค. 68 เวลา 14:05 น. • <strong style="color:#b91c1c;">2,000.00 บาท</strong> (DEMO-REF-001)</div>
          <div style="margin-top:6px;padding:6px;background:#fef2f2;border-left:3px solid #dc2626;">
            <strong>คำพูดลวงคำต่อคำ:</strong> “เค้าสั่งครีมไปไง เงินมันขาด2000 แฟนเค้ามันไปในที่อัปสัญญานโอนให้ เค้าได้ก็ค่ำๆ แค่ทักไปยืมมัน ค่ำๆ คืนให้”
          </div>
          <div style="margin-top:6px;"><strong>ประเด็นนำสืบ:</strong> แสร้งสร้างความจำเป็นเฉพาะหน้าหลอกให้โอนทันที แต่เมื่อถึงค่ำกลับบ่ายเบี่ยงไม่คืนเงิน ส่อเจตนาทุจริตมาแต่แรก</div>
        </div>
      </div>"""

    ch7_body = """
      <div style="padding:6px 8px;background:#f0f9ff;border:1px solid #bae6fd;border-radius:6px;font-size:8.8pt;margin-bottom:6px;">
        <strong>สถานะสายพาน SSOT:</strong> LOCKED &amp; VERIFIED • หั่นภาพแชทด้วย <code>Dicut_Chat</code> ขนาด <code>807×1115 px</code> (ไม่ผ่ากลางบับเบิ้ล 100%) • ตรวจจับสลิปซ้ำข้ามชุดอัตโนมัติ
      </div>
      <table class="court-table">
        <thead><tr><th style="width:34px;text-align:center;">#</th><th>ไฟล์ต้นฉบับ (ตัวอย่าง)</th><th style="text-align:center;">ประเภทที่จำแนก</th><th>Dicut_Chat Quiet Zone</th><th style="text-align:center;">Sort Gate</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;">1</td><td><code>V1_Set1_001.jpg</code> (ยาว 6,274 px)</td><td style="text-align:center;">TYPE_CHAT</td><td>หั่นได้ 6 หน้า A4 (ไม่ตัดกลางประโยค)</td><td style="text-align:center;color:#047857;font-weight:800;">PASS</td></tr>
          <tr><td style="text-align:center;">2</td><td><code>SLIP_DEMO_01.jpg</code></td><td style="text-align:center;">TYPE_SLIP_SOLO</td><td>จับคู่เวลา 14:05 น. เข้ากับแชท จ.1</td><td style="text-align:center;color:#047857;font-weight:800;">LOCKED</td></tr>
          <tr><td style="text-align:center;">3</td><td><code>SLIP_DUP_CHECK_99.jpg</code></td><td style="text-align:center;">DUPLICATE_DROP</td><td>ตรวจพบ SHA-256 / Ref ซ้ำ ➔ ตัดทิ้งกันนับยอดเบิ้ล</td><td style="text-align:center;color:#b45309;font-weight:800;">DEDUPED</td></tr>
        </tbody>
      </table>"""

    ch8_body = f"""
      <div style="font-size:8.8pt;margin-bottom:5px;"><strong>Agent 2 — ผังเส้นทางการเงิน 4 เลน (4-Lane Financial Flow):</strong></div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px;font-size:8.2pt;">
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 1: ต้นทาง</strong><br>{PLAINTIFF}</div>
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 2: พยานหลักฐาน</strong><br>2,630 หน้า A4 • 114 สลิป</div>
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 3: บัญชีรับโอน</strong><br>5 รายชื่อจำลอง (เครือข่าย)</div>
        <div style="padding:6px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:5px;"><strong style="color:#065f46;">Lane 4: สุทธิ Net Loss</strong><br><strong style="color:#047857;font-size:10pt;">฿577,653.00</strong></div>
      </div>
      <div style="font-size:8.8pt;margin-bottom:4px;"><strong>Agent 1 — ตารางคัดแยกบุคคลเป้าหมายและบัญชีเครือข่าย (จำลองชื่อกัน PDPA):</strong></div>
      <table class="court-table"><thead><tr><th>ชื่อ–นามสกุล (จำลอง)</th><th>บทบาทในคดี</th><th style="text-align:center;">กรรม</th><th style="text-align:right;">ยอดเงิน</th><th>บัญชี (จำลอง)</th></tr></thead><tbody>{recipients_rows}</tbody></table>"""

    ch9_body = """
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">[Agent 3] สกัดคำพูดลวงคำต่อคำ (Verbatim Quote) และชี้ “จุดตายหลักฐาน (Smoking Gun)” เพื่อมัดตัวผู้กระทำผิดทางอาญา:</div>
      <div class="smoking-card">
        <div style="font-weight:800;color:#991b1b;">[จ.1] ข้ออ้าง “ค่าครีม &amp; แฟนอับสัญญาณ” — 2,000.00 บาท (23 ม.ค. 68 • 14:05 น.)</div>
        <div style="margin:3px 0;font-style:italic;color:#1e293b;">“@ เค้าสั่งครีมไปไง เงินมันขาด2000 แฟนเค้ามันไปในที่อัปสัญญานโอนให้ เค้าได้ก็ค่ำๆ แค่ทักไปยืมมัน ค่ำๆ คืนให้”</div>
        <div><strong>จุดตาย Smoking Gun:</strong> อ้างข้อเท็จจริงเฉพาะหน้าที่ตรวจสอบไม่ได้ (แฟนอับสัญญาณ) + กำหนดเวลาคืนชัดเจน (“ค่ำๆ”) เพื่อจูงใจให้โอนทันที</div>
      </div>
      <div class="smoking-card" style="margin-top:6px;">
        <div style="font-weight:800;color:#991b1b;">[จ.4] ข้ออ้าง “เดินชนน้ำหอมแตกใน สนง.” — 2,000.00 บาท (23 ม.ค. 68 • 16:40 น.)</div>
        <div style="margin:3px 0;font-style:italic;color:#1e293b;">“ค่าน้ำหอม 2000 ที่ไปเดินชนเค้าแตก แล้วเรื่องถึง สนง. เค้าต้องเอาไปจ่ายเค้า ไม่งั้นมีปัญหา”</div>
        <div><strong>จุดตาย Smoking Gun:</strong> สร้างเรื่องวิกฤตฉับพลันภายในวันเดียวกับ จ.1 (ห่างเพียง 2 ชม.) เพื่อบีบให้ผู้เสียหายรีบโอนซ้ำ</div>
      </div>"""

    ch10_body = f"""
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">[Agent 4 — เฉพาะแพ็กเกจ Forensic Pro] สำนวนฟ้องร้องครบทั้ง ๔ แถบย่อย แยกเล่มรายบุคคลไม่ปะปนกัน:</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:8.5pt;">
        <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;color:#0f172a;margin-bottom:3px;">ก. แฟ้มฟ้องแยกบุคคล (5 เล่มจำลอง)</div>
          <div>1) <strong>น.ส.จิณห์ เขตการ:</strong> 26 กรรม (183,300 บ.) + สลิปนอกแชท</div>
          <div>2) <strong>นางสาวปรี พลี:</strong> 2 กรรม (9,000 บ.)</div>
          <div>3) <strong>น.ส.วัน เขตการ / น.ส.ทัศ เขตการ / ณัช กสิกรรม:</strong> แยกเล่มรับ–โยกเงินรายบัญชี</div>
        </div>
        <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;color:#0f172a;margin-bottom:3px;">ข. ร่างหมายเรียกพยานเอกสาร (ป.วิ.อ. ม.๒๒๖)</div>
          <div>ระบุชื่อ–เลขบัญชีธนาคารปลายทาง (กรุงศรี / กสิกรไทย / ออมสิน) ขอ Bank Statement ย้อนหลัง, KYC เปิดบัญชี, Audit Log/IP และกล้อง CCTV หน้าตู้ ATM</div>
        </div>
      </div>
      <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#fef2f2;margin-top:8px;font-size:8.5pt;">
        <div style="font-weight:800;color:#991b1b;">ค. ร่างหนังสือคำร้อง ปปง. ขอให้อายัดทรัพย์สินชั่วคราว (พ.ร.บ.ฟอกเงิน ม.๓(๑๘), ม.๔๘, ม.๔๙)</div>
        <div>คำร้องส่งเลขาธิการ ปปง. และธนาคารแห่งประเทศไทย ชี้มูลความผิดฉ้อโกงเป็นปกติธุระ (ยอดสุทธิ 577,653.00 บาท) เพื่ออายัดเส้นทางเงินก่อนถูกยักย้ายถ่ายเท</div>
      </div>"""

    ch11_body = """
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-bottom:8px;font-size:8.5pt;">
        <div style="padding:7px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:6px;"><strong>การ์ด ๑: ยอดความเสียหายสุทธิจริง</strong><div style="font-size:12pt;font-weight:900;color:#047857;">฿577,653.00</div><div>ตัดยอดโอนคืน &amp; สลิปซ้ำออก 100%</div></div>
        <div style="padding:7px;background:#f0f9ff;border:1px solid #7dd3fc;border-radius:6px;"><strong>การ์ด ๒: บัญชีปลายทางหลัก (Whale Index)</strong><div style="font-size:12pt;font-weight:900;color:#0369a1;">น.ส.จิณห์ เขตการ (~92%)</div><div>ตัวการหลักรับเงินสูงสุดของคดี</div></div>
        <div style="padding:7px;background:#fff1f2;border:1px solid #fda4af;border-radius:6px;"><strong>การ์ด ๓: ดัชนีความถี่การโอน (Velocity)</strong><div style="font-size:12pt;font-weight:900;color:#be123c;">114 ธุรกรรม / 10 เดือน</div><div>โอนซ้ำวันละหลายครั้งในช่วงบีบบังคับ</div></div>
        <div style="padding:7px;background:#fffbeb;border:1px solid #fcd34d;border-radius:6px;"><strong>การ์ด ๔: Hash &amp; Tamper Guard</strong><div style="font-size:12pt;font-weight:900;color:#b45309;">SHA-256 Clean</div><div>สแกนตัด Ref ซ้ำข้ามไฟล์เรียบร้อย</div></div>
      </div>
      <div style="padding:7px 9px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;font-size:8.4pt;">
        <strong>สรุปผลวิเคราะห์ ๖ มิติแห่งคดี (6-Dimensions Forensic Matrix):</strong> มิติที่ ๑ เจตนาทุจริตมาแต่แรก • มิติที่ ๒ พฤติกรรมเร่งรัดฉุกเฉินซ้ำซ้อน • มิติที่ ๓ เส้นทางเงินเข้าบัญชีเครือข่าย 5 ราย • มิติที่ ๔ หักล้างข้ออ้างกู้ยืมแพ่ง • มิติที่ ๕ ความเชื่อมโยงหลักฐานสลิป+แชท • มิติที่ ๖ ดัชนีความเสี่ยงยักย้ายทรัพย์
      </div>"""

    cross_pro_extra = (
        "<div>• <strong>พิรุธข้ามชุดแชท V1–V4 (Forensic Pro):</strong> เทียบคำพูด V1 (ม.ค. อ้างค่าครีม/น้ำหอม) กับ V4 (ธ.ค. ยอมรับยอดหนี้ 700,000 บ. และท้าให้ไปฟ้องในศาล) ปิดประตูอ้างไม่รู้เห็น</div>"
        if rank >= 3 else
        "<div style='color:#475569;'>• <em>(หมายเหตุ: ใน Standard ตรวจพิรุธภายในชุด 1,500 ไฟล์ • หากต้องการตรวจพิรุธข้ามหลายโปรไฟล์ V1–V4 สูงสุด 3,500 ไฟล์ ใช้แพ็กเกจ Forensic Pro)</em></div>"
    )
    ch12_body = f"""
      <div style="display:grid;grid-template-columns:1fr;gap:6px;font-size:8.5pt;line-height:1.4;">
        <div style="padding:7px;border:1px solid #cbd5e1;border-radius:6px;">
          <div style="font-weight:800;color:#0f172a;">แถบ ๑. Cross-Exam Simulator — คำถามซักค้านชี้นำ 4 จังหวะ (ตัวอย่าง จ.1)</div>
          <div><strong>จังหวะ ๑ (ตรึงตัวตน):</strong> วันที่ 23 ม.ค. 68 เวลา 14:05 น. บัญชี น.ส.จิณห์ เขตการ ได้รับโอน 2,000 บ. จาก {PLAINTIFF} จริงหรือไม่? [จริง]</div>
          <div><strong>จังหวะ ๒–๔ (ต้อนจนมุม):</strong> มีใบเสร็จสั่งซื้อครีมจริงหรือไม่? / เหตุใดจึงไม่คืนเงินในตอนค่ำตามที่พิมพ์แชทไว้? ➔ มัดเจตนาทุจริต</div>
        </div>
        <div style="padding:7px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;">
          <div style="font-weight:800;color:#0f172a;">แถบ ๒ &amp; ๔. Civil-to-Criminal Flip (พลิกข้อต่อสู้แพ่งเป็นคดีอาญา)</div>
          <div><strong>ข้ออ้างจำเลย:</strong> อ้างเป็นการยืมเงินธรรมดา (คดีแพ่ง) • <strong>คำทำลายข้ออ้าง:</strong> ไม่เคยทำสัญญาเงินกู้ แต่ใช้อุบายหลอกลวงเหตุฉุกเฉินเท็จเป็นปกติธุระ (เข้า ป.อ. ม.341/343)</div>
        </div>
        <div style="padding:7px;border:1px solid #6ee7b7;border-radius:6px;background:#ecfdf5;">
          <div style="font-weight:800;color:#065f46;">แถบ ๖. Deep Forensic (จุดพิรุธข้ามไฟล์ + ดัชนีคำกฎหมาย .json/.md + สรุปหมายเรียก)</div>
          <div>• <strong>จุดพิรุธวันเดียวกัน:</strong> 23 ม.ค. 68 เวลา 14:05 อ้างสั่งครีมขาดเงิน ➔ เวลา 16:40 อ้างเดินชนน้ำหอมแตก (ข้ออ้างซ้อนผิดวิสัย)</div>
          {cross_pro_extra}
          <div>• <strong>ดัชนีคำกฎหมายอัตโนมัติ:</strong> พบคำว่า <code>เงินมันขาด</code>, <code>ยืม</code>, <code>ค่ำๆ คืนให้</code>, <code>ค่าน้ำหอมแตก</code> ลงไฟล์ <code>.md</code> + <code>.json</code> พร้อมใช้งาน</div>
        </div>
      </div>"""

    chapter_bodies = [
        ch0_body, ch1_body, ch4_body, ch5_body, ch6_body, ch3_body,
        ch2_body, ch7_body, ch8_body, ch9_body, ch10_body, ch11_body, ch12_body,
    ]
    chapter_badges = [
        "MindMap Offline", "หน้าปก + คำรับรอง", "Fast Index จ.1–จ.114", "ข้อกฎหมายสำนวน",
        "2 หน้าคู่ ซ้าย–ขวา", "Executive Summary", "SHA-256 Hash Table",
        "SSOT + Dicut_Chat", "Agent 1 & 2 (4 เลน)", "Agent 3 (Smoking Gun)",
        "Agent 4 (แยกฟ้อง+ปปง.)", "Agent 5 (Pure Slip SOT)", "Agent 6 (ซักค้าน+Deep Forensic)",
    ]

    all_chapter_sections = "".join(
        render_chapter_card(idx, ch_no, ch_desc, min_pkg, pkg_id, chapter_bodies[idx], chapter_badges[idx])
        for idx, (ch_no, ch_desc, min_pkg) in enumerate(ALL_12_CHAPTERS)
    )

    unlocked_count = sum(1 for _, _, mp in ALL_12_CHAPTERS if rank >= pkg_rank(mp))

    html_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ตัวอย่าง COURT_DOCUMENT ครบทั้ง 12 หมวด — {pkg_title}</title>
  <style>
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{ margin: 0; padding: 0 14px 24px 14px; background: #0f172a; font-family: "Sarabun", "Tahoma", sans-serif; color: #0f172a; }}
    .sticky-nav {{
      position: sticky; top: 0; z-index: 40; max-width: 840px; margin: 0 auto 12px auto;
      background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(8px);
      border: 1px solid #334155; border-top: 0; border-radius: 0 0 12px 12px;
      padding: 8px 10px; box-shadow: 0 10px 25px rgba(0,0,0,0.45);
    }}
    .nav-title {{ font-size: 11px; color: #7dd3fc; font-weight: 800; margin-bottom: 5px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; }}
    .nav-pills {{ display: flex; flex-wrap: wrap; gap: 5px; }}
    .nav-pill {{
      text-decoration: none; font-size: 11px; font-weight: 700; padding: 3px 8px;
      border-radius: 999px; border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
      transition: all 0.15s ease;
    }}
    .nav-pill:hover {{ border-color: #38bdf8; color: #fff; background: #0284c7; }}
    .nav-pill.pill-ok {{ border-color: #10b981; background: rgba(16,185,129,0.16); color: #a7f3d0; }}
    .nav-pill.pill-lock {{ border-color: #b45309; background: rgba(245,158,11,0.12); color: #fde68a; }}
    .a4-page {{ max-width: 840px; margin: 0 auto 16px auto; background: #fff; border-radius: 8px; padding: 16px 20px; box-shadow: 0 12px 30px rgba(0,0,0,0.45); scroll-margin-top: 86px; position: relative; }}
    .a4-page.ch-locked {{ border: 2px dashed #f59e0b; background: #fffdf5; }}
    .page-header {{ display:flex; justify-content:space-between; align-items:center; gap:8px; border-bottom:2px solid #0f172a; padding-bottom:6px; margin-bottom:10px; font-size:10.5pt; font-weight:800; color:#0f172a; flex-wrap:wrap; }}
    .ph-right {{ font-size:8.8pt; }}
    .page-footer {{ display:flex; justify-content:space-between; border-top:1px solid #cbd5e1; margin-top:10px; padding-top:6px; font-size:8.5pt; color:#64748b; flex-wrap:wrap; gap:6px; }}
    .cover-box {{ border:2px solid #0f172a; border-radius:6px; padding:12px; margin-bottom:10px; background:#f8fafc; }}
    .cover-kicker {{ font-size:8.5pt; font-weight:800; color:#0369a1; letter-spacing:0.4px; }}
    .cover-h1 {{ margin:2px 0 4px 0; font-size:14.5pt; font-weight:900; }}
    .cover-sub {{ font-size:9.3pt; color:#334155; margin-bottom:8px; }}
    .sec-block {{ border:1px solid #cbd5e1; border-radius:6px; overflow:hidden; margin-bottom:8px; }}
    .sec-head {{ background:#e2e8f0; color:#0f172a; padding:6px 10px; font-weight:800; font-size:9.5pt; display:flex; justify-content:space-between; }}
    .sec-head.dark {{ background:#0f172a; color:#fff; }}
    .sec-content {{ padding:8px 10px; font-size:9.2pt; }}
    .court-table {{ width:100%; border-collapse:collapse; font-size:8.7pt; }}
    .court-table th, .court-table td {{ border:1px solid #cbd5e1; padding:5px 7px; text-align:left; vertical-align:middle; }}
    .court-table th {{ background:#f1f5f9; font-weight:800; }}
    .toc-row:hover {{ background:#f0f9ff !important; }}
    .chip-ok {{ display:inline-block; padding:2px 7px; border-radius:5px; background:#dcfce7; color:#166534; font-weight:800; font-size:8.2pt; }}
    .chip-lock {{ display:inline-block; padding:2px 7px; border-radius:5px; background:#fef3c7; color:#92400e; font-weight:800; font-size:8.2pt; }}
    .btn-jump {{ display:inline-block; padding:3px 9px; border-radius:5px; background:#0284c7; color:#fff; text-decoration:none; font-size:8.2pt; font-weight:700; }}
    .btn-jump:hover {{ background:#0369a1; }}
    .lock-overlay-bar {{ background:#fef3c7; border:1px solid #f59e0b; border-radius:6px; padding:8px 11px; margin-bottom:9px; display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; font-size:9pt; color:#92400e; }}
    .btn-upgrade-mini {{ background:#d97706; color:#fff; text-decoration:none; padding:4px 10px; border-radius:6px; font-size:8.3pt; font-weight:800; white-space:nowrap; }}
    .dimmed-preview {{ opacity: 0.68; filter: grayscale(20%); }}
    .smoking-card {{ padding:8px; border:1px solid #fca5a5; background:#fef2f2; border-radius:6px; font-size:8.6pt; }}
    .badge-inline {{ display:inline-block; padding:1px 5px; background:#e0f2fe; color:#0369a1; border-radius:4px; font-weight:700; font-size:8pt; }}
    code {{ font-family:monospace; background:#e2e8f0; padding:1px 4px; border-radius:3px; }}
  </style>
</head>
<body>
  <div class="sticky-nav">
    <div class="nav-title">
      <span>📂 แพ็กเกจปัจจุบัน: {pkg_title} (รวมแล้ว {unlocked_count}/13 หมวด) — คลิกที่หมวดเพื่อดูหน้าตาเอกสารจริง:</span>
      <span style="color:#fde68a;">PDPA Sanitized • ชื่อจำลอง 5 ราย</span>
    </div>
    <div class="nav-pills">
      {''.join(nav_pills)}
    </div>
  </div>

  <section id="toc-top" class="a4-page">
    <div class="page-header">
      <div class="ph-left">สารบัญรวมเล่มเอกสารครบทั้ง 12 หมวด (หมวด 0–12) — แยกสิทธิ์ตามแพ็กเกจ</div>
      <div class="ph-right"><span class="chip-ok">{pkg_title}</span></div>
    </div>
    <div style="font-size:9.3pt;color:#334155;margin-bottom:8px;">
      คลิกปุ่ม <strong>“👁️ ดูหน้าตาเอกสาร”</strong> ในแต่ละแถว หรือเลื่อนลงด้านล่างเพื่อดู <strong>หน้าตาเอกสาร A4 จริงของทุกหมวด (หมวด 0 ถึง หมวด 12)</strong> แยกให้เห็นชัดว่าแพ็กเกจนี้ได้หมวดใดบ้าง และหมวดใดปลดล็อกในแพ็กเกจถัดไป
    </div>
    <div class="sec-block">
      <div class="sec-head dark"><span>สารบัญเอกสารทั้งหมด 12 หมวด (หมวด 0 ถึง หมวด 12)</span><span>ปลดล็อก {unlocked_count}/13 หมวดในแพ็กเกจนี้</span></div>
      <div class="sec-content" style="padding:4px;">
        <table class="court-table">
          <thead><tr><th style="width:70px;">หมวด</th><th>ชื่อเอกสารและสิ่งที่ลูกค้าได้รับในหมวดนั้น</th><th style="width:135px;text-align:center;">สิทธิ์แพ็กเกจนี้</th><th style="width:118px;text-align:center;">เปิดดูหน้าตา</th></tr></thead>
          <tbody>{''.join(toc_rows)}</tbody>
        </table>
      </div>
    </div>
    <div class="page-footer"><span>ตัวอย่างสารบัญรวมเล่ม COURT_DOCUMENT (PDPA Protected — ใช้ชื่อจำลอง 5 ราย)</span><span>สารบัญกลาง • {pkg_id.upper()}</span></div>
  </section>

  {all_chapter_sections}
</body>
</html>"""
    out_p = os.path.join(OUT_DIR, f"court_document_{pkg_id}.html")
    with open(out_p, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return out_p


def build_individual_binder_sample():
    rows = "".join(
        f"<tr><td style='text-align:center;font-weight:800;'>DEF-0{i}</td><td><strong>{name}</strong><br><span style='color:#475569;font-size:8.5pt;'>{role}</span></td><td style='text-align:center;'>{cnt}</td><td style='text-align:right;font-weight:800;'>{amt}</td></tr>"
        for i, (name, role, cnt, amt, _) in enumerate(PSEUDONYMS, start=1)
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>ตัวอย่างแฟ้มฟ้องแยกบุคคล (Individual Dossiers — Forensic Pro)</title>
  <style>
    * {{ box-sizing:border-box; }}
    body {{ margin:0; padding:14px; background:#0f172a; font-family:"Sarabun","Tahoma",sans-serif; color:#0f172a; }}
    .a4-page {{ max-width:820px; margin:0 auto 14px auto; background:#fff; border-radius:6px; padding:16px 20px; box-shadow:0 12px 30px rgba(0,0,0,0.45); }}
    .page-header {{ display:flex; justify-content:space-between; border-bottom:2px solid #0f172a; padding-bottom:6px; margin-bottom:10px; font-weight:800; font-size:10.5pt; }}
    .court-table {{ width:100%; border-collapse:collapse; font-size:9pt; margin-bottom:8px; }}
    .court-table th, .court-table td {{ border:1px solid #cbd5e1; padding:6px 8px; text-align:left; }}
    .court-table th {{ background:#f1f5f9; font-weight:800; }}
    .sec-block {{ border:1px solid #cbd5e1; border-radius:6px; overflow:hidden; margin-top:8px; }}
    .sec-head {{ background:#0f172a; color:#fff; padding:6px 10px; font-weight:800; font-size:9.5pt; }}
    .sec-content {{ padding:9px 11px; font-size:9.2pt; line-height:1.45; }}
    .page-footer {{ display:flex; justify-content:space-between; border-top:1px solid #cbd5e1; margin-top:10px; padding-top:6px; font-size:8.5pt; color:#64748b; }}
  </style>
</head>
<body>
  <section class="a4-page">
    <div class="page-header">
      <div>สารบบแฟ้มฟ้องร้องแยกรายบุคคล (INDIVIDUAL TRIAL BINDERS — FORENSIC PRO)</div>
      <div style="color:#0369a1;">แยกฟ้อง 5 รายชื่อจำลอง</div>
    </div>
    <div style="font-size:9.5pt;color:#334155;margin-bottom:8px;">
      <strong>ผู้เสียหาย:</strong> {PLAINTIFF} • แยกแฟ้ม 1 คน = 1 เล่ม เพื่อไม่ให้พยานหลักฐานปะปนกันในชั้นพิจารณาคดี:
    </div>
    <table class="court-table">
      <thead><tr><th style="width:70px;text-align:center;">รหัส</th><th>ชื่อ–นามสกุล (จำลอง PDPA) / สถานะ</th><th style="width:90px;text-align:center;">จำนวนกรรม</th><th style="width:120px;text-align:right;">ยอดตามกรรม</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <div class="sec-block">
      <div class="sec-head">ตัวอย่างปกแฟ้ม DEF-01: น.ส.จิณห์ เขตการ — ตัวการหลัก (26 กรรม = 183,300.00 บาท)</div>
      <div class="sec-content">
        <div>• <strong>ฐานความผิด (Agent 4):</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง), ม.๓๔๓ (ฉ้อโกงเป็นปกติธุระ), ม.๙๑ (เรียงกระทงลงโทษ ๒๖ กรรม), พ.ร.บ.คอมพิวเตอร์ฯ ม.๑๔(๑)</div>
        <div>• <strong>ตัวอย่างกรรมที่ ๑ (จ.1 — 2,000.00 บ.):</strong> คำพูดลวงคำต่อคำ “@ เค้าสั่งครีมไปไง เงินมันขาด2000 แฟนเค้ามันไปในที่อัปสัญญานโอนให้ เค้าได้ก็ค่ำๆ ... คืนให้”</div>
        <div>• <strong>ตัวอย่างกรรมที่ ๔ (จ.4 — 2,000.00 บ.):</strong> คำพูดลวงคำต่อคำ “ค่าน้ำหอม 2000 ที่ไปเดินชนเค้าแตก แล้วเรื่องถึง สนง. เค้าต้องเอาไปจ่ายเค้า ไม่งั้นมีปัญหา”</div>
        <div>• <strong>สลิปนอกแชท (Mode 1) ที่ตรวจพบเพิ่ม:</strong> 35 ฉบับ ยอดรวม 208,480.50 บาท (แนบภาคผนวกท้ายเล่มกันลูกความเสียสิทธิ์)</div>
      </div>
    </div>
    <div class="page-footer"><span>ตัวอย่าง Individual Dossier (เฉพาะแพ็กเกจ Forensic Pro)</span><span>หน้าตัวอย่าง 1</span></div>
  </section>
</body>
</html>"""
    out_p = os.path.join(OUT_DIR, "individual_binder_sample.html")
    with open(out_p, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return out_p


def build_lawyer_mindmap_demo():
    """Offline interactive Zinc Accordion matching Photo 3 / Knowledge/LAWYER_CASE_MINDMAP.html (100% PDPA safe)."""
    html_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ตัวอย่างแผนผังคดีออฟไลน์ (LAWYER_CASE_MINDMAP.html — PDPA Sanitized Demo)</title>
  <style>
    :root {{ --zinc-950:#09090b; --zinc-900:#18181b; --zinc-800:#27272a; --zinc-700:#3f3f46; --zinc-400:#a1a1aa; --zinc-200:#e4e4e7; --zinc-100:#f4f4f5; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--zinc-950); color:var(--zinc-100); font-family:"Sarabun","Tahoma",sans-serif; line-height:1.55; padding:16px; }}
    .wrap {{ max-width:920px; margin:0 auto; }}
    .hero {{ background:var(--zinc-900); border:1px solid var(--zinc-700); border-radius:14px; padding:16px; margin-bottom:14px; }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(175px,1fr)); gap:8px; margin-top:10px; }}
    .stat {{ background:var(--zinc-950); border:1px solid var(--zinc-800); border-radius:10px; padding:8px 10px; }}
    .stat-k {{ font-size:11px; color:var(--zinc-400); }}
    .stat-v {{ font-size:14.5px; font-weight:800; color:#fbbf24; }}
    .acc-item {{ background:var(--zinc-900); border:1px solid var(--zinc-800); border-radius:12px; margin-bottom:10px; overflow:hidden; }}
    .acc-btn {{ width:100%; background:transparent; border:0; color:var(--zinc-100); padding:13px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; cursor:pointer; text-align:left; font-family:inherit; }}
    .acc-btn:hover {{ background:rgba(255,255,255,0.03); }}
    .chev {{ transition:transform 0.25s ease; font-size:12px; color:#38bdf8; }}
    .acc-item.open > .acc-btn .chev {{ transform:rotate(180deg); }}
    .acc-panel {{ display:none; padding:0 16px 14px 16px; border-top:1px solid var(--zinc-800); }}
    .acc-item.open > .acc-panel {{ display:block; }}
    .sub-card {{ background:var(--zinc-950); border:1px solid var(--zinc-800); border-radius:10px; padding:10px 12px; margin-top:9px; }}
    .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; background:rgba(56,189,248,0.16); border:1px solid rgba(56,189,248,0.4); color:#7dd3fc; }}
    .btn-open {{ padding:5px 10px; border-radius:7px; border:1px solid #38bdf8; background:#0284c7; color:#fff; font-size:11.5px; font-weight:700; cursor:pointer; font-family:inherit; }}
    .btn-vec {{ padding:5px 10px; border-radius:7px; border:1px solid #f59e0b; background:rgba(245,158,11,0.18); color:#fde68a; font-size:11.5px; font-weight:700; cursor:pointer; font-family:inherit; }}
    .viewer-modal {{ position:fixed; inset:0; background:rgba(0,0,0,0.88); display:none; align-items:center; justify-content:center; padding:16px; z-index:50; }}
    .viewer-modal.open {{ display:flex; }}
    .viewer-box {{ width:100%; max-width:900px; height:86vh; background:#18181b; border:1px solid #52525b; border-radius:12px; display:flex; flex-direction:column; overflow:hidden; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <h2 style="margin:0;font-size:17px;color:#fafafa;">🗺️ ตัวอย่าง LAWYER_CASE_MINDMAP.html (เปิดดูออฟไลน์ 100%)</h2>
        <span class="pill">ผู้ร้อง: {PLAINTIFF} • จำลอง 5 ชื่อกัน PDPA</span>
      </div>
      <div style="font-size:12.5px;color:var(--zinc-400);margin-top:4px;">
        ทดลองคลิกกางหัวข้อแต่ละช่วงเวลาและบุคคลเป้าหมายได้เลย — ทุกลิงก์เปิดดูตัวอย่าง 1 หน้า (ไฟล์จริงในเคสมี 2,630 หน้า A4_CANVAS + 30–114 กระทง)
      </div>
      <div class="stats">
        <div class="stat"><div class="stat-k">ภาพหลักฐานดิบ ➔ A4_CANVAS</div><div class="stat-v">1,261 ไฟล์ ➔ 2,630 หน้า</div></div>
        <div class="stat"><div class="stat-k">กระทงหลักฐานโอนเงิน</div><div class="stat-v">จ.1 – จ.114 (114 รายการ)</div></div>
        <div class="stat"><div class="stat-k">ยอดรวม / สุทธิหลังหักคืน</div><div class="stat-v">610,063 / 577,653 บ.</div></div>
        <div class="stat"><div class="stat-k">บุคคลเป้าหมายฟ้องร่วม</div><div class="stat-v">5 รายชื่อจำลอง (PDPA)</div></div>
      </div>
    </div>

    <div id="accRoot"></div>
  </div>

  <div id="previewModal" class="viewer-modal" role="dialog" aria-modal="true">
    <div class="viewer-box">
      <div style="padding:10px 14px;background:#09090b;border-bottom:1px solid #27272a;display:flex;justify-content:space-between;align-items:center;">
        <strong id="previewTitle" style="font-size:13.5px;color:#fde68a;">ตัวอย่างเอกสาร 1 หน้า</strong>
        <button type="button" class="btn-open" style="background:#27272a;border-color:#52525b;" onclick="closePreview()">✕ ปิด</button>
      </div>
      <div id="previewStage" style="flex:1;overflow:auto;background:#0f172a;"></div>
    </div>
  </div>

  <script>
    const urlPkg = (new URLSearchParams(location.search)).get('pkg') || 'forensic_pro';
    const docPath = `/showcase_demo/court_document_${{urlPkg}}.html`;
    let openIdx = 0;

    const SECTIONS = [
      {{
        title: "1. การคุยครั้งที่ 1 (19 ม.ค. 68 – 20 พ.ย. 68 • 3 โปรไฟล์ไลน์)",
        badge: "V1 – V3 • 114 กระทง (610,063 บ.)",
        bodyHtml: `
          <div style="font-size:12.5px;color:#d4d4d8;margin-top:8px;">
            “การคุยครั้งที่ 1 เป็นระยะเวลาค่อนข้างนาน และช่วงนั้นได้สร้างไลน์ส่วนตัวไว้คุยกัน 3 โปรไฟล์ (อยู่ในห้วง 19 ม.ค. 68 - 20 พ.ย. 68 ทั้งหมด)”
          </div>
          <div class="sub-card">
            <div style="font-weight:800;color:#7dd3fc;">📱 โปรไฟล์ที่ 1 — แยกการคุย 3 ไฟล์ (V1 Set 1–3 • คู่สนทนา: {PLAINTIFF} ⇄ น.ส.จิณห์ เขตการ)</div>
            <div style="margin-top:6px;font-size:12px;">
              <div>• <strong>19 ม.ค. 68 – 19 ก.พ. 68 (V1_Set1_1-100):</strong> 609 หน้า A4 • จ.1–จ.20 (48,130 บ.)</div>
              <div style="margin:5px 0 8px 0;display:flex;gap:6px;flex-wrap:wrap;">
                <button type="button" class="btn-open" onclick="openPreview('ตัวอย่าง A4_CANVAS 1:1 (หน้า 1/609 — โมเสก PDPA)','img','/showcase_demo/a4_canvas_sample.webp')">🖼️ เปิดดูตัวอย่าง A4_CANVAS</button>
                <button type="button" class="btn-vec" onclick="openPreview('ตัวอย่าง COURT_DOCUMENT (V1_Set1)','html',docPath)">📑 เปิดดูตัวอย่าง COURT_DOCUMENT</button>
              </div>
              <div>• <strong>20 ก.พ. 68 – 25 มี.ค. 68 (V1_Set2_101-200):</strong> 655 หน้า A4 • จ.21–จ.36 (39,740 บ.)</div>
              <div>• <strong>28 มี.ค. 68 – 2 ต.ค. 68 (V1_Set3_201-323):</strong> 808 หน้า A4 • จ.37–จ.59 (178,183 บ.)</div>
            </div>
          </div>
          <div class="sub-card">
            <div style="font-weight:800;color:#7dd3fc;">📱 โปรไฟล์ที่ 2 (V2_Chat2 • 4 มี.ค. 68 – 16 มี.ค. 68)</div>
            <div style="font-size:12px;color:#d4d4d8;">34 หน้า A4 • หลักฐานจำเลยโอนคืน 5,000 บ. + ทวงนัดโอน + ออกจากแชท</div>
          </div>
          <div class="sub-card">
            <div style="font-weight:800;color:#7dd3fc;">📱 โปรไฟล์ที่ 3 (V3_Chat3 • 12 พ.ค. 68 – 20 พ.ย. 68)</div>
            <div style="font-size:12px;color:#d4d4d8;">521 หน้า A4 • 55 กระทง (จ.60–จ.114 • 344,010 บ.) รวมรายการโอนเข้าบัญชีเครือข่าย 4 รายชื่อจำลอง</div>
          </div>`
      }},
      {{
        title: "2. การคุยครั้งที่ 2 (16 ธ.ค. 68 • วันเดียวและวันสุดท้าย)",
        badge: "V4_Chat4 • รับสภาพหนี้ 700,000 บ.",
        bodyHtml: `
          <div class="sub-card">
            <div style="font-weight:800;color:#fbbf24;">V4_Chat4 — เจรจาเซ็นรับสภาพหนี้ 700,000 บาท &amp; ท้าให้ฟ้องศาล</div>
            <div style="font-size:12px;color:#d4d4d8;margin:4px 0 8px 0;">3 หน้า A4_CANVAS • น.ส.จิณห์ เขตการ ไม่โต้แย้งยอดหนี้ 700,000 บ. และกล่าวท้าทาย (“เดี๋ยวไปประนีประนอมในศาลเอา”)</div>
            <button type="button" class="btn-vec" onclick="openPreview('ตัวอย่าง COURT_DOCUMENT (หมวด 9/12)','html',docPath)">📑 เปิดดูสรุปคำพูดลวง</button>
          </div>`
      }},
      {{
        title: "3. ส่วนตัวบุคคลที่ต้องการให้ฟ้องร้อง (5 รายชื่อจำลองกัน PDPA)",
        badge: "4 รายร่วม + 1 ตัวการหลัก",
        bodyHtml: `
          <div class="sub-card" style="font-size:12.5px;">
            <div>• <strong>01 นางสาวปรี พลี:</strong> ผู้ร่วมกระทำผิด/บัญชีรับโอน (2 กรรม • 9,000.00 บ.)</div>
            <div>• <strong>02 น.ส.วัน เขตการ:</strong> ผู้ร่วมกระทำผิด/เครือข่ายพี่น้อง (1 กรรม)</div>
            <div>• <strong>03 น.ส.ทัศ เขตการ:</strong> ผู้ร่วมกระทำผิด/เครือข่ายพี่น้อง (1 กรรม)</div>
            <div>• <strong>06 ณัช กสิกรรม:</strong> ผู้มีส่วนร่วมในการรับ–โยกเงิน</div>
            <div>• <strong>ตัวการหลัก — น.ส.จิณห์ เขตการ:</strong> 26 กรรมหลัก (183,300.00 บ.) + สลิปนอกแชท</div>
            <div style="margin-top:8px;">
              <button type="button" class="btn-open" onclick="openPreview('ตัวอย่าง Individual Dossier (แฟ้มแยกฟ้องรายบุคคล)','html','/showcase_demo/individual_binder_sample.html')">📘 เปิดดูตัวอย่าง COURT_DOCUMENT รายบุคคล</button>
            </div>
          </div>`
      }}
    ];

    function renderAcc() {{
      const root = document.getElementById('accRoot');
      root.innerHTML = SECTIONS.map((s, i) => `
        <div class="acc-item ${{openIdx === i ? 'open' : ''}}">
          <button type="button" class="acc-btn" aria-expanded="${{openIdx === i}}" onclick="toggleAcc(${{i}})">
            <div>
              <div style="font-weight:800;font-size:14px;">${{s.title}}</div>
              <div style="font-size:11.5px;color:#a1a1aa;">${{s.badge}}</div>
            </div>
            <span class="chev">▼</span>
          </button>
          <div class="acc-panel">${{s.bodyHtml}}</div>
        </div>`).join('');
    }}
    function toggleAcc(i) {{ openIdx = (openIdx === i) ? -1 : i; renderAcc(); }}
    function openPreview(title, kind, src) {{
      document.getElementById('previewTitle').innerText = title;
      const st = document.getElementById('previewStage');
      if (kind === 'img') {{
        st.innerHTML = `<div style="padding:14px;text-align:center;"><img src="${{src}}" style="max-width:100%;border-radius:6px;border:1px solid #334155;" /></div>`;
      }} else {{
        st.innerHTML = `<iframe src="${{src}}" style="width:100%;height:100%;border:0;background:#fff;"></iframe>`;
      }}
      document.getElementById('previewModal').classList.add('open');
    }}
    function closePreview() {{ document.getElementById('previewModal').classList.remove('open'); }}
    renderAcc();
  </script>
</body>
</html>"""
    out_p = os.path.join(OUT_DIR, "lawyer_mindmap_demo.html")
    with open(out_p, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return out_p


def build_knowledge_sample():
    sample = {
        "pipeline_funnel": {
            "raw_files": 1261,
            "a4_canvas_pages": 2630,
            "exhibit_counts": 114,
            "gross_thb": 610063.0,
            "net_thb": 577653.0,
        },
        "markitdown_preview": (
            f"# บันทึกความรู้พยานหลักฐานดิจิทัล (MarkItDown Sample • PDPA Sanitized)\n\n"
            f"- **ผู้ร้องเรียน:** {PLAINTIFF}\n"
            f"- **บุคคลเป้าหมายหลัก (จำลอง):** น.ส.จิณห์ เขตการ\n"
            f"- **ขอบเขตแชทตัวอย่าง:** V1_Set1_1-100 (23 ม.ค. 2568 • เวลา 13:53–14:05 น.)\n\n"
            "## ข้อความสำคัญที่ตรวจพบอัตโนมัติ\n"
            "- `[กู้ยืม / เร่งรัด / นัดคืน]` *(น.ส.จิณห์ เขตการ)*: \"เค้าสั่งครีมไปไง เงินมันขาด2000 แฟนเค้ามันไปในที่อัปสัญญานโอนให้ เค้าได้ก็ค่ำๆ แค่ทักไปยืมมัน ค่ำๆ คืนให้\"\n"
            "- `[สลิปยืนยัน จ.1]` **2,000.00 บาท** | ผู้โอน: นายณัฐชัย รักษาวงษ์ ➔ ผู้รับ: น.ส.จิณห์ เขตการ (`DEMO-REF-001`)\n"
        ),
        "legal_triggers_preview": {
            "total_hits_demo": 4,
            "categories": {
                "กู้ยืม/ดอกเบี้ย": 1,
                "รับสภาพหนี้/นัดคืน": 2,
                "เร่งรัด/ชักชวนโอน": 1,
            },
            "hits": [
                {
                    "exhibit": "จ.1",
                    "speaker": "น.ส.จิณห์ เขตการ",
                    "keywords": ["กู้ยืม/ขาดเงิน", "รับปากคืนค่ำ"],
                    "text": "เค้าสั่งครีมไปไง เงินมันขาด2000 ... ค่ำๆ คืนให้",
                    "statutes": ["ป.อ. ม.341", "พ.ร.บ.คอมฯ ม.14(1)", "ป.พ.พ. ม.420"]
                },
                {
                    "exhibit": "จ.4",
                    "speaker": "น.ส.จิณห์ เขตการ",
                    "keywords": ["อ้างเหตุฉุกเฉิน", "บีบให้โอนด่วน"],
                    "text": "ค่าน้ำหอม 2000 ที่ไปเดินชนเค้าแตก แล้วเรื่องถึง สนง. เค้าต้องเอาไปจ่ายเค้า ไม่งั้นมีปัญหา",
                    "statutes": ["ป.อ. ม.341", "พ.ร.บ.คอมฯ ม.14(1)"]
                }
            ]
        }
    }
    out_p = os.path.join(OUT_DIR, "knowledge_sample.json")
    with open(out_p, "w", encoding="utf-8") as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)
    return out_p


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    p1 = build_a4_canvas_demo()
    p2s = build_court_document_sample("starter")
    p2m = build_court_document_sample("standard")
    p2p = build_court_document_sample("forensic_pro")
    p3 = build_individual_binder_sample()
    p4 = build_lawyer_mindmap_demo()
    p5 = build_knowledge_sample()
    print("BUILT_SHOWCASE:", [os.path.basename(x) for x in (p1, p2s, p2m, p2p, p3, p4, p5)])


if __name__ == "__main__":
    main()
