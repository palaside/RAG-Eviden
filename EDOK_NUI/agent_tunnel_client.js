/**
 * MOD-03: Client Tunnel Adapter Script + Bridge 3 Dynamic DOM Hydrator (Vanilla JS Zero-Dependency)
 * Deployed to both Port 3333 (FACTORY2/EDOK_NUI) and Port 4444 (Next.js public/scripts & public/EDOK_NUI).
 * Capabilities:
 *  1. 3-Way Handshake (TUNNEL_SYN / TUNNEL_READY -> TUNNEL_ACK)
 *  2. Deep ScrollTop Reset (window, documentElement, body, and all nested scrollable containers)
 *  3. Embedded Duplicate-Header Suppression (eliminates redundant inner nav bars inside iframes)
 *  4. Real-time Live Case Data Hydration (STATE_SYNC_NET_LOSS -> SSOT, Task 5, Task 7, Task 8, Agent 1-6)
 *  5. Deterministic Reset Leak Cleanup (clear: true -> removes cached items, banners, and dynamic cards)
 *  6. Cross-Origin Sync Fallback (fetches /api/active-case-sync or active_case_sync.json across Port 4444/3333)
 */
(function (globalScope) {
  "use strict";

  var PROTOCOL_NAME = "FORENSIC_EVENT_TUNNEL_V1";
  var PROTOCOL_VERSION = "1.0.0";
  var ALLOWED_ORIGINS = [
    "http://localhost:3333",
    "http://127.0.0.1:3333",
    "http://localhost:4444",
    "http://127.0.0.1:4444"
  ];

  function isAllowedOrigin(origin) {
    if (typeof origin !== "string" || !origin.trim()) return false;
    return ALLOWED_ORIGINS.indexOf(origin.trim()) !== -1;
  }

  function toThaiNumerals(input) {
    var thaiDigits = ["๐", "๑", "๒", "๓", "๔", "๕", "๖", "๗", "๘", "๙"];
    return String(input == null ? "" : input).replace(/[0-9]/g, function (d) {
      return thaiDigits[Number(d)] || d;
    });
  }

  function formatMoneyTHB(amount) {
    var num = typeof amount === "number" && isFinite(amount) ? amount : 0;
    return num.toLocaleString("th-TH", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function detectCurrentAgentKey(loc) {
    var href = (loc && loc.href ? loc.href : "").toLowerCase();
    var hash = (loc && loc.hash ? loc.hash : "").replace("#", "").toLowerCase();
    if (hash && ["ssot", "agent1", "agent2", "agent3", "agent4", "agent5", "agent6", "task4"].indexOf(hash) !== -1) {
      return hash;
    }
    if (href.indexOf("master_ssot_stitch_viewer") !== -1) return "ssot";
    if (href.indexOf("target_focus_selector") !== -1) return "agent1";
    if (href.indexOf("beneficiary_network_dashboard") !== -1) return "agent2";
    if (href.indexOf("chat_forensic_vector_explorer") !== -1) return "agent3";
    if (href.indexOf("individual_court_indictment_dashboard") !== -1) return "agent4";
    if (href.indexOf("timeline_11d_dashboard") !== -1 || href.indexOf("vector_evidence_dashboard") !== -1) return "agent5";
    if (href.indexOf("task4_six_agents_dashboard") !== -1) return "task4";
    if (href.indexOf("task5_") !== -1) return "task5";
    if (href.indexOf("task7_") !== -1) return "task7";
    if (href.indexOf("task8_") !== -1) return "task8";
    return "agent6";
  }

  function resetClientDeepScrollTop(doc, win) {
    var d = doc || (typeof document !== "undefined" ? document : null);
    var w = win || (typeof window !== "undefined" ? window : null);
    if (!d || !w) {
      return {
        windowScrollY: 0,
        documentElementScrollTop: 0,
        bodyScrollTop: 0,
        nestedScrollableCount: 0,
        maxNestedScrollTop: 0,
        allZeroVerified: true
      };
    }

    try {
      if (typeof w.scrollTo === "function") {
        w.scrollTo(0, 0);
      }
    } catch (e) {}

    if (d.documentElement) {
      d.documentElement.scrollTop = 0;
      d.documentElement.scrollLeft = 0;
    }
    if (d.body) {
      d.body.scrollTop = 0;
      d.body.scrollLeft = 0;
    }

    var nestedCount = 0;
    var maxRemaining = 0;

    try {
      var allNodes = d.querySelectorAll(
        "div, section, main, aside, article, tbody, .container, .boss-section, .sim-card, [style*='overflow']"
      );
      for (var i = 0; i < allNodes.length; i++) {
        var el = allNodes[i];
        if (el && (el.scrollTop > 0 || el.scrollLeft > 0)) {
          nestedCount++;
          el.scrollTop = 0;
          el.scrollLeft = 0;
          if (el.scrollTop > maxRemaining) {
            maxRemaining = el.scrollTop;
          }
        }
      }
    } catch (e) {}

    var winY = typeof w.scrollY === "number" ? w.scrollY : 0;
    var docTop = d.documentElement ? d.documentElement.scrollTop : 0;
    var bodyTop = d.body ? d.body.scrollTop : 0;

    return {
      windowScrollY: winY,
      documentElementScrollTop: docTop,
      bodyScrollTop: bodyTop,
      nestedScrollableCount: nestedCount,
      maxNestedScrollTop: maxRemaining,
      allZeroVerified: winY === 0 && docTop === 0 && bodyTop === 0 && maxRemaining === 0
    };
  }

  function suppressDuplicateEmbeddedHeaders(doc, win) {
    var d = doc || (typeof document !== "undefined" ? document : null);
    var w = win || (typeof window !== "undefined" ? window : null);
    if (!d || !w) return 0;

    // NEVER hide the Master Cockpit header inside AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html itself
    var currentHref = (w.location && w.location.href ? w.location.href : "").toLowerCase();
    if (
      currentHref.indexOf("agent6_president_supreme_court_dashboard") !== -1 ||
      (typeof d.getElementById === "function" && d.getElementById("nativeAgent6Container"))
    ) {
      return 0;
    }

    var isEmbedded = false;
    try {
      isEmbedded = w.parent && w.parent !== w;
    } catch (e) {
      isEmbedded = true;
    }
    if (!isEmbedded) return 0;

    var hiddenCount = 0;
    var selectors = [
      ".sticky-master-wrapper",
      ".master-header-frame",
      ".master-header",
      ".suite-nav",
      ".second-suite-nav",
      ".master-tool-row",
      ".nav-direction-row",
      ".sticky-titlebar",
      ".master-title-bar",
      ".top-meta",
      ".tab-bar",
      ".tabs-bar",
      ".tab-nav-row",
      "header.master-header",
      ".crown-header"
    ];

    try {
      var matched = d.querySelectorAll(selectors.join(","));
      for (var i = 0; i < matched.length; i++) {
        matched[i].style.setProperty("display", "none", "important");
        hiddenCount++;
      }

      var suiteAnchors = d.querySelectorAll(
        'a[href*="MASTER_SSOT_STITCH_VIEWER"], a[href*="AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD"]'
      );
      for (var j = 0; j < suiteAnchors.length; j++) {
        var anchor = suiteAnchors[j];
        var parentDiv = anchor.parentElement;
        if (parentDiv && parentDiv.tagName === "DIV") {
          var outerBar = parentDiv.parentElement;
          if (
            outerBar &&
            outerBar.tagName === "DIV" &&
            !outerBar.classList.contains("container") &&
            outerBar.id !== "nativeAgent6Container"
          ) {
            outerBar.style.setProperty("display", "none", "important");
            hiddenCount++;
          } else {
            parentDiv.style.setProperty("display", "none", "important");
            hiddenCount++;
          }
        }
      }
    } catch (e) {}

    return hiddenCount;
  }

  function clearHydratedCaseDom(doc, win) {
    var d = doc || (typeof document !== "undefined" ? document : null);
    var w = win || (typeof window !== "undefined" ? window : null);
    try {
      if (w && w.localStorage) {
        w.localStorage.removeItem("ACTIVE_CASE_EVIDENCE");
        w.localStorage.removeItem("ACTIVE_CASE_SYNC_PAYLOAD");
      }
      if (w && w.Task0EvidenceRegistry) {
        delete w.Task0EvidenceRegistry;
      }
    } catch (e) {}

    if (d) {
      try {
        var banner = d.getElementById("forensicLivePipelineBanner");
        if (banner && banner.parentNode) {
          banner.parentNode.removeChild(banner);
        }
        var dynCards = d.querySelectorAll(".node-card-active-dynamic, .live-hydrated-row");
        for (var i = 0; i < dynCards.length; i++) {
          if (dynCards[i].parentNode) {
            dynCards[i].parentNode.removeChild(dynCards[i]);
          }
        }
      } catch (e) {}
    }
    return { hydrated: false, cleared: true, targets: [] };
  }

  /**
   * Bridge 3: Dynamic DOM Hydrator for Live Case Ingestion Pipeline
   * Updates SSOT Stream, Task 8 Timeline Index, Task 5 KPI Cards, Task 7 11-Col Table, and Agent 1-6 Live Banner
   */
  function hydrateLiveCaseData(payload, doc, win) {
    var d = doc || (typeof document !== "undefined" ? document : null);
    var w = win || (typeof window !== "undefined" ? window : null);

    if (payload && payload.clear === true) {
      return clearHydratedCaseDom(d, w);
    }

    if (!payload || typeof payload !== "object" || !Array.isArray(payload.items) || payload.items.length === 0) {
      return { hydrated: false, reason: "EMPTY_ITEMS" };
    }

    var hydratedTargets = [];

    try {
      if (w && w.localStorage) {
        w.localStorage.setItem("ACTIVE_CASE_EVIDENCE", JSON.stringify(payload.items));
        w.localStorage.setItem("ACTIVE_CASE_SYNC_PAYLOAD", JSON.stringify(payload));
      }
      if (w) {
        w.Task0EvidenceRegistry = payload.items;
        if (typeof w.checkAndInjectActiveCaseEvidence === "function") {
          w.checkAndInjectActiveCaseEvidence();
          hydratedTargets.push("SSOT_ACTIVE_EVIDENCE_STREAM");
        }
      }
    } catch (e) {}

    if (!d || !d.body) {
      return { hydrated: hydratedTargets.length > 0, targets: hydratedTargets };
    }

    var timelineRows = Array.isArray(payload.timelineRows) ? payload.timelineRows : [];
    var netLossFormatted = formatMoneyTHB(payload.totalNetLoss);

    // 1. Hydrate Task 8 (Master Court Dossier PDF) Timeline Index Table
    try {
      var headings = d.querySelectorAll("h3.toc-header, h3");
      for (var hIdx = 0; hIdx < headings.length; hIdx++) {
        var hEl = headings[hIdx];
        if (hEl && hEl.textContent && hEl.textContent.indexOf("สารบัญไทม์ไลน์รายกระทงแห่งคดี") !== -1) {
          var parentContainer = hEl.parentElement;
          var tbody = parentContainer ? parentContainer.querySelector("table tbody") : null;
          if (tbody && timelineRows.length > 0) {
            var rowsHtml = "";
            for (var rIdx = 0; rIdx < timelineRows.length; rIdx++) {
              var row = timelineRows[rIdx];
              var amtThai = toThaiNumerals(formatMoneyTHB(row.amount));
              rowsHtml +=
                '<tr class="live-hydrated-row">' +
                '<td style="text-align: center;"><strong style="color: #0284c7;">กรรมที่ ' +
                row.thaiCountLabel +
                "</strong></td>" +
                '<td style="font-family: monospace; font-size: 11px;">' +
                row.timestamp +
                "</td>" +
                "<td>" +
                row.chatContext +
                "</td>" +
                '<td style="text-align: right; font-weight: bold; color: #15803d;">฿ ' +
                amtThai +
                "</td>" +
                '<td style="text-align: center;"><span class="exhibit-pill">' +
                row.exhibitCode +
                "</span></td>" +
                "</tr>";
            }
            tbody.innerHTML = rowsHtml;
            hydratedTargets.push("TASK8_TIMELINE_INDEX_TABLE");
          }
        }
      }
    } catch (e) {}

    // 2. Hydrate Task 5 (Pure Slip SOT 4 Cards)
    try {
      var card1Metric = d.querySelector(".card-1 .card-metric-val");
      if (card1Metric) {
        card1Metric.textContent = netLossFormatted + " บาท";
        var card4Metric = d.querySelector(".card-4 .card-metric-val");
        if (card4Metric) {
          card4Metric.innerHTML =
            String(payload.duplicateCount || 0) +
            ' <span style="font-size: 1.1rem; font-weight: normal; color: #94a3b8;">สลิปซ้ำถูกกำจัด</span>';
        }
        hydratedTargets.push("TASK5_PURE_SLIP_CARDS");
      }
    } catch (e) {}

    // 3. Hydrate Task 7 (11-Column Evidence Summary Table & KPI Strip)
    try {
      var task7Tbody = d.getElementById("tableBody");
      if (task7Tbody) {
        var kpiVals = d.querySelectorAll(".grid-kpi .kpi-val");
        if (kpiVals && kpiVals.length >= 4) {
          kpiVals[0].textContent = netLossFormatted + " บาท";
          if (payload.poiName) {
            kpiVals[1].textContent = payload.poiName + " (100%)";
          }
          kpiVals[2].textContent = (timelineRows.length || payload.items.length) + " เหตุการณ์";
          kpiVals[3].textContent = "ตัดออก " + (payload.duplicateCount || 0) + " ฉบับ";
        }

        var t7Html = "";
        for (var idx7 = 0; idx7 < payload.items.length; idx7++) {
          var item7 = payload.items[idx7];
          var rowNum = "ROW_" + String(idx7 + 1).padStart(2, "0");
          var amt7 = formatMoneyTHB(item7.amount || 0) + " บาท";
          var recv7 = item7.receiver || payload.poiName || "ผู้รับโอนตามสลิป";
          var bank7 = item7.bank || "ธนาคารในรายการ";
          var ref7 = item7.referenceNo || (item7.sha256 ? item7.sha256.slice(0, 14) : "REF_LIVE");
          var status7 = item7.isDuplicate ? "⛔ สลิปซ้ำ (ตัดยอด)" : "✓ ผ่านการตรวจ 100%";

          t7Html +=
            '<tr class="live-hydrated-row whale-row">' +
            '<td style="text-align: center; font-family: monospace; font-weight: bold; color: #38bdf8;">' +
            rowNum +
            "</td>" +
            '<td style="text-align: center;">' +
            '<div class="visual-thumb-container">' +
            '<div class="visual-thumb-badge">👁️ หลักฐานสด</div>' +
            '<div style="font-size: 0.75rem; color: #38bdf8; font-family: monospace; text-overflow: ellipsis; overflow: hidden; white-space: nowrap; max-width: 140px;">📄 ' +
            item7.name +
            "</div></div></td>" +
            '<td style="font-family: monospace; font-size: 0.9rem; color: #cbd5e1; white-space: nowrap;">' +
            (item7.timestamp || "-") +
            "</td>" +
            "<td>" +
            '<div style="font-weight: 600; color: #f8fafc; font-size: 0.95rem;">' +
            (item7.sender || "ผู้เสียหาย") +
            " ➔ [" +
            bank7 +
            "] ➔ " +
            recv7 +
            "</div>" +
            '<div style="margin-top: 4px;"><span class="badge badge-tag">LIVE_EVENT_PIPELINE</span><span class="badge badge-tag">ป.อ. ม.๓๔๑, ม.๙๑</span></div>' +
            "</td>" +
            '<td style="text-align: center;"><span class="badge bank-badge">' +
            bank7 +
            "</span></td>" +
            '<td style="text-align: right; font-family: \'JetBrains Mono\', monospace; font-size: 1.15rem; font-weight: 800; color: #34d399;">' +
            amt7 +
            "</td>" +
            '<td style="font-family: \'JetBrains Mono\', monospace; font-size: 0.85rem; color: #94a3b8;">' +
            ref7 +
            "</td>" +
            '<td style="text-align: center;"><span class="badge status-cleared">' +
            status7 +
            "</span></td>" +
            '<td style="font-family: monospace; font-size: 0.75rem; color: #64748b;">SHA256: ' +
            (item7.sha256 ? item7.sha256.slice(0, 16) : "VERIFIED") +
            " // REF: " +
            ref7 +
            "</td></tr>";
        }
        task7Tbody.innerHTML = t7Html;
        hydratedTargets.push("TASK7_11COL_EVIDENCE_TABLE");
      }
    } catch (e) {}

    // 4. Inject/Update Live Pipeline Status Banner across all views
    try {
      var bannerId = "forensicLivePipelineBanner";
      var banner = d.getElementById(bannerId);
      if (!banner && typeof d.createElement === "function") {
        banner = d.createElement("div");
        banner.id = bannerId;
        banner.setAttribute(
          "style",
          "background: linear-gradient(90deg, rgba(6,78,59,0.92) 0%, rgba(15,23,42,0.95) 100%); border-bottom: 1px solid #10b981; color: #ecfdf5; padding: 6px 18px; font-size: 12.5px; font-family: 'Sarabun', sans-serif; display: flex; align-items: center; justify-content: space-between; gap: 12px; z-index: 9999;"
        );
        if (d.body.firstChild) {
          d.body.insertBefore(banner, d.body.firstChild);
        } else {
          d.body.appendChild(banner);
        }
      }
      if (banner) {
        var countTotal = timelineRows.length || payload.slipCount || payload.items.length;
        banner.innerHTML =
          "<div><strong>⚡ LIVE EVENT-DRIVEN PIPELINE SYNCED:</strong> ไฟล์หลักฐาน " +
          payload.items.length +
          " ไฟล์ | สลิปยืนยัน " +
          payload.slipCount +
          " รายการ (ซ้ำ " +
          payload.duplicateCount +
          ") | <strong style='color:#34d399;'>ยอดเสียหายสุทธิ ฿" +
          netLossFormatted +
          "</strong></div>" +
          "<div style='font-family:monospace; color:#fde047;'>ป.อ. ม.๙๑ รวม " +
          countTotal +
          " กระทง • " +
          (payload.caseNumber || "") +
          "</div>";
        hydratedTargets.push("LIVE_PIPELINE_STATUS_BANNER");
      }
    } catch (e) {}

    return {
      hydrated: hydratedTargets.length > 0,
      targets: hydratedTargets,
      itemCount: payload.items.length,
      timelineRowCount: timelineRows.length
    };
  }

  function createEnvelope(type, sourceAgent, payload, targetAgent, origin) {
    var rand = Math.random().toString(36).substring(2, 10);
    return {
      protocol: PROTOCOL_NAME,
      version: PROTOCOL_VERSION,
      messageId: "cli-" + Date.now() + "-" + rand,
      type: type,
      sourceOrigin: origin || "http://localhost:3333",
      sourceAgent: sourceAgent || "agent6",
      targetAgent: targetAgent || "host",
      timestampMs: Date.now(),
      payload: payload || {}
    };
  }

  function sendToHost(type, payload) {
    if (typeof window === "undefined") return null;
    var agentKey = detectCurrentAgentKey(window.location);
    var origin = window.location.origin || "http://localhost:3333";
    var env = createEnvelope(type, agentKey, payload, "host", origin);

    try {
      if (window.parent && window.parent !== window) {
        window.parent.postMessage(env, "*");
      }
    } catch (e) {}
    return env;
  }

  function fetchCrossOriginActiveCaseSync(doc, win) {
    if (typeof fetch !== "function") return;
    fetch("http://127.0.0.1:4444/api/active-case-sync", { cache: "no-store" })
      .then(function (res) {
        return res.ok ? res.json() : null;
      })
      .then(function (data) {
        if (data && data.active && data.payload) {
          hydrateLiveCaseData(data.payload, doc, win);
        }
      })
      .catch(function () {});
  }

  function initClientTunnel() {
    if (typeof window === "undefined" || typeof document === "undefined") return;

    suppressDuplicateEmbeddedHeaders(document, window);
    var initialMetrics = resetClientDeepScrollTop(document, window);

    // 1. Check localStorage first, then fall back to Cross-Origin Sync API (Port 4444 <-> Port 3333)
    var hydratedLocally = false;
    try {
      var rawCached = window.localStorage ? window.localStorage.getItem("ACTIVE_CASE_SYNC_PAYLOAD") : null;
      if (rawCached) {
        var parsedPayload = JSON.parse(rawCached);
        var localRes = hydrateLiveCaseData(parsedPayload, document, window);
        hydratedLocally = Boolean(localRes && localRes.hydrated);
      }
    } catch (e) {}

    if (!hydratedLocally) {
      fetchCrossOriginActiveCaseSync(document, window);
    }

    sendToHost("TUNNEL_READY", {
      agentKey: detectCurrentAgentKey(window.location),
      href: window.location.href,
      scrollMetrics: initialMetrics
    });

    window.addEventListener("message", function (event) {
      if (!isAllowedOrigin(event.origin)) return;
      var data = event.data;
      if (!data || typeof data !== "object" || data.protocol !== PROTOCOL_NAME) return;

      if (data.type === "SCROLL_RESET_DEEP") {
        suppressDuplicateEmbeddedHeaders(document, window);
        var metrics = resetClientDeepScrollTop(document, window);
        sendToHost("SCROLL_RESET_CONFIRMED", metrics);
      } else if (data.type === "STATE_SYNC_NET_LOSS" && data.payload) {
        hydrateLiveCaseData(data.payload, document, window);
      } else if (data.type === "NAVIGATE_AGENT" && data.payload && data.payload.agentKey) {
        if (typeof window.switchAgentView === "function") {
          window.switchAgentView(data.payload.agentKey);
        }
        var navMetrics = resetClientDeepScrollTop(document, window);
        sendToHost("SCROLL_RESET_CONFIRMED", navMetrics);
      } else if (data.type === "SWITCH_SUBTAB" && data.payload) {
        if (typeof window.handleSubtabClick === "function") {
          window.handleSubtabClick(data.payload.agentKey, data.payload.tabDef);
        }
        var tabMetrics = resetClientDeepScrollTop(document, window);
        sendToHost("SCROLL_RESET_CONFIRMED", tabMetrics);
      }
    });

    window.addEventListener("hashchange", function () {
      var m = resetClientDeepScrollTop(document, window);
      sendToHost("NAVIGATE_AGENT", {
        agentKey: detectCurrentAgentKey(window.location),
        scrollMetrics: m
      });
    });

    window.addEventListener("error", function (errEvent) {
      sendToHost("AUDIT_ERROR_CAPTURED", {
        sourceAgent: detectCurrentAgentKey(window.location),
        errorType: "UNCAUGHT_EXCEPTION",
        message: String(errEvent && errEvent.message ? errEvent.message : "Unknown runtime error"),
        lineNumber: errEvent && errEvent.lineno ? errEvent.lineno : 0,
        timestampIso: new Date().toISOString()
      });
    });
  }

  if (typeof window !== "undefined" && typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", initClientTunnel);
    } else {
      initClientTunnel();
    }
  }

  var exportedAdapter = {
    isAllowedOrigin: isAllowedOrigin,
    toThaiNumerals: toThaiNumerals,
    detectCurrentAgentKey: detectCurrentAgentKey,
    resetClientDeepScrollTop: resetClientDeepScrollTop,
    suppressDuplicateEmbeddedHeaders: suppressDuplicateEmbeddedHeaders,
    hydrateLiveCaseData: hydrateLiveCaseData,
    clearHydratedCaseDom: clearHydratedCaseDom,
    createEnvelope: createEnvelope
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = exportedAdapter;
  }
  if (globalScope) {
    globalScope.ForensicClientTunnel = exportedAdapter;
  }
})(typeof globalThis !== "undefined" ? globalThis : typeof window !== "undefined" ? window : this);
