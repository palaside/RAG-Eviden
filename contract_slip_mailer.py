import argparse
import base64
import hashlib
import html as html_lib
import json
import os
import re
import smtplib
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from email.message import EmailMessage

import cv2
import numpy as np
import pytesseract
from PIL import Image

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(REPO_ROOT, ".env")

THAI_BANK_CODES = {
    "002": "BBL (กรุงเทพ)",
    "004": "KBANK (กสิกรไทย)",
    "006": "KTB (กรุงไทย)",
    "011": "TTB (ทหารไทยธนชาต)",
    "014": "SCB (ไทยพาณิชย์)",
    "022": "CIMB Thai",
    "024": "UOB (ยูโอบี)",
    "025": "BAY (กรุงศรีอยุธยา)",
    "030": "GSB (ออมสิน)",
    "033": "GHB (อาคารสงเคราะห์)",
    "034": "BAAC (ธ.ก.ส.)",
    "069": "KKP (เกียรตินาคินภัทร)",
    "073": "LHFG (แลนด์ แอนด์ เฮ้าส์)",
}


def load_dotenv_dict():
    out = {}
    if os.path.exists(ENV_PATH):
        try:
            with open(ENV_PATH, "r", encoding="utf-8") as f:
                for raw in f:
                    line = raw.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    out[k] = v
        except Exception:
            pass
    for k, v in os.environ.items():
        if k not in out and v:
            out[k] = v
    return out


def parse_tlv(s):
    res = {}
    i = 0
    n = len(s or "")
    while i + 4 <= n:
        tag = s[i : i + 2]
        ln_str = s[i + 2 : i + 4]
        if not ln_str.isdigit():
            break
        ln = int(ln_str)
        val = s[i + 4 : i + 4 + ln]
        res[tag] = val
        i += 4 + ln
    return res


def parse_emvco_thai_qr(qr_text):
    """Parse Thai BOT Mini-QR EMVCo TLV string (Tag 00 -> 00:AID, 01:BankCode, 02:TransRef)."""
    if not qr_text or len(qr_text) < 12:
        return None
    top = parse_tlv(qr_text.strip())
    info = {
        "raw": qr_text.strip(),
        "bank_code": "",
        "bank_name": "",
        "qr_ref_id": "",
        "country": top.get("58", ""),
        "valid_format": False,
    }
    tag00 = top.get("00", "")
    if tag00:
        sub = parse_tlv(tag00)
        bcode = sub.get("01", "")
        tref = sub.get("02", "")
        if bcode or tref:
            info["bank_code"] = bcode
            info["bank_name"] = THAI_BANK_CODES.get(bcode, f"Bank#{bcode}" if bcode else "")
            info["qr_ref_id"] = tref
            info["valid_format"] = len(tref) >= 8
    return info


def decode_qr_from_image(img_path):
    """Try OpenCV QRCodeDetector across Unicode-safe imdecode + upscaled/thresholded corner crops."""
    try:
        buf = np.fromfile(img_path, dtype=np.uint8)
        img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    except Exception:
        img = None
    if img is None:
        return None
    det = cv2.QRCodeDetector()
    h, w = img.shape[:2]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    top_right = img[0 : int(h * 0.7), int(w * 0.45) : w]
    mid_right = img[int(h * 0.15) : int(h * 0.85), int(w * 0.4) : w]
    candidates = [img, gray, top_right, mid_right]
    for crop in (gray, top_right, mid_right):
        up2 = cv2.resize(crop if crop.ndim == 2 else cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        up3 = cv2.resize(crop if crop.ndim == 2 else cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), None, fx=3.0, fy=3.0, interpolation=cv2.INTER_CUBIC)
        _, th2 = cv2.threshold(up2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        _, th3 = cv2.threshold(up3, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        candidates.extend([up2, th2, up3, th3])

    for cand in candidates:
        try:
            data, _, _ = det.detectAndDecode(cand)
            if data and len(data.strip()) >= 10:
                return data.strip()
        except Exception:
            pass
    return None


def _run_local_ocr(img_path):
    """Lightweight offline Tesseract tha+eng OCR (uses zero external API credits)."""
    try:
        with Image.open(img_path) as im:
            im = im.convert("RGB")
            if im.width < 1100:
                scale = 2 if im.width >= 500 else 3
                im = im.resize((im.width * scale, im.height * scale), Image.Resampling.LANCZOS)
            txt = pytesseract.image_to_string(im, lang="tha+eng", config="--psm 6")
            return (txt or "").replace("\u0e4d\u0e32", "ำ").replace("ํา", "ำ")
    except Exception:
        return ""


def extract_slip_fields_from_ocr(ocr_text):
    text = ocr_text or ""
    flat = re.sub(r"\s+", " ", text)

    # Amount extraction (prefer amount near จำนวนเงิน / บาท, fallback decimal)
    amt = 0.0
    m_amt = re.search(r"จำนวนเงิน[^\d]{0,18}([\d,]+\.\d{2})", flat)
    if not m_amt:
        m_amt = re.search(r"([\d,]+\.\d{2})\s*บาท", flat)
    if not m_amt:
        vals = [float(x.replace(",", "")) for x in re.findall(r"(?<!\d)([\d,]+\.\d{2})(?!\d)", flat)]
        nonzero = [v for v in vals if 1.0 <= v < 50_000_000]
        if nonzero:
            amt = max(nonzero)
    else:
        amt = float(m_amt.group(1).replace(",", ""))

    # Reference ID extraction
    ref_id = ""
    for pat in (
        r"รหัสอ้างอิง[:\s]*([A-Za-z0-9]{10,32})",
        r"เลขที่รายการ[:\s]*([A-Za-z0-9]{10,32})",
        r"\b([0-9]{14,26}|[A-Za-z0-9]{15,28})\b",
    ):
        m_ref = re.search(pat, flat)
        if m_ref:
            cand = m_ref.group(1).strip()
            if not re.fullmatch(r"0+", cand):
                ref_id = cand
                break

    # Receiver & Account
    receiver = ""
    m_rec = re.search(r"(?:ไปยัง|ผู้รับเงิน|To)\s+([^\n]{3,60})", text)
    if m_rec:
        receiver = re.sub(r"\s+", " ", m_rec.group(1)).strip()
    accts = re.findall(r"(?:XXX[-\s]?[X\d]{1,4}[-\s]?[\dX]{3,6}(?:[-\s]?\d)?|\d{3}-\d-\d{5}-\d)", flat)

    bank = ""
    for b_kw in ("กสิกรไทย", "KBANK", "กรุงไทย", "KTB", "ไทยพาณิชย์", "SCB", "กรุงเทพ", "BBL", "กรุงศรี", "BAY", "ออมสิน", "GSB", "TTB", "พร้อมเพย์", "PromptPay"):
        if b_kw.lower() in flat.lower():
            bank = b_kw
            break

    is_slip_doc = bool(
        re.search(r"(โอนเงินสำเร็จ|ทำรายการสำเร็จ|รหัสอ้างอิง|จำนวนเงิน|ค่าธรรมเนียม|ไปยัง|พร้อมเพย์|Transfer)", flat, re.IGNORECASE)
    )
    return {
        "amount": round(amt, 2),
        "ocr_ref_id": ref_id,
        "receiver": receiver,
        "accounts_found": accts[:4],
        "bank": bank,
        "is_slip_doc": is_slip_doc,
        "ocr_preview": flat[:350],
    }


def _try_external_bank_api(env, qr_raw, expected_amount):
    """Pluggable Bank Slip Verification API (SlipOK / EasySlip / Thunder when keys exist in .env)."""
    slipok_key = env.get("SLIPOK_API_KEY", "").strip()
    slipok_branch = env.get("SLIPOK_BRANCH_ID", "").strip()
    easyslip_key = env.get("EASYSLIP_API_KEY", "").strip()
    thunder_key = env.get("THUNDER_API_KEY", "").strip()

    if slipok_key and slipok_branch and qr_raw:
        url = f"https://api.slipok.com/api/line/apikey/{slipok_branch}"
        payload = json.dumps({"data": qr_raw, "amount": expected_amount or 0, "log": True}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"x-authorization": slipok_key, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8", errors="replace"))
            d = body.get("data") or {}
            return {
                "provider": "SLIPOK",
                "called": True,
                "success": bool(body.get("success")),
                "amount": float(d.get("amount") or 0),
                "trans_ref": d.get("transRef") or "",
                "receiver_name": (d.get("receiver") or {}).get("displayName") or "",
                "raw": body,
            }
        except Exception as e:
            return {"provider": "SLIPOK", "called": True, "success": False, "error": str(e)}

    if easyslip_key and qr_raw:
        url = "https://developer.easyslip.com/api/v1/verify"
        payload = json.dumps({"payload": qr_raw}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Authorization": f"Bearer {easyslip_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8", errors="replace"))
            d = body.get("data") or {}
            return {
                "provider": "EASYSLIP",
                "called": True,
                "success": body.get("status") == 200,
                "amount": float((d.get("amount") or {}).get("amount") or 0),
                "trans_ref": d.get("transRef") or "",
                "receiver_name": ((d.get("receiver") or {}).get("account") or {}).get("name", {}).get("th", ""),
                "raw": body,
            }
        except Exception as e:
            return {"provider": "EASYSLIP", "called": True, "success": False, "error": str(e)}

    if thunder_key and qr_raw:
        url = "https://api.thunder.in.th/v1/verify"
        payload = json.dumps({"payload": qr_raw}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Authorization": f"Bearer {thunder_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8", errors="replace"))
            d = body.get("data") or {}
            return {
                "provider": "THUNDER",
                "called": True,
                "success": body.get("status") == 200,
                "amount": float((d.get("amount") or {}).get("amount") or 0),
                "trans_ref": d.get("transRef") or "",
                "receiver_name": ((d.get("receiver") or {}).get("account") or {}).get("name", {}).get("th", ""),
                "raw": body,
            }
        except Exception as e:
            return {"provider": "THUNDER", "called": True, "success": False, "error": str(e)}

    return {"provider": "LOCAL_QR_OCR", "called": False}


def _load_ledger(ledger_path):
    if os.path.exists(ledger_path):
        try:
            with open(ledger_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            pass
    return []


def _save_ledger(ledger_path, items):
    os.makedirs(os.path.dirname(ledger_path), exist_ok=True)
    with open(ledger_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def verify_slip(slip_path, expected_amount, ledger_path, record_to_ledger=False, contract_id=""):
    env = load_dotenv_dict()
    with open(slip_path, "rb") as f:
        raw_bytes = f.read()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()

    qr_raw = decode_qr_from_image(slip_path)
    qr_info = parse_emvco_thai_qr(qr_raw) if qr_raw else None
    ocr_text = _run_local_ocr(slip_path)
    ocr_info = extract_slip_fields_from_ocr(ocr_text)

    effective_ref = (qr_info.get("qr_ref_id") if qr_info else "") or ocr_info.get("ocr_ref_id") or ""
    effective_amt = ocr_info.get("amount") or 0.0

    # Bank API if configured
    bank_api = _try_external_bank_api(env, qr_raw, expected_amount)
    if bank_api.get("called") and bank_api.get("success"):
        if bank_api.get("amount", 0) > 0:
            effective_amt = bank_api["amount"]
        if bank_api.get("trans_ref"):
            effective_ref = bank_api["trans_ref"]
        if bank_api.get("receiver_name"):
            ocr_info["receiver"] = bank_api["receiver_name"]

    ledger = _load_ledger(ledger_path)
    dup_sha = any(it.get("sha256") == sha256 for it in ledger)
    dup_ref = bool(effective_ref) and any(it.get("ref_id") == effective_ref for it in ledger)

    exp_rec_name = env.get("EXPECTED_RECEIVER_NAME", "").strip()
    exp_rec_acct = re.sub(r"[^0-9]", "", env.get("EXPECTED_RECEIVER_ACCT", ""))

    receiver_ok = True
    receiver_note = "ตรวจพบข้อมูลผู้รับโอนบนสลิป"
    if exp_rec_name:
        norm_ocr = re.sub(r"\s+", "", ocr_info.get("ocr_preview", "")).lower()
        norm_exp = re.sub(r"\s+", "", exp_rec_name).lower()
        if norm_exp not in norm_ocr:
            receiver_ok = False
            receiver_note = f"ชื่อบัญชีผู้รับบนสลิปไม่ตรงกับ '{exp_rec_name}'"
        else:
            receiver_note = f"ชื่อผู้รับตรงกับบัญชีรับเงิน '{exp_rec_name}'"
    elif exp_rec_acct:
        digits_ocr = re.sub(r"[^0-9]", "", ocr_info.get("ocr_preview", ""))
        tail4 = exp_rec_acct[-4:] if len(exp_rec_acct) >= 4 else exp_rec_acct
        if tail4 and tail4 not in digits_ocr:
            receiver_ok = False
            receiver_note = f"เลขท้ายบัญชีผู้รับไม่ตรงกับ '...{tail4}'"
        else:
            receiver_note = f"เลขท้ายบัญชีผู้รับตรงกับ '...{tail4}'"
    else:
        receiver_note = "ยังไม่ล็อกบัญชีรับปลายทางใน .env (ตรวจแบบเปิด)"

    exp_amt = float(expected_amount or 0.0)
    amount_ok = True
    amount_note = f"ยอดบนสลิป {effective_amt:,.2f} บาท"
    if exp_amt > 0:
        if effective_amt <= 0:
            amount_ok = False
            amount_note = f"ไม่พบยอดเงินชัดเจนบนสลิป (ค่าจ้างที่ระบุ {exp_amt:,.2f} บาท)"
        elif effective_amt + 0.01 < exp_amt:
            amount_ok = False
            amount_note = f"ยอดโอน ({effective_amt:,.2f} บ.) น้อยกว่าค่าสัญญาจ้าง ({exp_amt:,.2f} บ.)"
        else:
            amount_note = f"ยอดโอนตรง/ครบถ้วน ({effective_amt:,.2f} บ. / ค่าจ้าง {exp_amt:,.2f} บ.)"

    qr_valid = bool(qr_info and qr_info.get("valid_format"))
    reasons = []
    if dup_sha:
        reasons.append("สลิปภาพซ้ำกับรายการที่เคยส่งเข้ามาแล้วในระบบ")
    if dup_ref:
        reasons.append(f"รหัสอ้างอิงสลิป ({effective_ref}) เคยถูกใช้งานไปแล้ว (กันสลิปซ้ำ)")
    if not ocr_info.get("is_slip_doc") and not qr_valid:
        reasons.append("ภาพที่แนบไม่พบโครงสร้างสลิปโอนเงินหรือ QR Code ธนาคาร")
    if not receiver_ok:
        reasons.append(receiver_note)
    if not amount_ok:
        reasons.append(amount_note)
    if bank_api.get("called") and not bank_api.get("success"):
        reasons.append(f"Bank API ({bank_api.get('provider')}) ปฏิเสธรายการ: {bank_api.get('error') or 'ตรวจสอบไม่ผ่าน'}")

    passed = len(reasons) == 0
    mode = "BANK_API_VERIFIED" if (bank_api.get("called") and bank_api.get("success")) else "LOCAL_QR_OCR_VERIFIED"

    result = {
        "passed": passed,
        "mode": mode,
        "bank_api_configured": bool(bank_api.get("called")),
        "bank_api_provider": bank_api.get("provider"),
        "sha256": sha256,
        "duplicate_image": dup_sha,
        "duplicate_ref": dup_ref,
        "qr_detected": bool(qr_raw),
        "qr_valid_format": qr_valid,
        "qr_bank": (qr_info or {}).get("bank_name", ""),
        "ref_id": effective_ref,
        "amount": effective_amt,
        "expected_amount": exp_amt,
        "amount_ok": amount_ok,
        "amount_note": amount_note,
        "receiver_detected": ocr_info.get("receiver", ""),
        "receiver_ok": receiver_ok,
        "receiver_note": receiver_note,
        "bank_detected": (qr_info or {}).get("bank_name") or ocr_info.get("bank") or "-",
        "reasons": reasons,
    }

    if passed and record_to_ledger:
        ledger.append({
            "contract_id": contract_id,
            "sha256": sha256,
            "ref_id": effective_ref,
            "amount": effective_amt,
            "mode": mode,
            "recorded_at": datetime.now().isoformat(),
        })
        _save_ledger(ledger_path, ledger)

    return result


def send_contract_email_alert(contract_meta, contract_dir):
    env = load_dotenv_dict()
    gmail_user = env.get("GMAIL_USER", "").strip()
    gmail_pass = env.get("GMAIL_APP_PASSWORD", "").strip()
    to_email = env.get("ALERT_TO_EMAIL", "").strip() or gmail_user

    cid = contract_meta.get("contract_id", "-")
    ctrl_no = contract_meta.get("control_no", "-")
    client_name = contract_meta.get("client_name", "-")
    client_phone = contract_meta.get("client_phone", "-")
    client_email = contract_meta.get("client_email", "-")
    fee = float(contract_meta.get("contract_fee") or 0.0)
    pkg_name = contract_meta.get("package_name") or "-"
    fee_bd = contract_meta.get("fee_breakdown") or "-"
    rush_txt = "⚡ งานด่วนไม่เกิน 48 ชม." if contract_meta.get("rush_48h") else "มาตรฐานไม่เกิน 7 วัน"
    bk_txt = f" (อ้างอิง BackUp เดิม: {contract_meta.get('existing_control_no')})" if contract_meta.get("is_backup_update") and contract_meta.get("existing_control_no") else ""
    deliv_items = contract_meta.get("package_deliverables") or []
    deliv_plain = "\n".join(f"  ✓ {d}" for d in deliv_items) or "  -"
    deliv_html = "".join(f"<li>{html_lib.escape(str(d))}</li>" for d in deliv_items)
    sent_date = contract_meta.get("submitted_date_th", "-")
    due_date = contract_meta.get("due_date_th", "-")
    slip = contract_meta.get("slip_verification") or {}
    files = contract_meta.get("evidence_files") or []

    files_text = "\n".join(
        f"  {i+1}. {f.get('name')} ({f.get('size_kb', '-')} KB) | SHA-256: {f.get('sha256', '-')}"
        for i, f in enumerate(files)
    ) or "  -"

    files_rows = "".join(
        f"<tr><td style='padding:6px;border:1px solid #cbd5e1;'>{i+1}</td>"
        f"<td style='padding:6px;border:1px solid #cbd5e1;'>{html_lib.escape(str(f.get('name')))}</td>"
        f"<td style='padding:6px;border:1px solid #cbd5e1;'>{html_lib.escape(str(f.get('size_kb', '-')))} KB</td>"
        f"<td style='padding:6px;border:1px solid #cbd5e1;font-family:monospace;font-size:11px;'>{html_lib.escape(str(f.get('sha256', '-')))}</td></tr>"
        for i, f in enumerate(files)
    )

    subject = f"[DIGITAL EVIDENCE] คำร้องสัญญาจ้างใหม่ {ctrl_no} — {pkg_name} — {client_name} (฿{fee:,.2f})"
    plain_body = (
        f"มีการส่งใบสัญญาว่าจ้างใหม่เข้าสู่ระบบ DIGITAL EVIDENCE\n"
        f"=====================================================\n"
        f"รหัสสัญญา: {cid} | เลขควบคุม: {ctrl_no}\n"
        f"ผู้ว่าจ้าง: {client_name} | โทร/Line: {client_phone} | อีเมล: {client_email}\n"
        f"แพ็กเกจ: {pkg_name}{bk_txt} ({rush_txt})\n"
        f"ค่าสัญญาจ้างสุทธิ: {fee:,.2f} บาท ({fee_bd})\n"
        f"วันที่ส่งไฟล์: {sent_date} | กำหนดรับงาน: {due_date}\n"
        f"ผลตรวจสลิป: {slip.get('mode', '-')} | ผ่าน={slip.get('passed')} | ยอด={slip.get('amount', 0):,.2f} บ. | Ref={slip.get('ref_id') or '-'}\n"
        f"ติ๊กยืนยันท้ายสัญญาครบทั้ง 3 ข้อ: YES (เวลา: {contract_meta.get('consent_timestamp', '-')})\n"
        f"\nขอบเขตงานที่ต้องส่งมอบตามแพ็กเกจ:\n{deliv_plain}\n"
        f"\nรายการไฟล์หลักฐานต้นฉบับ ({len(files)} ไฟล์):\n{files_text}\n"
    )
    html_body = f"""<!DOCTYPE html>
<html lang="th"><body style="font-family:Sarabun,Tahoma,sans-serif;background:#f8fafc;padding:20px;color:#0f172a;">
  <div style="max-width:720px;margin:0 auto;background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:20px;">
    <h2 style="margin:0 0 8px 0;color:#0f172a;">📄 แจ้งเตือนใบสัญญาว่าจ้างใหม่ — DIGITAL EVIDENCE</h2>
    <p style="margin:0 0 14px 0;color:#475569;font-size:13px;">รหัสสัญญา: <strong>{html_lib.escape(cid)}</strong> | เลขควบคุม: <strong>{html_lib.escape(ctrl_no)}</strong></p>
    <table style="width:100%;border-collapse:collapse;font-size:13px;margin-bottom:14px;">
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ผู้ว่าจ้าง / ผู้แจ้ง</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(client_name)}</strong> (โทร/Line: {html_lib.escape(client_phone)} • อีเมล: {html_lib.escape(client_email)})</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">แพ็กเกจที่เลือก</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(str(pkg_name))}</strong>{html_lib.escape(bk_txt)} • {html_lib.escape(rush_txt)}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ค่าสัญญาจ้างสุทธิ</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{fee:,.2f} บาท</strong> <span style="font-size:11.5px;color:#475569;">({html_lib.escape(str(fee_bd))})</span></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">วันส่งไฟล์ / กำหนดรับ</th><td style="padding:6px;border:1px solid #cbd5e1;">ส่งวันที่ {html_lib.escape(sent_date)} ➔ <strong>รับงานไม่เกินวันที่ {html_lib.escape(due_date)}</strong> ({html_lib.escape(rush_txt)})</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ผลตรวจสลิปค่าจ้าง</th><td style="padding:6px;border:1px solid #cbd5e1;">โหมด: <strong>{html_lib.escape(str(slip.get('mode', '-')))}</strong> | ยอดบนสลิป: {float(slip.get('amount') or 0):,.2f} บ. | Ref: <code>{html_lib.escape(str(slip.get('ref_id') or '-'))}</code> | ผู้รับ: {html_lib.escape(str(slip.get('receiver_note') or '-'))}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ยืนยันเงื่อนไข 3 ข้อท้ายสัญญา</th><td style="padding:6px;border:1px solid #cbd5e1;color:#047857;"><strong>✓ ลูกค้าติ๊กยืนยันครบทั้ง 3 ข้อแล้ว</strong> ({html_lib.escape(str(contract_meta.get('consent_timestamp', '-')))})</td></tr>
    </table>
    {f'<div style="margin-bottom:12px;padding:10px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;font-size:12px;"><strong>ขอบเขตที่ลูกค้าเลือก:</strong><ul style="margin:4px 0 0 18px;padding:0;">{deliv_html}</ul></div>' if deliv_html else ''}
    <h4 style="margin:12px 0 6px 0;">รายการไฟล์หลักฐานต้นฉบับ (แหล่งข้อมูลอ้างอิงหลักเพียงแหล่งเดียว)</h4>
    <table style="width:100%;border-collapse:collapse;font-size:12px;">
      <thead><tr style="background:#f1f5f9;"><th style="padding:6px;border:1px solid #cbd5e1;">#</th><th style="padding:6px;border:1px solid #cbd5e1;">ชื่อไฟล์</th><th style="padding:6px;border:1px solid #cbd5e1;">ขนาด</th><th style="padding:6px;border:1px solid #cbd5e1;">SHA-256</th></tr></thead>
      <tbody>{files_rows}</tbody>
    </table>
  </div>
</body></html>"""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = gmail_user or "noreply@digitalevidence.local"
    msg["To"] = to_email or "owner@digitalevidence.local"
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    preview_path = os.path.join(contract_dir, "email_alert_preview.eml")
    with open(preview_path, "wb") as ef:
        ef.write(bytes(msg))

    if not (gmail_user and gmail_pass and to_email):
        return {
            "email_sent": False,
            "email_status": "SAVED_LOCAL_PREVIEW_ONLY",
            "email_reason": "ยังไม่ได้กรอก GMAIL_USER / GMAIL_APP_PASSWORD ในระบบ",
            "preview_file": os.path.basename(preview_path),
        }

    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20, context=ctx) as server:
            server.login(gmail_user, gmail_pass)
            server.send_message(msg)
        return {
            "email_sent": True,
            "email_status": "GMAIL_SMTP_SENT",
            "sent_to": to_email,
            "preview_file": os.path.basename(preview_path),
        }
    except Exception as e:
        return {
            "email_sent": False,
            "email_status": "SMTP_SEND_FAILED",
            "email_reason": str(e),
            "preview_file": os.path.basename(preview_path),
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["verify_slip", "send_email"])
    ap.add_argument("--slip-path", default="")
    ap.add_argument("--expected-amount", type=float, default=0.0)
    ap.add_argument("--ledger-path", default="")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--contract-id", default="")
    ap.add_argument("--contract-dir", default="")
    ap.add_argument("--meta-file", default="")
    args = ap.parse_args()

    if args.action == "verify_slip":
        res = verify_slip(
            args.slip_path,
            args.expected_amount,
            args.ledger_path,
            record_to_ledger=args.record,
            contract_id=args.contract_id,
        )
        print(json.dumps(res, ensure_ascii=False))
    elif args.action == "send_email":
        with open(args.meta_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        res = send_contract_email_alert(meta, args.contract_dir)
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
