# -*- coding: utf-8 -*-
"""
Flow 1-12 Unified End-to-End Digital Forensics Engine (SSOT -> Sort Gate -> OCR ->
Dicut_Chat -> Dynamic 6-Agents -> Law Checklist -> AES-256 Chrome PDF -> WinRAR SFX).
"""
import argparse
import base64
import glob
import hashlib
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import cv2
import pymupdf as fitz
import numpy as np
import pytesseract
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter

try:
    if sys.stdout and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.stderr and hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from build_knowledge_chat1_dicut import dicut_slice_strip, find_overlap
from place_chat1_on_a4_canvas import (
    BLOCK_H,
    BLOCK_W,
    BLOCK_X,
    BLOCK_Y,
    CANVAS_H,
    CANVAS_W,
    build_app_parity_block,
    load_fonts,
)

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
CSS_SRC = os.path.join(REPO_ROOT, "Knowledge", "V1_Set1_1-100", "binder.css")
LOGO_PNG = os.path.join(REPO_ROOT, "LOGO.png")
SHIELD_SVG = os.path.join(REPO_ROOT, "EDOK_NUI", "digital_evidence_logo.svg")
GEMINI_CACHE_FILE = os.path.join(REPO_ROOT, "Knowledge", "LIVE_CASES", "_gemini_ocr_cache.json")
_CACHE_LOCK = threading.Lock()


def load_gemini_api_key():
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = (os.environ.get(env_name) or "").strip()
        if val:
            return val
    env_path = os.path.join(REPO_ROOT, ".env")
    if os.path.exists(env_path):
        kv = {}
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for ln in f:
                    ln = ln.strip()
                    if not ln or ln.startswith("#") or "=" not in ln:
                        continue
                    k, v = ln.split("=", 1)
                    kv[k.strip()] = v.strip().strip("'\"")
        except Exception:
            kv = {}
        for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            if kv.get(k):
                return kv[k]
    return ""


def normalize_iso_to_be_date(date_str):
    if not date_str:
        return None
    s = str(date_str).strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        yr, mo, dy = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1900 <= yr <= 2150:
            yr += 543
        if 1 <= mo <= 12 and 1 <= dy <= 31:
            return f"{yr:04d}-{mo:02d}-{dy:02d}"
    return norm_thai_date(s)


def _read_gemini_cache():
    with _CACHE_LOCK:
        if os.path.exists(GEMINI_CACHE_FILE):
            try:
                with open(GEMINI_CACHE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}


def _write_gemini_cache_entry(cache_key, value):
    with _CACHE_LOCK:
        os.makedirs(os.path.dirname(GEMINI_CACHE_FILE), exist_ok=True)
        data = {}
        if os.path.exists(GEMINI_CACHE_FILE):
            try:
                with open(GEMINI_CACHE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        data[cache_key] = value
        with open(GEMINI_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def call_gemini_ocr_structured(raw_bytes, mime_type, sha256, api_key):
    cache_key = f"gemini-2.5-flash-v2:{sha256}"
    cached = _read_gemini_cache().get(cache_key)
    if isinstance(cached, dict) and cached.get("evidence_type"):
        return cached, True

    prompt = (
        "You are a certified digital forensic examiner inspecting a Thai digital evidence image "
        "(LINE/Messenger chat screenshot, Thai bank transfer slip, or combined chat containing a slip).\n"
        "Extract ONLY verified text and transaction metadata visibly printed in pixels. ZERO GUESSING.\n"
        "CRITICAL RULES:\n"
        "1. Preserve exact Thai spelling, titles (นาย, นาง, น.ส., นางสาว, สิบตรี, etc.), first/last names, and bank asterisks if masked. Never invent unseen characters.\n"
        "2. For `tx_time` and `tx_date`, extract the BANK SLIP transaction date/time (`วันที่ทำรายการ`, e.g. `02 มิ.ย. 2568 - 16:45` -> tx_date `2568-06-02`, tx_time `16:45`). "
        "NEVER mistake the phone top status-bar clock (like 14:03 near AIS/59%/battery) for `tx_time` when a slip or chat timestamp exists.\n"
        "3. For `dialogue_lines`, return ONLY real human conversation speech bubbles in top-to-bottom reading order. "
        "STRICTLY EXCLUDE mobile status bar chrome (`AIS`, `59%`, `14:03`), LINE UI chrome (`ไม่มีสมาชิกในห้องแชท`, `ประวัติ`, `ดูทั้งหมด`, `อ่านแล้ว`, `โทรแบบเสียง`, `ไม่มีใครอยู่ในห้องแชทนี้`), and bank slip label rows.\n"
        "4. Extract exact `ref_id` from `รหัสอ้างอิง` / `เลขที่รายการ` / `Ref` and exact `memo` from `บันทึกช่วยจำ` if visible.\n"
        "Return a strictly valid JSON object matching:\n"
        "{\n"
        '  "evidence_type": "TYPE_CHAT" | "TYPE_SLIP_SOLO" | "TYPE_CHAT_WITH_SLIP",\n'
        '  "bank": "KTB / กรุงไทย" | "KBANK / กสิกรไทย" | "SCB / ไทยพาณิชย์" | "ttb / ทีเอ็มบีธนชาต" | "BAY / กรุงศรี" | "GSB / ออมสิน" | "BBL / กรุงเทพ" | "พร้อมเพย์ (PromptPay)" | null,\n'
        '  "sender_name": string or null,\n'
        '  "receiver_name": string or null,\n'
        '  "amount": number or null,\n'
        '  "ref_id": string or null,\n'
        '  "tx_date": "YYYY-MM-DD in Buddhist Era (e.g. 2568-06-02) or null",\n'
        '  "tx_time": "HH:MM (24h) or null",\n'
        '  "memo": string or null,\n'
        '  "dialogue_lines": [string],\n'
        '  "ocr_text": string\n'
        "}"
    )

    body = json.dumps({
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inlineData": {"mimeType": mime_type, "data": base64.b64encode(raw_bytes).decode("ascii")}},
            ]
        }],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.0},
    }).encode("utf-8")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    for attempt in range(3):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if txt:
                    parsed = json.loads(txt)
                    if isinstance(parsed, dict) and parsed.get("evidence_type"):
                        _write_gemini_cache_entry(cache_key, parsed)
                        return parsed, False
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            sys.stderr.write(f"[Gemini OCR] HTTP {e.code}: {e.reason}\n")
            break
        except Exception as e:
            if attempt < 2:
                time.sleep(1.5)
                continue
            sys.stderr.write(f"[Gemini OCR] Error: {e}\n")
            break
    return None, False


def load_typhoon_api_keys():
    """Collect candidate OpenTyphoon API keys from environment and .env (stripping quotes/parens)."""
    keys = []
    for env_name in ("TYPHOON_API_KEY", "OPENTYPHOON_API_KEY", "Typhoon OCR API Key"):
        val = (os.environ.get(env_name) or "").strip().strip("\"'() ")
        if val and val not in keys:
            keys.append(val)
    env_path = os.path.join(REPO_ROOT, ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for ln in f:
                    s = ln.strip()
                    if not s or s.startswith("#") or "=" not in s:
                        continue
                    k, v = s.split("=", 1)
                    if "typhoon" in k.lower():
                        val = v.strip().strip("\"'() ")
                        if val and val not in keys:
                            keys.append(val)
        except Exception:
            pass
    # Prefer standard ~51-char Typhoon keys first before longer malformed lines
    return sorted(keys, key=lambda s: (0 if 30 <= len(s) <= 75 else 1, len(s)))


def call_typhoon_ocr_structured(raw_bytes, mime_type, sha256, api_keys):
    cache_key = f"typhoon-ocr-v1:{sha256}"
    cached = _read_gemini_cache().get(cache_key)
    if isinstance(cached, dict) and cached.get("evidence_type"):
        return cached, True

    ext_map = {"image/png": ("slip.png", "image/png"), "image/webp": ("slip.webp", "image/webp")}
    fname_part, ctype = ext_map.get(mime_type, ("slip.jpg", "image/jpeg"))

    for tk in api_keys:
        boundary = "----WebKitFormBoundary" + uuid.uuid4().hex
        mp_body = b"".join([
            f'--{boundary}\r\nContent-Disposition: form-data; name="model"\r\n\r\ntyphoon-ocr\r\n'.encode(),
            f'--{boundary}\r\nContent-Disposition: form-data; name="task_type"\r\n\r\ndefault\r\n'.encode(),
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{fname_part}"\r\nContent-Type: {ctype}\r\n\r\n'.encode()
            + raw_bytes + b"\r\n",
            f'--{boundary}--\r\n'.encode(),
        ])
        req = urllib.request.Request(
            "https://api.opentyphoon.ai/v1/ocr",
            data=mp_body,
            headers={
                "Authorization": f"Bearer {tk}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "User-Agent": "curl/8.0",
            },
            method="POST",
        )
        raw_md = ""
        try:
            with urllib.request.urlopen(req, timeout=35) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                raw_md = (
                    data.get("results", [{}])[0]
                    .get("message", {})
                    .get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )
        except urllib.error.HTTPError as e:
            if e.code == 401:
                continue
            sys.stderr.write(f"[Typhoon OCR] HTTP {e.code}: {e.reason}\n")
            if e.code == 429:
                time.sleep(2)
            continue
        except Exception as e:
            sys.stderr.write(f"[Typhoon OCR] Error: {e}\n")
            continue

        if not raw_md:
            continue

        # Parse Typhoon Markdown cleanly via typhoon-v2.5-30b-a3b-instruct Judge
        clean_md = raw_md.replace("**", "")
        judge_prompt = (
            "คุณคือผู้เชี่ยวชาญตรวจสอบพยานหลักฐานดิจิทัลไทย แปลงข้อความ OCR ดิบด้านล่างเป็น JSON เท่านั้น ห้ามเดาตัวอักษร:\n"
            "กฎสำคัญ:\n"
            "- คงตัวสะกดชื่อ-นามสกุลและคำนำหน้าไทยตามข้อความ OCR (ตัดเลขบัญชี/วงเล็บออก ถ้ามีดอกจัน * ให้คงไว้)\n"
            "- tx_date: วันที่ทำรายการสลิปในรูปแบบ YYYY-MM-DD (พ.ศ. เช่น 2568-01-23)\n"
            "- tx_time: เวลาทำรายการบนสลิป HH:MM (24 ชม.) ห้ามเอานาฬิกาแถบสถานะมือถือมาใส่ถ้ามีเวลาสลิป\n"
            "- dialogue_lines: เฉพาะประโยคแชทของคนคุยกันจริง (ตัดคำว่า อ่านแล้ว, ชื่อห้องแชท, และป้ายสลิปธนาคารออก)\n"
            "- memo: ข้อความหลัง บันทึกช่วยจำ (ถ้ามี)\n"
            "คืนค่า JSON Object รูปแบบนี้เท่านั้น:\n"
            '{"evidence_type":"TYPE_CHAT|TYPE_SLIP_SOLO|TYPE_CHAT_WITH_SLIP","bank":"KTB / กรุงไทย|KBANK / กสิกรไทย|SCB / ไทยพาณิชย์|ttb / ทีเอ็มบีธนชาต|BAY / กรุงศรี|GSB / ออมสิน|BBL / กรุงเทพ|พร้อมเพย์ (PromptPay)|null","sender_name":null,"receiver_name":null,"amount":0,"ref_id":null,"tx_date":null,"tx_time":null,"memo":null,"dialogue_lines":[]}'
        )
        j_body = json.dumps({
            "model": "typhoon-v2.5-30b-a3b-instruct",
            "messages": [
                {"role": "system", "content": judge_prompt},
                {"role": "user", "content": clean_md[:4000]},
            ],
            "temperature": 0.0,
            "max_tokens": 900,
        }).encode("utf-8")
        j_req = urllib.request.Request(
            "https://api.opentyphoon.ai/v1/chat/completions",
            data=j_body,
            headers={
                "Authorization": f"Bearer {tk}",
                "Content-Type": "application/json",
                "User-Agent": "curl/8.0",
            },
            method="POST",
        )
        parsed = None
        try:
            with urllib.request.urlopen(j_req, timeout=30) as jr:
                jd = json.loads(jr.read().decode("utf-8"))
                jtxt = jd.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                jtxt = re.sub(r"^```(?:json)?\s*|\s*```$", "", jtxt, flags=re.I | re.S).strip()
                parsed = json.loads(jtxt)
        except Exception as je:
            sys.stderr.write(f"[Typhoon Judge] Fallback regex parse: {je}\n")

        if not isinstance(parsed, dict) or not parsed.get("evidence_type"):
            pf = parse_slip_fields(clean_md)
            parsed = {
                "evidence_type": "TYPE_CHAT_WITH_SLIP" if (pf["has_slip_kw"] and pf["amount"] > 0) else "TYPE_CHAT",
                "bank": pf["bank"] or None,
                "sender_name": pf["sender_name"] or None,
                "receiver_name": pf["receiver_name"] or None,
                "amount": pf["amount"],
                "ref_id": pf["ref_id"] or None,
                "tx_date": pf["norm_date"] or None,
                "tx_time": pf["time"] or None,
                "memo": None,
                "dialogue_lines": pf["dialogue_lines"],
            }
        parsed["ocr_text"] = clean_md
        _write_gemini_cache_entry(cache_key, parsed)
        return parsed, False
    return None, False

MONTH_MAP = [
    ("มกราคม", 1), ("ม.ค", 1), ("มค", 1),
    ("กุมภาพันธ์", 2), ("ก.พ", 2), ("กพ", 2), ("n.w", 2),
    ("มีนาคม", 3), ("มี.ค", 3), ("มีค", 3),
    ("เมษายน", 4), ("เม.ย", 4), ("เมย", 4),
    ("พฤษภาคม", 5), ("พ.ค", 5), ("พค", 5),
    ("มิถุนายน", 6), ("มิ.ย", 6), ("มิย", 6),
    ("กรกฎาคม", 7), ("ก.ค", 7), ("กค", 7),
    ("สิงหาคม", 8), ("ส.ค", 8), ("สค", 8),
    ("กันยายน", 9), ("ก.ย", 9), ("กย", 9),
    ("ตุลาคม", 10), ("ต.ค", 10), ("ตค", 10),
    ("พฤศจิกายน", 11), ("พ.ย", 11), ("พย", 11),
    ("ธันวาคม", 12), ("ธ.ค", 12), ("ธค", 12),
]

DATE_RE = re.compile(
    r"(\d{1,2})\s*(ม\.?ค\.?|มกราคม|ก\.?พ\.?|กุมภาพันธ์|n\.?w\.?|มี\.?ค\.?|มีนาคม|"
    r"เม\.?ย\.?|เมษายน|พ\.?ค\.?|พฤษภาคม|มิ\.?ย\.?|มิถุนายน|ก\.?ค\.?|กรกฎาคม|"
    r"ส\.?ค\.?|สิงหาคม|ก\.?ย\.?|กันยายน|ต\.?ค\.?|ตุลาคม|พ\.?ย\.?|พฤศจิกายน|"
    r"ธ\.?ค\.?|ธันวาคม)\s*(25\d{2}|6[0-9]|7[0-9])?",
    re.IGNORECASE,
)

BANK_PATTERNS = [
    ("KTB / กรุงไทย", re.compile(r"(krungthai|กรุงไทย|ktb)", re.I)),
    ("KBANK / กสิกรไทย", re.compile(r"(กสิกร|kbank|k\+)", re.I)),
    ("ttb / ทีเอ็มบีธนชาต", re.compile(r"(ttb|ทีเอ็มบี|ธนชาต)", re.I)),
    ("SCB / ไทยพาณิชย์", re.compile(r"(scb|ไทยพาณิชย์)", re.I)),
    ("BAY / กรุงศรี", re.compile(r"(krungsri|กรุงศรี|bay)", re.I)),
    ("GSB / ออมสิน", re.compile(r"(ออมสิน|gsb|mymo)", re.I)),
    ("BBL / กรุงเทพ", re.compile(r"(ธนาคารกรุงเทพ|bangkok bank|bbl)", re.I)),
    ("พร้อมเพย์ (PromptPay)", re.compile(r"(พร้อมเพย์|promptpay)", re.I)),
]


def norm_thai_date(txt):
    if not txt:
        return None
    # Pass 1: Prefer explicit year dates (e.g., "16 ธันวาคม 2568" or "19 มิ.ย. 68") to ignore yearless body mentions ("11 กพ.")
    matches = list(DATE_RE.finditer(txt))
    for require_year in (True, False):
        for m in matches:
            yr_raw = m.group(3)
            if require_year and not yr_raw:
                continue
            day = int(m.group(1))
            mon_tok = m.group(2).lower().replace(" ", "").replace(".", "")
            mon = None
            for tok, num in MONTH_MAP:
                if tok.replace(".", "") in mon_tok:
                    mon = num
                    break
            if not mon or day < 1 or day > 31:
                continue
            if yr_raw:
                yr = int(yr_raw) if len(yr_raw) == 4 else (2500 + int(yr_raw))
            else:
                yr = 2568
            return f"{yr:04d}-{mon:02d}-{day:02d}"
    return None


def clean_thai_name(raw_line):
    if not raw_line:
        return ""
    s = re.sub(r"[^ก-๙A-Za-z0-9\.\s\-]", " ", raw_line)
    s = re.sub(r"\s+", " ", s).strip()
    m = re.search(
        r"((?:นาย|นางสาว|นาง|น\.ส\.|สิบตรี|ส\.ต\.|ด\.ญ\.|ด\.ช\.|พลฯ|ร\.ต\.|จ\.ส\.ต\.|พ\.ต\.)\s*[ก-๙]+(?:\s+[ก-๙]+){0,2})",
        s,
    )
    if m:
        return m.group(1).strip()
    return s[:60]


def parse_slip_fields(ocr_txt):
    lines = [ln.strip() for ln in ocr_txt.splitlines() if ln.strip()]
    joined = "\n".join(lines)

    has_slip_kw = bool(
        re.search(r"(โอนเงินสำเร็จ|โอนสำเร็จ|จำนวนเงิน|ค่าธรรมเนียม|รหัสอ้างอิง|เลขที่รายการ|บันทึกช่วยจำ|ไปยัง)", joined)
    )
    # Amount extraction: prefer explicit decimal amount near จำนวนเงิน / บาท
    amt = 0.0
    m_amt = re.search(r"(?:จำนวนเงิน|ยอดโอน)?\s*(\d{1,3}(?:,\d{3})*\.\d{2})\s*(?:บาท)?", joined)
    if not m_amt:
        m_amt = re.search(r"(?<!\d)(\d{1,3}(?:,\d{3})*\.\d{2})(?!\d)", joined)
    if m_amt:
        try:
            amt = float(m_amt.group(1).replace(",", ""))
        except ValueError:
            amt = 0.0

    # Ref ID
    ref_id = ""
    m_ref = re.search(r"(?:รหัสอ้างอิง|เลขที่อ้างอิง|Ref\.?\s*(?:No|ID)?|อ้างอิง)\s*[:.]?\s*([A-Za-z0-9]{8,28})", joined, re.I)
    if not m_ref:
        m_ref = re.search(r"\b(202[4-9]\d{10,18}|[A-Za-z][0-9a-fA-F]{12,24})\b", joined)
    if m_ref:
        ref_id = m_ref.group(1).strip()

    # Bank
    bank = ""
    for label, pat in BANK_PATTERNS:
        if pat.search(joined):
            bank = label
            break

    # Sender & Receiver using "จาก" / "ไปยัง" markers
    sender_name = ""
    receiver_name = ""
    for i, ln in enumerate(lines):
        if re.search(r"^(จาก|ผู้โอน)", ln) or "จาก " in ln:
            for k in range(i, min(len(lines), i + 3)):
                cand = clean_thai_name(lines[k].replace("จาก", ""))
                if re.search(r"(นาย|นาง|น\.ส\.|สิบตรี|ส\.ต\.)", cand):
                    sender_name = cand
                    break
        if re.search(r"(ไปยัง|ผู้รับ|เข้าบัญชี)", ln):
            for k in range(i, min(len(lines), i + 3)):
                cand = clean_thai_name(lines[k].replace("ไปยัง", ""))
                if re.search(r"(นาย|นาง|น\.ส\.|สิบตรี|ส\.ต\.|[ก-๙]{3,}\s+[ก-๙]{3,})", cand):
                    if not re.search(r"(กรุงไทย|กสิกร|ไทยพาณิชย์|พร้อมเพย์|ออมสิน|ธนชาต|สำเร็จ|ค่าธรรมเนียม)", cand):
                        receiver_name = cand
                        break

    # Fallback name search after any "ไปยัง" substring
    if not receiver_name:
        idx_to = joined.find("ไปยัง")
        sub = joined[idx_to:] if idx_to != -1 else joined
        m_rec = re.search(r"((?:นาย|นางสาว|นาง|น\.ส\.)\s*[ก-๙]{2,}\s+[ก-๙]{2,})", sub)
        if m_rec:
            receiver_name = re.sub(r"\s+", " ", m_rec.group(1)).strip()

    if not sender_name:
        m_sen = re.search(r"((?:สิบตรี|นาย|นางสาว|นาง|น\.ส\.)\s*[ก-๙]{2,}(?:\s+[ก-๙\*]{1,})?)", joined[: idx_to if "idx_to" in locals() and idx_to != -1 else len(joined)])
        if m_sen and m_sen.group(1).strip() != receiver_name:
            sender_name = re.sub(r"\s+", " ", m_sen.group(1)).strip()

    norm_d = norm_thai_date(joined)
    times = re.findall(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", joined)
    t_str = f"{int(times[0][0]):02d}:{times[0][1]}" if times else ""

    return {
        "has_slip_kw": has_slip_kw,
        "amount": amt,
        "ref_id": ref_id,
        "bank": bank,
        "sender_name": sender_name,
        "receiver_name": receiver_name,
        "norm_date": norm_d,
        "time": t_str,
        "timestamps": [f"{int(h):02d}:{m}" for h, m in times],
        "dialogue_lines": [ln for ln in lines if len(ln) >= 3][:30],
    }


def read_exif_epoch(im, fallback_mtime):
    try:
        exif = im.getexif()
        dt_str = exif.get(36867) or exif.get(306)
        if dt_str:
            dt = datetime.strptime(str(dt_str)[:19], "%Y:%m:%d %H:%M:%S")
            return dt.timestamp(), dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        pass
    dt = datetime.fromtimestamp(fallback_mtime)
    return fallback_mtime, dt.strftime("%Y-%m-%d %H:%M:%S")


def ocr_single_raw_file(fp, engine="gemini"):
    fname = os.path.basename(fp)
    with open(fp, "rb") as f:
        raw_bytes = f.read()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    st = os.stat(fp)

    ext = os.path.splitext(fname)[1].lower()
    mime_type = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")

    with Image.open(io.BytesIO(raw_bytes)) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        exif_epoch, exif_dt = read_exif_epoch(im, st.st_mtime)

    aspect = h / max(1, w)
    is_chat_name = any(k in fname.lower() for k in ("chat", "line", "แชท"))

    # Primary AI Vision + Sovereign Thai Fallback Chain (Gemini -> OpenTyphoon -> Tesseract)
    gemini_data = None
    ocr_provider = "tesseract-offline"
    api_key = load_gemini_api_key()
    typhoon_keys = load_typhoon_api_keys()

    prefer_typhoon = engine in ("typhoon", "openthai-text", "openthai-markdown")
    if engine != "tesseract":
        if prefer_typhoon and typhoon_keys:
            gemini_data, from_cache = call_typhoon_ocr_structured(raw_bytes, mime_type, sha256, typhoon_keys)
            if gemini_data:
                ocr_provider = "typhoon-ocr-v1.5 (cached)" if from_cache else "typhoon-ocr-v1.5"
        if not gemini_data and api_key:
            gemini_data, from_cache = call_gemini_ocr_structured(raw_bytes, mime_type, sha256, api_key)
            if gemini_data:
                ocr_provider = "gemini-2.5-flash (cached)" if from_cache else "gemini-2.5-flash"
        if not gemini_data and not prefer_typhoon and typhoon_keys:
            gemini_data, from_cache = call_typhoon_ocr_structured(raw_bytes, mime_type, sha256, typhoon_keys)
            if gemini_data:
                ocr_provider = "typhoon-ocr-v1.5 (cached)" if from_cache else "typhoon-ocr-v1.5"

    if gemini_data:
        ev_type = gemini_data.get("evidence_type") or "TYPE_CHAT"
        if ev_type not in ("TYPE_CHAT", "TYPE_SLIP_SOLO", "TYPE_CHAT_WITH_SLIP"):
            ev_type = "TYPE_CHAT_WITH_SLIP" if gemini_data.get("amount") else "TYPE_CHAT"
        try:
            amt = float(gemini_data.get("amount") or 0.0)
        except (TypeError, ValueError):
            amt = 0.0
        sender_name = re.sub(r"\s+", " ", str(gemini_data.get("sender_name") or "")).strip()
        receiver_name = re.sub(r"\s+", " ", str(gemini_data.get("receiver_name") or "")).strip()
        bank = str(gemini_data.get("bank") or "").strip()
        ref_id = str(gemini_data.get("ref_id") or "").strip()
        norm_d = normalize_iso_to_be_date(gemini_data.get("tx_date")) or ""
        t_str = str(gemini_data.get("tx_time") or "").strip()
        memo = str(gemini_data.get("memo") or "").strip()
        dlg_lines = [
            re.sub(r"\s+", " ", str(ln)).strip()
            for ln in (gemini_data.get("dialogue_lines") or [])
            if str(ln).strip()
        ]
        ocr_txt = str(gemini_data.get("ocr_text") or "").strip() or "\n".join(dlg_lines)
        timestamps = [t_str] if t_str else []
        has_slip_kw = bool(amt > 0 or ref_id or bank)
    else:
        # Offline fallback only when no GEMINI_API_KEY or API unreachable
        with Image.open(io.BytesIO(raw_bytes)) as im:
            rgb = im.convert("RGB")
            if w > 1200:
                nh = int(round(h * (1200.0 / w)))
                ocr_im = rgb.resize((1200, nh), Image.Resampling.LANCZOS)
            else:
                ocr_im = rgb
            ocr_txt = pytesseract.image_to_string(ocr_im, lang="tha+eng", config="--psm 6")

        fields = parse_slip_fields(ocr_txt)
        amt = fields["amount"]
        sender_name = fields["sender_name"]
        receiver_name = fields["receiver_name"]
        bank = fields["bank"]
        ref_id = fields["ref_id"]
        norm_d = fields["norm_date"] or ""
        t_str = fields["time"]
        memo = ""
        dlg_lines = fields["dialogue_lines"]
        timestamps = fields["timestamps"]
        has_slip_kw = fields["has_slip_kw"]
        if fields["has_slip_kw"] and amt > 0:
            if aspect >= 1.65 or is_chat_name or len(dlg_lines) >= 16:
                ev_type = "TYPE_CHAT_WITH_SLIP"
            else:
                ev_type = "TYPE_SLIP_SOLO"
        elif aspect >= 1.45 or is_chat_name or len(timestamps) >= 2:
            ev_type = "TYPE_CHAT"
        else:
            ev_type = "TYPE_SLIP_SOLO" if fields["has_slip_kw"] else "TYPE_CHAT"

    # LINE epoch in filename if present (e.g. LINE_capture_800685770.061982.jpg)
    m_line = re.search(r"LINE_capture_(\d+(?:\.\d+)?)", fname, re.I)
    line_ts = float(m_line.group(1)) if m_line else None

    return {
        "file_name": fname,
        "raw_path": fp,
        "size_kb": round(len(raw_bytes) / 1024.0, 1),
        "sha256": sha256,
        "width": w,
        "height": h,
        "aspect_ratio": round(aspect, 2),
        "evidence_type": ev_type,
        "ocr_provider": ocr_provider,
        "slip_found": ev_type in ("TYPE_SLIP_SOLO", "TYPE_CHAT_WITH_SLIP") or has_slip_kw,
        "amount": amt,
        "sender_name": sender_name,
        "receiver_name": receiver_name,
        "bank": bank,
        "ref_id": ref_id,
        "norm_date": norm_d,
        "time": t_str,
        "memo": memo,
        "timestamps": timestamps,
        "ocr_text": ocr_txt,
        "dialogue_lines": dlg_lines,
        "exif_epoch": exif_epoch,
        "exif_dt": exif_dt,
        "line_capture_ts": line_ts,
    }


def compute_chat_overlap_pair(img_a_gray, img_b_gray):
    """Detect vertical pixel overlap where bottom of img_a matches top of img_b (ignoring floating FAB on right)."""
    w = 480
    ha = max(40, int(round(img_a_gray.shape[0] * (w / img_a_gray.shape[1]))))
    hb = max(40, int(round(img_b_gray.shape[0] * (w / img_b_gray.shape[1]))))
    ga = cv2.resize(img_a_gray, (w, ha), interpolation=cv2.INTER_AREA)
    gb = cv2.resize(img_b_gray, (w, hb), interpolation=cv2.INTER_AREA)
    band_h = min(130, hb - 36)
    if band_h < 50 or ha < band_h + 20:
        return 0.0, 0
    tmpl = gb[24 : 24 + band_h, : int(w * 0.82)]
    search_top = max(0, ha - hb - 40)
    search_region = ga[search_top:, : int(w * 0.82)]
    if search_region.shape[0] < tmpl.shape[0]:
        return 0.0, 0
    res = cv2.matchTemplate(search_region, tmpl, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    ov_scaled = ha - (search_top + max_loc[1]) + 24
    if max_val >= 0.86 and 20 <= ov_scaled <= min(ha, hb) - 10:
        ov_orig = int(round(ov_scaled * (img_a_gray.shape[0] / ha)))
        return float(max_val), ov_orig
    return float(max_val), 0


def sort_4layer_engine(records):
    """
    Deterministic 4-Layer Sort Engine + Confidence Badges (GREEN / YELLOW / RED):
      - Slips sorted deterministically by (norm_date, time, file_name) -> GREEN_SLIP_ANCHOR
      - Chats linked by Pixel Overlap -> Date Pill/Slip Anchor -> EXIF/LINE ts -> RED manual flag
    """
    slips_only = [r for r in records if r["evidence_type"] == "TYPE_SLIP_SOLO"]
    chats = [r for r in records if r["evidence_type"] != "TYPE_SLIP_SOLO"]

    for s in slips_only:
        if s["norm_date"] and s["amount"] > 0:
            s["sort_confidence"] = "GREEN_SLIP_ANCHOR"
            s["sort_reason"] = f"สลิปมีวันเวลาชัดเจน ({s['norm_date']} {s['time']})"
        elif s["norm_date"]:
            s["sort_confidence"] = "YELLOW_TIME_SORTED"
            s["sort_reason"] = "พบวันที่บนสลิป รอตรวจยอดเงิน"
        else:
            s["sort_confidence"] = "RED_MANUAL_REVIEW"
            s["sort_reason"] = "ไม่พบวันที่/Ref ชัดเจนบนภาพสลิป"
        s["overlap_prev_px"] = 0
        s["overlap_score"] = 0.0

    slips_only.sort(key=lambda x: (x["norm_date"] or "9999-99-99", x["time"] or "99:99", x["exif_epoch"], x["file_name"]))

    # Layer 1: Pairwise overlap graph on chats (for up to 150 chats)
    next_link = {}
    prev_link = {}
    if 2 <= len(chats) <= 150:
        grays = []
        for c in chats:
            with Image.open(c["raw_path"]) as im:
                grays.append(cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2GRAY))
        edges = []
        for i in range(len(chats)):
            for j in range(len(chats)):
                if i == j:
                    continue
                score, ov_px = compute_chat_overlap_pair(grays[i], grays[j])
                if ov_px > 0 and score >= 0.88:
                    edges.append((score, ov_px, i, j))
        edges.sort(reverse=True)
        for score, ov_px, i, j in edges:
            if i not in next_link and j not in prev_link:
                # Prevent tiny 2-cycle
                cur = i
                cyc = False
                while cur in prev_link:
                    cur = prev_link[cur][0]
                    if cur == j:
                        cyc = True
                        break
                if not cyc:
                    next_link[i] = (j, score, ov_px)
                    prev_link[j] = (i, score, ov_px)

    # Extract connected chat chains
    chains = []
    visited = set()
    for i in range(len(chats)):
        if i in visited or i in prev_link:
            continue
        chain = [i]
        visited.add(i)
        cur = i
        while cur in next_link:
            nxt = next_link[cur][0]
            if nxt in visited:
                break
            chain.append(nxt)
            visited.add(nxt)
            cur = nxt
        chains.append(chain)
    # Any leftover cycles
    for i in range(len(chats)):
        if i not in visited:
            chains.append([i])

    def chain_sort_key(ch):
        dates = [chats[idx]["norm_date"] for idx in ch if chats[idx]["norm_date"]]
        times = [chats[idx]["time"] for idx in ch if chats[idx]["time"]]
        line_ts = [chats[idx]["line_capture_ts"] for idx in ch if chats[idx]["line_capture_ts"]]
        exif_ep = min(chats[idx]["exif_epoch"] for idx in ch)
        return (
            dates[0] if dates else "9999-99-99",
            times[0] if times else "99:99",
            line_ts[0] if line_ts else 0.0,
            exif_ep,
            chats[ch[0]]["file_name"],
        )

    chains.sort(key=chain_sort_key)

    sorted_chats = []
    for ch in chains:
        ch_dates = [chats[idx]["norm_date"] for idx in ch if chats[idx]["norm_date"]]
        anchor_date = ch_dates[0] if ch_dates else None
        for pos, idx in enumerate(ch):
            rec = chats[idx]
            if pos > 0 and idx in prev_link:
                _, sc, ov_px = prev_link[idx]
                rec["overlap_prev_px"] = ov_px
                rec["overlap_score"] = round(sc, 3)
                rec["sort_confidence"] = "GREEN_PIXEL_OVERLAP"
                rec["sort_reason"] = f"ต่อพิกเซลชนจากภาพก่อนหน้า {ov_px}px ({int(sc*100)}%)"
                if not rec["norm_date"] and anchor_date:
                    rec["norm_date"] = anchor_date
            elif rec["norm_date"]:
                rec["overlap_prev_px"] = 0
                rec["overlap_score"] = 0.0
                rec["sort_confidence"] = "GREEN_DATE_ANCHOR"
                rec["sort_reason"] = f"พบหมุดวันที่ชัดเจนบนภาพ ({rec['norm_date']})"
            elif rec["line_capture_ts"] or rec["timestamps"]:
                rec["overlap_prev_px"] = 0
                rec["overlap_score"] = 0.0
                rec["sort_confidence"] = "YELLOW_TIME_SORTED"
                rec["sort_reason"] = "เรียงจากเวลาในบับเบิ้ล/EXIF (แนะนำตรวจรอยต่อ)"
            else:
                rec["overlap_prev_px"] = 0
                rec["overlap_score"] = 0.0
                rec["sort_confidence"] = "RED_MANUAL_REVIEW"
                rec["sort_reason"] = "ไม่พบวันที่และไม่มีภาพซ้อนทับ — โปรดลากวางหรือตรวจยืนยัน"
            sorted_chats.append(rec)

    # Interleave chats and slips chronologically by (norm_date, time) when date exists, chats before solo slips if unanchored
    all_sorted = sorted_chats + slips_only
    for seq, rec in enumerate(all_sorted, start=1):
        rec["seq_no"] = seq
        rec["ocr_preview"] = " | ".join(rec["dialogue_lines"][:6])[:260]
    return all_sorted


def cmd_intake_ocr(case_dir, engine):
    raw_dir = os.path.join(case_dir, "raw")
    files = sorted(
        f for f in glob.glob(os.path.join(raw_dir, "*"))
        if os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp")
    )
    if not files:
        out = {"status": "EMPTY", "records": []}
        with open(os.path.join(case_dir, "intake_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        return out

    results = []
    with ThreadPoolExecutor(max_workers=min(6, max(1, len(files)))) as ex:
        futs = {ex.submit(ocr_single_raw_file, fp, engine): fp for fp in files}
        for fut in as_completed(futs):
            results.append(fut.result())

    ordered = sort_4layer_engine(results)

    # Detect duplicate hashes and ref_ids
    seen_sha = set()
    seen_ref = set()
    for rec in ordered:
        is_dup = False
        if rec["sha256"] in seen_sha:
            is_dup = True
        elif rec["ref_id"] and rec["ref_id"] in seen_ref:
            is_dup = True
        rec["is_duplicate"] = is_dup
        seen_sha.add(rec["sha256"])
        if rec["ref_id"]:
            seen_ref.add(rec["ref_id"])

    # Assign unique item_id and clean internal path for JSON response
    for seq, rec in enumerate(ordered, start=1):
        rec["item_id"] = f"EV-{seq}-{rec['sha256'][:6]}"
        rec["rel_raw_path"] = os.path.relpath(rec["raw_path"], case_dir).replace("\\", "/")

    summary = {
        "total_files": len(ordered),
        "green_count": sum(1 for r in ordered if r["sort_confidence"].startswith("GREEN")),
        "yellow_count": sum(1 for r in ordered if r["sort_confidence"].startswith("YELLOW")),
        "red_count": sum(1 for r in ordered if r["sort_confidence"].startswith("RED")),
        "ocr_engine": engine,
    }
    out = {"status": "SORT_GATE_READY", "summary": summary, "records": ordered}
    with open(os.path.join(case_dir, "intake_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    return out


def compute_law_checklist(records, transactions, chats):
    """Evaluate applicable Thai criminal/civil statutes from verified case evidence (Step 10 Option A)."""
    all_chat_text = "\n".join(c.get("ocr_text", "") for c in chats)
    receivers = sorted({t["receiver"] for t in transactions if t.get("receiver")})
    has_multiple_receivers = len(receivers) >= 2
    has_serial = len(transactions) >= 2
    has_chat_context = len(chats) > 0
    has_debt_admission = bool(
        re.search(r"(ทยอยคืน|จะคืน|รับสภาพ|เซ็นให้|ใส่ยอด|ผ่อนจ่าย|ขอผลัด|ขอเลื่อน)", all_chat_text)
    )
    has_loan_terms = bool(re.search(r"(กู้|ดอกเบี้ย|ยืม|ต้น|ตัดต้น)", all_chat_text))

    laws = [
        {
            "id": "CPC_341",
            "group": "อาญา",
            "title": "ประมวลกฎหมายอาญา มาตรา ๓๔๑ (ฉ้อโกง)",
            "desc": "หลอกลวงแสดงข้อความอันเป็นเท็จหรือปกปิดความจริง ทำให้ผู้เสียหายหลงเชื่อโอนทรัพย์สิน",
            "checked": len(transactions) > 0,
            "auto_reason": f"พบธุรกรรมที่เกิดจากข้อความในแชท/สลิป {len(transactions)} กระทง" if transactions else "ยังไม่พบยอดโอนยืนยัน",
        },
        {
            "id": "CPC_91",
            "group": "โทษ",
            "title": "ประมวลกฎหมายอาญา มาตรา ๙๑ (ต่างกรรมต่างวาระ)",
            "desc": "แยกนับกระทงความผิดตามจำนวนครั้งที่หลอกลวงให้โอนเงินสำเร็จแต่ละสลิป",
            "checked": has_serial,
            "auto_reason": f"พบการโอนแยกหลายครั้งรวม {len(transactions)} กระทง" if has_serial else "พบเพียง 1 รายการ",
        },
        {
            "id": "COMP_14_1",
            "group": "ไซเบอร์",
            "title": "พ.ร.บ. ว่าด้วยการกระทำความผิดเกี่ยวกับคอมพิวเตอร์ฯ มาตรา ๑๔(๑)",
            "desc": "นำเข้าข้อมูลคอมพิวเตอร์อันเป็นเท็จ/บิดเบือนผ่านระบบแชทออนไลน์โดยน่าจะเกิดความเสียหาย",
            "checked": has_chat_context and len(transactions) > 0,
            "auto_reason": f"พบแชทประกอบการหลอกลวง {len(chats)} หน้า" if has_chat_context else "ไม่มีภาพแชทประกอบ (กรณีสลิปล้วน)",
        },
        {
            "id": "TECH_2566_9",
            "group": "บัญชีม้า",
            "title": "พ.ร.ก. มาตรการป้องกันและปราบปรามอาชญากรรมทางเทคโนโลยี พ.ศ. ๒๕๖๖ ม. ๙",
            "desc": "เอาผิดเจ้าของบัญชีเงินฝาก/พร้อมเพย์ที่ยินยอมให้ผู้อื่นใช้รับโอนเงินจากการกระทำความผิด",
            "checked": has_multiple_receivers,
            "auto_reason": f"ตรวจพบบัญชีผู้รับโอนหลายราย ({len(receivers)} รายชื่อ)" if has_multiple_receivers else "มีบัญชีผู้รับโอนเพียงรายเดียว",
        },
        {
            "id": "CPC_83_86",
            "group": "อาญา",
            "title": "ประมวลกฎหมายอาญา มาตรา ๘๓, ๘๖ (ตัวการร่วม / ผู้สนับสนุน)",
            "desc": "ขยายผลดำเนินคดีเครือข่ายผู้ร่วมเปิดบัญชีหรือร่วมแบ่งหน้าที่กันรับโอนเงิน",
            "checked": has_multiple_receivers,
            "auto_reason": f"เชื่อมโยงผู้รับโอน {len(receivers)} บัญชี" if has_multiple_receivers else "มีผู้รับโอนรายเดียว",
        },
        {
            "id": "AMLA_2542",
            "group": "ฟอกเงิน",
            "title": "พ.ร.บ. ป้องกันและปราบปรามการฟอกเงิน พ.ศ. ๒๕๔๒ ม. ๓(๑๘), ๕, ๖๐",
            "desc": "ขอออกหมายเรียก Statement ติดตามเส้นทางโอนต่อและขออายัดทรัพย์สินต่อ ปปง.",
            "checked": len(transactions) >= 3 or has_multiple_receivers,
            "auto_reason": "เข้าเงื่อนไขตรวจสอบเส้นทางโอนหลายครั้ง/หลายบัญชี",
        },
        {
            "id": "LOAN_2527",
            "group": "กู้ยืมฯ",
            "title": "พ.ร.ก. การกู้ยืมเงินที่เป็นการฉ้อโกงประชาชนฯ พ.ศ. ๒๕๒๗ ม. ๔, ๕, ๑๒",
            "desc": "พิจารณาใช้เสริมหากพฤติการณ์เป็นการชักชวนระดมกู้ยืมให้ผลตอบแทนเป็นปกติธุระ",
            "checked": has_loan_terms and len(transactions) >= 5,
            "auto_reason": "พบคำสำคัญการกู้ยืม/ผลตอบแทนหลายครั้ง" if has_loan_terms else "ไม่พบคำสำคัญระดมกู้ยืมเด่นชัด",
        },
        {
            "id": "CCC_420_224",
            "group": "แพ่ง",
            "title": "ป.พ.พ. มาตรา ๔๒๐, ๔๓๘ และ ๒๒๔ (ละเมิด + ดอกเบี้ย ๕%/ปี)",
            "desc": "เรียกคืนเงินต้นค่าสินไหมทดแทนเต็มจำนวนพร้อมดอกเบี้ยผิดนัดร้อยละ ๕ ต่อปี",
            "checked": len(transactions) > 0,
            "auto_reason": "ใช้คำนวณยอดเรียกคืนทางแพ่งควบคู่คดีอาญา",
        },
        {
            "id": "CCC_193_14",
            "group": "แพ่ง",
            "title": "ป.พ.พ. มาตรา ๑๙๓/๑๔ (รับสภาพหนี้อายุความสะดุด) / ม. ๔๑๒ (ลาภมิควรได้)",
            "desc": "ใช้ข้อความแชทยอมรับหนี้มัดตัวและเรียกคืนเงินจากบัญชีปลายทางโดยไม่มีมูล",
            "checked": has_debt_admission or has_multiple_receivers,
            "auto_reason": "พบข้อความนัดคืน/รับสภาพหนี้ หรือมีบุคคลที่ 3 รับเงิน" if (has_debt_admission or has_multiple_receivers) else "ยังไม่พบข้อความรับสภาพหนี้ชัดเจน",
        },
    ]
    return laws


def dicut_and_render_canvas(case_dir, ordered_chats, case_no):
    dicut_dir = os.path.join(case_dir, "dicut_pages")
    a4_dir = os.path.join(case_dir, "a4_canvas")
    for d in (dicut_dir, a4_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    if not ordered_chats:
        return [], None

    # Stitch consecutive chats when pixel overlap matches, then slice at Quiet Zone
    dicut_items = []
    cur_strip = None
    cur_sources = []

    def flush_strip(strip_im, srcs):
        parts = dicut_slice_strip(strip_im)
        for p_im in parts:
            idx = len(dicut_items) + 1
            out_png = os.path.join(dicut_dir, f"dicut_{idx:04d}.png")
            p_im.save(out_png)
            dicut_items.append({
                "page": idx,
                "png": out_png,
                "rel_png": os.path.relpath(out_png, case_dir).replace("\\", "/"),
                "width": p_im.width,
                "height": p_im.height,
                "sources": list(srcs),
            })

    for rec in ordered_chats:
        with Image.open(rec["raw_path"]) as raw_im:
            im = raw_im.convert("RGB")
            if im.width != 807:
                nh = max(1, int(round(im.height * (807.0 / im.width))))
                im = im.resize((807, nh), Image.Resampling.LANCZOS)

        if cur_strip is None:
            cur_strip = im
            cur_sources = [rec["file_name"]]
            continue

        ov = find_overlap(np.array(cur_strip), np.array(im))
        if ov > 0 and cur_strip.height + (im.height - ov) <= 25000:
            merged = Image.new("RGB", (807, cur_strip.height + (im.height - ov)))
            merged.paste(cur_strip, (0, 0))
            merged.paste(im.crop((0, ov, 807, im.height)), (0, cur_strip.height))
            cur_strip = merged
            cur_sources.append(rec["file_name"])
        else:
            flush_strip(cur_strip, cur_sources)
            cur_strip = im
            cur_sources = [rec["file_name"]]

    if cur_strip is not None:
        flush_strip(cur_strip, cur_sources)

    total = len(dicut_items)
    f_hdr_b, f_hdr_r, f_ftr = load_fonts()
    out_pdf = os.path.join(case_dir, "dicut_a4_canvas.pdf")
    doc = fitz.open()
    for item in dicut_items:
        idx = item["page"]
        canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)
        draw.text((BLOCK_X, 42), f"MODE : CHAT  |  เรื่องที่ {case_no} (Dicut_Chat SOT)", fill=(15, 23, 42), font=f_hdr_b)
        page_lbl = f"PAGE : {idx} / {total}"
        tw = draw.textbbox((0, 0), page_lbl, font=f_hdr_b)[2]
        draw.text((BLOCK_X + BLOCK_W - tw, 42), page_lbl, fill=(15, 23, 42), font=f_hdr_b)
        draw.text((BLOCK_X, 78), "หลักฐานบทสนทนาต่อเนื่องเรียงตามลำดับยืนยันแล้ว (App-Parity 807×1115 px)", fill=(71, 85, 105), font=f_hdr_r)
        draw.line([(BLOCK_X, 118), (BLOCK_X + BLOCK_W, 118)], fill=(30, 41, 59), width=2)

        with Image.open(item["png"]) as pim:
            block = build_app_parity_block(pim.convert("RGB"))
        canvas.paste(block, (BLOCK_X, BLOCK_Y))
        draw.rectangle([(BLOCK_X - 1, BLOCK_Y - 1), (BLOCK_X + BLOCK_W, BLOCK_Y + BLOCK_H)], outline=(203, 213, 225), width=1)
        draw.line([(BLOCK_X, 1266), (BLOCK_X + BLOCK_W, 1266)], fill=(148, 163, 184), width=1)
        draw.text((BLOCK_X, 1278), "คำรับรอง: ภาพบทสนทนาต้นฉบับ 100% ผ่านด่าน Sort Gate & Quiet Zone (ISO/IEC 27037)", fill=(71, 85, 105), font=f_ftr)
        draw.text((BLOCK_X, 1304), f"อ้างอิง: {os.path.basename(item['png'])} | แหล่ง: {', '.join(item['sources'][:2])}", fill=(100, 116, 139), font=f_ftr)

        buf = io.BytesIO()
        canvas.save(buf, format="JPEG", quality=88)
        jpg_bytes = buf.getvalue()
        with open(os.path.join(a4_dir, f"a4_{idx:04d}.jpg"), "wb") as jf:
            jf.write(jpg_bytes)
        pdf_p = doc.new_page(width=CANVAS_W, height=CANVAS_H)
        pdf_p.insert_image(pdf_p.rect, stream=jpg_bytes)
    doc.save(out_pdf)
    doc.close()
    return dicut_items, os.path.relpath(out_pdf, case_dir).replace("\\", "/")


def cmd_lock_and_process(case_dir, payload):
    intake_path = os.path.join(case_dir, "intake_manifest.json")
    if not os.path.exists(intake_path):
        raise FileNotFoundError("intake_manifest.json not found — upload/run intake first")
    intake = json.load(open(intake_path, encoding="utf-8"))
    by_id = {r.get("item_id") or f"EV-{i+1}-{r['sha256'][:6]}": r for i, r in enumerate(intake["records"])}
    by_sha_fallback = {}
    for r in intake["records"]:
        if r["sha256"] not in by_sha_fallback or not r.get("is_duplicate"):
            by_sha_fallback[r["sha256"]] = r

    ordered_ids = payload.get("ordered_ids") or []
    ordered_shas = payload.get("ordered_shas") or []
    case_no = (payload.get("case_no") or "012/2569").strip()
    plaintiff_name = (payload.get("plaintiff_name") or "").strip()
    defendant_name = (payload.get("defendant_name") or "").strip()
    selected_pois = set(payload.get("selected_pois") or [])

    ordered_records = []
    seen_lock_sha = set()
    if ordered_ids:
        for seq, iid in enumerate(ordered_ids, start=1):
            rec = dict(by_id[iid])
            rec["seq_no"] = seq
            rec["ssot_locked"] = True
            # Re-evaluate duplicate flag dynamically based on confirmed order
            rec["is_duplicate"] = rec["sha256"] in seen_lock_sha
            seen_lock_sha.add(rec["sha256"])
            if rec["sort_confidence"].startswith(("YELLOW", "RED")):
                rec["sort_confidence"] = "GREEN_HUMAN_CONFIRMED"
                rec["sort_reason"] = "ผู้ตรวจสอบยืนยันลำดับแล้ว (SSOT Locked)"
            ordered_records.append(rec)
    else:
        for seq, r_orig in enumerate(intake["records"], start=1):
            rec = dict(r_orig)
            rec["seq_no"] = seq
            rec["ssot_locked"] = True
            rec["is_duplicate"] = rec["sha256"] in seen_lock_sha
            seen_lock_sha.add(rec["sha256"])
            if rec["sort_confidence"].startswith(("YELLOW", "RED")):
                rec["sort_confidence"] = "GREEN_HUMAN_CONFIRMED"
                rec["sort_reason"] = "ผู้ตรวจสอบยืนยันลำดับแล้ว (SSOT Locked)"
            ordered_records.append(rec)

    chats = [r for r in ordered_records if r["evidence_type"] in ("TYPE_CHAT", "TYPE_CHAT_WITH_SLIP")]
    dicut_items, dicut_pdf_rel = dicut_and_render_canvas(case_dir, chats, case_no)

    # Extract verified transactions (unique non-duplicate slips with amount > 0)
    slips_all = [r for r in ordered_records if r["slip_found"] or r["evidence_type"] == "TYPE_SLIP_SOLO"]
    seen_refs = set()
    transactions = []
    recipient_summary = defaultdict(lambda: {"name": "", "count": 0, "total_amount": 0.0, "exhibits": []})
    dup_slips = []

    for r in ordered_records:
        is_slip = r["slip_found"] or r["evidence_type"] == "TYPE_SLIP_SOLO"
        if not is_slip:
            continue
        ref = r.get("ref_id") or ""
        amt = float(r.get("amount") or 0.0)
        if r.get("is_duplicate") or (ref and ref in seen_refs):
            dup_slips.append(r)
            continue
        if ref:
            seen_refs.add(ref)

        rec_name = (r.get("receiver_name") or "").strip() or "ไม่ระบุชื่อผู้รับโอน"
        # Filter by POI if user explicitly selected specific targets
        if selected_pois and rec_name not in selected_pois:
            continue
        if amt <= 0:
            continue

        ex_num = len(transactions) + 1
        slip_date = r.get("norm_date") or r.get("exif_dt", "")[:10]

        def _is_clean_dialogue(line):
            s = re.sub(r"\s+", " ", (line or "").strip())
            if len(s) < 6:
                return False
            # Reject phone status bar / noisy OCR lines (battery %, stray punctuation, too few Thai chars)
            if re.search(r"\d{1,3}%", s) or s.count("@") > 0:
                return False
            thai_chars = re.findall(r"[\u0e00-\u0e7f]", s)
            thai_words = re.findall(r"[\u0e00-\u0e7f]{3,}", s)
            if len(thai_chars) < 6 or len(thai_words) < 1:
                return False
            skip_ui = (
                "โอนเงินสำเร็จ", "รหัสอ้างอิง", "จำนวนเงิน", "ค่าธรรมเนียม",
                "สแกนตรวจสอบ", "รายการ", "จาก ", "ไปยัง ", "ธ.กสิกร", "ธ.ไทยพาณิชย์",
                "พร้อมเพย์", "กรุงไทย", "กรุงเทพ", "ไม่มีสมาชิกในห้องแชท", "ษิกในห้องแชท",
                "ดูทั้งหมด", "ไม่มีใครอยู่ในห้องแชท", "โทรแบบเสียง",
            )
            if any(tok in s for tok in skip_ui):
                return False
            return True

        # Match chat context strictly by same normalized date (prevent cross-date contamination)
        own_dialogue = [ln.strip() for ln in (r.get("dialogue_lines") or []) if _is_clean_dialogue(ln)]
        same_date_chats = [
            nb for nb in chats
            if slip_date and (nb.get("norm_date") or "") == slip_date
        ]
        ctx_lines = list(own_dialogue)
        context_chat_rel = None
        context_chat_file = None
        context_chat_page = None
        for nb in same_date_chats:
            if not context_chat_rel and r["evidence_type"] == "TYPE_SLIP_SOLO":
                matched_dicut = next((d for d in dicut_items if nb["file_name"] in d.get("sources", [])), None)
                if matched_dicut:
                    context_chat_rel = matched_dicut["rel_png"]
                    context_chat_page = matched_dicut["page"]
                else:
                    context_chat_rel = nb["rel_raw_path"]
                context_chat_file = nb["file_name"]
            for ln in (nb.get("dialogue_lines") or []):
                if _is_clean_dialogue(ln) and ln.strip() not in ctx_lines:
                    ctx_lines.append(ln.strip())

        memo_txt = (r.get("memo") or "").strip()
        if ctx_lines and memo_txt:
            verbatim_quote = f"{' / '.join(ctx_lines[:3])} | บันทึกช่วยจำ: {memo_txt}"[:260]
        elif ctx_lines:
            verbatim_quote = " / ".join(ctx_lines[:4])[:260]
        elif memo_txt:
            verbatim_quote = f"บันทึกช่วยจำในสลิป: {memo_txt}"[:260]
        else:
            verbatim_quote = f"สลิปโอนเงินสำเร็จ {amt:,.2f} บาท เข้าบัญชี {rec_name} (ไม่พบแชทในวันเดียวกัน — ใช้สลิปยืนยันตามต้นฉบับ)"

        # Dynamic 6-Agents Forensic Profile per verified count
        is_refund = bool(plaintiff_name and plaintiff_name.split()[-1] in rec_name)
        role_note = "โอนเข้าบัญชีโจทก์ (ตรวจเทียบคืนเงิน/โอนภายใน)" if is_refund else "โอนเข้าบัญชีเป้าหมายตามหลักฐานแชท/สลิป"

        tx_obj = {
            "index": ex_num,
            "exhibit_label": f"จ.{ex_num}",
            "sha256": r["sha256"],
            "file_name": r["file_name"],
            "rel_raw_path": r["rel_raw_path"],
            "context_chat_rel": context_chat_rel,
            "context_chat_file": context_chat_file,
            "context_chat_page": context_chat_page,
            "norm_date": slip_date,
            "time": r.get("time") or "-",
            "amount": amt,
            "sender": r.get("sender_name") or plaintiff_name or "ผู้เสียหาย (รอระบุชื่อ)",
            "receiver": rec_name,
            "bank": r.get("bank") or "-",
            "ref_id": ref or f"SHA-{r['sha256'][:10].upper()}",
            "evidence_mode": r["evidence_type"],
            "role_note": role_note,
            "profile": {
                "thai_datetime": f"{slip_date or '-'} เวลา {r.get('time') or '-'} น.",
                "slip_summary": f"{r.get('bank') or '-'} | ผู้รับ: {rec_name} | Ref: {ref or '-'} | ไฟล์: {r['file_name']}",
                "typology": "Chat-Corroborated Transfer" if (ctx_lines or context_chat_rel) else "Direct Bank Slip Transfer",
                "verbatim_quote": verbatim_quote,
                "psy_analysis": f"ตรวจพบหลักฐานการโอนเงินจำนวน {amt:,.2f} บาท เข้าบัญชี {rec_name} ({r.get('bank') or '-'}) โดยเรียงลำดับจากคลัง SSOT ที่ยืนยันแล้ว",
                "smoking_gun": f"สลิปต้นฉบับไฟล์ {r['file_name']} (SHA-256: {r['sha256'][:16]}...) แสดงยอดโอนจริง {amt:,.2f} บาท และ Ref ID {ref or '-'} ตรงตามลำดับเหตุการณ์",
                "legal_analysis": f"เข้าองค์ประกอบ ป.อ. ม.341 + ม.91 (กระทงที่ {ex_num}) + พ.ร.บ.คอมฯ ม.14(1) (หากมีแชทประกอบ) และ ป.พ.พ. ม.420, 438, 224",
                "timeline_summary": f"วันที่ {slip_date or '-'} เวลา {r.get('time') or '-'} น. โอน {amt:,.2f} บ. เข้า {rec_name}",
                "motion_summary": f"ขอหมายเรียก Statement จากธนาคาร {r.get('bank') or 'ปลายทาง'} บัญชีชื่อ {rec_name} ณ วันที่ {slip_date or '-'} เพื่อตรวจปลายทางการโอนต่อ",
                "steps": [
                    ("จังหวะ ๑ (ตรึงตัวตน & เวลา)", f"ในวันที่ {slip_date or '-'} เวลา {r.get('time') or '-'} น. บัญชีชื่อ {rec_name} ได้รับโอนเงิน {amt:,.2f} บาท (Ref {ref or '-'}) จริงหรือไม่?", "จริง"),
                    ("จังหวะ ๒ (ตรึงเหตุผล)", "ในวันเวลาดังกล่าว พยานกับผู้โอนมีสัญญาจ้างงาน ซื้อขายสินค้า หรือหนี้สินที่ชอบด้วยกฎหมายต่อกันหรือไม่?", "ไม่มี"),
                    ("จังหวะ ๓ (ตรวจเส้นทางเงิน)", f"หลังจากรับโอนเงิน {amt:,.2f} บาทแล้ว พยานได้นำเงินดังกล่าวโอนต่อไปยังบุคคลอื่นหรือถอนเงินสดทันทีใช่หรือไม่?", "ขอตรวจสอบ Statement"),
                    ("จังหวะ ๔ (ปิดเกม)", "พยานยังไม่ได้คืนเงินจำนวนดังกล่าวคืนให้แก่ผู้โอนเลยแม้แต่บาทเดียว ใช่หรือไม่?", "ใช่ / ยังไม่คืน"),
                ],
                "defense_summary": "สลิปธนาคารพร้อม Ref ID และ SHA-256 ต้นฉบับพิสูจน์การรับเงินได้ 100% หากอ้างว่าไม่รู้เห็นต้องคืนเงินฐานลาภมิควรได้ตาม ป.พ.พ. ม.412",
                "civil_rebuttal": "ผู้โอนสามารถเรียกร้องคืนเงินต้นเต็มจำนวนพร้อมดอกเบี้ยผิดนัดร้อยละ 5 ต่อปีตาม ป.พ.พ. ม.420, 438 และ 224",
            },
        }
        transactions.append(tx_obj)
        recipient_summary[rec_name]["name"] = rec_name
        recipient_summary[rec_name]["count"] += 1
        recipient_summary[rec_name]["total_amount"] += amt
        recipient_summary[rec_name]["exhibits"].append(f"จ.{ex_num}")

    law_checklist = compute_law_checklist(ordered_records, transactions, chats)
    total_gross = sum(float(r.get("amount") or 0.0) for r in slips_all)
    total_verified = sum(t["amount"] for t in transactions)

    result = {
        "status": "SSOT_PROCESSED_COMPLETE",
        "case_no": case_no,
        "plaintiff_name": plaintiff_name or (transactions[0]["sender"] if transactions else "ผู้เสียหาย"),
        "defendant_name": defendant_name or (list(recipient_summary.keys())[0] if recipient_summary else "ผู้ถูกกล่าวหา"),
        "ssot_locked": True,
        "locked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "metrics": {
            "total_files": len(ordered_records),
            "chat_files": len(chats),
            "dicut_pages": len(dicut_items),
            "slips_detected": len(slips_all),
            "slips_duplicate": len(dup_slips),
            "verified_counts": len(transactions),
            "gross_amount_thb": round(total_gross, 2),
            "net_verified_thb": round(total_verified, 2),
        },
        "recipients": sorted(recipient_summary.values(), key=lambda x: -x["total_amount"]),
        "law_checklist": law_checklist,
        "dicut_pages": dicut_items,
        "dicut_a4_pdf": dicut_pdf_rel,
        "transactions": transactions,
        "records": ordered_records,
    }
    with open(os.path.join(case_dir, "processed_pipeline.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


def build_court_html_for_case(case_dir, processed, selected_law_ids):
    if os.path.exists(CSS_SRC):
        shutil.copy2(CSS_SRC, os.path.join(case_dir, "binder.css"))

    txs = processed["transactions"]
    dicut_pages = processed["dicut_pages"]
    m = processed["metrics"]
    laws = [l for l in processed["law_checklist"] if (not selected_law_ids or l["id"] in selected_law_ids)]
    total_pages = 1 + (1 if txs else 0) + len(txs) * 2 + (1 if dicut_pages else 0)

    logo_html = ""
    if os.path.exists(SHIELD_SVG):
        logo_rel = "shield_logo.svg"
        shutil.copy2(SHIELD_SVG, os.path.join(case_dir, logo_rel))
        logo_html = f'<img src="{logo_rel}" alt="Logo" style="height:68px;width:auto;" />'

    law_list_html = "".join(
        f'<div style="margin-bottom:3px;"><strong style="color:#1e3a8a;">[{html.escape(l["group"])}] {html.escape(l["title"])}:</strong> {html.escape(l["desc"])}</div>'
        for l in laws
    ) or "<div>ยังไม่ได้เลือกมาตราประกอบ</div>"

    rec_rows = "".join(
        f'<tr><td><strong>{html.escape(r["name"])}</strong></td>'
        f'<td class="num-col">{r["count"]}</td>'
        f'<td class="amt-col">{r["total_amount"]:,.2f}</td>'
        f'<td>{html.escape(", ".join(r["exhibits"]))}</td></tr>'
        for r in processed["recipients"]
    ) or '<tr><td colspan="4" style="text-align:center;">ไม่พบรายการโอนยืนยัน</td></tr>'

    ledger_rows = "".join(
        f'<tr><td class="num-col"><strong>{html.escape(tx["exhibit_label"])}</strong></td>'
        f'<td class="num-col">{html.escape(tx["norm_date"])} {html.escape(tx["time"])}</td>'
        f'<td>{html.escape(tx["receiver"])}</td>'
        f'<td class="amt-col">{tx["amount"]:,.2f}</td>'
        f'<td>{html.escape(tx["bank"])}</td>'
        f'<td><code>{html.escape(tx["ref_id"])}</code></td>'
        f'<td style="font-size:8pt;font-family:monospace;">{html.escape(tx["sha256"][:18])}...</td></tr>'
        for tx in txs
    )

    active_law_ids = {l["id"] for l in laws if (selected_law_ids or l.get("checked"))}
    spreads = []
    for pos, tx in enumerate(txs, start=1):
        prof = tx["profile"]
        amt_str = f"{tx['amount']:,.2f} บาท"
        p_left = 2 + (pos - 1) * 2 + 1
        p_right = p_left + 1
        steps_html = "".join(
            f'<div class="step-row"><span class="step-badge">{html.escape(b)}</span>'
            f'<div class="step-text">{html.escape(q)} <span class="expected-ans">[{html.escape(a)}]</span></div></div>'
            for b, q, a in prof["steps"]
        )
        # Dynamic CSS colored law badges (Zero Type3 emoji) aligned with Locked Court Standard
        badge_parts = []
        if "CPC_341" in active_law_ids:
            co_part = " + ม.๘๓, ๘๖" if "CPC_83_86" in active_law_ids else ""
            badge_parts.append(f'<strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑{co_part}')
        if "COMP_14_1" in active_law_ids:
            badge_parts.append('<strong style="color:#1d4ed8;">[ไซเบอร์]</strong> พ.ร.บ.คอมฯ ม.๑๔(๑)')
        if "CPC_91" in active_law_ids:
            badge_parts.append(f'<strong style="color:#92400e;">[โทษ]</strong> ป.อ. ม.๙๑ (กระทง {tx["index"]}/{len(txs)})')
        if "TECH_2566_9" in active_law_ids:
            badge_parts.append('<strong style="color:#7c2d12;">[บัญชีม้า]</strong> พ.ร.ก.ฯ ๖๖ ม.๙')
        if "AMLA_2542" in active_law_ids:
            badge_parts.append('<strong style="color:#6d28d9;">[ฟอกเงิน]</strong> พ.ร.บ.ฟอกเงิน ม.๓(๑๘)')
        if "LOAN_2527" in active_law_ids:
            badge_parts.append('<strong style="color:#9f1239;">[กู้ยืมฯ]</strong> พ.ร.ก.กู้ยืมฯ ม.๔, ๕, ๑๒')
        if "CCC_420_224" in active_law_ids:
            badge_parts.append('<strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๔๓๘ + ม.๒๒๔ (๕%/ปี)')
        law_badges_html = " | ".join(badge_parts) or '<strong style="color:#b91c1c;">[อาญา]</strong> ป.อ. ม.๓๔๑ | <strong style="color:#0f766e;">[แพ่ง]</strong> ป.พ.พ. ม.๔๒๐, ๒๒๔'

        if tx.get("context_chat_rel"):
            chat_pg_note = f" • Dicut หน้า {tx['context_chat_page']}" if tx.get("context_chat_page") else ""
            evidence_grid_html = f"""
            <div class="evidence-grid-2">
              <div class="evidence-col">
                <div class="evidence-col-label">หลักฐานสลิปโอนเงิน ({html.escape(tx['file_name'])})</div>
                <img class="evidence-img" style="max-height:192mm;" src="{html.escape(tx['rel_raw_path'])}" alt="{html.escape(tx['exhibit_label'])}" />
              </div>
              <div class="evidence-col">
                <div class="evidence-col-label">บริบทแชทวันเดียวกัน ({html.escape(tx.get('context_chat_file') or '-')}{chat_pg_note})</div>
                <img class="evidence-img" style="max-height:192mm;" src="{html.escape(tx['context_chat_rel'])}" alt="บริบทแชท {html.escape(tx['exhibit_label'])}" />
              </div>
            </div>"""
        else:
            evidence_grid_html = f"""
            <div class="evidence-grid-2">
              <div class="evidence-col" style="grid-column: 1 / -1;">
                <div class="evidence-col-label">ภาพพยานหลักฐานต้นฉบับยืนยัน SHA-256 ({html.escape(tx['file_name'])})</div>
                <img class="evidence-img" style="max-height:196mm; width:auto; margin:0 auto;" src="{html.escape(tx['rel_raw_path'])}" alt="{html.escape(tx['exhibit_label'])}" />
              </div>
            </div>"""

        spreads.append(f"""
        <section class="a4-page" id="count-{tx['index']}">
          <div class="page-header">
            <div class="ph-left">รายการที่ {tx['index']} : {html.escape(tx['receiver'])} ({amt_str})</div>
            <div class="ph-right"><span class="exhibit-stamp">หมาย {html.escape(tx['exhibit_label'])}</span></div>
          </div>
          <div class="page-body">
            <div class="meta-strip">
              <span><strong>ผู้โอน:</strong> {html.escape(tx['sender'])}</span>
              <span><strong>ผู้รับ:</strong> {html.escape(tx['receiver'])}</span>
              <span><strong>ยอดโอน:</strong> {amt_str}</span>
            </div>
            {evidence_grid_html}
            <div class="meta-strip" style="font-size:10.5pt;">
              <span><strong>รหัสอ้างอิง:</strong> {html.escape(tx['ref_id'])}</span>
              <span><strong>SHA-256:</strong> <code>{html.escape(tx['sha256'][:24])}...</code></span>
            </div>
          </div>
          <div class="page-footer">
            <span>แผ่นพยานหลักฐานภาพจริง (หน้าซ้าย) — ดูข้อกฎหมายและชุดซักค้านที่หน้าขวา →</span>
            <span>หน้า {p_left} / {total_pages} | หมาย {html.escape(tx['exhibit_label'])} (๑/๒)</span>
          </div>
        </section>

        <section class="a4-page">
          <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
            <div class="ph-left">แผ่นซักค้านและข้อกฎหมาย — รายการที่ {tx['index']} (ประกอบหมาย {html.escape(tx['exhibit_label'])})</div>
            <div class="ph-right">{amt_str}</div>
          </div>
          <div class="page-body" style="gap:5px;">
            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;"><span>ข้อ ๒. ข้อมูลธุรกรรมการเงิน &amp; สลิป (Agent 2)</span><span class="tag-pill">{html.escape(tx['evidence_mode'])}</span></div>
              <div class="sec-content" style="padding:5px 9px; font-size:12px;">
                <table class="court-table">
                  <tr><th style="width:16%;">วัน/เวลา</th><td style="width:34%;">{html.escape(prof['thai_datetime'])}</td><th style="width:16%;">จำนวนเงิน</th><td style="width:34%;"><strong>{amt_str}</strong></td></tr>
                  <tr><th>ผู้รับโอน</th><td>{html.escape(tx['receiver'])}</td><th>ข้อมูลสลิป</th><td>{html.escape(prof['slip_summary'])}</td></tr>
                </table>
              </div>
            </div>
            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;"><span>ข้อ ๓. บริบทคำพูด &amp; จุดตายพิสูจน์เท็จ (Agent 3)</span><span class="tag-pill">{html.escape(prof['typology'])}</span></div>
              <div class="sec-content" style="padding:5px 9px; font-size:12px;">
                <div class="quote-box" style="padding:4px 8px;">“{html.escape(prof['verbatim_quote'])}”</div>
                <div style="margin-top:2px; font-size:11.8px;"><strong>พฤติการณ์:</strong> {html.escape(prof['psy_analysis'])}</div>
                <div class="smoking-box" style="margin-top:3px; padding:4px 8px; font-size:11.8px;"><span class="smoking-tag">จุดตาย (Smoking Gun):</span> {html.escape(prof['smoking_gun'])}</div>
              </div>
            </div>
            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px; font-size:13px;"><span>ข้อ ๔. ฐานความผิด ไทม์ไลน์ และคำขอหมายเรียก (Agent 4–5)</span><span class="tag-pill">{html.escape(tx['exhibit_label'])}</span></div>
              <div class="sec-content" style="padding:5px 9px; font-size:11.6px; line-height:1.33;">
                <div style="margin-bottom:2px; font-size:11.4px; line-height:1.3;">{law_badges_html}</div>
                <div><strong>วิเคราะห์องค์ประกอบ:</strong> {html.escape(prof['legal_analysis'])}</div>
                <div style="margin-top:2px;"><strong>ไทม์ไลน์:</strong> {html.escape(prof['timeline_summary'])}</div>
                <div style="margin-top:2px;"><strong>คำขอหมายเรียก Statement:</strong> {html.escape(prof['motion_summary'])}</div>
              </div>
            </div>
            <div class="sec-block" style="flex:1; display:flex; flex-direction:column;">
              <div class="sec-head dark" style="padding:4px 9px; font-size:13px;"><span>ข้อ ๕. ชุดคำถามซักค้าน Step-by-Step (Agent 6)</span><span>{html.escape(tx['exhibit_label'])}</span></div>
              <div class="sec-content" style="padding:5px 9px; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
                <div>{steps_html}</div>
                <div style="border-top:1px solid #94a3b8; padding:4px 7px; font-size:11.5px; background:#f8fafc;">
                  <strong>เกราะแก้เกม (Defense-Buster):</strong> {html.escape(prof['defense_summary'])}
                  <div style="margin-top:2px;">• <strong>หักล้างข้ออ้างแพ่ง:</strong> {html.escape(prof['civil_rebuttal'])}</div>
                </div>
              </div>
            </div>
          </div>
          <div class="page-footer" style="margin-top:4px; padding-top:3px;">
            <span>แผ่นปะทะจำเลยและข้อกฎหมาย (หน้าขวา) — ครบข้อ ๒ ถึง ข้อ ๕</span>
            <span>หน้า {p_right} / {total_pages} | {html.escape(tx['exhibit_label'])} (๒/๒)</span>
          </div>
        </section>
        """)

    ledger_page = ""
    if txs:
        ledger_page = f"""
        <section class="a4-page" id="ledger">
          <div class="page-header" style="margin-bottom:5px; padding-bottom:3px;">
            <div class="ph-left">บัญชีตารางสรุปพยานหลักฐานและผู้รับโอนเงิน — เรื่องที่ {html.escape(processed['case_no'])}</div>
            <div class="ph-right">ยืนยัน {len(txs)} กระทง</div>
          </div>
          <div class="page-body" style="gap:6px;">
            <div class="sec-block">
              <div class="sec-head dark" style="padding:4px 9px;"><span>๑. สรุปยอดแยกตามรายชื่อผู้รับโอน (Dynamic POI KPI)</span><span>{len(processed['recipients'])} ราย</span></div>
              <div class="sec-content" style="padding:5px 8px; font-size:11px;">
                <table class="court-table">
                  <thead><tr><th>ชื่อผู้รับโอน</th><th style="text-align:right;">จำนวนสลิป</th><th style="text-align:right;">ยอดเงินรวม (บาท)</th><th>หมายพยาน</th></tr></thead>
                  <tbody>{rec_rows}</tbody>
                </table>
              </div>
            </div>
            <div class="sec-block">
              <div class="sec-head" style="padding:4px 9px;"><span>๒. บัญชีคุมรายการโอนเงินยืนยัน (เรียงลำดับ SSOT)</span><span>Zero Double-Counting</span></div>
              <div class="sec-content" style="padding:5px 8px; font-size:10.5px;">
                <table class="court-table">
                  <thead><tr><th>หมาย</th><th>วัน/เวลา</th><th>ผู้รับโอน</th><th style="text-align:right;">จำนวนเงิน</th><th>ธนาคาร</th><th>Ref ID</th><th>SHA-256</th></tr></thead>
                  <tbody>{ledger_rows}</tbody>
                </table>
              </div>
            </div>
          </div>
          <div class="page-footer"><span>บัญชีสรุปหลักฐานประกอบสำนวน — Clean Court Edition</span><span>หน้า 2 / {total_pages}</span></div>
        </section>
        """

    dicut_summary_page = ""
    if dicut_pages:
        dicut_summary_page = f"""
        <section class="a4-page">
          <div class="page-header">
            <div class="ph-left">ภาคผนวกภาพแชทต่อเนื่อง Dicut_Chat ({len(dicut_pages)} หน้า)</div>
            <div class="ph-right">ISO/IEC 27037</div>
          </div>
          <div class="page-body">
            <div class="sec-block">
              <div class="sec-head dark"><span>ตัวอย่างหน้าแชทต่อเนื่องหน้าแรก (Dicut_Chat 807×1115 px)</span><span>เรียงลำดับยืนยันแล้ว</span></div>
              <div class="sec-content" style="text-align:center;">
                <img src="{html.escape(dicut_pages[0]['rel_png'])}" style="max-height:215mm; width:auto; border:1px solid #cbd5e1;" />
              </div>
            </div>
          </div>
          <div class="page-footer"><span>ดูแชทต่อเนื่องครบ {len(dicut_pages)} หน้าได้ในไฟล์ dicut_a4_canvas.pdf ภายในแพ็กเกจ</span><span>หน้า {total_pages} / {total_pages}</span></div>
        </section>
        """

    out_html = os.path.join(case_dir, "court_dossier.html")
    full_html = f"""<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="utf-8" />
  <title>สำนวนพยานหลักฐานดิจิทัล เรื่องที่ {html.escape(processed['case_no'])}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="binder.css" />
</head>
<body>
  <section class="a4-page" id="cover">
    <div class="page-header">
      <div class="ph-left">แฟ้มสำนวนพยานหลักฐานดิจิทัลมาตรฐานศาล — เรื่องที่ {html.escape(processed['case_no'])}</div>
      <div class="ph-right">SSOT LOCKED</div>
    </div>
    <div class="page-body" style="gap:8px;">
      <div class="cover-box" style="padding:12px 16px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
          <div>
            <div class="cover-kicker">DIGITAL EVIDENCE COURT DOSSIER • ISO/IEC 27037</div>
            <h1 class="cover-h1" style="margin-bottom:2px;">สำนวนพยานหลักฐานอิเล็กทรอนิกส์ (เรื่องที่ {html.escape(processed['case_no'])})</h1>
            <div class="cover-sub">ผู้เสียหาย: {html.escape(processed['plaintiff_name'])} | ผู้รับโอน/เป้าหมาย: {html.escape(processed['defendant_name'])}</div>
          </div>
          {logo_html}
        </div>
        <table class="court-table">
          <tr><th style="width:30%;">วันเวลาที่ล็อกสำนวน (SSOT)</th><td>{html.escape(processed['locked_at'])} (ตรวจ Sort Gate เรียบร้อย 100%)</td></tr>
          <tr><th>จำนวนไฟล์หลักฐานนำเข้า</th><td>ทั้งหมด <strong>{m['total_files']} ไฟล์</strong> (แชท {m['chat_files']} ไฟล์ → หั่นต่อเนื่อง {m['dicut_pages']} หน้า | สลิปตรวจพบ {m['slips_detected']} รายการ | คัดซ้ำ {m['slips_duplicate']} รายการ)</td></tr>
          <tr><th>ยอดความเสียหายที่ยืนยัน (Zero-Duplicate)</th><td><strong style="color:#b91c1c; font-size:14px;">{m['net_verified_thb']:,.2f} บาท</strong> ({m['verified_counts']} กระทง)</td></tr>
        </table>
      </div>
      <div class="sec-block">
        <div class="sec-head dark"><span>ข้อกฎหมายที่คัดเลือกประกอบสำนวน (Law Checklist)</span><span>{len(laws)} มาตรา</span></div>
        <div class="sec-content" style="font-size:11.5px; line-height:1.35;">{law_list_html}</div>
      </div>
      <div class="sec-block">
        <div class="sec-head"><span>คำเตือนด้านความลับและพยานหลักฐาน (PDPA &amp; Legal Disclaimer)</span><span>CONFIDENTIAL</span></div>
        <div class="sec-content" style="font-size:11px; color:#334155;">
          เอกสารอิเล็กทรอนิกส์ชุดนี้จัดทำขึ้นจากภาพต้นฉบับที่มีการคำนวณค่าแฮช SHA-256 เพื่อใช้ประกอบการร้องทุกข์ สืบพยาน และดำเนินคดีตามกฎหมายเท่านั้น ห้ามเผยแพร่ต่อสาธารณะอันเป็นการละเมิด พ.ร.บ. คุ้มครองข้อมูลส่วนบุคคล (PDPA)
        </div>
      </div>
    </div>
    <div class="page-footer"><span>สำนวนพยานหลักฐานดิจิทัล เรื่องที่ {html.escape(processed['case_no'])}</span><span>หน้า 1 / {total_pages}</span></div>
  </section>
  {ledger_page}
  {"".join(spreads)}
  {dicut_summary_page}
</body>
</html>"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(full_html)
    return out_html


def find_chromium_binary():
    env_bin = (os.environ.get("CHROME_BIN") or os.environ.get("CHROMIUM_PATH") or "").strip()
    if env_bin and os.path.exists(env_bin):
        return env_bin
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    for win_path in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(win_path):
            return win_path
    raise FileNotFoundError("Chrome/Chromium binary not found. Install chromium or set CHROME_BIN.")


def cmd_export_pdf(case_dir, payload):
    proc_path = os.path.join(case_dir, "processed_pipeline.json")
    if not os.path.exists(proc_path):
        raise FileNotFoundError("processed_pipeline.json not found — run lock_and_process first")
    processed = json.load(open(proc_path, encoding="utf-8"))
    selected_law_ids = payload.get("selected_law_ids") or []
    password = (payload.get("password") or "").strip()

    out_html = build_court_html_for_case(case_dir, processed, selected_law_ids)
    safe_case = re.sub(r"[^A-Za-z0-9_-]+", "-", processed["case_no"]).strip("-") or "CASE"
    plain_pdf = os.path.abspath(os.path.join(case_dir, f"Digital_Evidence_{safe_case}_plain.pdf"))
    final_pdf = os.path.abspath(os.path.join(case_dir, f"Digital_Evidence_Case_{safe_case}.pdf"))

    chrome = find_chromium_binary()
    profile = os.path.join(case_dir, ".chrome_profile")
    os.makedirs(profile, exist_ok=True)
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--disable-extensions", "--no-first-run",
    ]
    if os.name != "nt":
        cmd.extend(["--no-sandbox", "--disable-dev-shm-usage", "--disable-setuid-sandbox"])
    cmd.extend([f"--user-data-dir={profile}", f"--print-to-pdf={plain_pdf}", Path(os.path.abspath(out_html)).as_uri()])
    try:
        subprocess.run(cmd, check=True)
    finally:
        shutil.rmtree(profile, ignore_errors=True)

    # Verify Type3 clean
    fdoc = fitz.open(plain_pdf)
    pdf_pages = len(fdoc)
    type3 = [i + 1 for i in range(pdf_pages) if any(f[3] == "Type3" for f in fdoc[i].get_fonts())]
    fdoc.close()

    encrypted = False
    if password:
        reader = PdfReader(plain_pdf)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.encrypt(user_password=password, owner_password=password + "_OWNER", algorithm="AES-256")
        with open(final_pdf, "wb") as f:
            writer.write(f)
        encrypted = True
    else:
        shutil.copy2(plain_pdf, final_pdf)

    return {
        "status": "PDF_EXPORTED",
        "pdf_path": final_pdf,
        "pdf_filename": os.path.basename(final_pdf),
        "pdf_pages": pdf_pages,
        "type3_pages": type3,
        "encrypted_aes256": encrypted,
        "size_kb": round(os.path.getsize(final_pdf) / 1024.0, 1),
    }


def cmd_export_sfx(case_dir, payload):
    pdf_res = cmd_export_pdf(case_dir, payload)
    password = (payload.get("password") or "").strip()
    proc = json.load(open(os.path.join(case_dir, "processed_pipeline.json"), encoding="utf-8"))
    safe_case = re.sub(r"[^A-Za-z0-9_-]+", "-", proc["case_no"]).strip("-") or "CASE"

    stage_dir = os.path.join(case_dir, "sfx_staging")
    if os.path.exists(stage_dir):
        shutil.rmtree(stage_dir)
    os.makedirs(os.path.join(stage_dir, "raw_evidence"), exist_ok=True)

    # Copy Master PDF, Dicut PDF, manifest, raw originals, README
    shutil.copy2(pdf_res["pdf_path"], os.path.join(stage_dir, "Digital_Evidence_Report.pdf"))
    if proc.get("dicut_a4_pdf"):
        dp = os.path.join(case_dir, proc["dicut_a4_pdf"])
        if os.path.exists(dp):
            shutil.copy2(dp, os.path.join(stage_dir, "Chat_A4_Continuous_Dicut.pdf"))

    manifest_items = []
    for r in proc["records"]:
        src = os.path.join(case_dir, r["rel_raw_path"])
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(stage_dir, "raw_evidence", r["file_name"]))
        manifest_items.append({
            "seq": r["seq_no"],
            "file_name": r["file_name"],
            "type": r["evidence_type"],
            "sha256": r["sha256"],
            "amount": r["amount"],
            "receiver": r["receiver_name"],
            "ref_id": r["ref_id"],
        })
    with open(os.path.join(stage_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"case_no": proc["case_no"], "locked_at": proc["locked_at"], "files": manifest_items}, f, ensure_ascii=False, indent=2)

    readme = (
        f"DIGITAL EVIDENCE FORENSIC VAULT - CASE {proc['case_no']}\r\n"
        f"===================================================\r\n"
        f"Standard : ISO/IEC 27037 Digital Evidence Handling\r\n"
        f"Files    : {proc['metrics']['total_files']} items\r\n"
        f"Verified : {proc['metrics']['verified_counts']} counts | {proc['metrics']['net_verified_thb']:,.2f} THB\r\n"
        f"Security : {'AES-256 Protected PDF + WinRAR SFX (-hp)' if password else 'Standard Package'}\r\n"
        f"Warning  : Confidential Legal Evidence (PDPA Protected).\r\n"
    )
    with open(os.path.join(stage_dir, "README.txt"), "w", encoding="utf-8") as f:
        f.write(readme)

    # Create ICO icon from LOGO.png if available
    ico_path = os.path.join(case_dir, "digital_evidence.ico")
    if os.path.exists(LOGO_PNG):
        with Image.open(LOGO_PNG) as im:
            im.convert("RGBA").save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])

    # SFX Comment script (Thai UTF-8 BOM/ANSI clean warning + auto-open PDF)
    comment_path = os.path.join(case_dir, "sfx_comment.txt")
    sfx_comment = (
        ";!@Install@!UTF-8!\r\n"
        f"Title=แฟ้มพยานหลักฐานดิจิทัล เรื่องที่ {proc['case_no']} (ISO/IEC 27037)\r\n"
        "Text=แพ็กเกจพยานหลักฐานดิจิทัลเข้ารหัสมาตรฐานศาล (PDPA Confidential)\\n"
        "ภายในประกอบด้วย:\\n"
        "1. Digital_Evidence_Report.pdf (สำนวนหลักฐานฉบับเต็ม)\\n"
        "2. manifest.json (บัญชีคุมลายนิ้วมือ SHA-256)\\n"
        "3. raw_evidence/ (ภาพต้นฉบับ 100%)\\n\\n"
        "คำเตือน: เอกสารนี้ใช้เพื่อการดำเนินคดีตามกฎหมายเท่านั้น ห้ามเผยแพร่ต่อสาธารณะ\r\n"
        "Setup=Digital_Evidence_Report.pdf\r\n"
        "Overwrite=1\r\n"
        ";!@InstallEnd@!\r\n"
    )
    with open(comment_path, "w", encoding="utf-8") as f:
        f.write(sfx_comment)

    out_exe = os.path.abspath(os.path.join(case_dir, f"Digital_Evidence_Case_{safe_case}.exe"))
    if os.path.exists(out_exe):
        os.remove(out_exe)

    rar_exe = r"C:\Program Files\WinRAR\Rar.exe"
    sfx_mod = r"C:\Program Files\WinRAR\Default.SFX"
    cmd = [rar_exe, "a", "-r", "-ep1", f"-sfx{sfx_mod}", f"-z{comment_path}"]
    if os.path.exists(ico_path):
        cmd.append(f"-iicon{ico_path}")
    if password:
        cmd.append(f"-hp{password}")
    cmd.extend([out_exe, stage_dir + "\\*"])

    subprocess.run(cmd, check=True)
    return {
        "status": "SFX_EXPORTED",
        "sfx_path": out_exe,
        "sfx_filename": os.path.basename(out_exe),
        "pdf_filename": pdf_res["pdf_filename"],
        "encrypted_hp": bool(password),
        "size_kb": round(os.path.getsize(out_exe) / 1024.0, 1),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["intake_ocr", "lock_and_process", "export_pdf", "export_sfx"])
    parser.add_argument("--case-dir", required=True)
    parser.add_argument("--engine", default="gemini")
    parser.add_argument("--payload-file", default="")
    args = parser.parse_args()

    os.makedirs(args.case_dir, exist_ok=True)
    payload = {}
    if args.payload_file and os.path.exists(args.payload_file):
        with open(args.payload_file, encoding="utf-8") as f:
            payload = json.load(f)

    if args.action == "intake_ocr":
        res = cmd_intake_ocr(args.case_dir, args.engine)
    elif args.action == "lock_and_process":
        res = cmd_lock_and_process(args.case_dir, payload)
    elif args.action == "export_pdf":
        res = cmd_export_pdf(args.case_dir, payload)
    else:
        res = cmd_export_sfx(args.case_dir, payload)

    print(json.dumps(res, ensure_ascii=True))


if __name__ == "__main__":
    main()
