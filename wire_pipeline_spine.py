# -*- coding: utf-8 -*-
"""Idempotently wire shared/pipeline-spine.css and shared/pipeline-spine.js into all 8 core pages."""
import os

PAGES = [
    "EDOK_NUI/MASTER_SSOT_STITCH_VIEWER.html",
    "EDOK_NUI/TARGET_FOCUS_SELECTOR.html",
    "EDOK_NUI/BENEFICIARY_NETWORK_DASHBOARD.html",
    "EDOK_NUI/SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html",
    "EDOK_NUI/CHAT_FORENSIC_VECTOR_EXPLORER.html",
    "EDOK_NUI/INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html",
    "EDOK_NUI/TIMELINE_11D_DASHBOARD.html",
    "EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html",
]

CSS_TAG = '  <link rel="stylesheet" href="shared/pipeline-spine.css" />'
JS_TAGS = '  <script src="shared/spine-data.js"></script>\n  <script src="shared/pipeline-spine.js"></script>'

for path in PAGES:
    if not os.path.exists(path):
        print("Missing:", path)
        continue
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()

    changed = False
    if "shared/pipeline-spine.css" not in c and "</head>" in c:
        c = c.replace("</head>", f"{CSS_TAG}\n</head>", 1)
        changed = True
    if "shared/pipeline-spine.js" not in c and "</body>" in c:
        c = c.replace("</body>", f"{JS_TAGS}\n</body>", 1)
        changed = True

    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.write(c)
        print("Wired Spine into:", path)
    else:
        print("Already wired:", path)
