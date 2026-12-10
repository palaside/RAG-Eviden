#!/usr/bin/env python3
"""
Builds 100% Synthetic & PDPA-Clean Public SaaS Demo Assets inside showcase_demo/ for /contract:
- Zero personal case data, zero real names, zero real chat captures, zero private dossier metrics.
- Matches exact contiguous chapter ladder: Starter (0-4) | Standard (0-8) | Forensic Pro (0-12).
- Uses WebP + HTML Vector showcase + 30%/70% Split Mind-Map Tree.
"""

import json
import os
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT_DIR, "showcase_demo")

DEMO_PLAINTIFF = "นายสมชาย ใจดี (นามสมมติ)"
DEMO_DEFENDANTS = [
    ("นาย ก. นามสมมติ", "ตัวการหลัก / ผู้หลอกลวง (จำลอง)", "12 กรรม", "92,000.00 บาท", "ธ.ตัวอย่าง A (xxx-x-xx101-x)"),
    ("น.ส. ข. นามสมมติ", "ผู้ร่วมกระทำผิด / บัญชีรับโอนที่ 2 (จำลอง)", "4 กรรม", "21,500.00 บาท", "ธ.ตัวอย่าง B (xxx-x-xx202-x)"),
    ("นาย ค. นามสมมติ", "ตัวกลาง / บัญชีรับโอนที่ 3 (จำลอง)", "2 กรรม", "5,000.00 บาท", "พร้อมเพย์ (08x-xxx-x003)"),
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


def mosaic_rect(img, box, block=11):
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
    """Create 100% synthetic 807x1115 px A4_CANVAS demo WebP (no real user captures)."""
    canvas = Image.new("RGB", (807, 1115), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    f_hdr_b = load_thai_font(15, bold=True)
    f_hdr = load_thai_font(13, bold=False)
    f_lbl_b = load_thai_font(14, bold=True)
    f_sm = load_thai_font(12, bold=False)
    f_slip_b = load_thai_font(16, bold=True)
    f_slip_amt = load_thai_font(22, bold=True)

    # Top Header
    draw.rectangle((18, 14, 789, 54), fill=(15, 23, 42))
    draw.text((28, 25), "ตัวอย่าง A4_CANVAS 1:1 (Dicut_Chat) — กรรมที่ ๑ (จ.1) | ชุดสาธิตระบบ", fill=(255, 255, 255), font=f_hdr_b)
    draw.text((665, 26), "ISO/IEC 27037", fill=(125, 211, 252), font=f_hdr)

    # Synthetic LINE Chat Panel on Left (428 x 780)
    cx, cy = 22, 84
    cw, ch = 428, 760
    draw.text((cx, 63), "ภาพแชทจัดหน้า 1:1 (เบลอโมเสกข้อความทั่วไป/โปรไฟล์):", fill=(15, 23, 42), font=f_lbl_b)

    chat_panel = Image.new("RGB", (cw, ch), (116, 148, 192))
    cd = ImageDraw.Draw(chat_panel)
    # Chat top header bar (masked)
    cd.rectangle((0, 0, cw, 46), fill=(35, 45, 65))
    cd.text((16, 14), "<  นาย ก. นามสมมติ (DEMO CHAT)", fill=(241, 245, 249), font=f_lbl_b)

    # Upper casual bubbles (then pixelated via mosaic_rect)
    cd.ellipse((14, 66, 52, 104), fill=(203, 213, 225))
    cd.rounded_rectangle((64, 64, 280, 114), radius=12, fill=(255, 255, 255))
    cd.text((76, 78), "สวัสดีครับ สนใจสินค้าชุดนี้", fill=(30, 41, 59), font=f_sm)

    cd.rounded_rectangle((170, 134, 412, 184), radius=12, fill=(134, 239, 172))
    cd.text((184, 148), "มีสินค้าพร้อมส่งไหมครับวันนี้", fill=(15, 23, 42), font=f_sm)

    cd.ellipse((14, 204, 52, 242), fill=(226, 232, 240))
    cd.rounded_rectangle((64, 202, 332, 254), radius=12, fill=(255, 255, 255))
    cd.text((76, 218), "มีพร้อมส่งครับ เหลือ 1 ชุดสุดท้าย", fill=(30, 41, 59), font=f_sm)

    # Mosaic blur top non-issue zone + header avatar area
    mosaic_rect(chat_panel, (8, 56, cw - 8, 270), block=12)

    # Clear Smoking Gun Bubble (NOT blurred)
    cd.ellipse((14, 294, 54, 334), fill=(71, 85, 105))
    mosaic_rect(chat_panel, (12, 292, 56, 336), block=10)
    cd.rounded_rectangle((64, 288, cw - 14, 418), radius=14, fill=(255, 255, 255), outline=(220, 38, 38), width=3)
    cd.text((78, 304), "รบกวนโอนมัดจำสินค้า 5,000 บาท เข้าบัญชี", fill=(15, 23, 42), font=f_lbl_b)
    cd.text((78, 332), "นาย ก. นามสมมติ ก่อนเที่ยงวันนี้นะครับ", fill=(15, 23, 42), font=f_lbl_b)
    cd.text((78, 360), "เดี๋ยวช่วงเย็นจัดส่งและแจ้งเลขพัสดุทันทีครับ", fill=(185, 28, 28), font=f_lbl_b)
    cd.text((346, 392), "10:12 น.", fill=(100, 116, 139), font=f_sm)

    # Reply slip confirm bubble + lower casual bubbles (blurred)
    cd.rounded_rectangle((196, 444, cw - 14, 502), radius=12, fill=(134, 239, 172))
    cd.text((210, 462), "โอนเรียบร้อยครับ 5,000.00 บาท", fill=(15, 23, 42), font=f_sm)

    cd.ellipse((14, 524, 52, 562), fill=(226, 232, 240))
    cd.rounded_rectangle((64, 522, 340, 578), radius=12, fill=(255, 255, 255))
    cd.text((76, 538), "ได้รับยอดแล้วครับ ขอบคุณครับ", fill=(30, 41, 59), font=f_sm)
    cd.rounded_rectangle((64, 600, 310, 650), radius=12, fill=(255, 255, 255))
    cd.text((76, 616), "ขอเวลาตรวจสอบพัสดุสักครู่ครับ", fill=(30, 41, 59), font=f_sm)
    mosaic_rect(chat_panel, (8, 514, cw - 8, ch - 12), block=12)

    canvas.paste(chat_panel, (cx, cy))
    draw.rectangle((cx, cy, cx + cw, cy + ch), outline=(100, 116, 139), width=2)
    draw.rectangle((cx + 8, cy + 292, cx + 60, cy + 316), fill=(15, 23, 42))
    draw.text((cx + 12, cy + 295), "PDPA", fill=(255, 255, 255), font=f_sm)

    # Callout under chat
    draw.rectangle((cx, cy + ch + 12, cx + cw, cy + ch + 104), fill=(254, 242, 242), outline=(220, 38, 38), width=2)
    draw.text((cx + 10, cy + ch + 20), "[!] จุดตายตัวอย่าง (Smoking Gun — เปิดคมชัด):", fill=(185, 28, 28), font=f_lbl_b)
    draw.text((cx + 10, cy + ch + 44), "“รบกวนโอนมัดจำสินค้า 5,000 บ. ก่อนเที่ยง... เย็นนี้แจ้งเลขพัสดุ”", fill=(15, 23, 42), font=f_sm)
    draw.text((cx + 10, cy + ch + 68), "ระบบ Dicut_Chat ตัดหน้าตามช่องว่าง Quiet Zone ไม่ผ่ากลางข้อความ", fill=(71, 85, 105), font=f_sm)

    # Right Panel: Simulated Demo Bank Slip
    rx, rw = 468, 318
    draw.text((rx, 63), "สลิปประกอบแชท (ข้อมูลจำลอง 100%):", fill=(15, 23, 42), font=f_lbl_b)

    draw.rounded_rectangle((rx, 84, rx + rw, 540), radius=12, fill=(248, 250, 252), outline=(14, 165, 233), width=2)
    draw.rectangle((rx, 84, rx + rw, 134), fill=(2, 132, 199))
    draw.text((rx + 18, 97), "โอนเงินสำเร็จ (E-SLIP DEMO)", fill=(255, 255, 255), font=f_slip_b)

    draw.text((rx + 18, 148), "วันที่–เวลา: 12 พ.ค. 2568 • 10:15 น.", fill=(51, 65, 85), font=f_sm)
    draw.text((rx + 18, 174), "จำนวนเงินโอน:", fill=(71, 85, 105), font=f_sm)
    draw.text((rx + 18, 195), "5,000.00 บาท", fill=(185, 28, 28), font=f_slip_amt)
    draw.line((rx + 16, 232, rx + rw - 16, 232), fill=(203, 213, 225), width=1)

    draw.text((rx + 18, 244), "จากบัญชี (ผู้เสียหายจำลอง):", fill=(100, 116, 139), font=f_sm)
    draw.text((rx + 18, 265), DEMO_PLAINTIFF, fill=(15, 23, 42), font=f_slip_b)
    draw.text((rx + 18, 289), "ธ.ตัวอย่าง • xxx-x-xx001-x", fill=(71, 85, 105), font=f_sm)
    draw.line((rx + 16, 316, rx + rw - 16, 316), fill=(203, 213, 225), width=1)

    draw.text((rx + 18, 328), "ไปยังบัญชี (ผู้รับโอนจำลอง):", fill=(100, 116, 139), font=f_sm)
    draw.text((rx + 18, 349), "นาย ก. นามสมมติ", fill=(3, 105, 161), font=f_slip_b)
    draw.text((rx + 18, 373), "ธ.ตัวอย่าง A • xxx-x-xx101-x", fill=(71, 85, 105), font=f_sm)
    draw.line((rx + 16, 400, rx + rw - 16, 400), fill=(203, 213, 225), width=1)
    draw.text((rx + 18, 412), "เลขที่อ้างอิง: DEMO-SLIP-001", fill=(51, 65, 85), font=f_sm)

    draw.rectangle((rx + 98, 440, rx + 220, 524), fill=(30, 41, 59), outline=(148, 163, 184), width=1)
    draw.text((rx + 114, 466), "QR DEMO MASK", fill=(226, 232, 240), font=f_sm)
    draw.text((rx + 126, 486), "(ตัวอย่าง)", fill=(148, 163, 184), font=f_sm)

    draw.rounded_rectangle((rx, 558, rx + rw, 950), radius=10, fill=(241, 245, 249), outline=(148, 163, 184), width=1)
    draw.text((rx + 14, 572), "[SSOT] โครงสร้างหน้า A4 มาตรฐานศาล:", fill=(15, 23, 42), font=f_lbl_b)
    info_lines = [
        "• หมายพยานศาล: จ.1 (กรรมที่ ๑)",
        "• ชุดแชทตัวอย่าง: ชุด A (1 ใน 420 หน้า A4)",
        "• Dicut_Chat Quiet Zone: ไม่ผ่ากลางข้อความ",
        "• คู่กรณีจำลอง: สมชาย <-> นาย ก.",
        "• คำกฎหมาย: 'โอนมัดจำ', 'ส่งพัสดุ'",
        "• ฐานความผิด: ป.อ. ม.341 + คอมฯ ม.14(1)",
        "",
        "[PDPA] ตัวอย่างระบบคัดกรองความลับ:",
        "1. เบลอโมเสกข้อความสนทนาที่ไม่เกี่ยวข้อง",
        "2. ปิดบังรูปโปรไฟล์ / QR / เลขที่บัญชีจริง",
        "3. เปิดชัดเฉพาะถ้อยคำลวง + สลิปที่ตรงกัน",
    ]
    yy = 602
    for ln in info_lines:
        draw.text((rx + 14, yy), ln, fill=(30, 41, 59), font=f_sm)
        yy += 26

    draw.line((20, 1068, 787, 1068), fill=(148, 163, 184), width=1)
    draw.text((24, 1078), "DIGITAL EVIDENCE SUITE • ตัวอย่างจำลอง (SYNTHETIC SAMPLE)", fill=(71, 85, 105), font=f_sm)
    draw.text((645, 1078), "หน้าตัวอย่าง 1 / 420", fill=(15, 23, 42), font=f_lbl_b)

    out_webp = os.path.join(OUT_DIR, "a4_canvas_sample.webp")
    canvas.save(out_webp, "WEBP", quality=90)
    return out_webp


ALL_12_CHAPTERS = [
    ("หมวด 0", "แผนผังลำดับคดีสำหรับทนาย (Lawyer Case Mind Map Overview + HTML Offline)", "starter"),
    ("หมวด 1", "รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล (หน้าปกคดี + ยอดความเสียหายสุทธิ)", "starter"),
    ("หมวด 2", "สารบัญสืบค้นเร็ว — ธุรกรรมที่สอดคล้องกับ SOT (จ.1–จ.18 ค้นเจอใน 2 วิ)", "starter"),
    ("หมวด 3", "แฟ้มสำนวนสืบพยานและซักค้าน (สรุปข้อกฎหมายประกอบสำนวน)", "starter"),
    ("หมวด 4", "รายการธุรกรรม 2 หน้าคู่ ซ้าย–ขวา (ภาพสลิป+แชท เคียงคู่ประเด็นคำให้การ)", "starter"),
    ("หมวด 5", "ใบสรุปข้อมูลและเส้นทางการเงินที่ตรวจพบ (Executive Summary แยกผู้รับโอน)", "standard"),
    ("หมวด 6", "บัญชีคุมพยานหลักฐานดิจิทัล (Forensic Hash Manifest — SHA-256 ครบทุกไฟล์)", "standard"),
    ("หมวด 7", "[SSOT Stream] สายพานคัดกรองความซ้ำซ้อนและล็อกข้อมูลกลางคดี", "standard"),
    ("หมวด 8", "[Agent 1 & 2] คลังบุคคลเป้าหมาย + ผังเส้นทางการเงิน 4 เลน + ยอดสุทธิ Net Loss", "standard"),
    ("หมวด 9", "[Agent 3] นิติวิทยาศาสตร์ภาษา คำพูดลวงคำต่อคำ & จุดตาย (Smoking Gun)", "forensic_pro"),
    ("หมวด 10", "[Agent 4] แฟ้มฟ้องแยกรายบุคคล (Individual Dossiers 3 เล่ม) + หมายเรียก Statement + ปปง.", "forensic_pro"),
    ("หมวด 11", "[Agent 5] Pure Slip SOT (4 การ์ด 6 มิติ — Net Loss, Whale Index, Velocity, Tamper Guard)", "forensic_pro"),
    ("หมวด 12", "[Agent 6] Cross-Exam Simulator 4 จังหวะ + Flip แพ่งเป็นอาญา + ดัชนีพิรุธข้ามไฟล์ (.json/.md)", "forensic_pro"),
]


def pkg_rank(pkg_id):
    return {"starter": 1, "standard": 2, "forensic_pro": 3}[pkg_id]


def render_chapter_card(ch_idx, ch_no, ch_title, min_pkg, pkg_id, body_html, header_badge=""):
    rank = pkg_rank(pkg_id)
    req_rank = pkg_rank(min_pkg)
    unlocked = rank >= req_rank
    min_label = {"starter": "Starter (3,900 บ.)", "standard": "Standard (7,900 บ.)", "forensic_pro": "Forensic Pro (14,900 บ.)"}[min_pkg]
    pkg_label = {"starter": "STARTER", "standard": "STANDARD", "forensic_pro": "FORENSIC PRO"}[pkg_id]

    status_chip = (
        "<span class='chip-ok'>✅ รวมในแพ็กเกจนี้</span>"
        if unlocked else
        f"<span class='chip-lock'>🔒 ปลดล็อกใน {min_label}</span>"
    )
    lock_banner = ""
    if not unlocked:
        lock_banner = f"""
      <div class="lock-overlay-bar">
        <div>
          <strong>🔒 หมวดนี้สงวนสิทธิ์สำหรับแพ็กเกจ {min_label} ขึ้นไป</strong>
          <div style="font-size:8.6pt;color:#78350f;margin-top:2px;">ตัวอย่างด้านล่างแสดงโครงสร้างเอกสารจำลองที่จะได้รับเมื่ออัปเกรดเป็น {min_label}</div>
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
      <span>ตัวอย่างหน้าตาเอกสาร (เคสจำลองสาธิต • {pkg_label})</span>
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
        badge = "<span class='chip-ok'>✅ รวมในแพ็กเกจนี้</span>" if unlocked else f"<span class='chip-lock'>🔒 {req_lbl}</span>"
        toc_rows.append(
            f"<tr class='toc-row' style='{'opacity:0.75;background:#fffbeb;' if not unlocked else ''}'>"
            f"<td style='font-weight:800;white-space:nowrap;'>{ch_no}</td>"
            f"<td>{ch_desc}</td>"
            f"<td style='text-align:center;white-space:nowrap;'>{badge}</td>"
            f"<td style='text-align:center;white-space:nowrap;'><a href='#ch-{idx}' class='btn-jump'>👁️ ดูหน้าตาเอกสาร</a></td></tr>"
        )
        nav_pills.append(f"<a href='#ch-{idx}' class='nav-pill {'pill-lock' if not unlocked else 'pill-ok'}'>{'✓' if unlocked else '🔒'} {ch_no}</a>")

    recipients_rows = "".join(
        f"<tr><td style='font-weight:700;'>{name}</td><td>{role}</td><td style='text-align:center;'>{cnt}</td><td style='text-align:right;font-weight:700;'>{amt}</td><td style='font-size:8.3pt;'>{acct}</td></tr>"
        for name, role, cnt, amt, acct in DEMO_DEFENDANTS
    )

    ch0_body = f"""
      <div class="cover-box" style="background:#18181b;color:#f4f4f5;border-color:#3f3f46;">
        <div style="font-size:8.5pt;color:#7dd3fc;font-weight:800;">OFFLINE INTERACTIVE MIND MAP • แผนผังลำดับคดีสำหรับทนาย (30% / 70%)</div>
        <h2 style="margin:4px 0 6px 0;font-size:13pt;color:#fafafa;">LAWYER_CASE_MINDMAP.html (เปิดดูออฟไลน์ 100% — WebP + HTML Vector)</h2>
        <div style="font-size:9pt;color:#d4d4d8;">แบ่งหน้าจอซ้าย 30% โครงสร้างแตกกิ่งรายการ — ขวา 70% แสดงรายละเอียดสายพานความเชื่อมโยงและปุ่มเปิดไฟล์ WebP/Vector ทันที</div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px;">
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">ชุดแชทตัวอย่าง A</div><div style="font-weight:800;color:#fbbf24;">1–15 พ.ค. 68</div><div style="font-size:8pt;color:#e4e4e7;">310 หน้า A4 • จ.1–จ.14</div></div>
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">ชุดแชทตัวอย่าง B</div><div style="font-weight:800;color:#fbbf24;">18–25 พ.ค. 68</div><div style="font-size:8pt;color:#e4e4e7;">110 หน้า A4 • จ.15–จ.18</div></div>
          <div style="background:#27272a;padding:7px;border-radius:6px;border:1px solid #52525b;"><div style="font-size:8pt;color:#a1a1aa;">บัญชีรับโอนจำลอง</div><div style="font-weight:800;color:#34d399;">3 รายชื่อสมมติ</div><div style="font-size:8pt;color:#e4e4e7;">สุทธิ 118,500.00 บ.</div></div>
        </div>
      </div>"""

    ch1_body = f"""
      <div class="cover-box">
        <div class="cover-kicker">1. รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล • DEMO BOOKLET</div>
        <h1 class="cover-h1">หนังสือรับรองความสมบูรณ์ &amp; รายงานสรุปแฟ้มพยานหลักฐานดิจิทัล</h1>
        <div class="cover-sub"><strong>เลขเรื่องควบคุม:</strong> DE-DEMO-001 • <strong>ผู้แจ้งข้อมูล:</strong> {DEMO_PLAINTIFF} • <strong>คู่กรณีตัวอย่าง:</strong> นาย ก. นามสมมติ กับพวก</div>
        <table class="court-table">
          <tr><th style="width:32%;">ยอดความเสียหายสุทธิ (Net Loss)</th><td><strong style="color:#047857;font-size:11pt;">118,500.00 บาท</strong> (ยอดโอนรวม 125,000.00 บ. หักโอนคืน 6,500.00 บ.)</td></tr>
          <tr><th>ปริมาณหลักฐานตัวอย่าง</th><td>ไฟล์ดิบ <strong>180 ไฟล์</strong> ➔ แปลงเป็น <strong>420 หน้า A4_CANVAS</strong> + สลิปยืนยัน <strong>จ.1–จ.18</strong></td></tr>
          <tr><th>คำรับรองมาตรฐาน ISO/IEC 27037</th><td>ไม่ได้ดัดแปลง แก้ไข เพิ่ม–ลบเนื้อหาจากต้นฉบับ ตรวจเทียบค่าแฮช SHA-256 ครบทุกไฟล์</td></tr>
        </table>
      </div>"""

    ch2_body = """
      <div style="font-size:9pt;color:#334155;margin-bottom:6px;">สารบัญคลิกข้ามไปตรวจสลิปและแชทแต่ละกระทงได้ใน 2 วินาที (ตัวอย่าง 4 รายการแรกจาก จ.1–จ.18):</div>
      <table class="court-table">
        <thead><tr><th style="width:55px;text-align:center;">หมาย</th><th>วัน / เวลาโอน</th><th>ผู้รับโอน (นามสมมติ)</th><th style="text-align:right;">จำนวนเงิน</th><th>เหตุผลประกอบแชทตัวอย่าง</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.1</td><td>12 พ.ค. 68 • 10:15</td><td>นาย ก. นามสมมติ</td><td style="text-align:right;font-weight:800;">5,000.00 บ.</td><td>อ้างเรียกเงินมัดจำสินค้าแล้วไม่จัดส่ง</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.2</td><td>13 พ.ค. 68 • 14:20</td><td>นาย ก. นามสมมติ</td><td style="text-align:right;font-weight:800;">12,000.00 บ.</td><td>อ้างค่าธรรมเนียมเปิดล็อตสินค้าเพิ่มเติม</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.8</td><td>16 พ.ค. 68 • 11:05</td><td>น.ส. ข. นามสมมติ</td><td style="text-align:right;font-weight:800;">8,500.00 บ.</td><td>สั่งโอนเข้าบัญชีเครือข่ายผู้ร่วมกระทำผิดที่ 2</td></tr>
          <tr><td style="text-align:center;font-weight:800;color:#1d4ed8;">จ.15</td><td>20 พ.ค. 68 • 19:40</td><td>นาย ค. นามสมมติ</td><td style="text-align:right;font-weight:800;">2,500.00 บ.</td><td>อ้างค่าปรับเคลียร์ระบบก่อนปิดช่องทางติดต่อ</td></tr>
        </tbody>
      </table>"""

    laws_count = "2 ฐานหลัก (Starter)" if rank == 1 else "ครบ 9 ฐานความผิดอัตโนมัติ (อาญา + แพ่ง + ฟอกเงิน)"
    extra_laws_html = (
        """
        <tr><td><strong>๓. พ.ร.ก.บัญชีม้า / ป.อ. ม.๓๔๓ / ฟอกเงิน</strong></td><td>รับโอนหมุนเวียนหลายบัญชี (3 รายชื่อจำลอง) และฉ้อโกงเป็นปกติธุระ <span class="badge-inline">[Standard / Forensic Pro]</span></td></tr>
        <tr><td><strong>๔. พ.ร.ก.กู้ยืมเงินฯ &amp; ป.พ.พ. ม.๔๒๐, ๔๑๒</strong></td><td>เรียกดอกเบี้ย/ค่าเสียหายคืนเต็มจำนวน พร้อมขอหมายเรียก Statement &amp; ปปง.</td></tr>"""
        if rank >= 2 else
        """<tr><td colspan="2" style="background:#fffbeb;color:#92400e;"><em>* ในแพ็กเกจ Starter แสดงฐานกฎหมายหลัก 2 มาตรา • หากต้องการวิเคราะห์ครบทั้ง 9 ฐานกฎหมาย เลือกแพ็กเกจ Standard ขึ้นไป</em></td></tr>"""
    )
    ch3_body = f"""
      <div style="font-size:9pt;margin-bottom:6px;"><strong>ขอบเขตข้อกฎหมายในแพ็กเกจนี้:</strong> <span style="color:#0369a1;font-weight:800;">{laws_count}</span> • รองรับ ป.วิ.อ. ม.๒๒๖</div>
      <table class="court-table">
        <thead><tr><th style="width:34%;">ฐานความผิด / มาตรา</th><th>พฤติการณ์ตัวอย่างที่ปรับเข้าข้อกฎหมาย</th></tr></thead>
        <tbody>
          <tr><td><strong>๑. ป.อ. ม.๓๔๑ &amp; ม.๙๑ (เรียงกระทง)</strong></td><td>หลอกลวงแสดงข้อความอันเป็นเท็จให้โอนเงินต่างกรรมต่างวาระ</td></tr>
          <tr><td><strong>๒. พ.ร.บ.คอมพิวเตอร์ฯ ม.๑๔(๑)</strong></td><td>นำเข้าข้อมูลอันเป็นเท็จสู่ระบบสนทนาออนไลน์โดยทุจริต</td></tr>
          {extra_laws_html}
        </tbody>
      </table>"""

    ch4_body = f"""
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">แบบฟอร์มพิมพ์ <strong>2 หน้าคู่ (ซ้าย: ภาพหลักฐานสลิป+แชท 1:1 / ขวา: คำให้การและประเด็นนำสืบ)</strong>:</div>
      <div style="display:grid;grid-template-columns:1fr 1.15fr;gap:10px;align-items:start;">
        <div style="border:1.5px solid #0f172a;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;font-size:8.8pt;border-bottom:1px solid #cbd5e1;padding-bottom:4px;margin-bottom:6px;">[หน้าซ้าย] ภาพหลักฐาน จ.1 — นาย ก. นามสมมติ (5,000 บ.)</div>
          <img src="/showcase_demo/a4_canvas_sample.webp" alt="A4 Spread Left Demo" style="width:100%;border-radius:4px;border:1px solid #94a3b8;" />
        </div>
        <div style="border:1.5px solid #0f172a;border-radius:6px;padding:8px;background:#ffffff;font-size:8.6pt;line-height:1.45;">
          <div style="font-weight:800;font-size:8.8pt;border-bottom:1px solid #cbd5e1;padding-bottom:4px;margin-bottom:6px;">[หน้าขวา] คำให้การ &amp; ประเด็นซักค้าน กรรมที่ ๑ (จ.1)</div>
          <div><strong>ผู้โอน:</strong> {DEMO_PLAINTIFF} ➔ <strong>ผู้รับ:</strong> นาย ก. นามสมมติ</div>
          <div><strong>วันที่/ยอดเงิน:</strong> 12 พ.ค. 68 เวลา 10:15 น. • <strong style="color:#b91c1c;">5,000.00 บาท</strong> (DEMO-SLIP-001)</div>
          <div style="margin-top:6px;padding:6px;background:#fef2f2;border-left:3px solid #dc2626;">
            <strong>คำพูดตัวอย่าง:</strong> “รบกวนโอนมัดจำสินค้า 5,000 บาท เข้าบัญชีนาย ก. นามสมมติ ก่อนเที่ยงวันนี้นะครับ เดี๋ยวช่วงเย็นจัดส่งและแจ้งเลขพัสดุทันทีครับ”
          </div>
          <div style="margin-top:6px;"><strong>ประเด็นนำสืบ:</strong> หลอกให้โอนมัดจำสินค้าโดยกำหนดเวลาส่งของชัดเจน แต่เมื่อได้รับเงินกลับไม่ส่งมอบ</div>
        </div>
      </div>"""

    ch5_body = """
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:8px;">
        <div style="padding:8px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#065f46;font-weight:700;">ยอดความเสียหายสุทธิ</div><div style="font-size:13pt;font-weight:900;color:#047857;">฿118,500.00</div></div>
        <div style="padding:8px;background:#f0f9ff;border:1px solid #7dd3fc;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#075985;font-weight:700;">สลิปยืนยันเข้าบัญชี</div><div style="font-size:13pt;font-weight:900;color:#0369a1;">18 รายการ</div></div>
        <div style="padding:8px;background:#faf5ff;border:1px solid #d8b4fe;border-radius:6px;text-align:center;"><div style="font-size:8.5pt;color:#6b21a8;font-weight:700;">บัญชีผู้รับปลายทาง</div><div style="font-size:13pt;font-weight:900;color:#7e22ce;">3 รายชื่อสมมติ</div></div>
      </div>
      <table class="court-table">
        <thead><tr><th>ผู้รับโอน (นามสมมติ)</th><th style="text-align:center;">จำนวนสลิป</th><th style="text-align:right;">ยอดเงินรวม</th><th>กลุ่มหมายพยาน</th></tr></thead>
        <tbody>
          <tr><td><strong>นาย ก. นามสมมติ</strong> (ตัวการหลัก)</td><td style="text-align:center;">12 รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">92,000.00 บ.</td><td>จ.1–จ.7, จ.10–จ.14</td></tr>
          <tr><td><strong>น.ส. ข. นามสมมติ</strong> (บัญชีที่ 2)</td><td style="text-align:center;">4 รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">21,500.00 บ.</td><td>จ.8–จ.9, จ.16–จ.17</td></tr>
          <tr><td><strong>นาย ค. นามสมมติ</strong> (บัญชีที่ 3)</td><td style="text-align:center;">2 รายการ</td><td style="text-align:right;font-weight:800;color:#047857;">5,000.00 บ.</td><td>จ.15, จ.18</td></tr>
        </tbody>
      </table>"""

    ch6_body = """
      <div style="font-size:9pt;color:#334155;margin-bottom:6px;">ตารางตรึงลายนิ้วมือดิจิทัล (SHA-256 Checksum) ของไฟล์ต้นฉบับทุกไฟล์ เพื่อพิสูจน์ว่าไม่มีการตัดต่อหรือแก้ไขไฟล์</div>
      <table class="court-table">
        <thead><tr><th style="width:42px;text-align:center;">ลำดับ</th><th>ชื่อไฟล์ตัวอย่าง (Demo)</th><th style="width:76px;text-align:center;">หมวดหมู่</th><th style="width:74px;text-align:right;">ขนาด</th><th>SHA-256 Digital Fingerprint</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;">1</td><td><code>DEMO_CHAT_SET_A_01.jpg</code></td><td style="text-align:center;">CHAT</td><td style="text-align:right;">340 KB</td><td style="font-family:monospace;font-size:8pt;">9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08</td></tr>
          <tr><td style="text-align:center;">2</td><td><code>DEMO_SLIP_01_5000THB.jpg</code></td><td style="text-align:center;">SLIP</td><td style="text-align:right;">162 KB</td><td style="font-family:monospace;font-size:8pt;">4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a</td></tr>
          <tr><td style="text-align:center;">3</td><td><code>DEMO_CHAT_SET_B_01.jpg</code></td><td style="text-align:center;">CHAT</td><td style="text-align:right;">295 KB</td><td style="font-family:monospace;font-size:8pt;">e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855</td></tr>
        </tbody>
      </table>"""

    ch7_body = """
      <div style="padding:6px 8px;background:#f0f9ff;border:1px solid #bae6fd;border-radius:6px;font-size:8.8pt;margin-bottom:6px;">
        <strong>สถานะสายพาน SSOT:</strong> LOCKED &amp; VERIFIED • หั่นภาพแชทด้วย <code>Dicut_Chat</code> ขนาด <code>807×1115 px</code> • ตัดสลิปซ้ำอัตโนมัติ
      </div>
      <table class="court-table">
        <thead><tr><th style="width:34px;text-align:center;">#</th><th>ไฟล์นำเข้า (ตัวอย่าง)</th><th style="text-align:center;">ประเภทที่จำแนก</th><th>Dicut_Chat Quiet Zone</th><th style="text-align:center;">Sort Gate</th></tr></thead>
        <tbody>
          <tr><td style="text-align:center;">1</td><td><code>DEMO_CHAT_SET_A.jpg</code></td><td style="text-align:center;">TYPE_CHAT</td><td>หั่นได้ 4 หน้า A4 (ไม่ตัดกลางข้อความ)</td><td style="text-align:center;color:#047857;font-weight:800;">PASS</td></tr>
          <tr><td style="text-align:center;">2</td><td><code>DEMO_SLIP_01.jpg</code></td><td style="text-align:center;">TYPE_SLIP_SOLO</td><td>จับคู่เวลา 10:15 น. เข้ากับแชท จ.1</td><td style="text-align:center;color:#047857;font-weight:800;">LOCKED</td></tr>
          <tr><td style="text-align:center;">3</td><td><code>DEMO_SLIP_01_COPY.jpg</code></td><td style="text-align:center;">DUPLICATE_DROP</td><td>ตรวจพบ SHA-256 / Ref ซ้ำ ➔ ตัดทิ้งกันนับเบิ้ล</td><td style="text-align:center;color:#b45309;font-weight:800;">DEDUPED</td></tr>
        </tbody>
      </table>"""

    ch8_body = f"""
      <div style="font-size:8.8pt;margin-bottom:5px;"><strong>Agent 2 — ผังเส้นทางการเงิน 4 เลน (4-Lane Financial Flow):</strong></div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:8px;font-size:8.2pt;">
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 1: ต้นทาง</strong><br>{DEMO_PLAINTIFF}</div>
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 2: พยานหลักฐาน</strong><br>420 หน้า A4 • 18 สลิป</div>
        <div style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;"><strong>Lane 3: บัญชีรับโอน</strong><br>3 รายชื่อจำลอง</div>
        <div style="padding:6px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:5px;"><strong style="color:#065f46;">Lane 4: สุทธิ Net Loss</strong><br><strong style="color:#047857;font-size:10pt;">฿118,500.00</strong></div>
      </div>
      <table class="court-table"><thead><tr><th>ชื่อ–นามสกุล (นามสมมติ)</th><th>บทบาทในคดี</th><th style="text-align:center;">กรรม</th><th style="text-align:right;">ยอดเงิน</th><th>บัญชี (จำลอง)</th></tr></thead><tbody>{recipients_rows}</tbody></table>"""

    ch9_body = """
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">[Agent 3] สกัดคำพูดลวงคำต่อคำ (Verbatim Quote) และชี้ “จุดตายหลักฐาน (Smoking Gun)”:</div>
      <div class="smoking-card">
        <div style="font-weight:800;color:#991b1b;">[จ.1] ข้ออ้าง “มัดจำสินค้าพร้อมส่งทันที” — 5,000.00 บาท (12 พ.ค. 68 • 10:15 น.)</div>
        <div style="margin:3px 0;font-style:italic;color:#1e293b;">“รบกวนโอนมัดจำสินค้า 5,000 บาท เข้าบัญชีนาย ก. นามสมมติ ก่อนเที่ยงวันนี้นะครับ เดี๋ยวช่วงเย็นจัดส่งและแจ้งเลขพัสดุทันทีครับ”</div>
        <div><strong>จุดตาย Smoking Gun:</strong> ระบุคำมั่นเวลาส่งมอบชัดเพื่อให้โอนทันที แต่ไม่ส่งสินค้าจริง</div>
      </div>
      <div class="smoking-card" style="margin-top:6px;">
        <div style="font-weight:800;color:#991b1b;">[จ.2] ข้ออ้าง “ค่าธรรมเนียมปลดล็อกล็อตสินค้า” — 12,000.00 บาท (13 พ.ค. 68 • 14:20 น.)</div>
        <div style="margin:3px 0;font-style:italic;color:#1e293b;">“ต้องโอนค่าประกันล็อตเพิ่มอีก 12,000 บาท ถึงจะปล่อยยอดส่งของออกได้ครับ”</div>
        <div><strong>จุดตาย Smoking Gun:</strong> อ้างเงื่อนไขซ้ำซ้อนบีบให้โอนเพิ่มทั้งที่ยังไม่ส่งของรอบแรก</div>
      </div>"""

    ch10_body = f"""
      <div style="font-size:8.8pt;color:#334155;margin-bottom:6px;">[Agent 4 — เฉพาะแพ็กเกจ Forensic Pro] สำนวนฟ้องร้องแยกเล่มรายบุคคลไม่ปะปนกัน:</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:8.5pt;">
        <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;color:#0f172a;margin-bottom:3px;">ก. แฟ้มฟ้องแยกบุคคล (3 เล่มจำลอง)</div>
          <div>1) <strong>นาย ก. นามสมมติ:</strong> 12 กรรม (92,000 บ.)</div>
          <div>2) <strong>น.ส. ข. นามสมมติ:</strong> 4 กรรม (21,500 บ.)</div>
          <div>3) <strong>นาย ค. นามสมมติ:</strong> 2 กรรม (5,000 บ.)</div>
        </div>
        <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#f8fafc;">
          <div style="font-weight:800;color:#0f172a;margin-bottom:3px;">ข. ร่างหมายเรียกพยานเอกสาร (ป.วิ.อ. ม.๒๒๖)</div>
          <div>ระบุบัญชีธนาคารปลายทาง ขอ Bank Statement ย้อนหลัง, KYC เปิดบัญชี, Audit Log/IP และ CCTV หน้าตู้ ATM</div>
        </div>
      </div>
      <div style="border:1px solid #cbd5e1;border-radius:6px;padding:8px;background:#fef2f2;margin-top:8px;font-size:8.5pt;">
        <div style="font-weight:800;color:#991b1b;">ค. ร่างหนังสือคำร้อง ปปง. ขอให้อายัดทรัพย์สินชั่วคราว (พ.ร.บ.ฟอกเงิน ม.๓(๑๘), ม.๔๘)</div>
        <div>คำร้องส่ง ปปง. ชี้มูลความผิดฉ้อโกงเป็นปกติธุระ (ยอดสุทธิ 118,500.00 บาท) เพื่ออายัดเส้นทางเงินก่อนถูกยักย้าย</div>
      </div>"""

    ch11_body = """
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-bottom:8px;font-size:8.5pt;">
        <div style="padding:7px;background:#ecfdf5;border:1px solid #6ee7b7;border-radius:6px;"><strong>การ์ด ๑: ยอดความเสียหายสุทธิจริง</strong><div style="font-size:12pt;font-weight:900;color:#047857;">฿118,500.00</div><div>ตัดยอดโอนคืน &amp; สลิปซ้ำออก 100%</div></div>
        <div style="padding:7px;background:#f0f9ff;border:1px solid #7dd3fc;border-radius:6px;"><strong>การ์ด ๒: บัญชีปลายทางหลัก (Whale Index)</strong><div style="font-size:12pt;font-weight:900;color:#0369a1;">นาย ก. นามสมมติ (77.6%)</div><div>ตัวการหลักรับเงินสูงสุดของคดี</div></div>
        <div style="padding:7px;background:#fff1f2;border:1px solid #fda4af;border-radius:6px;"><strong>การ์ด ๓: ดัชนีความถี่การโอน (Velocity)</strong><div style="font-size:12pt;font-weight:900;color:#be123c;">18 ธุรกรรม / 14 วัน</div><div>โอนซ้ำถี่ในช่วงบีบบังคับ</div></div>
        <div style="padding:7px;background:#fffbeb;border:1px solid #fcd34d;border-radius:6px;"><strong>การ์ด ๔: Hash &amp; Tamper Guard</strong><div style="font-size:12pt;font-weight:900;color:#b45309;">SHA-256 Clean</div><div>สแกนตัด Ref ซ้ำข้ามไฟล์เรียบร้อย</div></div>
      </div>"""

    ch12_body = f"""
      <div style="display:grid;grid-template-columns:1fr;gap:6px;font-size:8.5pt;line-height:1.4;">
        <div style="padding:7px;border:1px solid #cbd5e1;border-radius:6px;">
          <div style="font-weight:800;color:#0f172a;">แถบ ๑. Cross-Exam Simulator — คำถามซักค้านชี้นำ 4 จังหวะ (ตัวอย่าง จ.1)</div>
          <div><strong>จังหวะ ๑–๔:</strong> ตรึงบัญชีผู้รับโอน ➔ ยืนยันข้อความนัดส่งของในแชท ➔ ชี้ข้อพิรุธไม่ส่งสินค้าตามกำหนด ➔ มัดเจตนาทุจริต</div>
        </div>
        <div style="padding:7px;border:1px solid #6ee7b7;border-radius:6px;background:#ecfdf5;">
          <div style="font-weight:800;color:#065f46;">แถบ ๖. Deep Forensic (จุดพิรุธข้ามชุดแชท + ดัชนี .json/.md)</div>
          <div>• เทียบความขัดแย้งระหว่าง ชุดแชท A กับ ชุดแชท B และบันทึกลงไฟล์ <code>.md</code> + <code>.json</code> อัตโนมัติ</div>
        </div>
      </div>"""

    chapter_bodies = [
        ch0_body, ch1_body, ch2_body, ch3_body, ch4_body, ch5_body,
        ch6_body, ch7_body, ch8_body, ch9_body, ch10_body, ch11_body, ch12_body,
    ]
    chapter_badges = [
        "MindMap Offline", "หน้าปก + คำรับรอง", "Fast Index จ.1–จ.18", "ข้อกฎหมายสำนวน",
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
    .sticky-nav {{ position: sticky; top: 0; z-index: 40; max-width: 840px; margin: 0 auto 12px auto; background: rgba(15, 23, 42, 0.96); backdrop-filter: blur(8px); border: 1px solid #334155; border-top: 0; border-radius: 0 0 12px 12px; padding: 8px 10px; box-shadow: 0 10px 25px rgba(0,0,0,0.45); }}
    .nav-title {{ font-size: 11px; color: #7dd3fc; font-weight: 800; margin-bottom: 5px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; }}
    .nav-pills {{ display: flex; flex-wrap: wrap; gap: 5px; }}
    .nav-pill {{ text-decoration: none; font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 999px; border: 1px solid #334155; background: #1e293b; color: #e2e8f0; }}
    .nav-pill.pill-ok {{ border-color: #10b981; background: rgba(16,185,129,0.16); color: #a7f3d0; }}
    .nav-pill.pill-lock {{ border-color: #b45309; background: rgba(245,158,11,0.12); color: #fde68a; }}
    .a4-page {{ max-width: 840px; margin: 0 auto 16px auto; background: #fff; border-radius: 8px; padding: 16px 20px; box-shadow: 0 12px 30px rgba(0,0,0,0.45); scroll-margin-top: 86px; position: relative; }}
    .a4-page.ch-locked {{ border: 2px dashed #f59e0b; background: #fffdf5; }}
    .page-header {{ display:flex; justify-content:space-between; align-items:center; gap:8px; border-bottom:2px solid #0f172a; padding-bottom:6px; margin-bottom:10px; font-size:10.5pt; font-weight:800; color:#0f172a; flex-wrap:wrap; }}
    .page-footer {{ display:flex; justify-content:space-between; border-top:1px solid #cbd5e1; margin-top:10px; padding-top:6px; font-size:8.5pt; color:#64748b; flex-wrap:wrap; gap:6px; }}
    .cover-box {{ border:2px solid #0f172a; border-radius:6px; padding:12px; margin-bottom:10px; background:#f8fafc; }}
    .cover-kicker {{ font-size:8.5pt; font-weight:800; color:#0369a1; }}
    .cover-h1 {{ margin:2px 0 4px 0; font-size:14.5pt; font-weight:900; }}
    .cover-sub {{ font-size:9.3pt; color:#334155; margin-bottom:8px; }}
    .sec-block {{ border:1px solid #cbd5e1; border-radius:6px; overflow:hidden; margin-bottom:8px; }}
    .sec-head.dark {{ background:#0f172a; color:#fff; padding:6px 10px; font-weight:800; font-size:9.5pt; display:flex; justify-content:space-between; }}
    .court-table {{ width:100%; border-collapse:collapse; font-size:8.7pt; }}
    .court-table th, .court-table td {{ border:1px solid #cbd5e1; padding:5px 7px; text-align:left; vertical-align:middle; }}
    .court-table th {{ background:#f1f5f9; font-weight:800; }}
    .chip-ok {{ display:inline-block; padding:2px 7px; border-radius:5px; background:#dcfce7; color:#166534; font-weight:800; font-size:8.2pt; }}
    .chip-lock {{ display:inline-block; padding:2px 7px; border-radius:5px; background:#fef3c7; color:#92400e; font-weight:800; font-size:8.2pt; }}
    .btn-jump {{ display:inline-block; padding:3px 9px; border-radius:5px; background:#0284c7; color:#fff; text-decoration:none; font-size:8.2pt; font-weight:700; }}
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
      <span>📂 แพ็กเกจปัจจุบัน: {pkg_title} (ปลดล็อก {unlocked_count}/13 หมวด) — คลิกดูหน้าตาเอกสารแต่ละหมวด:</span>
      <span style="color:#fde68a;">Synthetic Demo Data</span>
    </div>
    <div class="nav-pills">{''.join(nav_pills)}</div>
  </div>
  <section id="toc-top" class="a4-page">
    <div class="page-header">
      <div class="ph-left">สารบัญรวมเล่มเอกสารครบทั้ง 12 หมวด (หมวด 0–12) — แยกสิทธิ์ตามแพ็กเกจ</div>
      <div class="ph-right"><span class="chip-ok">{pkg_title}</span></div>
    </div>
    <div class="sec-block">
      <div class="sec-head dark"><span>สารบัญเอกสารทั้งหมด 12 หมวด (หมวด 0 ถึง หมวด 12)</span><span>ปลดล็อก {unlocked_count}/13 หมวด</span></div>
      <div style="padding:4px;">
        <table class="court-table">
          <thead><tr><th style="width:70px;">หมวด</th><th>ชื่อเอกสารและสิ่งที่ลูกค้าได้รับในหมวดนั้น</th><th style="width:135px;text-align:center;">สิทธิ์แพ็กเกจนี้</th><th style="width:118px;text-align:center;">เปิดดูหน้าตา</th></tr></thead>
          <tbody>{''.join(toc_rows)}</tbody>
        </table>
      </div>
    </div>
    <div class="page-footer"><span>ตัวอย่างสารบัญรวมเล่ม COURT_DOCUMENT (ข้อมูลสมมติสาธิต)</span><span>สารบัญกลาง • {pkg_id.upper()}</span></div>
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
        for i, (name, role, cnt, amt, _) in enumerate(DEMO_DEFENDANTS, start=1)
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>ตัวอย่างแฟ้มฟ้องแยกบุคคล (Individual Dossiers — Forensic Pro Demo)</title>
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
      <div>สารบบแฟ้มฟ้องร้องแยกรายบุคคล (INDIVIDUAL TRIAL BINDERS — DEMO)</div>
      <div style="color:#0369a1;">แยกฟ้อง 3 รายชื่อสมมติ</div>
    </div>
    <div style="font-size:9.5pt;color:#334155;margin-bottom:8px;">
      <strong>ผู้เสียหาย (นามสมมติ):</strong> {DEMO_PLAINTIFF} • แยกแฟ้ม 1 คน = 1 เล่ม เพื่อไม่ให้พยานหลักฐานปะปนกัน:
    </div>
    <table class="court-table">
      <thead><tr><th style="width:70px;text-align:center;">รหัส</th><th>ชื่อ–นามสกุล (นามสมมติ) / สถานะ</th><th style="width:90px;text-align:center;">จำนวนกรรม</th><th style="width:120px;text-align:right;">ยอดตามกรรม</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <div class="sec-block">
      <div class="sec-head">ตัวอย่างปกแฟ้ม DEF-01: นาย ก. นามสมมติ — ตัวการหลัก (12 กรรม = 92,000.00 บาท)</div>
      <div class="sec-content">
        <div>• <strong>ฐานความผิด (Agent 4):</strong> ป.อ. ม.๓๔๑ (ฉ้อโกง), ม.๓๔๓ (ปกติธุระ), ม.๙๑ (เรียงกระทง ๑๒ กรรม), พ.ร.บ.คอมพิวเตอร์ฯ ม.๑๔(๑)</div>
        <div>• <strong>ตัวอย่างกรรมที่ ๑ (จ.1 — 5,000.00 บ.):</strong> “รบกวนโอนมัดจำสินค้า 5,000 บาท เข้าบัญชีนาย ก. นามสมมติ ก่อนเที่ยงวันนี้นะครับ”</div>
      </div>
    </div>
    <div class="page-footer"><span>ตัวอย่าง Individual Dossier (ข้อมูลสมมติสาธิต)</span><span>หน้าตัวอย่าง 1</span></div>
  </section>
</body>
</html>"""
    out_p = os.path.join(OUT_DIR, "individual_binder_sample.html")
    with open(out_p, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return out_p


def build_lawyer_mindmap_demo():
    """Offline interactive 30/70 Split MindMap Tree for Synthetic Demo Case (WebP + HTML Vector)."""
    html_doc = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ตัวอย่าง LAWYER_CASE_MINDMAP.html (30/70 Tree Demo)</title>
  <style>
    :root {{ --z950:#09090b; --z900:#121216; --z850:#18191f; --z800:#27272a; --z700:#3f3f46; --z400:#a1a1aa; --z200:#e4e4e7; --z100:#f4f4f5; --amb:#fbbf24; --sky:#38bdf8; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--z950); color:var(--z100); font-family:"Sarabun","Tahoma",sans-serif; font-size:14px; line-height:1.52; padding:12px; font-variant-numeric:tabular-nums; }}
    .wrap {{ max-width:1280px; margin:0 auto; display:flex; flex-direction:column; gap:10px; }}
    .topbar {{ background:var(--z900); border:1px solid var(--z800); border-radius:12px; padding:12px 14px; }}
    .pipe-strip {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(175px,1fr)); gap:8px; margin-top:10px; }}
    .pipe-step {{ background:var(--z850); border:1px solid var(--z800); border-radius:9px; padding:8px 10px; cursor:pointer; text-align:left; font-family:inherit; color:inherit; }}
    .pipe-step:hover {{ border-color:var(--sky); }}
    .pipe-k {{ font-size:11px; color:var(--z400); }}
    .pipe-v {{ font-size:13.5px; font-weight:800; color:var(--amb); margin-top:1px; }}
    .split-shell {{ display:grid; grid-template-columns:minmax(255px, 30%) minmax(0, 70%); gap:12px; align-items:start; }}
    .tree-pane {{ background:var(--z900); border:1px solid var(--z800); border-radius:12px; padding:12px; position:sticky; top:10px; max-height:calc(100vh - 24px); overflow:auto; }}
    .detail-pane {{ background:var(--z900); border:1px solid var(--z800); border-radius:12px; padding:16px 18px; min-height:460px; }}
    .tree-root-btn {{ width:100%; display:flex; align-items:center; justify-content:space-between; gap:8px; padding:9px 11px; border-radius:9px; border:1px solid var(--z700); background:var(--z850); color:#fafafa; font-weight:800; font-size:13px; cursor:pointer; font-family:inherit; text-align:left; }}
    .tree-root-btn.is-active {{ border-color:var(--amb); background:rgba(251,191,36,0.12); color:#fef3c7; }}
    .tree-trunk {{ margin:8px 0 0 11px; padding-left:12px; border-left:2px solid var(--z700); display:flex; flex-direction:column; gap:6px; }}
    .tree-branch {{ position:relative; }}
    .tree-branch::before {{ content:""; position:absolute; left:-12px; top:16px; width:10px; height:2px; background:var(--z700); }}
    .branch-btn {{ width:100%; display:flex; align-items:flex-start; justify-content:space-between; gap:6px; padding:7px 9px; border-radius:8px; border:1px solid var(--z800); background:var(--z950); color:var(--z200); font-size:12.5px; font-weight:700; cursor:pointer; font-family:inherit; text-align:left; }}
    .branch-btn.is-active {{ border-color:var(--sky); background:rgba(56,189,248,0.12); color:#fff; }}
    .branch-chev {{ font-size:11px; color:var(--z400); transition:transform 0.2s; margin-top:2px; flex-shrink:0; }}
    .branch-btn.is-expanded .branch-chev {{ transform:rotate(90deg); color:var(--amb); }}
    .branch-sub {{ display:none; margin:5px 0 2px 10px; padding-left:10px; border-left:1.5px dashed var(--z700); flex-direction:column; gap:4px; }}
    .branch-sub.is-open {{ display:flex; }}
    .leaf-btn {{ position:relative; width:100%; padding:6px 8px; border-radius:7px; border:1px solid transparent; background:rgba(24,25,31,0.65); color:#d4d4d8; font-size:12px; font-family:inherit; text-align:left; cursor:pointer; display:flex; flex-direction:column; gap:1px; }}
    .leaf-btn::before {{ content:""; position:absolute; left:-10px; top:13px; width:8px; height:1.5px; background:var(--z700); }}
    .leaf-btn.is-active {{ background:rgba(251,191,36,0.14); border-color:var(--amb); color:#fef3c7; font-weight:700; }}
    .leaf-meta {{ font-size:10.8px; color:var(--z400); }}
    .crumb {{ display:flex; align-items:center; flex-wrap:wrap; gap:6px; font-size:12px; color:var(--z400); padding-bottom:10px; border-bottom:1px solid var(--z800); margin-bottom:12px; }}
    .crumb-pill {{ padding:2px 8px; border-radius:999px; background:rgba(56,189,248,0.14); border:1px solid rgba(56,189,248,0.35); color:#7dd3fc; font-weight:700; font-size:11.5px; }}
    .flow-chain {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:8px; margin:12px 0; }}
    .flow-node {{ background:var(--z950); border:1px solid var(--z800); border-radius:10px; padding:10px 11px; }}
    .flow-lbl {{ font-size:11px; color:var(--sky); font-weight:800; }}
    .flow-val {{ font-size:13px; color:#fafafa; font-weight:700; margin-top:2px; }}
    .detail-card {{ background:var(--z950); border:1px solid var(--z800); border-radius:10px; padding:12px 14px; margin-top:10px; font-size:13px; }}
    .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; background:rgba(56,189,248,0.16); border:1px solid rgba(56,189,248,0.4); color:#7dd3fc; }}
    .btn-open {{ padding:6px 11px; border-radius:8px; border:1px solid #38bdf8; background:#0284c7; color:#fff; font-size:12px; font-weight:700; cursor:pointer; font-family:inherit; }}
    .btn-vec {{ padding:6px 11px; border-radius:8px; border:1px solid #f59e0b; background:rgba(245,158,11,0.18); color:#fde68a; font-size:12px; font-weight:700; cursor:pointer; font-family:inherit; }}
    .btn-link {{ padding:4px 9px; border-radius:6px; border:1px solid var(--z700); background:var(--z850); color:var(--z200); font-size:11.5px; font-weight:700; cursor:pointer; font-family:inherit; margin:3px 4px 0 0; }}
    .viewer-modal {{ position:fixed; inset:0; background:rgba(0,0,0,0.88); display:none; align-items:center; justify-content:center; padding:16px; z-index:50; }}
    .viewer-modal.open {{ display:flex; }}
    .viewer-box {{ width:100%; max-width:900px; height:86vh; background:#18181b; border:1px solid #52525b; border-radius:12px; display:flex; flex-direction:column; overflow:hidden; }}
    @media (max-width: 780px) {{ .split-shell {{ grid-template-columns:1fr; }} .tree-pane {{ position:static; max-height:none; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <h2 style="margin:0;font-size:16.5px;color:#fafafa;">🗺️ ตัวอย่าง LAWYER_CASE_MINDMAP.html (โครงสร้าง 30% / 70% • WebP + HTML Vector)</h2>
        <span class="pill">กรณีศึกษาจำลอง (Synthetic Demo) • {DEMO_PLAINTIFF}</span>
      </div>
      <div class="pipe-strip">
        <button type="button" class="pipe-step" onclick="selectNode('root')"><div class="pipe-k">① ภาพรวมสายพานสาธิต</div><div class="pipe-v">180 ไฟล์ ➔ 420 หน้า A4</div></button>
        <button type="button" class="pipe-step" onclick="selectNode('b_chat1')"><div class="pipe-k">② ช่วงที่ 1 (ช่องทางหลัก)</div><div class="pipe-v">ชุดแชท A • 14 กระทง</div></button>
        <button type="button" class="pipe-step" onclick="selectNode('b_chat2')"><div class="pipe-k">③ ช่วงที่ 2 (แชทเจรจา)</div><div class="pipe-v">ชุดแชท B • 4 กระทง</div></button>
        <button type="button" class="pipe-step" onclick="selectNode('b_targets')"><div class="pipe-k">④ ผู้รับโอนจำลอง</div><div class="pipe-v">3 รายชื่อ • สุทธิ 118,500 บ.</div></button>
      </div>
    </div>

    <div class="split-shell">
      <aside class="tree-pane" aria-label="โครงสร้างคดี Mind Map (โซนซ้าย 30%)">
        <div style="font-size:11.5px;font-weight:800;color:#a1a1aa;margin-bottom:6px;">โครงสร้างสายพาน (คลิกแตกหัวข้อ)</div>
        <div id="treeRoot"></div>
      </aside>
      <main class="detail-pane" aria-label="รายละเอียดความเชื่อมโยง (โซนขวา 70%)" id="detailPane"></main>
    </div>
  </div>

  <div id="previewModal" class="viewer-modal" role="dialog" aria-modal="true">
    <div class="viewer-box">
      <div style="padding:10px 14px;background:#09090b;border-bottom:1px solid #27272a;display:flex;justify-content:space-between;align-items:center;">
        <strong id="previewTitle" style="font-size:13.5px;color:#fde68a;">ตัวอย่างเอกสารจำลอง</strong>
        <button type="button" class="btn-open" style="background:#27272a;border-color:#52525b;" onclick="closePreview()">✕ ปิด</button>
      </div>
      <div id="previewStage" style="flex:1;overflow:auto;background:#0f172a;"></div>
    </div>
  </div>

  <script>
    const urlPkg = (new URLSearchParams(location.search)).get('pkg') || 'forensic_pro';
    const docPath = `/showcase_demo/court_document_${{urlPkg}}.html`;
    let activeId = 'demo_a1';
    const expanded = {{ b_chat1: true, b_chat2: true, b_targets: true }};

    const TREE = [
      {{
        id: 'b_chat1',
        title: '1. การสนทนาช่วงที่ 1 (1–15 พ.ค. 68)',
        meta: 'ชุดแชท A • 310 หน้า • จ.1–จ.14',
        crumb: ['โครงสร้างคดีสาธิต', 'ช่วงที่ 1 (ชุดแชท A)'],
        headline: 'ชุดแชทตัวอย่าง A: การชักชวนโอนมัดจำสินค้าและค่าประกันล็อต',
        chain: [['ช่วงเวลา', '1 – 15 พ.ค. 68'], ['หน้า A4 WebP', '310 หน้า (Dicut_Chat)'], ['รายการโอน', 'จ.1–จ.14 (92,000.00 บ.)']],
        summaryHtml: `<div class="detail-card"><strong>📌 ตัวอย่างการเชื่อมโยง:</strong> คลิกข้อย่อยทางซ้ายเพื่อดูไฟล์ WebP A4 และ HTML Vector สำหรับชั้นศาล</div>`,
        children: [
          {{
            id: 'demo_a1',
            title: 'ชุด A1 (1–7 พ.ค. 68) • จ.1–จ.7',
            meta: '165 หน้า WebP A4 • 48,000 บ.',
            crumb: ['โครงสร้างคดีสาธิต', 'ช่วงที่ 1', 'ชุด A1 (จ.1–จ.7)'],
            headline: 'ชุดแชท A1: คำสั่งโอนมัดจำครั้งแรก (จ.1–จ.7)',
            chain: [['คู่สนทนาจำลอง', '{DEMO_PLAINTIFF} ⇄ นาย ก.'], ['ไฟล์ A4 เบาพิเศษ', '165 หน้า WebP A4'], ['สรุปคำฟ้อง', 'HTML Vector หมวด 0–12']],
            summaryHtml: `
              <div class="detail-card">
                <div>• แสดงการจัดคู่แชทคำต่อคำกับสลิป จ.1 พร้อมเอกสาร HTML Vector:</div>
                <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">
                  <button type="button" class="btn-open" onclick="openPreview('เปิดฉบับเบา (WebP A4 Demo)','img','/showcase_demo/a4_canvas_sample.webp')">🖼️ เปิดดูฉบับเบา (WebP A4)</button>
                  <button type="button" class="btn-vec" onclick="openPreview('เปิดฉบับเบา (HTML Vector Demo)','html',docPath)">📑 เปิดดูฉบับเบา (HTML Vector)</button>
                </div>
              </div>`
          }},
          {{
            id: 'demo_a2',
            title: 'ชุด A2 (8–15 พ.ค. 68) • จ.8–จ.14',
            meta: '145 หน้า WebP A4 • 44,000 บ.',
            crumb: ['โครงสร้างคดีสาธิต', 'ช่วงที่ 1', 'ชุด A2 (จ.8–จ.14)'],
            headline: 'ชุดแชท A2: กระจายยอดโอนเข้าบัญชีเครือข่ายที่ 2',
            chain: [['ช่วงเวลา', '8 – 15 พ.ค. 68'], ['บัญชีเชื่อมโยง', 'นาย ก. & น.ส. ข. (นามสมมติ)'], ['ยอดรวมช่วงนี้', '44,000.00 บาท']],
            summaryHtml: `<div class="detail-card"><div>• เริ่มมีการให้โอนเข้าบัญชีเครือข่าย <strong>น.ส. ข. นามสมมติ</strong></div><div style="margin-top:8px;"><button type="button" class="btn-link" onclick="selectNode('demo_t2')">🔗 ดูข้อมูลบัญชี น.ส. ข. นามสมมติ ➔</button></div></div>`
          }}
        ]
      }},
      {{
        id: 'b_chat2',
        title: '2. การสนทนาช่วงที่ 2 (18–25 พ.ค. 68)',
        meta: 'ชุดแชท B • 110 หน้า • จ.15–จ.18',
        crumb: ['โครงสร้างคดีสาธิต', 'ช่วงที่ 2 (ชุดแชท B)'],
        headline: 'ชุดแชทตัวอย่าง B: ทวงถามคืนเงินและปิดช่องทางติดต่อ',
        chain: [['ช่วงเวลา', '18 – 25 พ.ค. 68'], ['หน้า A4 WebP', '110 หน้า'], ['ยอดสุทธิหลังหักคืน', '118,500.00 บ. (หักคืน 6,500 บ.)']],
        summaryHtml: `<div class="detail-card"><div>• มีหลักฐานโอนคืนบางส่วน 6,500 บาท ก่อนปิดแชท (ระบบ Net Loss หักออกให้อัตโนมัติ)</div><div style="margin-top:8px;"><button type="button" class="btn-vec" onclick="openPreview('เปิดดู HTML Vector (สรุปยอดสุทธิ)','html',docPath)">📑 เปิดดูสรุปคำฟ้อง (HTML Vector)</button></div></div>`,
        children: []
      }},
      {{
        id: 'b_targets',
        title: '3. บุคคลเป้าหมายตัวอย่าง (3 รายสมมติ)',
        meta: 'แยกเล่มรายบุคคล • 118,500.00 บ.',
        crumb: ['โครงสร้างคดีสาธิต', 'บุคคลเป้าหมาย (3 รายสมมติ)'],
        headline: 'ผังผู้รับโอนเงินตัวอย่าง 3 รายชื่อ (Synthetic Demo)',
        chain: [['ผู้เสียหายสมมติ', '{DEMO_PLAINTIFF}'], ['ตัวการหลัก', 'นาย ก. นามสมมติ (92,000 บ.)'], ['ผู้รับโอนร่วม', 'น.ส. ข. & นาย ค. นามสมมติ']],
        summaryHtml: `<div class="detail-card"><button type="button" class="btn-open" onclick="openPreview('ตัวอย่าง Individual Dossier (HTML Vector)','html','/showcase_demo/individual_binder_sample.html')">📘 เปิดดูตัวอย่างแฟ้มแยกฟ้องรายบุคคล</button></div>`,
        children: [
          {{ id: 'demo_t1', title: 'DEF-01 • นาย ก. นามสมมติ', meta: '12 กรรม • 92,000.00 บ.', crumb: ['โครงสร้างคดีสาธิต', 'บุคคลเป้าหมาย', 'นาย ก. นามสมมติ'], headline: 'DEF-01: นาย ก. นามสมมติ (ตัวการหลัก)', chain: [['ชุดแชทที่สั่งโอน', 'ชุดแชท A1, A2'], ['จำนวนกรรม', '12 กรรม (92,000 บ.)'], ['ฐานความผิด', 'ป.อ. ม.341 + คอมฯ ม.14(1)']], summaryHtml: `<div class="detail-card"><button type="button" class="btn-open" onclick="openPreview('DEF-01 (Demo)','html','/showcase_demo/individual_binder_sample.html')">📘 เปิดดูปกแฟ้มรายบุคคล</button></div>` }},
          {{ id: 'demo_t2', title: 'DEF-02 • น.ส. ข. นามสมมติ', meta: '4 กรรม • 21,500.00 บ.', crumb: ['โครงสร้างคดีสาธิต', 'บุคคลเป้าหมาย', 'น.ส. ข. นามสมมติ'], headline: 'DEF-02: น.ส. ข. นามสมมติ (บัญชีรับโอนที่ 2)', chain: [['ชุดแชทที่สั่งโอน', 'ชุดแชท A2'], ['จำนวนกรรม', '4 กรรม (21,500 บ.)'], ['คำขอศาล', 'ป.อ. ม.83/86 + บัญชีม้า']], summaryHtml: `<div class="detail-card">แยกแฟ้มเฉพาะรายการเข้าบัญชี น.ส. ข.</div>` }},
          {{ id: 'demo_t3', title: 'DEF-03 • นาย ค. นามสมมติ', meta: '2 กรรม • 5,000.00 บ.', crumb: ['โครงสร้างคดีสาธิต', 'บุคคลเป้าหมาย', 'นาย ค. นามสมมติ'], headline: 'DEF-03: นาย ค. นามสมมติ (บัญชีรับโอนที่ 3)', chain: [['ชุดแชทที่สั่งโอน', 'ชุดแชท B'], ['จำนวนกรรม', '2 กรรม (5,000 บ.)'], ['คำขอศาล', 'หมายเรียก Statement & ปปง.']], summaryHtml: `<div class="detail-card">แยกแฟ้มเฉพาะรายการเข้าบัญชี นาย ค.</div>` }}
        ]
      }}
    ];

    const ROOT_NODE = {{
      id: 'root',
      crumb: ['โครงสร้างคดีสาธิต', 'ภาพรวมสายพาน End-to-End'],
      headline: 'ภาพรวมสายพานจำลองของระบบ (180 ไฟล์ ➔ 420 หน้า A4 ➔ จ.1–จ.18 ➔ 3 รายชื่อสมมติ)',
      chain: [['1. หั่นแชท WebP A4', '180 ไฟล์ ➔ 420 หน้า'], ['2. สกัดธุรกรรม', 'จ.1–จ.18 (สุทธิ 118,500 บ.)'], ['3. ส่งศาล & แยกฟ้อง', '3 รายชื่อจำลอง + 12 หมวด']],
      summaryHtml: `<div class="detail-card">คลิกหัวข้อทางโซนซ้าย (30%) เพื่อดูโครงสร้างและเปิดไฟล์ WebP + HTML Vector ทางโซนขวา (70%)</div>`
    }};

    function findNode(id) {{
      if (id === 'root') return ROOT_NODE;
      for (const b of TREE) {{
        if (b.id === id) return b;
        for (const c of (b.children || [])) if (c.id === id) return c;
      }}
      return ROOT_NODE;
    }}
    function toggleBranch(bid) {{ expanded[bid] = !expanded[bid]; activeId = bid; renderAll(); }}
    function selectNode(id) {{
      activeId = id;
      for (const b of TREE) if (b.id === id || (b.children || []).some(c => c.id === id)) expanded[b.id] = true;
      renderAll();
    }}
    function renderAll() {{
      document.getElementById('treeRoot').innerHTML = `
        <button type="button" class="tree-root-btn ${{activeId === 'root' ? 'is-active' : ''}}" onclick="selectNode('root')">
          <span>📌 ภาพรวมโครงสร้างสาธิต</span><span style="font-size:11px;color:#fbbf24;">3 กิ่ง</span>
        </button>
        <div class="tree-trunk" role="tree">
          ${{TREE.map(b => {{
            const isExp = Boolean(expanded[b.id]);
            const isAct = activeId === b.id;
            const hasC = (b.children || []).length > 0;
            return `<div class="tree-branch">
              <button type="button" class="branch-btn ${{isExp ? 'is-expanded' : ''}} ${{isAct ? 'is-active' : ''}}" aria-expanded="${{isExp}}" onclick="${{hasC ? `toggleBranch('${{b.id}}')` : `selectNode('${{b.id}}')`}}">
                <div><div>${{b.title}}</div><div class="leaf-meta">${{b.meta}}</div></div>
                ${{hasC ? '<span class="branch-chev">▶</span>' : ''}}
              </button>
              ${{hasC ? `<div class="branch-sub ${{isExp ? 'is-open' : ''}}">${{b.children.map(c => `<button type="button" class="leaf-btn ${{activeId === c.id ? 'is-active' : ''}}" onclick="selectNode('${{c.id}}')"><span>${{c.title}}</span><span class="leaf-meta">${{c.meta}}</span></button>`).join('')}}</div>` : ''}}
            </div>`;
          }}).join('')}}
        </div>`;

      const node = findNode(activeId);
      document.getElementById('detailPane').innerHTML = `
        <div class="crumb"><span>📍 เส้นทางสายพาน:</span>${{node.crumb.map((x, i) => `${{i > 0 ? '<span>➔</span>' : ''}}<span class="${{i === node.crumb.length - 1 ? 'crumb-pill' : ''}}">${{x}}</span>`).join('')}}</div>
        <h3 style="margin:0 0 8px 0;font-size:17px;color:#fafafa;">${{node.headline}}</h3>
        <div class="flow-chain">${{node.chain.map((st, idx) => `<div class="flow-node"><div class="flow-lbl">ขั้นตอน ${{idx + 1}} • ${{st[0]}}</div><div class="flow-val">${{st[1]}}</div></div>`).join('')}}</div>
        ${{node.summaryHtml}}`;
    }}
    function openPreview(title, kind, src) {{
      document.getElementById('previewTitle').innerText = title;
      const st = document.getElementById('previewStage');
      st.innerHTML = kind === 'img'
        ? `<div style="padding:14px;text-align:center;"><img src="${{src}}" style="max-width:100%;border-radius:6px;border:1px solid #334155;" /></div>`
        : `<iframe src="${{src}}" style="width:100%;height:100%;border:0;background:#fff;"></iframe>`;
      document.getElementById('previewModal').classList.add('open');
    }}
    function closePreview() {{ document.getElementById('previewModal').classList.remove('open'); }}
    renderAll();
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
            "raw_files": 180,
            "a4_canvas_pages": 420,
            "exhibit_counts": 18,
            "gross_thb": 125000.0,
            "net_thb": 118500.0,
        },
        "markitdown_preview": (
            f"# บันทึกความรู้พยานหลักฐานดิจิทัล (MarkItDown Synthetic Sample)\n\n"
            f"- **ผู้เสียหาย (นามสมมติ):** {DEMO_PLAINTIFF}\n"
            f"- **คู่กรณีจำลอง:** นาย ก. นามสมมติ\n"
            f"- **ชุดแชทตัวอย่าง:** ชุดแชท A1 (12 พ.ค. 2568 • เวลา 10:12–10:15 น.)\n\n"
            "## ข้อความสำคัญที่ตรวจพบอัตโนมัติ\n"
            "- `[มัดจำสินค้า / กำหนดเวลาส่ง]` *(นาย ก. นามสมมติ)*: \"รบกวนโอนมัดจำสินค้า 5,000 บาท เข้าบัญชีนาย ก. นามสมมติ ก่อนเที่ยงวันนี้นะครับ เดี๋ยวช่วงเย็นจัดส่งและแจ้งเลขพัสดุทันทีครับ\"\n"
            "- `[สลิปยืนยัน จ.1]` **5,000.00 บาท** | ผู้โอน: นายสมชาย ใจดี ➔ ผู้รับ: นาย ก. นามสมมติ (`DEMO-SLIP-001`)\n"
        ),
        "legal_triggers_preview": {
            "total_hits_demo": 2,
            "categories": {
                "ชักชวนโอนมัดจำ": 1,
                "เรียกเงินเพิ่มเติม": 1,
            },
            "hits": [
                {
                    "exhibit": "จ.1",
                    "speaker": "นาย ก. นามสมมติ",
                    "keywords": ["โอนมัดจำสินค้า", "นัดส่งทันที"],
                    "text": "รบกวนโอนมัดจำสินค้า 5,000 บาท ... เดี๋ยวช่วงเย็นจัดส่งและแจ้งเลขพัสดุทันทีครับ",
                    "statutes": ["ป.อ. ม.341", "พ.ร.บ.คอมฯ ม.14(1)", "ป.พ.พ. ม.420"]
                },
                {
                    "exhibit": "จ.2",
                    "speaker": "นาย ก. นามสมมติ",
                    "keywords": ["เรียกค่าธรรมเนียมเพิ่ม"],
                    "text": "ต้องโอนค่าประกันล็อตเพิ่มอีก 12,000 บาท ถึงจะปล่อยยอดส่งของออกได้ครับ",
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
