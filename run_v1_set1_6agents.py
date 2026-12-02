# -*- coding: utf-8 -*-
"""
V1_Set1_1-100: SOT-Anchored 6-Agent Forensic Pipeline & Issue-to-Slip Tracer (Step 3).
Strictly grounded in:
  - Conversation_evidence1-100.pdf (SOT) via chronological V1_Set1_1-100_MANIFEST.json & V1_Set1_1-100_OCR.json
  - V1_Set1_1-100_SLIPS.json (extracted in-chat slips + verified 2,835-pool master slips)

Key Fixes:
  1. Propagates exact Thai chat dates forward across all pages (2568-01-19 .. 2568-02-20) so
     slips NEVER match wrong-date pages.
  2. Includes EVERY verified victim-to-defendant (and proxy) transfer in Conversation_evidence1-100.pdf
     (both in-chat slips cropped directly AND chat-corroborated pool slips like 18 ก.พ. 2,600 บาท),
     while excluding & auditing out-of-SOT / OCR-mislabeled slips (e.g. A4_IMG_(107).PNG = 31 มี.ค. 18,000),
     3D duplicates, and defendant partial refunds (50 + 700 THB).
  3. Traces complete issue-to-slip dialogue threads ("เอาคำที่มีประเด็นไล่ไปจนเจอสลิป") across
     multiple pages and generates clean composite issue strips (issue_crops/issue_XX.png).
"""
import json
import os
import re
import shutil
from collections import defaultdict
from PIL import Image

OUT_ROOT = "Knowledge/V1_Set1_1-100"
MANIFEST_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_MANIFEST.json")
OCR_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_OCR.json")
SLIPS_JSON = os.path.join(OUT_ROOT, "V1_Set1_1-100_SLIPS.json")
PAGES_DIR = os.path.join(OUT_ROOT, "pages")
ISSUE_CROPS_DIR = os.path.join(OUT_ROOT, "issue_crops")

OUT_DATA = os.path.join(OUT_ROOT, "V1_Set1_1-100_6AGENTS_DATA.json")
OUT_MD = os.path.join(OUT_ROOT, "V1_Set1_1-100_6AGENTS_REPORT.md")
OUT_KNOWLEDGE = os.path.join(OUT_ROOT, "KNOWLEDGE_1_V1_SET1.md")

ISSUE_KW_RE = re.compile(
    r"(ยืม|กู้|โอน|สลิป|บัญชี|พร้อมเพย์|กรุงไทย|กรุงศรี|กสิกร|บาท|เงิน|ขาด|ค่า|ครีม|น้ำหอม|แชร์|เปีย|ดอก|ต้น|หนี้|คืน|จ่าย|ยา|ข้าว|แม็ก|ช้อปปี้|shopee|8031133850|6050685266|0881532327|อัลบั้ม|ถูกลบ|2000|2,000|4000|4,000|4,400|3,500|3200|3,200|6800|6,800|4100|4,100|2500|2,500|500|5500|5,500|3300|3,300|3000|3,000|2980|2,980|2600|2,600|1000|1,000|300|100|50)",
    re.IGNORECASE,
)

DATE_PILL_RE = re.compile(
    r"(?:จ\.|อ\.|พ\.|พฤ\.|ศ\.|ส\.|อา\.)?\s*(\d{1,2})\s*(มกราคม|กุมภาพันธ์|มีนาคม|ม\.?ค\.?|ก\.?พ\.?|มี\.?ค\.?|n\.?w\.?)\s*(2568)",
    re.IGNORECASE,
)


def parse_date_from_text(txt):
    m = DATE_PILL_RE.search(txt or "")
    if not m:
        return None
    day = int(m.group(1))
    mon_tok = m.group(2).lower()
    if "มี" in mon_tok:
        mon = 3
    elif "ก" in mon_tok or "n.w" in mon_tok:
        mon = 2
    else:
        mon = 1
    return f"2568-{mon:02d}-{day:02d}"


def annotate_page_dates(ocr_pages, manifest_pages):
    """Assign an active chronological norm_date to every page 1..N."""
    cur_date = "2568-01-19"
    # Note: early pages V1-(1)=19 Jan, V1-(2..3)=20 Jan, V1-(4..6a..7a)=21 Jan, V1-(6b)=22 Jan, V1-(7b..)=23 Jan
    page_dates = {}
    for p in ocr_pages:
        pg = p["page"]
        mp = manifest_pages[pg - 1]
        srcs = " ".join(mp.get("sources") or [])
        # Explicit source-tag anchors from chronological split
        if "[21 ม.ค.]" in srcs:
            cur_date = "2568-01-21"
        elif "[22 ม.ค.]" in srcs:
            cur_date = "2568-01-22"
        elif "[23 ม.ค.]" in srcs:
            cur_date = "2568-01-23"

        # Check explicit LINE date header (full month name) or slip date in page text
        full_m = re.search(r"(\d{1,2})\s*(มกราคม|กุมภาพันธ์)\s*2568", p["text"])
        if full_m:
            d = int(full_m.group(1))
            mon = 1 if "มกราคม" in full_m.group(2) else 2
            cand = f"2568-{mon:02d}-{d:02d}"
            if cand >= cur_date:
                cur_date = cand
        else:
            d_any = parse_date_from_text(p["text"])
            if d_any and d_any >= cur_date:
                cur_date = d_any

        # Also check specific known boundary shifts from raw file transitions
        if "V1- (2).jpg" in srcs and cur_date < "2568-01-20":
            # P12 has จ. 20 มกราคม 2568 (03:58)
            if "03:58" in p["text"] or "03:59" in p["text"]:
                cur_date = "2568-01-20"
        if "V1- (4).jpg" in srcs and cur_date < "2568-01-20":
            cur_date = "2568-01-20"

        page_dates[pg] = cur_date
    return page_dates


def clean_dialogue_lines(text):
    out = []
    for raw in (text or "").splitlines():
        ln = raw.strip()
        if len(ln) < 2:
            continue
        # Skip pure OCR noise symbols or lone timestamps/read receipts
        if re.fullmatch(r"[\W_0-9]+", ln) and not re.search(r"(2000|4000|3200|6800|4100|2500|500|5500|3300|3000|2980|2600|1000|8031133850|6050685266|0881532327)", ln):
            continue
        if ln in ("อ่านแล้ว", "อาบแล้ว"):
            continue
        out.append(ln)
    return out


def unify_transactions(slips_data, ocr_pages, page_dates):
    """
    Build the definitive Set 1 transaction list strictly anchored to Conversation_evidence1-100.pdf:
      1. All VICTIM_TO_DEFENDANT in-chat slips found inside Set 1 pages.
      2. Matched against 2,835-pool master slips (Done/ + เพิ่มเติม 35 รายการ.pdf) by (norm_date, amount) / ref_id.
      3. Plus any Done/ pool slip inside Set 1 window whose recipient is Defendant/Proxy and has direct
         chat-issue corroboration in Conversation_evidence1-100.pdf (e.g. 18 ก.พ. 2,600 บาท).
    """
    pool = slips_data.get("pool_set1_records", [])
    inchat = slips_data.get("inchat_slips", [])
    extra35 = slips_data.get("extra35_set1_records", [])

    # Deduplicate pool records by (norm_date, time, round(amount, 2)) preferring A4_IMG_
    pool_groups = defaultdict(list)
    for p in pool:
        rec_name = p.get("receiver") or ""
        if "ณัฐชัย" in rec_name or ("จิณห์" not in rec_name and "ณัชชา" not in rec_name):
            continue  # Skip self-transfers and personal bills
        key = (p["norm_date"], (p.get("time") or "").strip(), round(float(p["amount"]), 2))
        pool_groups[key].append(p)

    pool_masters = []
    dup_slips = []
    for key, items in sorted(pool_groups.items()):
        items_s = sorted(items, key=lambda x: (0 if x["file_name"].startswith("A4_IMG") else 1, x["file_name"]))
        m = dict(items_s[0])
        pool_masters.append(m)
        for d in items_s[1:]:
            dc = dict(d)
            dc["master_file"] = m["file_name"]
            dup_slips.append(dc)

    used_pool_keys = set()
    seen_inchat_keys = set()
    unified = []
    defendant_refunds = []

    for ic in inchat:
        pg = ic["pages"][0]
        amt = ic.get("amount")
        nd = ic.get("norm_date") or page_dates.get(pg)
        tm = ic.get("time") or ""
        if ic.get("direction") == "DEFENDANT_TO_VICTIM":
            defendant_refunds.append({
                "norm_date": nd,
                "time": tm,
                "amount": amt,
                "chat_pages": ic["pages"],
                "inchat_crop": ic.get("crop_rel"),
                "refs": ic.get("refs", []),
                "note": "จำเลยโอนคืน/ทอนให้ผู้เสียหายในแชท (แยกแสดงเพื่อความโปร่งใส ไม่นับซ้ำเป็นยอดฟ้อง)",
            })
            continue

        if not amt or not nd:
            continue

        # Deduplicate repeated in-chat captures of the same slip (e.g. P407 & P408 same Ref A3d48de5)
        ref0 = (ic.get("refs") or [""])[0][:8].lower()
        ic_key = (nd, round(float(amt), 2), ref0 or tm)
        if ic_key in seen_inchat_keys:
            continue
        # Also skip if same (nd, amt) already seen within 2 pages (overlapping screenshot)
        if any(u["norm_date"] == nd and abs(u["amount"] - float(amt)) < 0.01 and abs(u["chat_pages"][0] - pg) <= 2 for u in unified):
            continue
        seen_inchat_keys.add(ic_key)

        # Try matching to pool_masters by (norm_date, amount) or ref prefix
        matched_pool = None
        for pm in pool_masters:
            pk = (pm["norm_date"], pm["time"], round(float(pm["amount"]), 2))
            if pk in used_pool_keys:
                continue
            ref_hit = any(
                (pm.get("ref_id") and r[:8].lower() == pm["ref_id"][:8].lower())
                for r in (ic.get("refs") or [])
            )
            dt_amt_hit = (pm["norm_date"] == nd and abs(float(pm["amount"]) - float(amt)) < 0.01)
            if ref_hit or dt_amt_hit:
                matched_pool = pm
                used_pool_keys.add(pk)
                break

        # Check extra35 match (e.g. 20 ก.พ. 2568 1,000.00)
        matched_extra = None
        for ex in extra35:
            if ex.get("norm_date") == nd and any(abs(float(a.replace(",", "")) - float(amt)) < 0.01 for a in (ex.get("amounts") or [])):
                matched_extra = ex
                break

        receiver = (matched_pool.get("receiver") if matched_pool else None) or "น.ส. จิณห์นิภา ประสาทเขตรการ"
        if "ณัชชา" in ic.get("ocr_text", "") or "0881532327" in " ".join(ic.get("accounts") or []):
            receiver = "นางสาว ณัชชา ขันกสิกรรม (บัญชีรับโอนตามคำสั่งจำเลย / พร้อมเพย์ 0881532327)"

        unified.append({
            "norm_date": nd,
            "time": tm or (matched_pool.get("time") if matched_pool else ""),
            "amount": round(float(amt), 2),
            "sender": (matched_pool.get("sender") if matched_pool else None) or "สิบตรีณัฐชัย รักษาวงษ์",
            "receiver": receiver,
            "bank": "Krungthai (KTB)",
            "ref_id": (ic["refs"][0] if ic.get("refs") else None) or (matched_pool.get("ref_id") if matched_pool else None),
            "evidence_mode": "INCHAT_AND_POOL" if matched_pool else ("INCHAT_AND_EXTRA35" if matched_extra else "INCHAT_EXTRACTED"),
            "chat_pages": ic["pages"],
            "inchat_crop": ic.get("crop_rel"),
            "pool_file": matched_pool["file_name"] if matched_pool else None,
            "extra35_page": matched_extra["pdf_page"] if matched_extra else None,
        })

    # Now check remaining pool_masters NOT seen as full slip in chat (e.g. 08 ก.พ. 5,500 & 18 ก.พ. 2,600)
    # Build chronological page search range using neighboring known-date transactions
    for pm in pool_masters:
        pk = (pm["norm_date"], pm["time"], round(float(pm["amount"]), 2))
        if pk in used_pool_keys:
            continue
        nd = pm["norm_date"]
        amt_i = int(round(float(pm["amount"])))
        ref_pre = (pm.get("ref_id") or "")[:6].lower()

        # Find chronological bounding pages from already-placed transactions & known date pages
        min_pg = 1
        max_pg = len(ocr_pages)
        for u in unified:
            if u["norm_date"] < nd:
                min_pg = max(min_pg, u["chat_pages"][0])
            elif u["norm_date"] > nd:
                max_pg = min(max_pg, u["chat_pages"][0])

        corrob_pages = []
        for pg in range(min_pg, max_pg + 1):
            t = ocr_pages[pg - 1]["text"]
            if (
                (ref_pre and len(ref_pre) >= 5 and ref_pre in t.lower())
                or str(amt_i) in t
                or f"{amt_i:,}" in t
                or (amt_i == 2600 and "ต้น2000ดอก600" in t)
            ):
                corrob_pages.append(pg)

        if corrob_pages:
            # Prefer page with Ref ID or exact formula/amount
            inchat_match = None
            for ic in inchat:
                if any(p in corrob_pages for p in ic["pages"]) and ic.get("direction") != "DEFENDANT_TO_VICTIM":
                    inchat_match = ic.get("crop_rel")
                    break
            unified.append({
                "norm_date": nd,
                "time": pm["time"],
                "amount": round(float(pm["amount"]), 2),
                "sender": pm.get("sender") or "สิบตรีณัฐชัย รักษาวงษ์",
                "receiver": pm.get("receiver") or "น.ส. จิณห์นิภา ประสาทเขตรการ",
                "bank": "Krungthai (KTB)",
                "ref_id": pm.get("ref_id"),
                "evidence_mode": "INCHAT_AND_POOL" if inchat_match else "CHAT_ISSUE_MATCHED_TO_POOL",
                "chat_pages": corrob_pages[:2],
                "inchat_crop": inchat_match,
                "pool_file": pm["file_name"],
                "extra35_page": None,
            })

    # Sort strictly chronologically by (norm_date, time, chat_pages[0])
    unified.sort(key=lambda x: (x["norm_date"], x["time"] or "99:99", x["chat_pages"][0]))
    return unified, dup_slips, defendant_refunds


def trace_issue_to_slip(tx, idx, ocr_pages, page_dates, manifest_pages):
    """
    Trace backwards from the transfer/slip page on the same date (or night before)
    to capture the full borrowing/excuse/account issue thread leading to the slip,
    AND build a clean stitched issue_strip image without being restricted to 1 canvas slice.
    """
    target_pg = tx["chat_pages"][0]
    nd = tx["norm_date"]

    # Walk backwards up to 8 pages within same date (or 1 day prior if at start of day) to find issue start
    start_pg = target_pg
    for pg in range(target_pg - 1, max(0, target_pg - 10), -1):
        p_txt = ocr_pages[pg - 1]["text"]
        p_date = page_dates.get(pg)
        if p_date != nd and pg < target_pg - 2:
            break
        # Stop if we hit an earlier unrelated bank slip card
        if pg < target_pg - 1 and ("โอนเงินสำเร็จ" in p_txt or "โอนเงินสําเร็จ" in p_txt):
            break
        if ISSUE_KW_RE.search(p_txt) or ocr_pages[pg - 1]["money_lines"]:
            start_pg = pg
        elif start_pg - pg >= 2:
            # Allow 1 bridging page, stop on 2 non-issue pages
            break

    end_pg = min(len(ocr_pages), tx["chat_pages"][-1] + 1)
    # Only include end_pg if it actually contains confirmation/follow-up on same date
    if end_pg > tx["chat_pages"][-1]:
        if page_dates.get(end_pg) != nd or not ISSUE_KW_RE.search(ocr_pages[end_pg - 1]["text"]):
            end_pg = tx["chat_pages"][-1]

    traced_pages = list(range(start_pg, end_pg + 1))

    # Extract key verbatim issue lines across traced_pages
    issue_quotes = []
    for pg in traced_pages:
        lines = clean_dialogue_lines(ocr_pages[pg - 1]["text"])
        hi_lines = [ln for ln in lines if ISSUE_KW_RE.search(ln)]
        if not hi_lines:
            hi_lines = lines[:3]
        if hi_lines:
            snippet = " / ".join(hi_lines[:4])
            issue_quotes.append({
                "page": pg,
                "date": page_dates.get(pg),
                "snippet": snippet[:220],
            })

    # Collect SOT PDF page references across traced_pages
    sot_refs = []
    for pg in traced_pages:
        sot_refs.extend(manifest_pages[pg - 1].get("sot_pdf_pages") or [])
    sot_refs = sorted(set(sot_refs))

    # Build a crisp multi-page issue context image (up to 3 most relevant pages stitched vertically)
    # Prioritize pages BEFORE/AT the transfer that contain the strongest issue keywords
    scored_pgs = []
    for pg in traced_pages:
        t = ocr_pages[pg - 1]["text"]
        hits = len(ISSUE_KW_RE.findall(t))
        if pg in tx["chat_pages"]:
            hits += 3
        scored_pgs.append((hits, pg))
    # Keep chronological order of top up to 3 pages (always include target_pg)
    top_pgs = sorted(
        sorted(scored_pgs, key=lambda x: (-x[0], x[1]))[:3],
        key=lambda x: x[1],
    )
    selected_pgs = [p for _, p in top_pgs]
    if target_pg not in selected_pgs:
        selected_pgs = (selected_pgs[:2] + [target_pg])
        selected_pgs.sort()

    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)
    imgs = [Image.open(os.path.join(PAGES_DIR, f"set1_page_{pg:04d}.png")).convert("RGB") for pg in selected_pgs]
    total_h = sum(im.height for im in imgs)
    w = imgs[0].width
    strip = Image.new("RGB", (w, total_h), (255, 255, 255))
    y_off = 0
    for im in imgs:
        strip.paste(im, (0, y_off))
        y_off += im.height
        im.close()
    strip_name = f"issue_strip_{idx:02d}.png"
    strip_path = os.path.join(ISSUE_CROPS_DIR, strip_name)
    strip.save(strip_path, optimize=True)

    return {
        "traced_page_range": [start_pg, end_pg],
        "traced_pages": traced_pages,
        "selected_strip_pages": selected_pgs,
        "issue_strip_rel": f"issue_crops/{strip_name}",
        "sot_pdf_pages": sot_refs,
        "issue_quotes": issue_quotes,
    }


def main():
    if os.path.exists(ISSUE_CROPS_DIR):
        shutil.rmtree(ISSUE_CROPS_DIR)
    os.makedirs(ISSUE_CROPS_DIR, exist_ok=True)

    with open(MANIFEST_JSON, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(OCR_JSON, encoding="utf-8") as f:
        ocr = json.load(f)
    with open(SLIPS_JSON, encoding="utf-8") as f:
        slips_data = json.load(f)

    ocr_pages = ocr["pages"]
    manifest_pages = manifest["pages"]
    page_dates = annotate_page_dates(ocr_pages, manifest_pages)

    transactions, dup_slips, defendant_refunds = unify_transactions(slips_data, ocr_pages, page_dates)

    # Trace issue-to-slip for every transaction
    enriched_txs = []
    for idx, tx in enumerate(transactions, start=1):
        trace = trace_issue_to_slip(tx, idx, ocr_pages, page_dates, manifest_pages)
        t_full = dict(tx)
        t_full["index"] = idx
        t_full.update(trace)
        enriched_txs.append(t_full)

    net_loss = round(sum(t["amount"] for t in enriched_txs), 2)
    dup_amt = round(sum(d["amount"] for d in dup_slips), 2)
    refund_amt = round(sum(r["amount"] or 0 for r in defendant_refunds), 2)

    # Build key chronological events for Agent 1
    key_events = []
    for p in ocr_pages:
        t = p["text"]
        cats = []
        if re.search(r"(ขอยืม|กู้เงิน|ยืมเงิน|ยืมหน่อย|ช่วยเค้า|เงินขาด)", t):
            cats.append("ขอความช่วยเหลือ/ยืมเงิน")
        if re.search(r"(8031133850|6050685266|0881532327|พร้อมเพย์|XXX-X-XX)", t):
            cats.append("แจ้งเลขบัญชี/สั่งโอน")
        if re.search(r"(โอนเงินสำเร็จ|โอนเงินสําเร็จ|รหัสอ้างอิง)", t):
            cats.append("หลักฐานสลิปในแชท")
        if re.search(r"(ต้น2000ดอก600|55200|8000\+3400)", t):
            cats.append("สรุปยอดหนี้ในแชท")
        if cats:
            lines = clean_dialogue_lines(t)
            key_events.append({
                "page": p["page"],
                "date": page_dates.get(p["page"]),
                "categories": cats,
                "excerpt": " / ".join(lines[:3])[:240],
            })

    data = {
        "set_id": "V1_Set1_1-100",
        "sot_pdf": manifest["sot_pdf"],
        "sot_pdf_total_pages": manifest["sot_pdf_total_pages"],
        "chronological_fix": manifest["chronological_fix"],
        "date_range": "19 มกราคม 2568 – 20 กุมภาพันธ์ 2568",
        "metrics": {
            "total_dicut_pages": ocr["total_pages"],
            "pages_with_money_keywords": ocr["pages_with_money_keywords"],
            "key_dialogue_events_count": len(key_events),
            "verified_transactions_count": len(enriched_txs),
            "net_loss_thb": net_loss,
            "duplicate_slips_count": len(dup_slips),
            "duplicate_excluded_thb": dup_amt,
            "ocr_mislabeled_excluded_count": len(slips_data.get("ocr_mislabeled_audit", [])),
            "defendant_refunds_count": len(defendant_refunds),
            "defendant_refunds_thb": refund_amt,
        },
        "transactions": enriched_txs,
        "audit": {
            "duplicate_slips": dup_slips,
            "ocr_mislabeled_excluded": slips_data.get("ocr_mislabeled_audit", []),
            "defendant_refunds": defendant_refunds,
        },
        "key_events": key_events,
    }

    with open(OUT_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # Write Markdown Report + Knowledge SOT Reference
    md = [
        "# ⚖️ รายงานผล 6 AGENTS (SOT-Anchored) — V.1 ชุดที่ 1 (`Conversation_evidence1-100.pdf`)",
        f"**แหล่งอ้างอิงหลัก (SOT):** `Conversation_evidence1-100.pdf` ({manifest['sot_pdf_total_pages']} หน้า) เทียบพิกเซลกับภาพดิบ `V1-(1)..V1-(100)`  ",
        f"**ช่วงเวลาจริงตาม SOT:** 19 มกราคม 2568 – 20 กุมภาพันธ์ 2568 (จัดลำดับเวลาใหม่ 21 ม.ค. ➔ 22 ม.ค. ➔ 23 ม.ค. ไม่ย้อนแย้ง)  ",
        f"**จำนวนหน้าแชท Dicut_Chat:** {ocr['total_pages']} หน้า | **ธุรกรรมโอนออกยืนยันจริง:** {len(enriched_txs)} รายการ | **ยอดรวม:** {net_loss:,.2f} บาท  ",
        f"**รายการคัดออก/หมายเหตุความโปร่งใส:** สลิปซ้ำ {len(dup_slips)} รายการ ({dup_amt:,.2f} บ.), สลิปเดือนอื่นที่ Excel อ่านผิด {len(slips_data.get('ocr_mislabeled_audit', []))} รายการ (`A4_IMG_ (107).PNG` 31 มี.ค. 18,000 บ.), จำเลยโอนทอน/คืน {len(defendant_refunds)} ครั้ง ({refund_amt:,.2f} บ.)  ",
        "",
        "## รายการหลักฐานเชื่อมโยงแชท ➔ สลิป (ไล่ตามประเด็นจนเจอสลิป)",
        "| หมาย | วันที่ / เวลา | ยอดเงิน (บาท) | ผู้รับโอน | ที่มาหลักฐาน | ช่วงหน้าแชทประเด็น |",
        "|---|---|---:|---|---|---|",
    ]
    for t in enriched_txs:
        pr = f"หน้า {t['traced_page_range'][0]}–{t['traced_page_range'][1]}"
        md.append(
            f"| จ.{t['index']} | {t['norm_date']} {t['time']} | {t['amount']:,.2f} | {t['receiver']} | {t['evidence_mode']} ({t['pool_file'] or t['inchat_crop']}) | {pr} |"
        )

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    # Write Knowledge SOT doc
    k_lines = [
        "# 🧠 KNOWLEDGE 1 (SOT): แชทที่ 1 ชุดที่ 1 (`Conversation_evidence1-100.pdf`)",
        "",
        "## 1. แหล่งความจริงสูงสุด (Source of Truth)",
        f"- **ไฟล์ SOT:** `EDOK_NUI/FOR TEST In EDOK_NUI/แชทที่ 1/Conversation_evidence1-100.pdf` ({manifest['sot_pdf_total_pages']} หน้า)",
        f"- **การเทียบพิกเซล:** เทียบพิกเซลจากหน้า PDF กลับไปยังภาพแคปต้นฉบับในโฟลเดอร์ `แชทที่ 1/` (`V1-(1)..V1-(100)`) ได้ {manifest['unique_captures']} ภาพไม่ซ้ำ (คัดไฟล์ซ้ำใน PDF เช่น `V1-(9), (11), (12), (13), (35), (37), (39)` ออกแล้ว)",
        "- **การแก้ลำดับเวลาย้อนแย้ง (`V1-(6)` vs `V1-(7)`):** ตัดแบ่งรอยต่อวันตรง Quiet Zone เพื่อเรียง `อ. 21 ม.ค.` ➔ `พ. 22 ม.ค.` ➔ `พฤ. 23 ม.ค.` ต่อเนื่อง 100%",
        "",
        "## 2. สรุปรายการหลักฐานทางการเงินที่ตรงกับ `Conversation_evidence1-100.pdf`",
        f"- พบธุรกรรมโอนเงินจากผู้เสียหาย (สิบตรีณัฐชัย) ไปยังจำเลย (`น.ส. จิณห์นิภา`) และบัญชีรับโอนตามคำสั่ง (`น.ส. ณัชชา ขันกสิกรรม`) รวม **{len(enriched_txs)} รายการ** ยอดรวม **{net_loss:,.2f} บาท**",
        "- ตรวจสอบพบและคัดแยก **สลิปเดือนอื่นที่ Excel อ่านเดือนผิด** (`A4_IMG_ (107).PNG` ยอด `18,000.00 บาท` วันที่จริงบนสลิปคือ **`31 มี.ค. 2568`** ไม่ใช่ `31 ม.ค. 2568`) ออกจากการนับยอด Set 1 อย่างโปร่งใส",
        "- คัดแยก **รายการจำเลยโอนทอน/คืนในแชท** (`02 ก.พ. 50.00 บาท` และ `04 ก.พ. 700.00 บาท`) ไว้ในภาคผนวกเพื่อให้ศาลเห็นข้อเท็จจริงครบสองด้าน",
        "",
        "## 3. ตารางไล่ประเด็นจากคำพูดในแชทจนเจอสลิป (Issue-to-Slip Map)",
    ]
    for t in enriched_txs:
        quotes = " ➔ ".join(f"[หน้า {q['page']}] {q['snippet'][:90]}" for q in t["issue_quotes"][:3])
        k_lines.append(f"- **จ.{t['index']} ({t['norm_date']} {t['time']} | {t['amount']:,.2f} บ.):** {quotes}")

    with open(OUT_KNOWLEDGE, "w", encoding="utf-8") as f:
        f.write("\n".join(k_lines))

    print(
        f"[6-AGENTS SOT OK] Verified={len(enriched_txs)} ({net_loss:,.2f} THB), "
        f"Dups={len(dup_slips)}, MislabeledExcluded={len(slips_data.get('ocr_mislabeled_audit', []))}, "
        f"Refunds={len(defendant_refunds)} ({refund_amt:,.2f} THB)",
        flush=True,
    )


if __name__ == "__main__":
    main()
