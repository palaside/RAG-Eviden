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
from email.utils import make_msgid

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

    # Receiver & Account (handle same-line and next-line Thai slip headers)
    receivers_found = []
    for m_rec in re.finditer(r"(?:ไปยัง|ถึง|ผู้รับ(?:เงิน|โอน)?|To)\s*[:\n\r ]+([^\n\r]{3,75})", text, flags=re.IGNORECASE):
        cand = re.sub(r"\s+", " ", m_rec.group(1)).strip()
        cand = re.split(r"(?:กรุงไทย|กสิกรไทย|ไทยพาณิชย์|กรุงเทพ|กรุงศรี|ออมสิน|พร้อมเพย์|KBANK|KTB|SCB|BBL|BAY|GSB|TTB|XXX|PromptPay|\d{3,})", cand, maxsplit=1, flags=re.IGNORECASE)[0].strip(" :-•|")
        if len(cand) >= 3 and cand not in receivers_found:
            receivers_found.append(cand)
    receiver = receivers_found[0] if receivers_found else ""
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
        "receivers_found": receivers_found,
        "accounts_found": accts[:4],
        "bank": bank,
        "is_slip_doc": is_slip_doc,
        "ocr_preview": flat[:350],
        "ocr_full": flat,
    }


THAI_HONORIFIC_RE = re.compile(r"^(?:นางสาว|น\.ส\.|นาย|นาง|ด\.ช\.|ด\.ญ\.|ว่าที่\s*ร\.ต\.|ร\.ต\.ท\.|ร\.ต\.อ\.|พ\.ต\.ท\.|mr\.|mrs\.|ms\.)\s*", flags=re.IGNORECASE)


def normalize_thai_person_tokens(name):
    s = re.sub(r"\s+", " ", str(name or "").strip())
    while True:
        nxt = THAI_HONORIFIC_RE.sub("", s).strip()
        if nxt == s:
            break
        s = nxt
    toks = [t.lower() for t in re.split(r"\s+", s) if t and not re.fullmatch(r"[*\-_.]+", t)]
    return toks


def target_matches_receiver(target_name, rec_name):
    t_toks = normalize_thai_person_tokens(target_name)
    r_toks = normalize_thai_person_tokens(rec_name)
    if len(t_toks) < 2 or not r_toks:
        return False
    t_first, t_last = t_toks[0], t_toks[1]
    r_first = r_toks[0]
    r_last = r_toks[1] if len(r_toks) > 1 else ""
    if t_first != r_first:
        return False
    if r_last and "*" not in r_last and len(r_last) >= 2:
        return t_last == r_last
    if r_last:
        # Masked surname on slip (e.g. "ร***" -> initial "ร")
        clean_init = re.sub(r"[*.\s]+", "", r_last)
        return bool(clean_init) and t_last.startswith(clean_init)
    # Only first name token parsed: accept only if full first+last substring appears in raw rec_name
    return (t_first + t_last) in re.sub(r"\s+", "", str(rec_name or "").lower())


def scan_evidence_receivers(evidence_dir, target_names=None, limit=25):
    img_exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    arch_exts = {".zip", ".rar", ".7z", ".pdf"}
    receivers = []
    has_archive_or_pdf = False
    scanned = 0
    if os.path.isdir(evidence_dir):
        for fn in sorted(os.listdir(evidence_dir)):
            fp = os.path.join(evidence_dir, fn)
            if not os.path.isfile(fp):
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext in arch_exts:
                has_archive_or_pdf = True
                continue
            if ext not in img_exts:
                continue
            if scanned >= limit:
                continue
            scanned += 1
            txt = _run_local_ocr(fp)
            info = extract_slip_fields_from_ocr(txt)
            if info.get("is_slip_doc") or info.get("receivers_found"):
                for rec in info.get("receivers_found", []):
                    if len(normalize_thai_person_tokens(rec)) >= 1 and rec not in receivers:
                        receivers.append(rec)

    unmatched = []
    for tn in (target_names or []):
        toks = normalize_thai_person_tokens(tn)
        if len(toks) < 2:
            unmatched.append(tn)
            continue
        if receivers and not has_archive_or_pdf:
            if not any(target_matches_receiver(tn, rec) for rec in receivers):
                unmatched.append(tn)

    return {
        "ok": True,
        "scanned_images": scanned,
        "has_archive_or_pdf": has_archive_or_pdf,
        "receivers": receivers,
        "unmatched_targets": unmatched,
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
    ocr_all_txt = (ocr_info.get("ocr_full") or ocr_info.get("ocr_preview") or "") + " " + (ocr_info.get("receiver") or "")
    norm_ocr = re.sub(r"\s+", "", ocr_all_txt).lower()
    digits_ocr = re.sub(r"[^0-9]", "", ocr_all_txt)
    tail4 = exp_rec_acct[-4:] if len(exp_rec_acct) >= 4 else exp_rec_acct

    if exp_rec_name or exp_rec_acct:
        name_matched = False
        acct_matched = False
        if exp_rec_name:
            clean_exp = re.sub(r"^(?:นางสาว|น\.ส\.|นาย|นาง|mr\.|mrs\.|ms\.)\s*", "", exp_rec_name, flags=re.IGNORECASE).strip()
            name_tokens = [t.lower() for t in re.split(r"\s+", clean_exp) if t]
            first_tok = name_tokens[0] if name_tokens else re.sub(r"\s+", "", exp_rec_name).lower()
            last_tok = name_tokens[1] if len(name_tokens) > 1 else ""
            norm_exp = re.sub(r"\s+", "", exp_rec_name).lower()
            if norm_exp in norm_ocr or (first_tok and first_tok in norm_ocr and (not last_tok or last_tok in norm_ocr or f"{first_tok}{last_tok[0]}" in norm_ocr)):
                name_matched = True
        if tail4 and tail4 in digits_ocr:
            acct_matched = True

        if exp_rec_name and exp_rec_acct:
            if name_matched or acct_matched:
                receiver_note = f"ผู้รับตรงกับบัญชี '{exp_rec_name}' (...{tail4})"
            else:
                receiver_ok = False
                receiver_note = f"ชื่อ/เลขบัญชีผู้รับบนสลิปไม่ตรงกับ '{exp_rec_name}' (...{tail4})"
        elif exp_rec_name:
            if name_matched:
                receiver_note = f"ชื่อผู้รับตรงกับบัญชี '{exp_rec_name}'"
            else:
                receiver_ok = False
                receiver_note = f"ชื่อบัญชีผู้รับบนสลิปไม่ตรงกับ '{exp_rec_name}'"
        else:
            if acct_matched:
                receiver_note = f"เลขท้ายบัญชีผู้รับตรงกับ '...{tail4}'"
            else:
                receiver_ok = False
                receiver_note = f"เลขท้ายบัญชีผู้รับไม่ตรงกับ '...{tail4}'"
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
        "ocr_ref_id": str(ocr_info.get("ocr_ref_id") or ""),
        "qr_ref_id": str((qr_info or {}).get("qr_ref_id") or ""),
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


def _build_contract_msgid(contract_id, suffix="spec"):
    h = hashlib.sha256(f"{contract_id}:{suffix}".encode("utf-8")).hexdigest()[:24]
    clean_suf = re.sub(r"[^a-z0-9.]", "", str(suffix or "spec").lower()) or "spec"
    return f"<{h}.{clean_suf}@digitalevidence.app>"


def _build_thread_reply_meta(env, contract_meta):
    """Build RFC-5322 Gmail thread reply headers linking back to the initial Spec Alert email."""
    gmail_user = env.get("GMAIL_USER", "").strip()
    owner_email = (env.get("ALERT_TO_EMAIL", "").strip() or gmail_user).lower()
    client_email = str(contract_meta.get("client_email") or "").strip()
    same_mailbox = (not client_email) or (bool(owner_email) and client_email.lower() == owner_email)

    alert_info = contract_meta.get("email_alert") or {}
    cid = contract_meta.get("contract_id", "-")
    orig_msg_id = str(alert_info.get("message_id") or _build_contract_msgid(cid, "spec")).strip()
    orig_subj = str(alert_info.get("subject") or "").strip()
    if not orig_subj:
        spec_id = (contract_meta.get("job_spec") or {}).get("spec_id") or f"SPEC-{cid[-6:].upper()}"
        queue_no = contract_meta.get("queue_no") or "-"
        slip_ref = str((contract_meta.get("job_spec") or {}).get("slip_ref_id") or (contract_meta.get("slip_verification") or {}).get("ref_id") or "-").strip()
        fee = float(contract_meta.get("contract_fee") or 0.0)
        client_name = contract_meta.get("client_name", "-")
        orig_subj = f"[DIGITAL EVIDENCE] ใบสเป็ค {spec_id} | คิว {queue_no} | Ref:{slip_ref} — {client_name} (฿{fee:,.2f})"
    reply_subj = orig_subj if orig_subj.lower().startswith("re:") else f"Re: {orig_subj}"
    return {
        "owner_email": env.get("ALERT_TO_EMAIL", "").strip() or gmail_user,
        "same_mailbox": same_mailbox,
        "in_reply_to": orig_msg_id,
        "references": orig_msg_id,
        "reply_subject": reply_subj,
    }


def _dispatch_email(env, to_addr, subject, plain_body, html_body, preview_path, message_id="", in_reply_to="", references=""):
    gmail_user = env.get("GMAIL_USER", "").strip()
    gmail_pass = env.get("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()
    msg_id = message_id or make_msgid(domain="digitalevidence.app")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = gmail_user or "noreply@digitalevidence.local"
    msg["To"] = to_addr or "owner@digitalevidence.local"
    msg["Message-ID"] = msg_id
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to
    if references:
        msg["References"] = references
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    with open(preview_path, "wb") as ef:
        ef.write(bytes(msg))

    if not (gmail_user and gmail_pass and to_addr):
        return {
            "email_sent": False,
            "email_status": "SAVED_LOCAL_PREVIEW_ONLY",
            "email_reason": "ยังไม่ได้กรอก GMAIL_USER / GMAIL_APP_PASSWORD หรืออีเมลปลายทาง",
            "preview_file": os.path.basename(preview_path),
            "message_id": msg_id,
            "subject": subject,
        }

    last_err = None
    for mode in ("ssl465", "starttls587"):
        try:
            ctx = ssl.create_default_context()
            if mode == "ssl465":
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20, context=ctx) as server:
                    server.login(gmail_user, gmail_pass)
                    server.send_message(msg)
            else:
                with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
                    server.ehlo()
                    server.starttls(context=ctx)
                    server.ehlo()
                    server.login(gmail_user, gmail_pass)
                    server.send_message(msg)
            return {
                "email_sent": True,
                "email_status": "GMAIL_SMTP_SENT",
                "sent_to": to_addr,
                "preview_file": os.path.basename(preview_path),
                "message_id": msg_id,
                "subject": subject,
            }
        except smtplib.SMTPAuthenticationError as auth_e:
            return {
                "email_sent": False,
                "email_status": "SMTP_AUTH_FAILED",
                "email_reason": f"ชื่ออีเมลหรือ App Password 16 หลักไม่ถูกต้อง ({auth_e.smtp_code}: {auth_e.smtp_error.decode('utf-8', 'ignore') if isinstance(auth_e.smtp_error, bytes) else auth_e.smtp_error})",
                "preview_file": os.path.basename(preview_path),
                "message_id": msg_id,
                "subject": subject,
            }
        except Exception as e:
            last_err = e

    err_txt = str(last_err)
    if "unexpectedly closed" in err_txt.lower():
        err_txt = "Google ปิดการเชื่อมต่อหลังตรวจสอบสิทธิ์ไม่ผ่าน (กรุณาเช็ก App Password 16 หลักของบัญชีผู้ส่งอีกครั้ง)"
    return {
        "email_sent": False,
        "email_status": "SMTP_SEND_FAILED",
        "email_reason": err_txt,
        "preview_file": os.path.basename(preview_path),
        "message_id": msg_id,
        "subject": subject,
    }


def send_contract_email_alert(contract_meta, contract_dir):
    env = load_dotenv_dict()
    gmail_user = env.get("GMAIL_USER", "").strip()
    to_email = env.get("ALERT_TO_EMAIL", "").strip() or gmail_user

    cid = contract_meta.get("contract_id", "-")
    queue_no = contract_meta.get("queue_no") or "-"
    ctrl_no = contract_meta.get("control_no", "-")
    client_name = contract_meta.get("client_name", "-")
    client_phone = contract_meta.get("client_phone", "-")
    client_email = contract_meta.get("client_email", "-")
    lock_pw = contract_meta.get("lock_password") or ""
    pw_owner_txt = lock_pw if lock_pw else "(ลูกค้าไม่ได้ตั้งรหัส)"
    fee = float(contract_meta.get("contract_fee") or 0.0)
    pkg_name = contract_meta.get("package_name") or "-"
    fee_bd = contract_meta.get("fee_breakdown") or "-"
    rush_txt = "⚡ งานด่วนไม่เกิน 48 ชม." if contract_meta.get("rush_48h") else "มาตรฐานไม่เกิน 7 วัน"
    bk_txt = f" (อ้างอิง BackUp เดิม: {contract_meta.get('existing_control_no')})" if contract_meta.get("is_backup_update") and contract_meta.get("existing_control_no") else ""
    deliv_items = contract_meta.get("package_deliverables") or []
    deliv_plain = "\n".join(f"  ✓ {d}" for d in deliv_items) or "  -"
    deliv_html = "".join(f"<li>{html_lib.escape(str(d))}</li>" for d in deliv_items)
    targets = contract_meta.get("target_persons") or []
    targets_plain = "\n".join(
        f"  {i+1}. {t.get('name', '-')} [{t.get('role_label') or t.get('role') or 'อัตโนมัติ'}]"
        for i, t in enumerate(targets)
    ) or "  (ให้ระบบคัดแยกอัตโนมัติจากไฟล์)"
    targets_html = "<br>".join(
        f"{i+1}. <strong>{html_lib.escape(str(t.get('name', '-')))}</strong> ({html_lib.escape(str(t.get('role_label') or t.get('role') or 'อัตโนมัติ'))})"
        for i, t in enumerate(targets)
    ) or "ให้ระบบคัดแยกอัตโนมัติจากไฟล์"
    sent_date = contract_meta.get("submitted_date_th", "-")
    slip = contract_meta.get("slip_verification") or {}
    files = contract_meta.get("evidence_files") or []
    job_spec = contract_meta.get("job_spec") or {}
    spec_id = job_spec.get("spec_id") or f"SPEC-{cid[-6:].upper()}"
    slip_ref_exact = str(job_spec.get("slip_ref_id") or slip.get("ref_id") or "").strip()
    slip_ocr_ref = str(job_spec.get("slip_ocr_ref_id") or slip.get("ocr_ref_id") or "").strip()
    slip_ocr_extra_html = (
        f" <span style='color:#475569;font-size:11.5px;'>(พิมพ์บนภาพสลิป: <code>{html_lib.escape(slip_ocr_ref)}</code>)</span>"
        if slip_ocr_ref and slip_ocr_ref != slip_ref_exact else ""
    )
    approve_url = str(contract_meta.get("approve_url") or "").strip()
    approve_url_public = str(contract_meta.get("approve_url_public") or "").strip()
    approve_url_lan = str(contract_meta.get("approve_url_lan") or "").strip()
    approve_url_local = str(contract_meta.get("approve_url_local") or approve_url or "").strip()
    c_key = contract_meta.get("customer_key") or job_spec.get("customer_key") or ""
    c_key_pat = contract_meta.get("customer_key_pattern") or job_spec.get("customer_key_pattern") or "000-DDMMYY-HHMM-00000-00-XXXX"
    c_key_display = c_key if c_key else f"ออกรหัสจริงเมื่อกดรับงาน ({c_key_pat})"
    feats = job_spec.get("features") or {}
    spec_mods = [
        ("รวมเล่ม PDF + จัดหน้าแชท A4 (Dicut)", feats.get("master_pdf_dicut", True)),
        ("แผนผังคดี Offline MindMap", feats.get("offline_mindmap", True)),
        ("คลัง MarkItDown (.md + .json) 30 วัน", feats.get("markitdown_json_vault", True)),
        ("คัดแยกผู้รับโอน Net Loss + Agents 1–6", feats.get("work4_agents_1_to_6", True)),
        ("แฟ้มแยกฟ้องรายบุคคล (Individual Dossiers)", feats.get("individual_dossiers", False)),
        ("ตรวจพิรุธข้ามไฟล์ + คำขอหมายเรียก/ปปง.", feats.get("cross_file_audit", False)),
    ]
    spec_plain = "\n".join(f"  [{'ON' if on else 'OFF'}] {lbl}" for lbl, on in spec_mods)
    spec_html = "".join(
        f"<div>{'✅' if on else '⛔'} <strong>{html_lib.escape(lbl)}</strong></div>"
        for lbl, on in spec_mods
    )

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

    subject = f"[DIGITAL EVIDENCE] ใบสเป็ค {spec_id} | คิว {queue_no} | Ref:{slip_ref_exact or '-'} — {client_name} (฿{fee:,.2f})"
    approve_lines = []
    if approve_url_public:
        approve_lines.append(f"- 🌐 นอกบ้าน / มือถือ 4G/5G: {approve_url_public}")
    if approve_url_lan:
        approve_lines.append(f"- 📶 มือถือ (Wi-Fi เดียวกัน): {approve_url_lan}")
    if approve_url_local:
        approve_lines.append(f"- 🖥️ บนเครื่องคอมนี้: {approve_url_local}")
    approve_plain = ("\nลิงก์ Approve รับงานอัตโนมัติ (เลือกตามช่องทางที่เปิดอ่านเมล):\n" + "\n".join(approve_lines) + "\n") if approve_lines else ""
    plain_body = (
        f"มีใบสเป็คงาน & สัญญาว่าจ้างใหม่เข้าสู่คิว DIGITAL EVIDENCE (รอผู้จัดทำตรวจยอดและกดยืนยันรับงาน)\n"
        f"=====================================================\n"
        f"รหัสใบสเป็ค: {spec_id} | ลำดับคิว: {queue_no} | รหัสสัญญา: {cid} | เลขควบคุม: {ctrl_no}\n"
        f"เลขอ้างอิงสลิปในใบสเป็ค (ตรงกันทุกตัวอักษร): {slip_ref_exact or '-'}\n"
        f"รหัสลูกค้า (30 วัน): {c_key_display}\n"
        f"ผู้ว่าจ้าง: {client_name} | โทร/Line: {client_phone} | อีเมล: {client_email}\n"
        f"🔑 รหัสผ่านล็อคไฟล์ที่ลูกค้าตั้ง (เฉพาะหลังบ้าน): {pw_owner_txt}\n"
        f"แพ็กเกจ: {pkg_name}{bk_txt} ({rush_txt})\n"
        f"ค่าสัญญาจ้างสุทธิ: {fee:,.2f} บาท ({fee_bd})\n"
        f"วันที่ส่งเข้าคิว: {sent_date} (กำหนดส่งยังไม่เริ่มนับ — เริ่มนับเมื่อผู้จัดทำกดยืนยันรับงาน)\n"
        f"ผลตรวจสลิปเบื้องต้น: {slip.get('mode', '-')} | ผ่าน={slip.get('passed')} | ยอด={slip.get('amount', 0):,.2f} บ. | Ref={slip_ref_exact or '-'}\n"
        f"ติ๊กยืนยันท้ายสัญญาครบทั้ง 3 ข้อ: YES (เวลา: {contract_meta.get('consent_timestamp', '-')})\n"
        f"{approve_plain}"
        f"\n[JOB SPEC] สเป็คการทำงานตามแพ็กเกจที่ระบบหลังบ้านจะรันอัตโนมัติ:\n{spec_plain}\n"
        f"\nบุคคลเป้าหมายที่ลูกค้าระบุ ({len(targets)} รายชื่อ):\n{targets_plain}\n"
        f"\nขอบเขตงานที่ต้องส่งมอบตามแพ็กเกจ:\n{deliv_plain}\n"
        f"\nรายการไฟล์หลักฐานต้นฉบับ ({len(files)} ไฟล์):\n{files_text}\n"
    )
    btn_items_html = []
    if approve_url_public:
        btn_items_html.append(
            f'<a href="{html_lib.escape(approve_url_public, quote=True)}" target="_blank" rel="noopener" '
            f'style="display:inline-block;margin:4px 5px;padding:11px 18px;background:#059669;color:#ffffff;font-size:14px;font-weight:800;text-decoration:none;border-radius:8px;">'
            f'🌐 Approve นอกบ้าน (4G/5G)</a>'
        )
    if approve_url_lan:
        btn_items_html.append(
            f'<a href="{html_lib.escape(approve_url_lan, quote=True)}" target="_blank" rel="noopener" '
            f'style="display:inline-block;margin:4px 5px;padding:11px 16px;background:#0284c7;color:#ffffff;font-size:13.5px;font-weight:800;text-decoration:none;border-radius:8px;">'
            f'📶 Approve มือถือ (Wi-Fi เดียวกัน)</a>'
        )
    if approve_url_local:
        btn_items_html.append(
            f'<a href="{html_lib.escape(approve_url_local, quote=True)}" target="_blank" rel="noopener" '
            f'style="display:inline-block;margin:4px 5px;padding:11px 16px;background:#1e293b;color:#ffffff;font-size:13.5px;font-weight:800;text-decoration:none;border-radius:8px;">'
            f'🖥️ Approve บนคอมเครื่องนี้</a>'
        )
    btns_block_html = (
        '<div style="text-align:center;">' + "".join(btn_items_html) + '</div>'
        '<div style="font-size:11.5px;color:#047857;text-align:center;margin-top:6px;">เลือกกดปุ่มตามอุปกรณ์ที่เปิดอีเมล ➔ เปิดหน้า "ตรวจสลิป &amp; Confirm 1 ที" (ป้องกันบอทเมลกดลั่น + รองรับ Admin PIN) เมื่อ Confirm แล้วระบบจะรับงานและรันเข้า BackUp อัตโนมัติ</div>'
    ) if btn_items_html else ''

    approve_card_html = f"""
    <div style="margin:0 0 16px 0;padding:14px 16px;background:#ecfdf5;border:2px solid #10b981;border-radius:10px;">
      <div style="font-size:13px;font-weight:800;color:#065f46;margin-bottom:6px;">
        🧾 เลขอ้างอิงสลิปในใบสเป็ค (เทียบกับแอปธนาคารให้ตรงทุกตัวอักษร):
      </div>
      <div style="padding:8px 12px;background:#ffffff;border:1px dashed #059669;border-radius:8px;margin-bottom:10px;">
        <code style="font-size:17px;font-weight:900;color:#0f172a;letter-spacing:0.4px;">{html_lib.escape(slip_ref_exact or '-')}</code>{slip_ocr_extra_html}
        <div style="font-size:12px;color:#334155;margin-top:4px;">
          ยอดบนสลิป: <strong style="color:#047857;">{float(slip.get('amount') or 0):,.2f} บาท</strong> • ธนาคาร: <strong>{html_lib.escape(str(slip.get('bank_detected') or '-'))}</strong> • คิว: <strong>{html_lib.escape(str(queue_no))}</strong>
        </div>
      </div>
      {btns_block_html}
    </div>"""
    html_body = f"""<!DOCTYPE html>
<html lang="th"><body style="font-family:Sarabun,Tahoma,sans-serif;background:#f8fafc;padding:20px;color:#0f172a;">
  <div style="max-width:720px;margin:0 auto;background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:20px;">
    <h2 style="margin:0 0 8px 0;color:#0f172a;">📋 ใบสเป็คงาน {html_lib.escape(str(spec_id))} • คิว {html_lib.escape(str(queue_no))} — DIGITAL EVIDENCE</h2>
    <p style="margin:0 0 12px 0;color:#b45309;font-size:13px;font-weight:700;">🟡 สถานะ: รอผู้จัดทำตรวจสอบยอดเงินจริงกับสลิป แล้วกด Approve เพื่อเริ่มรับงานและประมวลผลอัตโนมัติ</p>
    {approve_card_html}
    <table style="width:100%;border-collapse:collapse;font-size:13px;margin-bottom:14px;">
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">รหัสใบสเป็ค / คิว</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(str(spec_id))}</strong> • คิว <strong>{html_lib.escape(str(queue_no))}</strong> | {html_lib.escape(cid)}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#eff6ff;border:1px solid #cbd5e1;">🏷️ รหัสลูกค้า (30 วัน)</th><td style="padding:6px;background:#f8fafc;border:1px solid #cbd5e1;"><code>{html_lib.escape(str(c_key_display))}</code></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ผู้ว่าจ้าง / ผู้แจ้ง</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(client_name)}</strong> (โทร/Line: {html_lib.escape(client_phone)} • อีเมล: {html_lib.escape(client_email)})</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#fef3c7;border:1px solid #cbd5e1;">🔑 รหัสผ่านล็อคไฟล์ (เฉพาะหลังบ้าน)</th><td style="padding:6px;background:#fffbeb;border:1px solid #cbd5e1;"><code style="font-size:14px;font-weight:800;color:#991b1b;">{html_lib.escape(pw_owner_txt)}</code></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">🎯 บุคคลเป้าหมาย ({len(targets)} รายชื่อ)</th><td style="padding:6px;border:1px solid #cbd5e1;">{targets_html}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">แพ็กเกจที่เลือก</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(str(pkg_name))}</strong>{html_lib.escape(bk_txt)} • {html_lib.escape(rush_txt)}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ค่าสัญญาจ้างสุทธิ</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{fee:,.2f} บาท</strong> <span style="font-size:11.5px;color:#475569;">({html_lib.escape(str(fee_bd))})</span></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ผลตรวจสลิปเบื้องต้น</th><td style="padding:6px;border:1px solid #cbd5e1;">โหมด: <strong>{html_lib.escape(str(slip.get('mode', '-')))}</strong> | ยอดบนสลิป: {float(slip.get('amount') or 0):,.2f} บ. | Ref: <code>{html_lib.escape(str(slip.get('ref_id') or '-'))}</code> | ผู้รับ: {html_lib.escape(str(slip.get('receiver_note') or '-'))}</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ยืนยันเงื่อนไข 3 ข้อท้ายสัญญา</th><td style="padding:6px;border:1px solid #cbd5e1;color:#047857;"><strong>✓ ลูกค้าติ๊กยืนยันครบทั้ง 3 ข้อแล้ว</strong> ({html_lib.escape(str(contract_meta.get('consent_timestamp', '-')))})</td></tr>
    </table>
    <div style="margin-bottom:12px;padding:10px;background:#eff6ff;border:1px solid #93c5fd;border-radius:8px;font-size:12px;line-height:1.6;">
      <strong style="color:#1d4ed8;">⚙️ สเป็คโมดูลที่จะรันในระบบ ({html_lib.escape(str(pkg_name))}):</strong>
      {spec_html}
    </div>
    {f'<div style="margin-bottom:12px;padding:10px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;font-size:12px;"><strong>ขอบเขตที่ลูกค้าเลือก:</strong><ul style="margin:4px 0 0 18px;padding:0;">{deliv_html}</ul></div>' if deliv_html else ''}
    <h4 style="margin:12px 0 6px 0;">รายการไฟล์หลักฐานต้นฉบับ (แหล่งข้อมูลอ้างอิงหลักเพียงแหล่งเดียว)</h4>
    <table style="width:100%;border-collapse:collapse;font-size:12px;">
      <thead><tr style="background:#f1f5f9;"><th style="padding:6px;border:1px solid #cbd5e1;">#</th><th style="padding:6px;border:1px solid #cbd5e1;">ชื่อไฟล์</th><th style="padding:6px;border:1px solid #cbd5e1;">ขนาด</th><th style="padding:6px;border:1px solid #cbd5e1;">SHA-256</th></tr></thead>
      <tbody>{files_rows}</tbody>
    </table>
  </div>
</body></html>"""

    spec_msg_id = _build_contract_msgid(cid, "spec")
    owner_res = _dispatch_email(
        env, to_email, subject, plain_body, html_body,
        os.path.join(contract_dir, "email_alert_preview.eml"),
        message_id=spec_msg_id,
    )
    # No separate Queue-Ack email on submit; customer reviews queue & spec live on web,
    # and receives 1 official confirmation email once approved.
    owner_res["client_ack"] = {
        "email_sent": False,
        "email_status": "CONSOLIDATED_ON_APPROVE",
    }
    return owner_res


def _send_threaded_decision_emails(env, contract_meta, contract_dir, client_subject, client_plain, client_html, client_preview_name, owner_note_plain, owner_note_html, msg_tag):
    """Reply inside the existing Spec thread for owner, while sending clean standalone mail when client uses a different address."""
    cid = contract_meta.get("contract_id", "-")
    client_email = str(contract_meta.get("client_email") or "").strip()
    tinfo = _build_thread_reply_meta(env, contract_meta)

    if tinfo["same_mailbox"]:
        target = client_email or tinfo["owner_email"]
        res = _dispatch_email(
            env, target, tinfo["reply_subject"], client_plain, client_html,
            os.path.join(contract_dir, client_preview_name),
            message_id=_build_contract_msgid(cid, msg_tag),
            in_reply_to=tinfo["in_reply_to"],
            references=tinfo["references"],
        )
        res["threaded_reply"] = True
        return res

    client_res = _dispatch_email(
        env, client_email, client_subject, client_plain, client_html,
        os.path.join(contract_dir, client_preview_name),
        message_id=_build_contract_msgid(cid, f"{msg_tag}.client"),
    )
    if tinfo["owner_email"]:
        owner_preview = client_preview_name.replace(".eml", "_owner_thread.eml")
        owner_reply = _dispatch_email(
            env, tinfo["owner_email"], tinfo["reply_subject"], owner_note_plain, owner_note_html,
            os.path.join(contract_dir, owner_preview),
            message_id=_build_contract_msgid(cid, f"{msg_tag}.owner"),
            in_reply_to=tinfo["in_reply_to"],
            references=tinfo["references"],
        )
        client_res["owner_thread_reply"] = owner_reply
    return client_res


def send_contract_accept_email(contract_meta, contract_dir):
    env = load_dotenv_dict()
    cid = contract_meta.get("contract_id", "-")
    queue_no = contract_meta.get("queue_no") or "-"
    ctrl_no = contract_meta.get("control_no", "-")
    c_key = contract_meta.get("customer_key") or (contract_meta.get("job_spec") or {}).get("customer_key") or "-"
    client_name = contract_meta.get("client_name", "-")
    client_email = contract_meta.get("client_email", "-")
    fee = float(contract_meta.get("contract_fee") or 0.0)
    pkg_name = contract_meta.get("package_name") or "-"
    rush_txt = "⚡ งานด่วนไม่เกิน 48 ชม." if contract_meta.get("rush_48h") else "มาตรฐานไม่เกิน 7 วัน"
    accepted_at_th = contract_meta.get("accepted_at_th") or "-"
    due_date_th = contract_meta.get("due_date_th") or "-"
    slip = contract_meta.get("slip_verification") or {}

    subject = f"[DIGITAL EVIDENCE] ✅ ยืนยันรับงาน {ctrl_no} • รหัสลูกค้า {c_key} (ส่งภายใน {due_date_th})"
    plain = (
        f"เรียนคุณ {client_name}\n\n"
        f"ผู้จัดทำ DIGITAL EVIDENCE ได้ตรวจสอบสลิปและยอดเงินโอนจำนวน {fee:,.2f} บาท เรียบร้อยแล้วตรงกันครบถ้วน\n"
        f"ขอยืนยันการรับงานเข้าสู่ระบบอย่างเป็นทางการ และเริ่มนับระยะเวลาส่งมอบตั้งแต่เวลานี้เป็นต้นไป:\n"
        f"- ลำดับคิว: {queue_no} | เลขควบคุม: {ctrl_no} | รหัสสัญญา: {cid}\n"
        f"- 🔑 รหัสลูกค้า (อายุ 30 วัน / ใช้ตรวจรับงาน & อัปเดตไฟล์เพิ่ม 1,500 บ.): {c_key}\n"
        f"- แพ็กเกจ: {pkg_name} ({rush_txt})\n"
        f"- อ้างอิงสลิปที่ตรวจผ่าน: {slip.get('ref_id') or '-'} (ยอด {float(slip.get('amount') or fee):,.2f} บ.)\n"
        f"- วันเวลาที่ตอบรับงานและเริ่มนับเวลา: {accepted_at_th}\n"
        f"- กำหนดส่งมอบงานไม่เกิน: {due_date_th}\n"
    )
    html_body = f"""<!DOCTYPE html>
<html lang="th"><body style="font-family:Sarabun,Tahoma,sans-serif;background:#f8fafc;padding:20px;color:#0f172a;">
  <div style="max-width:680px;margin:0 auto;background:#fff;border:2px solid #10b981;border-radius:10px;padding:20px;">
    <h2 style="margin:0 0 8px 0;color:#065f46;">✅ ยืนยันตรวจสอบสลิปตรงกัน &amp; เริ่มนับเวลารับงาน ({html_lib.escape(str(queue_no))})</h2>
    <p style="font-size:13.5px;color:#334155;">เรียนคุณ <strong>{html_lib.escape(client_name)}</strong>, ผู้จัดทำได้ตรวจสอบยอดเงินโอนในบัญชีกับสลิปของท่านเรียบร้อยแล้วตรงกันครบถ้วน และยืนยันรับงานอย่างเป็นทางการดังนี้:</p>
    <table style="width:100%;border-collapse:collapse;font-size:13px;margin:12px 0;">
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">ลำดับคิว / เลขควบคุมงาน</th><td style="padding:6px;border:1px solid #cbd5e1;"><strong>{html_lib.escape(str(queue_no))}</strong> | เลขควบคุม: <strong>{html_lib.escape(str(ctrl_no))}</strong></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#eff6ff;border:1px solid #cbd5e1;">🔑 รหัสลูกค้า (อายุ 30 วัน)</th><td style="padding:6px;background:#eff6ff;border:1px solid #cbd5e1;"><code style="font-size:14.5px;font-weight:800;color:#1d4ed8;">{html_lib.escape(str(c_key))}</code><div style="font-size:11.5px;color:#475569;margin-top:2px;">* ใช้ตรวจสถานะคิว ตรวจรับงาน และใช้ยืนยันสิทธิ์อัปเดตเพิ่มหลักฐานในรอบ 30 วัน (1,500 บ.)</div></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#f1f5f9;border:1px solid #cbd5e1;">แพ็กเกจ / ยอดเงินที่ตรวจตรงกัน</th><td style="padding:6px;border:1px solid #cbd5e1;">{html_lib.escape(str(pkg_name))} • <strong>{fee:,.2f} บาท</strong> (Ref: <code>{html_lib.escape(str(slip.get('ref_id') or '-'))}</code>)</td></tr>
      <tr><th style="text-align:left;padding:6px;background:#ecfdf5;border:1px solid #cbd5e1;">⏱️ เวลาตอบรับงาน (เริ่มนับเวลา)</th><td style="padding:6px;background:#ecfdf5;border:1px solid #cbd5e1;"><strong style="color:#065f46;">{html_lib.escape(str(accepted_at_th))}</strong></td></tr>
      <tr><th style="text-align:left;padding:6px;background:#fefce8;border:1px solid #cbd5e1;">📅 กำหนดส่งมอบงาน ({html_lib.escape(rush_txt)})</th><td style="padding:6px;background:#fefce8;border:1px solid #cbd5e1;"><strong style="color:#92400e;">ไม่เกินวันที่ {html_lib.escape(str(due_date_th))}</strong></td></tr>
    </table>
  </div>
</body></html>"""
    owner_note_plain = (
        f"[อัปเดตสถานะในใบสเป็คเดิม]\n"
        f"✅ ยืนยันรับงานแล้ว — เลขควบคุม: {ctrl_no} | รหัสลูกค้า: {c_key}\n"
        f"เวลาเริ่มนับงาน: {accepted_at_th} | กำหนดส่งไม่เกิน: {due_date_th}\n"
        f"ส่งอีเมลยืนยันให้ลูกค้า ({client_name} <{client_email}>) เรียบร้อยแล้ว\n"
    )
    owner_note_html = (
        f"<div style='font-family:Sarabun,Tahoma,sans-serif;padding:14px;border:2px solid #10b981;border-radius:10px;background:#ecfdf5;color:#065f46;'>"
        f"<strong>✅ อัปเดตสถานะ: ยืนยันรับงาน &amp; ส่งเข้า BackUp แล้ว</strong><br>"
        f"เลขควบคุม: <strong>{html_lib.escape(str(ctrl_no))}</strong> • รหัสลูกค้า 30 วัน: <code>{html_lib.escape(str(c_key))}</code><br>"
        f"ส่งอีเมลแจ้งลูกค้า ({html_lib.escape(client_name)} &lt;{html_lib.escape(client_email)}&gt;) เรียบร้อยแล้ว</div>"
    )
    return _send_threaded_decision_emails(
        env, contract_meta, contract_dir,
        subject, plain, html_body, "client_accepted_preview.eml",
        owner_note_plain, owner_note_html, "accept",
    )


def send_contract_reject_email(contract_meta, contract_dir):
    env = load_dotenv_dict()
    cid = contract_meta.get("contract_id", "-")
    queue_no = contract_meta.get("queue_no") or "-"
    client_name = contract_meta.get("client_name", "-")
    reason = contract_meta.get("reject_reason") or "รายละเอียดสลิปหรือยอดโอนไม่ตรงกับข้อมูลในบัญชี"

    subject = f"[DIGITAL EVIDENCE] ❌ แจ้งผลการตรวจสอบสลิปไม่ตรงกัน — คิว {queue_no}"
    plain = (
        f"เรียนคุณ {client_name}\n\n"
        f"ผู้จัดทำตรวจสอบรายการในคิว {queue_no} (รหัสสัญญา {cid}) พบว่ายอดเงิน/สลิปยังไม่ถูกต้อง:\n"
        f"เหตุผล: {reason}\n\nกรุณาติดต่อผู้จัดทำหรืออัปโหลดสลิปใหม่ครับ"
    )
    html_body = f"""<!DOCTYPE html>
<html lang="th"><body style="font-family:Sarabun,Tahoma,sans-serif;background:#f8fafc;padding:20px;color:#0f172a;">
  <div style="max-width:680px;margin:0 auto;background:#fff;border:2px solid #ef4444;border-radius:10px;padding:20px;">
    <h2 style="margin:0 0 8px 0;color:#991b1b;">❌ แจ้งผลตรวจสลิปคิว {html_lib.escape(str(queue_no))}</h2>
    <p style="font-size:13.5px;color:#334155;">เรียนคุณ <strong>{html_lib.escape(client_name)}</strong>, ระบบยังไม่สามารถยืนยันรับงานได้ เนื่องจาก:</p>
    <div style="padding:12px;background:#fef2f2;border:1px solid #fca5a5;border-radius:8px;color:#991b1b;font-weight:700;">{html_lib.escape(str(reason))}</div>
  </div>
</body></html>"""
    owner_note_plain = f"[อัปเดตสถานะในใบสเป็คเดิม]\n❌ ปฏิเสธคำร้องคิว {queue_no} แล้ว เหตุผล: {reason}\n"
    owner_note_html = f"<div style='font-family:Sarabun,Tahoma,sans-serif;padding:12px;border:2px solid #ef4444;border-radius:8px;background:#fef2f2;color:#991b1b;'><strong>❌ ปฏิเสธคำร้องคิว {html_lib.escape(str(queue_no))} แล้ว</strong><br>เหตุผล: {html_lib.escape(str(reason))}</div>"
    return _send_threaded_decision_emails(
        env, contract_meta, contract_dir,
        subject, plain, html_body, "client_rejected_preview.eml",
        owner_note_plain, owner_note_html, "reject",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["verify_slip", "send_email", "send_accept_email", "send_reject_email", "scan_receivers"])
    ap.add_argument("--slip-path", default="")
    ap.add_argument("--expected-amount", type=float, default=0.0)
    ap.add_argument("--ledger-path", default="")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--contract-id", default="")
    ap.add_argument("--contract-dir", default="")
    ap.add_argument("--meta-file", default="")
    ap.add_argument("--evidence-dir", default="")
    ap.add_argument("--targets-json", default="")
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
    elif args.action == "scan_receivers":
        t_names = []
        if args.targets_json:
            try:
                t_names = json.loads(args.targets_json)
            except Exception:
                t_names = []
        res = scan_evidence_receivers(args.evidence_dir, target_names=t_names)
        print(json.dumps(res, ensure_ascii=False))
    elif args.action == "send_email":
        with open(args.meta_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        res = send_contract_email_alert(meta, args.contract_dir)
        print(json.dumps(res, ensure_ascii=False))
    elif args.action == "send_accept_email":
        with open(args.meta_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        res = send_contract_accept_email(meta, args.contract_dir)
        print(json.dumps(res, ensure_ascii=False))
    elif args.action == "send_reject_email":
        with open(args.meta_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        res = send_contract_reject_email(meta, args.contract_dir)
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
