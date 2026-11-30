# -*- coding: utf-8 -*-
"""
Generate compact offline data bundle (EDOK_NUI/shared/spine-data.js)
from real case JSONs for Global Quick-Search (Ctrl+K), Active Context Spine,
Net Loss Reconciliation, and SHA-256 Integrity Stamp.
"""
import json
import os
import re

os.makedirs("EDOK_NUI/shared", exist_ok=True)


def parse_baht(text):
    if not text:
        return 0.0
    m = re.search(r"([\d,]+(?:\.\d+)?)", str(text))
    if not m:
        return 0.0
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return 0.0


def main():
    with open("EDOK_NUI/TIMELINE_11D_EVIDENCE_DATA.json", "r", encoding="utf-8") as f:
        t = json.load(f)
    with open("all_scanned_slips.json", "r", encoding="utf-8") as f:
        slips = json.load(f)

    counts_idx = []
    for tc in t.get("timeline_counts", []):
        idx = tc["count_index"]
        binder = (
            "BINDER_01_JINNIPHA.html" if idx <= 26
            else "BINDER_02_PREEYACHAT.html" if idx <= 28
            else "BINDER_03_WANWISA.html" if idx == 29
            else "BINDER_04_TATSANEE.html"
        )
        counts_idx.append({
            "idx": idx,
            "no": tc.get("count_no", f"กรรมที่ {idx}"),
            "title": tc.get("category") or tc.get("count_title", ""),
            "person": tc.get("person", ""),
            "amount": tc.get("dim_6_amount", ""),
            "datetime": tc.get("dim_5_datetime", ""),
            "chat": tc.get("dim_3_real_chat", ""),
            "smoking": tc.get("dim_9_smoking_gun", ""),
            "binder": f"TRIAL_BINDERS/{binder}#count-{idx}",
        })

    slips_idx = []
    raw_slip_sum = 0.0
    for i, s in enumerate(slips, start=1):
        amt_str = str(s.get("amount") or "0.00")
        raw_slip_sum += parse_baht(amt_str)
        slips_idx.append({
            "id": f"SLIP_{i:03d}",
            "file": s.get("file", ""),
            "amt": amt_str,
            "dt": s.get("date_time") or "-",
            "rec": s.get("recipient_name") or "ไม่ระบุ",
            "banks": ", ".join(s.get("banks") or ["-"]),
        })

    defendants = [
        {"id": "DEF-01", "name": "น.ส. จิณห์นิภา ปราสาทเขตต์การ", "role": "ตัวการหลัก (๒๖ กรรม)", "binder": "TRIAL_BINDERS/BINDER_01_JINNIPHA.html"},
        {"id": "DEF-02", "name": "น.ส. ปรียาฉัตร รัตนพันธุ์ (พี่แมว)", "role": "ผู้ร่วมฯ / บัญชีม้า (๒ กรรม)", "binder": "TRIAL_BINDERS/BINDER_02_PREEYACHAT.html"},
        {"id": "DEF-03", "name": "น.ส. วันวิสาข์ บุญมาเลิศ", "role": "เครือข่ายพี่น้อง (๑ กรรม)", "binder": "TRIAL_BINDERS/BINDER_03_WANWISA.html"},
        {"id": "DEF-04", "name": "น.ส. ทัศนีย์ พรมทอง", "role": "เครือข่ายพี่น้อง (๑ กรรม)", "binder": "TRIAL_BINDERS/BINDER_04_TATSANEE.html"},
    ]

    bundle = {
        "stats": {
            "ssot_nodes": 577,
            "duplicates_purged": 194,
            "total_counts": len(counts_idx),
            "total_slips": len(slips_idx),
            "raw_slip_sum": round(raw_slip_sum, 2),
            "jinnipha_counts_sum": 183300.00,
            "jinnipha_mode1_count": 35,
            "jinnipha_mode1_sum": 208480.50,
        },
        "defendants": defendants,
        "counts": counts_idx,
        "slips": slips_idx,
    }

    js_out = "window.SPINE_DATA = " + json.dumps(bundle, ensure_ascii=False) + ";\n"
    out_path = "EDOK_NUI/shared/spine-data.js"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(js_out)
    print(f"Generated {out_path} ({os.path.getsize(out_path):,} bytes)")


if __name__ == "__main__":
    main()
