const http = require('http');
const https = require('https');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { exec } = require('child_process');

const PORT = process.env.PORT || 3333;
const HOST = process.env.HOST || '0.0.0.0';
const AI_IDLE_TTL_MS = Math.max(1000, Number(process.env.AI_SWITCH_IDLE_MS || 5 * 60 * 1000));

function readEnvFileMap() {
  const map = {};
  const envPath = path.join(__dirname, '.env');
  if (!fs.existsSync(envPath)) return map;
  const lines = fs.readFileSync(envPath, 'utf8').split('\n');
  for (let line of lines) {
    line = line.trim();
    if (!line || line.startsWith('#') || !line.includes('=')) continue;
    const eqIdx = line.indexOf('=');
    const k = line.slice(0, eqIdx).trim();
    const v = line.slice(eqIdx + 1).trim().replace(/^["']|["']$/g, '');
    if (v) map[k] = v;
  }
  return map;
}

function getEnvValue(names) {
  for (const name of names) {
    if (process.env[name] && process.env[name].trim()) return process.env[name].trim();
  }
  const fileMap = readEnvFileMap();
  for (const name of names) {
    if (fileMap[name]) return fileMap[name];
  }
  return null;
}

// Load API Key & optional Admin PIN from environment or .env file
function getGoogleApiKey() {
  return getEnvValue(['GEMINI_API_KEY', 'GOOGLE_API_KEY']);
}

function getTyphoonApiKey() {
  return getEnvValue(['TYPHOON_API_KEY', 'OPENTYPHOON_API_KEY', 'Typhoon OCR API Key']);
}

function getAdminPin() {
  return getEnvValue(['ADMIN_ACCESS_PIN', 'ADMIN_PIN']);
}

// Owner-controlled AI API Gatekeeper Switch (Default: OFF, auto-cutoff 5 min idle after OCR)
const aiSwitchState = {
  enabled: false,
  turnedOnAt: 0,
  lastUsedAt: 0,
  expiresAt: 0,
  ocrRunningCount: 0,
  cutoffReason: 'INITIAL_LOCKED'
};

function refreshAiSwitch() {
  if (
    aiSwitchState.enabled &&
    aiSwitchState.ocrRunningCount === 0 &&
    aiSwitchState.expiresAt > 0 &&
    Date.now() >= aiSwitchState.expiresAt
  ) {
    aiSwitchState.enabled = false;
    aiSwitchState.expiresAt = 0;
    aiSwitchState.cutoffReason = 'AUTO_IDLE_5MIN';
    console.log('🔒 [AI SWITCH] Auto-cutoff to OFF after 5 minutes idle.');
  }
}

function getAiSwitchSnapshot() {
  refreshAiSwitch();
  const remainingMs = aiSwitchState.enabled
    ? (aiSwitchState.ocrRunningCount > 0 ? AI_IDLE_TTL_MS : Math.max(0, aiSwitchState.expiresAt - Date.now()))
    : 0;
  return {
    enabled: aiSwitchState.enabled,
    ocrRunning: aiSwitchState.ocrRunningCount > 0,
    ocrRunningCount: aiSwitchState.ocrRunningCount,
    idleTimeoutSeconds: Math.round(AI_IDLE_TTL_MS / 1000),
    remainingSeconds: Math.ceil(remainingMs / 1000),
    expiresAt: aiSwitchState.expiresAt || null,
    lastUsedAt: aiSwitchState.lastUsedAt || null,
    cutoffReason: aiSwitchState.cutoffReason,
    pinRequired: Boolean(getAdminPin()),
    apiKeyConfigured: Boolean(getGoogleApiKey() || getTyphoonApiKey())
  };
}

function verifyAdminPin(candidatePin) {
  const expected = getAdminPin();
  if (!expected) return true;
  const a = Buffer.from(String(candidatePin || ''), 'utf8');
  const b = Buffer.from(expected, 'utf8');
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

setInterval(refreshAiSwitch, 1000).unref();

// PDPA Storage Cleanup: remove expired runtime case folders in Knowledge/LIVE_CASES/
const LIVE_CASES_DIR = path.join(__dirname, 'Knowledge', 'LIVE_CASES');
const LIVE_CASE_TTL_HOURS = Math.max(1, Number(process.env.LIVE_CASE_TTL_HOURS || 24));
function cleanupExpiredLiveCases() {
  try {
    if (!fs.existsSync(LIVE_CASES_DIR)) return;
    const cutoffMs = Date.now() - LIVE_CASE_TTL_HOURS * 3600 * 1000;
    for (const entry of fs.readdirSync(LIVE_CASES_DIR, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const dirPath = path.join(LIVE_CASES_DIR, entry.name);
      try {
        const st = fs.statSync(dirPath);
        if (st.mtimeMs < cutoffMs) {
          fs.rmSync(dirPath, { recursive: true, force: true });
        }
      } catch (e) {
        console.warn('[PDPA Cleanup] dir warn:', e.message);
      }
    }
  } catch (e) {
    console.warn('[PDPA Cleanup] warn:', e.message);
  }
}
cleanupExpiredLiveCases();
setInterval(cleanupExpiredLiveCases, 30 * 60 * 1000).unref();

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.pdf': 'application/pdf',
  '.zip': 'application/zip',
  '.exe': 'application/octet-stream'
};

const { execFile } = require('child_process');

function safeCaseId(raw) {
  return String(raw || 'CASE_LIVE').replace(/[^A-Za-z0-9_-]+/g, '_').replace(/^_+|_+$/g, '') || 'CASE_LIVE';
}

function readJsonBody(req, limitBytes = 250 * 1024 * 1024) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    req.on('data', (c) => {
      total += c.length;
      if (total > limitBytes) {
        reject(new Error('PAYLOAD_TOO_LARGE'));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on('end', () => {
      try {
        resolve(JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}'));
      } catch (e) {
        reject(e);
      }
    });
    req.on('error', reject);
  });
}

function runPythonFlow(action, caseDir, args = []) {
  return new Promise((resolve, reject) => {
    const script = path.join(__dirname, 'flow12_pipeline_engine.py');
    const pyBin = process.env.PYTHON_BIN || (process.platform === 'win32' ? 'python' : 'python3');
    execFile(
      pyBin,
      [script, action, '--case-dir', caseDir, ...args],
      {
        cwd: __dirname,
        maxBuffer: 50 * 1024 * 1024,
        env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUTF8: '1' }
      },
      (err, stdout, stderr) => {
        if (err) {
          reject(new Error((stderr || err.message || 'PYTHON_FLOW_ERROR').trim()));
          return;
        }
        try {
          const lines = stdout.trim().splitlines ? stdout.trim().splitlines() : stdout.trim().split(/\r?\n/);
          const lastJson = lines[lines.length - 1];
          resolve(JSON.parse(lastJson));
        } catch (parseErr) {
          reject(new Error('INVALID_PYTHON_JSON: ' + stdout + ' ' + stderr));
        }
      }
    );
  });
}

const server = http.createServer((req, res) => {
  const urlParts = req.url.split('?');
  const reqPath = urlParts[0];

  // =========================================================================
  // OWNER AI API SWITCH (/api/ai-switch): Manual ON + Auto-Cutoff 5 min idle
  // =========================================================================
  if (reqPath === '/api/ai-switch' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(JSON.stringify(getAiSwitchSnapshot()));
    return;
  }

  if (reqPath === '/api/ai-switch' && req.method === 'POST') {
    (async () => {
      try {
        const payload = await readJsonBody(req, 64 * 1024);
        const action = String(payload.action || '').toLowerCase();
        if (action === 'off') {
          aiSwitchState.enabled = false;
          aiSwitchState.expiresAt = 0;
          aiSwitchState.cutoffReason = 'MANUAL_OFF';
          res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify(getAiSwitchSnapshot()));
          return;
        }
        if (action === 'on') {
          if (!verifyAdminPin(payload.pin)) {
            res.writeHead(401, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({ error: 'INVALID_ADMIN_PIN', message: 'รหัส PIN สำหรับเปิดสวิตช์ไม่ถูกต้อง', ...getAiSwitchSnapshot() }));
            return;
          }
          const now = Date.now();
          aiSwitchState.enabled = true;
          aiSwitchState.turnedOnAt = now;
          aiSwitchState.lastUsedAt = now;
          aiSwitchState.expiresAt = now + AI_IDLE_TTL_MS;
          aiSwitchState.cutoffReason = '';
          res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify(getAiSwitchSnapshot()));
          return;
        }
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ error: 'INVALID_ACTION' }));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ error: err.message }));
      }
    })();
    return;
  }

  // ---------------------------------------------------------------------------
  // API ROUTE: /api/active-case-sync (legacy dev/test route; disabled in prod)
  // ---------------------------------------------------------------------------
  if (reqPath === '/api/active-case-sync' && req.method === 'POST') {
    if (process.env.NODE_ENV === 'production') {
      res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ success: false, error: 'LEGACY_ROUTE_DISABLED_IN_PRODUCTION' }));
      return;
    }
    let body = '';
    req.on('data', chunk => { body += chunk; });
    req.on('end', async () => {
      try {
        const payload = JSON.parse(body);
        const jsonFiles = [
          'active_case_sync.json',
          'LIVE_SSOT_OCR_DATA.json',
          'LIVE_BENEFICIARY_RECORDS.json',
          'LIVE_INDICTMENT_COUNTS.json',
          'LIVE_TIMELINE_11D.json'
        ];
        const dirs = [
          path.join(process.cwd(), 'public', 'EDOK_NUI'),
          path.join('..', 'FACTORY2', 'EDOK_NUI')
        ];
        for (const dir of dirs) {
          await fs.promises.mkdir(dir, { recursive: true });
        }
        const writtenFiles = [];
        const placeholder = JSON.stringify({ payloadCaseId: payload.caseId, generatedAt: new Date().toISOString() }, null, 2);
        for (const dir of dirs) {
          for (const file of jsonFiles) {
            const filePath = path.join(dir, file);
            await fs.promises.writeFile(filePath, placeholder, 'utf8');
            writtenFiles.push(filePath);
          }
        }
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ success: true, writtenFiles }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ success: false, error: err.message }));
      }
    });
    return;
  }

  // =========================================================================
  // API ROUTE: /api/gemini-ocr
  // =========================================================================
  if (reqPath === '/api/gemini-ocr' && req.method === 'POST') {
    // existing handler unchanged (will be inserted below)
    //
    // Note: original code continues after this block; we will add new route after it.
    //
    // -----------------------------------------------
    // New API ROUTE: /api/active-case-sync
    // -----------------------------------------------
  
    let body = '';
    req.on('data', chunk => { body += chunk; });
    req.on('end', () => {
      try {
        const payload = JSON.parse(body);
        let b64Data = payload.image || '';
        if (b64Data.startsWith('data:')) {
          b64Data = b64Data.split(',')[1];
        }
        const mimeType = payload.mimeType || 'image/jpeg';
        const apiKey = getGoogleApiKey();
        refreshAiSwitch();
        if (!aiSwitchState.enabled) {
          res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ success: false, error: 'AI_API_SWITCH_OFF', message: 'สวิตช์ AI API ปิดอยู่ (OFF) — กรุณากดเปิดเป็น ON ก่อนใช้งาน', aiSwitch: getAiSwitchSnapshot() }));
          return;
        }

        if (!apiKey) {
          res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ success: false, error: 'GEMINI_API_KEY_MISSING' }));
          return;
        }
        aiSwitchState.ocrRunningCount += 1;
        aiSwitchState.lastUsedAt = Date.now();
        let ocrSettled = false;
        const releaseGeminiOcr = () => {
          if (ocrSettled) return;
          ocrSettled = true;
          aiSwitchState.ocrRunningCount = Math.max(0, aiSwitchState.ocrRunningCount - 1);
          if (aiSwitchState.enabled) {
            aiSwitchState.lastUsedAt = Date.now();
            aiSwitchState.expiresAt = Date.now() + AI_IDLE_TTL_MS;
          }
        };

        const promptText = 
          'You are a certified digital forensic examiner in criminal cases. ' +
          'Analyze this Thai digital evidence image (LINE/messenger chat screenshot or bank transfer slip). ' +
          'Extract all text, timestamps, and financial transaction metadata accurately. ' +
          'CRITICAL NAMING RULE: The complainant / transfer sender name is "นาย ณัฐชัย รักษาวงษ์" (spelled with "ว" in รักษาวงษ์, NOT "พ" or รักษาพงษ์ or ภักษาเจริญ). Ensure 100% correct Thai orthography. ' +
          'Identify the exact recipient name (e.g. นางสาว อลงกรณ์ แจ่มเมือง, น.ส. จิณห์นิภา ประสาทเขตรการ, น.ส. ปรียาฉัตร ชิมพลี, or any recipient stated in the slip / chat). Extract the true recipient accurately from the evidence without guessing. ' +
          'Return a strictly valid JSON object matching this schema:\n' +
          '{\n' +
          '  "evidence_type": "TYPE_CHAT" | "TYPE_SLIP_SOLO" | "TYPE_CHAT_WITH_SLIP",\n' +
          '  "dialogue_text": "all visible chat dialogues in reading order, or null",\n' +
          '  "bank": "SCB" | "KBANK" | "KTB" | "BBL" | "TTB" | "GSB" | "PROMPTPAY" | "Krungthai" | "Kiatnakin" | null,\n' +
          '  "receiver_name": "exact recipient name in Thai or null",\n' +
          '  "receiver_account": "account number or masked number, or null",\n' +
          '  "sender_name": "exact sender name in Thai or null",\n' +
          '  "sender_account": "sender account number or null",\n' +
          '  "amount": float number of transfer amount (e.g. 5600.0) or null,\n' +
          '  "ref_id": "transaction reference code / transaction ID or null",\n' +
          '  "datetime": "transaction datetime in YYYY-MM-DD HH:mm:ss format or null",\n' +
          '  "confidence": 0.0 to 1.0\n' +
          '}';

        const geminiReqBody = JSON.stringify({
          contents: [{
            parts: [
              { text: promptText },
              { inlineData: { mimeType: mimeType, data: b64Data } }
            ]
          }],
          generationConfig: {
            responseMimeType: 'application/json',
            temperature: 0.0
          }
        });

        const gReq = https.request({
          hostname: 'generativelanguage.googleapis.com',
          path: `/v1beta/models/gemini-2.5-flash:generateContent?key=${apiKey}`,
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Content-Length': Buffer.byteLength(geminiReqBody)
          }
        }, (gRes) => {
          let gData = '';
          gRes.on('data', c => { gData += c; });
          gRes.on('end', () => {
            releaseGeminiOcr();
            try {
              const parsedG = JSON.parse(gData);
              const textContent = parsedG.candidates?.[0]?.content?.parts?.[0]?.text;
              if (textContent) {
                const extracted = JSON.parse(textContent);
                // Forensic Entity Disambiguation & Canonical Name Healing
                if (extracted.sender_name && typeof extracted.sender_name === 'string') {
                  const s = extracted.sender_name.trim();
                  if (s.includes('ณัฐชัย') && ['รักษา', 'ภักษา', 'พงษ์', 'วงษ์', 'เจริญ'].some(k => s.includes(k))) {
                    extracted.sender_name = 'นาย ณัฐชัย รักษาวงษ์';
                  }
                }
                extracted.success = true;
                extracted.model = 'gemini-2.5-flash';
                res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
                res.end(JSON.stringify(extracted));
              } else {
                res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
                res.end(JSON.stringify({ success: false, raw: gData }));
              }
            } catch (err) {
              res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
              res.end(JSON.stringify({ success: false, error: err.message, raw: gData }));
            }
          });
        });

        gReq.on('error', (err) => {
          releaseGeminiOcr();
          res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ success: false, error: err.message }));
        });

        gReq.write(geminiReqBody);
        gReq.end();
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ success: false, error: 'MALFORMED_REQUEST', detail: err.message }));
      }
    });
    return;
  }

  // =========================================================================
  // FLOW 1-12 E2E API ROUTES (/api/flow/*)
  // =========================================================================
  if (reqPath === '/api/flow/intake' && req.method === 'POST') {
    (async () => {
      try {
        refreshAiSwitch();
        if (!aiSwitchState.enabled) {
          res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            status: 'API_LOCKED',
            error: 'AI_API_SWITCH_OFF',
            message: 'สวิตช์ AI API ปิดอยู่ (OFF) — กรุณากดเปิดสวิตช์เป็น ON ก่อนเริ่มสแกน OCR',
            aiSwitch: getAiSwitchSnapshot()
          }));
          return;
        }
        const payload = await readJsonBody(req);
        const cid = safeCaseId(payload.caseId || payload.case_no);
        const caseDir = path.join(LIVE_CASES_DIR, cid);
        const rawDir = path.join(caseDir, 'raw');
        if (payload.reset !== false && fs.existsSync(rawDir)) {
          fs.rmSync(rawDir, { recursive: true, force: true });
        }
        fs.mkdirSync(rawDir, { recursive: true });

        const files = Array.isArray(payload.files) ? payload.files : [];
        for (const f of files) {
          const safeName = path.basename(String(f.name || 'image.jpg')).replace(/[<>:"/\\|?*]+/g, '_');
          const b64 = String(f.dataUrl || '').replace(/^data:[^;]+;base64,/, '');
          const outPath = path.join(rawDir, safeName);
          fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));
          if (f.lastModified) {
            const ts = new Date(Number(f.lastModified));
            if (!isNaN(ts.getTime())) fs.utimesSync(outPath, ts, ts);
          }
        }
        const engine = String(payload.engine || 'gemini');
        aiSwitchState.ocrRunningCount += 1;
        aiSwitchState.lastUsedAt = Date.now();
        let out;
        try {
          out = await runPythonFlow('intake_ocr', caseDir, ['--engine', engine]);
        } finally {
          aiSwitchState.ocrRunningCount = Math.max(0, aiSwitchState.ocrRunningCount - 1);
          if (aiSwitchState.enabled) {
            aiSwitchState.lastUsedAt = Date.now();
            aiSwitchState.expiresAt = Date.now() + AI_IDLE_TTL_MS;
          }
        }
        out.caseId = cid;
        out.aiSwitch = getAiSwitchSnapshot();
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(out));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message, aiSwitch: getAiSwitchSnapshot() }));
      }
    })();
    return;
  }

  if (reqPath === '/api/flow/lock-process' && req.method === 'POST') {
    (async () => {
      try {
        const payload = await readJsonBody(req);
        const cid = safeCaseId(payload.caseId || payload.case_no);
        const caseDir = path.join(LIVE_CASES_DIR, cid);
        fs.mkdirSync(caseDir, { recursive: true });
        const payloadFile = path.join(caseDir, 'lock_payload.json');
        fs.writeFileSync(payloadFile, JSON.stringify(payload, null, 2), 'utf8');
        const out = await runPythonFlow('lock_and_process', caseDir, ['--payload-file', payloadFile]);
        out.caseId = cid;
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(out));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/flow/export-pdf' && req.method === 'POST') {
    (async () => {
      try {
        const payload = await readJsonBody(req);
        const cid = safeCaseId(payload.caseId || payload.case_no);
        const caseDir = path.join(LIVE_CASES_DIR, cid);
        const payloadFile = path.join(caseDir, 'export_payload.json');
        fs.writeFileSync(payloadFile, JSON.stringify(payload, null, 2), 'utf8');
        const out = await runPythonFlow('export_pdf', caseDir, ['--payload-file', payloadFile]);
        out.caseId = cid;
        out.download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.pdf_filename)}`;
        if (out.bundle_zip_filename) {
          out.bundle_download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.bundle_zip_filename)}`;
        }
        if (out.mindmap_filename) {
          out.mindmap_download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.mindmap_filename)}`;
        }
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(out));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/flow/export-sfx' && req.method === 'POST') {
    res.writeHead(410, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({
      status: 'ERROR',
      error: 'SFX_REMOVED_USE_AES256_PDF',
      message: 'ระบบปรับเป็นโหมดส่งออก PDF เข้ารหัส AES-256 แบบสเตทเม้นแล้ว (ยกเลิกแพ็กเกจ .exe เพื่อรองรับทุกอุปกรณ์และ Cloud)'
    }));
    return;
  }

  if (reqPath === '/api/flow/download' && req.method === 'GET') {
    const parsedUrl = new URL(req.url, `http://${req.headers.host}`);
    const cid = safeCaseId(parsedUrl.searchParams.get('caseId'));
    const relFile = path.normalize(parsedUrl.searchParams.get('file') || '').replace(/^(\.\.[/\\])+/, '');
    const caseDir = path.join(LIVE_CASES_DIR, cid);
    const fullPath = path.join(caseDir, relFile);
    if (!fullPath.startsWith(caseDir) || !fs.existsSync(fullPath) || !fs.statSync(fullPath).isFile()) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('File Not Found');
      return;
    }
    const ext = path.extname(fullPath).toLowerCase();
    const headers = { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' };
    if (ext === '.exe' || parsedUrl.searchParams.get('dl') === '1') {
      headers['Content-Disposition'] = `attachment; filename*=UTF-8''${encodeURIComponent(path.basename(fullPath))}`;
    }
    res.writeHead(200, headers);
    fs.createReadStream(fullPath).pipe(res);
    return;
  }

  // =========================================================================
  // API ROUTE: /api/run-pipeline (legacy test trigger — blocked in prod/PIN-gated)
  // =========================================================================
  if (reqPath === '/api/run-pipeline' && req.method === 'POST') {
    const hdrPin = req.headers['x-admin-pin'];
    if (process.env.NODE_ENV === 'production' || !verifyAdminPin(hdrPin)) {
      res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ success: false, error: 'LEGACY_ROUTE_LOCKED' }));
      return;
    }
    const cmd = 'python -c "from master_pipeline_orchestrator import MasterPipelineOrchestrator; from test_master_e2e_detect_to_task9 import TestMasterE2EWorkflow; TestMasterE2EWorkflow.setUpClass(); t = TestMasterE2EWorkflow(); t.setUp(); orch = MasterPipelineOrchestrator(\'012/2569\'); orch.execute_full_pipeline(t.evidence_dataset, \'MASTER_PIPELINE_OUTPUT.json\')"';
    exec(cmd, { cwd: __dirname }, (error, stdout, stderr) => {
      if (error) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ success: false, error: error.message, stderr }));
        return;
      }
      const outPath = path.join(__dirname, 'MASTER_PIPELINE_OUTPUT.json');
      fs.readFile(outPath, 'utf8', (fErr, data) => {
        if (fErr) {
          res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ success: false, error: fErr.message }));
        } else {
          res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(data);
        }
      });
    });
    return;
  }

  // Helper to find evidence files across known directories
  function findEvidenceFile(filename) {
    if (!filename) return null;
    const cleanName = path.basename(filename);
    const candidateDirs = [
      path.join(__dirname, 'EDOK_NUI', 'FOR TEST In EDOK_NUI', 'แชทที่ 3'),
      path.join(__dirname, 'test_assets'),
      path.join(__dirname, 'EDOK_NUI'),
      path.join(__dirname, 'artifacts'),
      path.join(__dirname, 'EDOK_NUI', 'SSOT_STREAM_ASSETS'),
      __dirname
    ];

    for (const dir of candidateDirs) {
      const full = path.join(dir, cleanName);
      if (fs.existsSync(full)) {
        try {
          if (fs.statSync(full).isFile()) return full;
        } catch (e) {}
      }
    }
    return null;
  }

  // =========================================================================
  // API: EVIDENCE IMAGE STREAMER (/api/evidence-image?name=...)
  // =========================================================================
  if (reqPath.startsWith('/api/evidence-image')) {
    const parsedUrl = new URL(req.url, `http://${req.headers.host}`);
    const imgName = parsedUrl.searchParams.get('name') || '';
    const foundPath = findEvidenceFile(imgName);

    if (foundPath) {
      const ext = path.extname(foundPath).toLowerCase();
      const contentType = MIME_TYPES[ext] || 'image/jpeg';
      res.writeHead(200, {
        'Content-Type': contentType,
        'Cache-Control': 'public, max-age=86400'
      });
      fs.createReadStream(foundPath).pipe(res);
      return;
    } else {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Evidence Image Not Found');
      return;
    }
  }

  // =========================================================================
  // STATIC FILE SERVING
  // =========================================================================
  let decodedPath = '';
  try {
    decodedPath = decodeURIComponent(reqPath);
  } catch (e) {
    decodedPath = reqPath;
  }

  let normPath = decodedPath;
  if (normPath === '/' || normPath === '') {
    normPath = '/index.html';
  }

  let filePath = path.resolve(__dirname, '.' + (normPath.startsWith('/') ? normPath : '/' + normPath));

  // Pre-Deploy Static Security Shield: block dotfiles (.env, .git), server code, Python scripts, archives, and LIVE_CASES
  const rootResolved = path.resolve(__dirname);
  const relStatic = path.relative(rootResolved, filePath).replace(/\\/g, '/');
  const lowerRel = relStatic.toLowerCase();
  const hasDotSegment = relStatic.split('/').some(seg => seg.startsWith('.'));
  const blockedExact = new Set(['server.js', 'package.json', 'package-lock.json', 'requirements.txt']);
  const blockedExt = /\.(env|py|pyc|ps1|bat|cmd|sh|rar|zip|7z|exe|log|db|sqlite)$/i;
  if (
    !filePath.startsWith(rootResolved + path.sep) && filePath !== rootResolved ||
    hasDotSegment ||
    blockedExact.has(lowerRel) ||
    blockedExt.test(lowerRel) ||
    lowerRel.startsWith('knowledge/live_cases/') ||
    lowerRel === 'knowledge/live_cases'
  ) {
    res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Forbidden');
    return;
  }

  // If file doesn't exist at direct path and it's an image, attempt auto-resolution
  if (!fs.existsSync(filePath) && /\.(jpe?g|png|webp|gif|bmp|svg)$/i.test(normPath)) {
    const resolvedImg = findEvidenceFile(path.basename(normPath));
    if (resolvedImg) {
      filePath = resolvedImg;
    }
  }

  // Security check: stay within workspace
  if (!filePath.startsWith(__dirname)) {
    res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Forbidden');
    return;
  }

  fs.stat(filePath, (err, stats) => {
    if (err || !stats.isFile()) {
      // For images, never fallback to index.html (prevents broken image icon)
      if (/\.(jpe?g|png|webp|gif|bmp|svg)$/i.test(normPath)) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Image Not Found');
        return;
      }

      // Fallback to index.html for SPA routing
      const fallback = path.join(__dirname, 'index.html');
      fs.readFile(fallback, (fErr, content) => {
        if (fErr) {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Not Found');
        } else {
          res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
          res.end(content);
        }
      });
      return;
    }

    const ext = path.extname(filePath).toLowerCase();
    const contentType = MIME_TYPES[ext] || 'application/octet-stream';

    fs.readFile(filePath, (readErr, content) => {
      if (readErr) {
        res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
        res.end('Internal Server Error');
      } else {
        res.writeHead(200, { 'Content-Type': contentType });
        res.end(content);
      }
    });
  });
});

server.listen(PORT, HOST, () => {
  console.log(`\n======================================================`);
  console.log(`🚀 DIGITAL EVIDENCE SUITE V.2 SERVER IS LIVE!`);
  console.log(`👉 Bind: http://${HOST}:${PORT}/ (Local: http://localhost:${PORT}/)`);
  console.log(`🔒 AI API Switch: OFF (Manual ON + 5-Min Idle Auto-Cutoff)`);
  console.log(`🤖 Gemini Multimodal OCR API: POST http://localhost:${PORT}/api/gemini-ocr`);
  console.log(`⚡ DETECT -> TASK 9 Pipeline: POST http://localhost:${PORT}/api/run-pipeline`);
  console.log(`======================================================\n`);
});
