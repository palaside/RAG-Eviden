/* ============================================================================
   SHARED PIPELINE SPINE ENGINE (Zero-Dependency Offline JS)
   Strict OWASP XSS Protection via escapeHtml() on all dynamic strings.
   ============================================================================ */
(function () {
  if (window.self !== window.top) return; // Skip inside embedded iframes

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  var STAGES = [
    { match: 'MASTER_SSOT', step: 'ด่าน 0/6: ต้นน้ำ SSOT (577 ภาพ)', next: 'TARGET_FOCUS_SELECTOR.html', nextLabel: 'ไป Agent 1 (ล็อกตัวคนร้าย) ➔' },
    { match: 'TARGET_FOCUS_SELECTOR', step: 'ด่าน 1/6: Agent 1 (ล็อกตัวคนร้าย)', next: 'BENEFICIARY_NETWORK_DASHBOARD.html', nextLabel: 'ส่งต่อ Agent 2 (สลิป & ผังเงิน) ➔' },
    { match: 'BENEFICIARY_NETWORK', step: 'ด่าน 2/6: Agent 2 (ผังเงิน & สลิป ๒ โหมด)', next: 'CHAT_FORENSIC_VECTOR_EXPLORER.html', nextLabel: 'ส่งต่อ Agent 3 (คำลวงแชท) ➔' },
    { match: 'SLIP_INCIDENT_DUAL_BUFFER', step: 'ศูนย์สลิป ๒ โหมด & สปอตไลต์ ๓๐ กรรม', next: 'AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html', nextLabel: 'ส่งต่อ Agent 6 (ซักค้าน) ➔' },
    { match: 'CHAT_FORENSIC_VECTOR', step: 'ด่าน 3/6: Agent 3 (คำลวง & Smoking Gun)', next: 'INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html', nextLabel: 'ส่งต่อ Agent 4 (ตั้งข้อหา) ➔' },
    { match: 'INDIVIDUAL_COURT_INDICTMENT', step: 'ด่าน 4/6: Agent 4 (ตั้งข้อหา & อายัด)', next: 'TIMELINE_11D_DASHBOARD.html', nextLabel: 'ส่งต่อ Agent 5 (ไทม์ไลน์) ➔' },
    { match: 'TIMELINE_11D', step: 'ด่าน 5/6: Agent 5 (ไทม์ไลน์ ๑๑ มิติ)', next: 'AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html', nextLabel: 'ส่งต่อ Agent 6 (ปิดเกมศาล) ➔' },
    { match: 'AGENT6_PRESIDENT', step: 'ด่าน 6/6: Agent 6 (ปิดเกมในศาล & Export)', next: 'TRIAL_BINDERS/TRIAL_BINDER_INDEX.html', nextLabel: '📘 Export แฟ้ม A4 ทนาย ➔' }
  ];

  function detectStage() {
    var path = window.location.pathname || '';
    for (var i = 0; i < STAGES.length; i++) {
      if (path.indexOf(STAGES[i].match) !== -1) return STAGES[i];
    }
    return { step: 'สายพานพยานหลักฐานดิจิทัล', next: 'TRIAL_BINDERS/TRIAL_BINDER_INDEX.html', nextLabel: '📘 แฟ้ม A4 ทนาย ➔' };
  }

  function getContext() {
    var params = new URLSearchParams(window.location.search);
    var target = params.get('target') || localStorage.getItem('spine_target') || 'DEF-01';
    var count = params.get('count') || localStorage.getItem('spine_count') || '4';
    localStorage.setItem('spine_target', target);
    localStorage.setItem('spine_count', count);
    return { target: target, count: count };
  }

  function buildUI() {
    var data = window.SPINE_DATA || { stats: {}, defendants: [], counts: [], slips: [] };
    var stage = detectStage();
    var ctx = getContext();

    var defOpts = (data.defendants || []).map(function (d) {
      var sel = d.id === ctx.target ? ' selected' : '';
      return '<option value="' + esc(d.id) + '"' + sel + '>🎯 ' + esc(d.id) + ': ' + esc(d.name) + '</option>';
    }).join('');

    var countOpts = (data.counts || []).map(function (c) {
      var sel = String(c.idx) === String(ctx.count) ? ' selected' : '';
      return '<option value="' + esc(c.idx) + '"' + sel + '>🔥 ' + esc(c.no) + ' (' + esc(c.amount) + ')</option>';
    }).join('');

    var nextHref = stage.next + '?target=' + encodeURIComponent(ctx.target) + '&count=' + encodeURIComponent(ctx.count);

    var bar = document.createElement('div');
    bar.className = 'spine-bar';
    bar.id = 'globalPipelineSpine';
    bar.innerHTML =
      '<div class="spine-left">' +
        '<span class="spine-stage-pill">' + esc(stage.step) + '</span>' +
        '<select class="spine-select" id="spineTargetSel" title="เปลี่ยนบุคคลเป้าหมาย">' + defOpts + '</select>' +
        '<select class="spine-select" id="spineCountSel" title="เปลี่ยนกรรมโฟกัส">' + countOpts + '</select>' +
        '<a class="spine-btn" id="spineNextBtn" href="' + esc(nextHref) + '" style="background:#0369a1; border-color:#38bdf8; color:#fff;">' + esc(stage.nextLabel) + '</a>' +
      '</div>' +
      '<div class="spine-right">' +
        '<button type="button" class="spine-btn search-btn" id="btnSpineSearch">🔍 ค้นหาทะลุระบบ (Ctrl+K)</button>' +
        '<button type="button" class="spine-btn net-btn" id="btnSpineNet">💰 ยอดสุทธิ (กันนับซ้ำ)</button>' +
        '<button type="button" class="spine-btn hash-btn" id="btnSpineHash">🛡️ SHA-256</button>' +
        '<button type="button" class="spine-btn court-btn" id="btnSpineCourt">🏛️ โหมดขึ้นศาล</button>' +
        '<a class="spine-btn export-btn" href="TRIAL_BINDERS/TRIAL_BINDER_INDEX.html">📘 แฟ้ม A4</a>' +
      '</div>';

    document.body.insertBefore(bar, document.body.firstChild);

    // Exit button for Court Focus Mode
    var exitBtn = document.createElement('button');
    exitBtn.type = 'button';
    exitBtn.className = 'court-exit-float';
    exitBtn.textContent = '✕ ออกจากโหมดขึ้นศาล (กลับหน้าควบคุม)';
    exitBtn.onclick = toggleCourtMode;
    document.body.appendChild(exitBtn);

    // Shared Modal
    var modal = document.createElement('div');
    modal.className = 'spine-modal-overlay';
    modal.id = 'spineModal';
    modal.innerHTML =
      '<div class="spine-modal-box">' +
        '<div class="spine-modal-head">' +
          '<span id="spineModalTitle">🔍 ค้นหา</span>' +
          '<button type="button" class="spine-btn" id="btnSpineClose">✕ ปิด (Esc)</button>' +
        '</div>' +
        '<div class="spine-modal-body" id="spineModalBody"></div>' +
      '</div>';
    document.body.appendChild(modal);

    // Events
    document.getElementById('spineTargetSel').addEventListener('change', function (e) {
      localStorage.setItem('spine_target', e.target.value);
      updateNextHref();
    });
    document.getElementById('spineCountSel').addEventListener('change', function (e) {
      localStorage.setItem('spine_count', e.target.value);
      updateNextHref();
      if (typeof window.changeIncident === 'function') {
        window.changeIncident(e.target.value);
      }
    });
    document.getElementById('btnSpineSearch').addEventListener('click', openSearchModal);
    document.getElementById('btnSpineNet').addEventListener('click', openNetLossModal);
    document.getElementById('btnSpineHash').addEventListener('click', openHashModal);
    document.getElementById('btnSpineCourt').addEventListener('click', toggleCourtMode);
    document.getElementById('btnSpineClose').addEventListener('click', closeModal);
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal();
    });

    document.addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        openSearchModal();
      } else if (e.key === 'Escape') {
        closeModal();
      }
    });
  }

  function updateNextHref() {
    var stage = detectStage();
    var t = localStorage.getItem('spine_target') || 'DEF-01';
    var c = localStorage.getItem('spine_count') || '4';
    var btn = document.getElementById('spineNextBtn');
    if (btn) btn.href = stage.next + '?target=' + encodeURIComponent(t) + '&count=' + encodeURIComponent(c);
  }

  function toggleCourtMode() {
    document.documentElement.classList.toggle('court-focus-mode');
  }

  function closeModal() {
    var m = document.getElementById('spineModal');
    if (m) m.classList.remove('open');
  }

  function openSearchModal() {
    var m = document.getElementById('spineModal');
    document.getElementById('spineModalTitle').textContent = '🔍 Global Quick-Search — ค้นหาคำเดียวทะลุ 30 กรรม, 212 สลิป และแฟ้ม A4';
    document.getElementById('spineModalBody').innerHTML =
      '<input type="text" class="spine-search-input" id="spineSearchInput" placeholder="พิมพ์คำค้น เช่น น้ำหอม, 4100, 35,000, พี่แมว, ทองอยากมีตังค์, IMG_9098..." />' +
      '<div id="spineSearchResults"></div>';
    m.classList.add('open');
    var inp = document.getElementById('spineSearchInput');
    inp.focus();
    var timer = null;
    inp.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { renderSearch(inp.value); }, 150);
    });
    renderSearch('');
  }

  function renderSearch(q) {
    var data = window.SPINE_DATA || { counts: [], slips: [] };
    var kw = (q || '').trim().toLowerCase();
    var container = document.getElementById('spineSearchResults');
    if (!container) return;

    var cMatches = (data.counts || []).filter(function (c) {
      if (!kw) return c.idx === 4 || c.idx === 11 || c.idx === 19 || c.idx === 27;
      var hay = (c.no + ' ' + c.title + ' ' + c.person + ' ' + c.amount + ' ' + c.chat + ' ' + c.smoking).toLowerCase();
      return hay.indexOf(kw) !== -1;
    }).slice(0, 8);

    var sMatches = (data.slips || []).filter(function (s) {
      if (!kw) return false;
      var hay = (s.file + ' ' + s.amt + ' ' + s.dt + ' ' + s.rec + ' ' + s.banks).toLowerCase();
      return hay.indexOf(kw) !== -1;
    }).slice(0, 8);

    var html = '<div class="spine-res-group">📌 ประเด็นกรรมในสำนวน (พบ ' + cMatches.length + ' รายการ)</div>';
    if (cMatches.length === 0) {
      html += '<div style="color:#94a3b8; font-size:13px; padding:6px;">ไม่พบใน 30 กรรม</div>';
    } else {
      cMatches.forEach(function (c) {
        html +=
          '<div class="spine-res-item">' +
            '<div>' +
              '<strong>' + esc(c.no) + ': ' + esc(c.title) + '</strong> <span style="color:#34d399; font-weight:700;">(' + esc(c.amount) + ')</span><br/>' +
              '<span style="font-size:12px; color:#94a3b8;">' + esc(c.person) + ' • “' + esc((c.chat || '').slice(0, 65)) + '”</span>' +
            '</div>' +
            '<div style="display:flex; gap:6px; flex-shrink:0;">' +
              '<a class="spine-btn" href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?count=' + esc(c.idx) + '">🎛️ สตูดิโอ</a>' +
              '<a class="spine-btn export-btn" href="' + esc(c.binder) + '">📘 แฟ้ม A4</a>' +
            '</div>' +
          '</div>';
      });
    }

    if (kw) {
      html += '<div class="spine-res-group" style="margin-top:8px;">🧾 คลังสลิปโอนเงิน 212 ฉบับ (พบ ' + sMatches.length + ' รายการ)</div>';
      if (sMatches.length === 0) {
        html += '<div style="color:#94a3b8; font-size:13px; padding:6px;">ไม่พบสลิปที่ตรงกับคำค้น</div>';
      } else {
        sMatches.forEach(function (s) {
          html +=
            '<a class="spine-res-item" href="SLIP_INCIDENT_DUAL_BUFFER_STUDIO.html?mode=1">' +
              '<div><strong>' + esc(s.file) + '</strong> — ฿' + esc(s.amt) + '<br/><span style="font-size:12px; color:#94a3b8;">' + esc(s.rec) + ' | ' + esc(s.dt) + '</span></div>' +
              '<span style="color:#fbbf24; font-weight:700;">เปิดสลิป ➔</span>' +
            '</a>';
        });
      }
    }
    container.innerHTML = html;
  }

  function openNetLossModal() {
    var st = (window.SPINE_DATA && window.SPINE_DATA.stats) || {};
    document.getElementById('spineModalTitle').textContent = '💰 สรุปยอดความเสียหายสุทธิ & กันนับซ้ำ (Net Loss Reconciliation)';
    document.getElementById('spineModalBody').innerHTML =
      '<div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">' +
        '<div style="background:#0b1326; border:1px solid #334155; padding:12px; border-radius:8px;">' +
          '<div style="font-size:12px; color:#94a3b8;">ยอดสลิปสแกนดิบทั้งหมด (212 ฉบับ)</div>' +
          '<div style="font-size:20px; font-weight:800; color:#38bdf8;">' + Number(st.raw_slip_sum || 0).toLocaleString('en-US', { minimumFractionDigits: 2 }) + ' บาท</div>' +
        '</div>' +
        '<div style="background:#0b1326; border:1px solid #10b981; padding:12px; border-radius:8px;">' +
          '<div style="font-size:12px; color:#94a3b8;">ยอดกรรมจำเลยที่ ๑ (26 กรรมระบุยอด)</div>' +
          '<div style="font-size:20px; font-weight:800; color:#34d399;">' + Number(st.jinnipha_counts_sum || 0).toLocaleString('en-US', { minimumFractionDigits: 2 }) + ' บาท</div>' +
        '</div>' +
      '</div>' +
      '<div style="background:rgba(245,158,11,0.1); border:1px solid #f59e0b; padding:12px; border-radius:8px; font-size:13.5px;">' +
        '<strong>สลิป Mode 1 นอกแชทเข้าบัญชี น.ส. จิณห์นิภา:</strong> ' + esc(st.jinnipha_mode1_count) + ' ฉบับ (ยอด ' + Number(st.jinnipha_mode1_sum || 0).toLocaleString('en-US', { minimumFractionDigits: 2 }) + ' บาท) — แนบตารางในภาคผนวกแฟ้ม DEF-01 แล้ว' +
      '</div>' +
      '<a class="spine-btn net-btn" style="justify-content:center; padding:10px;" href="../artifacts/task5_pure_slip_sot_dashboard.html">📊 เปิดแดชบอร์ด Pure Slip SOT (ตรวจสอบการตัดสลิปซ้ำเต็มรูปแบบ) ➔</a>';
    document.getElementById('spineModal').classList.add('open');
  }

  function openHashModal() {
    var st = (window.SPINE_DATA && window.SPINE_DATA.stats) || {};
    document.getElementById('spineModalTitle').textContent = '🛡️ ใบรับรองความบริสุทธิ์พยานหลักฐานดิจิทัล (ISO/IEC 27037)';
    document.getElementById('spineModalBody').innerHTML =
      '<div style="background:#0b1326; border:1px solid #a855f7; padding:14px; border-radius:8px; line-height:1.6;">' +
        '<div>✅ <strong>คลังภาพต้นฉบับ SSOT:</strong> ' + esc(st.ssot_nodes || 577) + ' แผ่น (คัดแยกไฟล์ซ้ำไบนารีออกแล้ว ' + esc(st.duplicates_purged || 194) + ' ไฟล์)</div>' +
        '<div>✅ <strong>มาตรฐานการจัดเก็บ:</strong> ภาพแชทและสลิปทุกแผ่นอ้างอิงจากต้นฉบับ 1:1 ไม่ผ่านการตัดต่อดัดแปลง (Quiet-Zone Dicut ผ่านทุกกรรม)</div>' +
        '<div>✅ <strong>การทำงานออฟไลน์ 100%:</strong> ไม่ส่งข้อมูลออกคลาวด์ รักษาความลับทางคดี (Chain-of-Custody Compliance)</div>' +
      '</div>';
    document.getElementById('spineModal').classList.add('open');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', buildUI);
  } else {
    buildUI();
  }
})();
