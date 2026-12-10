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
const BACKUPS_DIR = path.join(__dirname, 'Knowledge', 'BACKUPS');
const BACKUP_COUNTER_FILE = path.join(BACKUPS_DIR, 'counter_state.json');
const CONTRACTS_DIR = path.join(__dirname, 'Knowledge', 'CONTRACTS');
const SLIP_LEDGER_FILE = path.join(CONTRACTS_DIR, 'slip_ledger.json');
const QUEUE_STATE_FILE = path.join(CONTRACTS_DIR, 'queue_state.json');
const BACKUP_TTL_DAYS = 30;
const BACKUP_TTL_MS = BACKUP_TTL_DAYS * 24 * 60 * 60 * 1000;

function ensureContractsDir() {
  fs.mkdirSync(CONTRACTS_DIR, { recursive: true });
}

// FIFO Promise Mutex so concurrent client contract submissions never collide
let contractQueueMutex = Promise.resolve();
function withContractQueueLock(fn) {
  const run = contractQueueMutex.then(fn, fn);
  contractQueueMutex = run.catch(() => {});
  return run;
}

function writeJsonAtomic(filePath, obj) {
  const tmpPath = `${filePath}.tmp_${Date.now()}_${Math.random().toString(16).slice(2, 8)}`;
  fs.writeFileSync(tmpPath, JSON.stringify(obj, null, 2), 'utf8');
  fs.renameSync(tmpPath, filePath);
}

function reserveNextQueueTicket() {
  ensureContractsDir();
  const yr = defaultBuddhistYear();
  let st = { year: yr, seq: 0 };
  try {
    if (fs.existsSync(QUEUE_STATE_FILE)) {
      const raw = JSON.parse(fs.readFileSync(QUEUE_STATE_FILE, 'utf8'));
      st.seq = Math.max(0, Math.floor(Number(raw.seq) || 0));
      st.year = Number(raw.year) || yr;
    }
  } catch (_) { }
  if (st.year !== yr) {
    st.year = yr;
    st.seq = 0;
  }
  st.seq += 1;
  st.updated_at = new Date().toISOString();
  writeJsonAtomic(QUEUE_STATE_FILE, st);
  return {
    queue_seq: st.seq,
    queue_no: `Q-${String(st.seq).padStart(3, '0')}/${st.year}`
  };
}

function listAllContracts() {
  ensureContractsDir();
  const list = [];
  for (const entry of fs.readdirSync(CONTRACTS_DIR, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.name.startsWith('.')) continue;
    const mp = path.join(CONTRACTS_DIR, entry.name, 'contract_meta.json');
    if (!fs.existsSync(mp)) continue;
    try {
      list.push(JSON.parse(fs.readFileSync(mp, 'utf8')));
    } catch (_) { }
  }
  list.sort((a, b) => String(b.consent_timestamp || '').localeCompare(String(a.consent_timestamp || '')));
  return list;
}

function safeJobSpecPublicView(spec) {
  if (!spec || typeof spec !== 'object') return null;
  const clone = { ...spec };
  const hasPw = Boolean(clone.has_lock_password || (clone.lock_password && String(clone.lock_password).length > 0));
  delete clone.lock_password;
  clone.has_lock_password = hasPw;
  return clone;
}

function getCustomerKeySecret() {
  if (process.env.CUSTOMER_KEY_SECRET && process.env.CUSTOMER_KEY_SECRET.trim()) {
    return process.env.CUSTOMER_KEY_SECRET.trim();
  }
  ensureBackupsDir();
  const secFile = path.join(BACKUPS_DIR, '.customer_key_secret');
  try {
    if (fs.existsSync(secFile)) {
      const existing = fs.readFileSync(secFile, 'utf8').trim();
      if (existing.length >= 16) return existing;
    }
    const created = crypto.randomBytes(32).toString('hex');
    fs.writeFileSync(secFile, created, 'utf8');
    return created;
  } catch (_) {
    return 'CHAWAKOM_DEFAULT_KEY_SECRET_V1';
  }
}

function getPackageCode5(pkgId) {
  const id = String(pkgId || 'standard');
  if (id === 'starter') return '03900';
  if (id === 'forensic_pro') return '14900';
  return '07900';
}

function getOptionCode2(isBackupUpdate, isRush48h) {
  if (isBackupUpdate && isRush48h) return '03';
  if (isRush48h) return '02';
  if (isBackupUpdate) return '01';
  return '00';
}

function buildCustomerKeyPattern(pkgId, isBackupUpdate, isRush48h, seqStr = '000') {
  const pkg5 = getPackageCode5(pkgId);
  const opt2 = getOptionCode2(isBackupUpdate, isRush48h);
  return `${String(seqStr || '000').padStart(3, '0')}-DDMMYY-HHMM-${pkg5}-${opt2}-XXXX`;
}

function generateCustomerKey(seqNum, dateObj, pkgId, isBackupUpdate, isRush48h) {
  const d = dateObj instanceof Date ? dateObj : new Date();
  const seqStr = String(Math.max(0, Math.floor(Number(seqNum) || 0))).padStart(3, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const yyThai = String((d.getFullYear() + 543) % 100).padStart(2, '0');
  const hh = String(d.getHours()).padStart(2, '0');
  const min = String(d.getMinutes()).padStart(2, '0');
  const pkg5 = getPackageCode5(pkgId);
  const opt2 = getOptionCode2(isBackupUpdate, isRush48h);
  const core = `${seqStr}-${dd}${mm}${yyThai}-${hh}${min}-${pkg5}-${opt2}`;
  const sig4 = crypto.createHmac('sha256', getCustomerKeySecret()).update(core).digest('hex').slice(0, 4).toUpperCase();
  return `${core}-${sig4}`;
}

function normalizePhoneDigits(s) {
  return String(s || '').replace(/[^0-9]/g, '');
}

function verifyCustomerKeyAccess({ customer_key, client_email, client_phone }) {
  const rawKey = String(customer_key || '').trim().toUpperCase();
  const match = rawKey.match(/^(\d{3,})-(\d{6})-(\d{4})-(\d{5})-(00|01|02|03)-([0-9A-F]{4})$/);
  if (!match) {
    return {
      ok: false,
      error: 'INVALID_CUSTOMER_KEY_FORMAT',
      error_detail: 'รูปแบบรหัสลูกค้า 30 วันไม่ถูกต้อง (ตัวอย่าง: 001-101269-0408-07900-00-A7F9)'
    };
  }
  const core = `${match[1]}-${match[2]}-${match[3]}-${match[4]}-${match[5]}`;
  const expectedSig = crypto.createHmac('sha256', getCustomerKeySecret()).update(core).digest('hex').slice(0, 4).toUpperCase();
  const sigBufA = Buffer.from(match[6], 'utf8');
  const sigBufB = Buffer.from(expectedSig, 'utf8');
  if (sigBufA.length !== sigBufB.length || !crypto.timingSafeEqual(sigBufA, sigBufB)) {
    return {
      ok: false,
      error: 'INVALID_CUSTOMER_KEY_SIGNATURE',
      error_detail: 'รหัสลูกค้า 30 วันไม่ผ่านการตรวจสอบลายเซ็นระบบ (กรุณาเช็กตัวเลข/ตัวอักษรท้ายรหัสอีกครั้ง)'
    };
  }

  cleanupExpiredBackups();
  ensureBackupsDir();
  let matchedBackup = null;
  for (const entry of fs.readdirSync(BACKUPS_DIR, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const mp = path.join(BACKUPS_DIR, entry.name, 'backup_meta.json');
    if (!fs.existsSync(mp)) continue;
    try {
      const m = JSON.parse(fs.readFileSync(mp, 'utf8'));
      if (String(m.customer_key || '').trim().toUpperCase() === rawKey) {
        matchedBackup = m;
        break;
      }
    } catch (_) { }
  }

  let matchedContract = null;
  for (const c of listAllContracts()) {
    if (String(c.customer_key || '').trim().toUpperCase() === rawKey) {
      matchedContract = c;
      break;
    }
  }

  const record = matchedBackup || matchedContract;
  if (!record) {
    return {
      ok: false,
      error: 'CUSTOMER_KEY_NOT_FOUND_OR_EXPIRED',
      error_detail: 'ไม่พบข้อมูลรหัสลูกค้านี้ในคลังสำรอง 30 วัน (อาจหมดอายุครบ 30 วันแล้ว หรือยังไม่ได้กดรับงาน)'
    };
  }

  const now = Date.now();
  const expiresMs = Number(
    (matchedBackup && matchedBackup.expires_at_ms) ||
    (matchedContract && matchedContract.customer_key_expires_ms) ||
    (matchedContract && matchedContract.accepted_at ? (Date.parse(matchedContract.accepted_at) + BACKUP_TTL_MS) : 0) ||
    0
  );
  if (expiresMs > 0 && now > expiresMs) {
    return {
      ok: false,
      error: 'CUSTOMER_KEY_EXPIRED',
      error_detail: 'รหัสลูกค้านี้หมดอายุครบ 30 วันแล้ว กรุณาทำรายการใหม่ตามแพ็กเกจครับ'
    };
  }
  const daysLeft = expiresMs > 0 ? Math.max(1, Math.ceil((expiresMs - now) / (24 * 60 * 60 * 1000))) : 30;

  const ownerEmail = String((matchedContract && matchedContract.client_email) || (matchedBackup && matchedBackup.client_email) || '').trim().toLowerCase();
  const ownerPhone = normalizePhoneDigits((matchedContract && matchedContract.client_phone) || (matchedBackup && matchedBackup.client_phone) || '');
  const reqEmail = String(client_email || '').trim().toLowerCase();
  const reqPhone = normalizePhoneDigits(client_phone || '');

  const emailMatched = Boolean(reqEmail && ownerEmail && reqEmail === ownerEmail);
  const phoneMatched = Boolean(reqPhone && ownerPhone && reqPhone.length >= 9 && (reqPhone === ownerPhone || reqPhone.slice(-9) === ownerPhone.slice(-9)));
  if (!emailMatched && !phoneMatched) {
    return {
      ok: false,
      error: 'CUSTOMER_KEY_OWNER_MISMATCH',
      error_detail: 'อีเมลหรือเบอร์โทรศัพท์ที่กรอกไม่ตรงกับเจ้าของรหัสลูกค้าเดิม กรุณากรอกอีเมล/เบอร์เดียวกับสัญญาครั้งแรก'
    };
  }

  return {
    ok: true,
    customer_key: rawKey,
    control_no: record.control_no || '000/2569',
    package_id: record.package_id || 'standard',
    package_name: record.package_name || 'Standard (สำนวนมาตรฐาน)',
    backup_id: matchedBackup ? matchedBackup.backup_id : (record.backup_id || ''),
    contract_id: record.contract_id || '',
    days_left: daysLeft,
    has_backup_snapshot: Boolean(matchedBackup)
  };
}

function buildCanonicalJobSpec(meta, incomingSpec = null) {
  const pkgId = String((meta && meta.package_id) || (incomingSpec && incomingSpec.package_id) || 'standard');
  const isStdOrPro = pkgId === 'standard' || pkgId === 'forensic_pro';
  const isPro = pkgId === 'forensic_pro';
  const cid = String((meta && meta.contract_id) || '');
  const specId = (incomingSpec && incomingSpec.spec_id) || `SPEC-${cid.slice(-6).toUpperCase() || Date.now().toString(36).toUpperCase()}`;
  const rawPw = String((meta && meta.lock_password) || (incomingSpec && incomingSpec.lock_password) || '').trim();
  const isBk = Boolean(meta && meta.is_backup_update);
  const isRush = Boolean(meta && meta.rush_48h);
  const existingSeqMatch = String((meta && meta.control_no) || '').match(/^(\d{3,})\//);
  const seqHint = existingSeqMatch ? existingSeqMatch[1] : '000';
  const cKey = String((meta && meta.customer_key) || (incomingSpec && incomingSpec.customer_key) || '').trim();
  const cPattern = (meta && meta.customer_key_pattern) || (incomingSpec && incomingSpec.customer_key_pattern) || buildCustomerKeyPattern(pkgId, isBk, isRush, seqHint);
  return {
    spec_version: '1.0',
    spec_id: specId,
    contract_id: cid,
    queue_no: String((meta && meta.queue_no) || ''),
    control_no: String((meta && meta.control_no) || ''),
    control_no_assigned: Boolean(meta && meta.control_no_assigned),
    customer_key: cKey,
    customer_key_pattern: cPattern,
    client_name: String((meta && meta.client_name) || ''),
    client_phone: String((meta && meta.client_phone) || ''),
    client_email: String((meta && meta.client_email) || ''),
    package_id: pkgId,
    package_name: String((meta && meta.package_name) || 'Standard (สำนวนมาตรฐาน)'),
    package_deliverables: Array.isArray(meta && meta.package_deliverables) ? meta.package_deliverables : [],
    features: {
      master_pdf_dicut: true,
      offline_mindmap: true,
      markitdown_json_vault: true,
      net_loss_reconciliation: isStdOrPro,
      work4_agents_1_to_6: isStdOrPro,
      individual_dossiers: isPro,
      cross_file_audit: isPro,
      amlc_subpoena_draft: isPro
    },
    rush_48h: isRush,
    is_backup_update: isBk,
    existing_control_no: String((meta && meta.existing_control_no) || ''),
    existing_customer_key: String((meta && meta.existing_customer_key) || ''),
    estimated_file_count: Number((meta && meta.estimated_file_count) || 0),
    contract_fee: Number((meta && meta.contract_fee) || 0),
    target_persons: Array.isArray(meta && meta.target_persons) ? meta.target_persons : [],
    notes: String((meta && meta.notes) || ''),
    has_lock_password: Boolean(rawPw),
    lock_password: rawPw,
    created_at: (incomingSpec && incomingSpec.created_at) || new Date().toISOString()
  };
}

function safeContractPublicView(meta) {
  const clone = { ...meta };
  const hasPw = Boolean(clone.lock_password && String(clone.lock_password).length > 0);
  delete clone.lock_password;
  clone.has_lock_password = hasPw;
  if (clone.job_spec) clone.job_spec = safeJobSpecPublicView(clone.job_spec);
  return clone;
}

function runPythonContractMailer(action, args = []) {
  return new Promise((resolve, reject) => {
    const script = path.join(__dirname, 'contract_slip_mailer.py');
    const pyBin = process.env.PYTHON_BIN || (process.platform === 'win32' ? 'python' : 'python3');
    execFile(
      pyBin,
      [script, action, ...args],
      {
        cwd: __dirname,
        maxBuffer: 20 * 1024 * 1024,
        env: { ...process.env, PYTHONIOENCODING: 'utf-8', PYTHONUTF8: '1' }
      },
      (err, stdout, stderr) => {
        if (err) {
          reject(new Error((stderr || err.message || 'CONTRACT_PYTHON_ERROR').trim()));
          return;
        }
        try {
          const lines = stdout.trim().split(/\r?\n/);
          resolve(JSON.parse(lines[lines.length - 1]));
        } catch (parseErr) {
          reject(new Error('INVALID_CONTRACT_JSON: ' + stdout + ' ' + stderr));
        }
      }
    );
  });
}

function updateDotEnvSettings(updates) {
  const envPath = path.join(__dirname, '.env');
  const existingLines = fs.existsSync(envPath)
    ? fs.readFileSync(envPath, 'utf8').split(/\r?\n/)
    : [];
  const applied = new Set();
  const nextLines = existingLines.map(line => {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#') || !trimmed.includes('=')) return line;
    const eqIdx = line.indexOf('=');
    const key = line.slice(0, eqIdx).trim();
    if (Object.prototype.hasOwnProperty.call(updates, key)) {
      applied.add(key);
      const val = String(updates[key] ?? '').replace(/[\r\n]+/g, ' ').trim();
      process.env[key] = val;
      return `${key}=${val}`;
    }
    return line;
  });
  for (const [k, rawVal] of Object.entries(updates)) {
    if (!applied.has(k)) {
      const val = String(rawVal ?? '').replace(/[\r\n]+/g, ' ').trim();
      process.env[k] = val;
      nextLines.push(`${k}=${val}`);
    }
  }
  fs.writeFileSync(envPath, nextLines.join('\n'), 'utf8');
}

function readIntegrationConfigSnapshot() {
  const envNow = readEnvFileMap();
  return {
    gmail_user: envNow.GMAIL_USER || process.env.GMAIL_USER || '',
    gmail_configured: Boolean((envNow.GMAIL_USER || process.env.GMAIL_USER) && (envNow.GMAIL_APP_PASSWORD || process.env.GMAIL_APP_PASSWORD)),
    alert_to_email: envNow.ALERT_TO_EMAIL || process.env.ALERT_TO_EMAIL || envNow.GMAIL_USER || process.env.GMAIL_USER || '',
    expected_bank_name: envNow.EXPECTED_BANK_NAME || process.env.EXPECTED_BANK_NAME || '',
    expected_receiver_name: envNow.EXPECTED_RECEIVER_NAME || process.env.EXPECTED_RECEIVER_NAME || '',
    expected_receiver_acct: envNow.EXPECTED_RECEIVER_ACCT || process.env.EXPECTED_RECEIVER_ACCT || '',
    slipok_configured: Boolean((envNow.SLIPOK_API_KEY || process.env.SLIPOK_API_KEY) && (envNow.SLIPOK_BRANCH_ID || process.env.SLIPOK_BRANCH_ID)),
    easyslip_configured: Boolean(envNow.EASYSLIP_API_KEY || process.env.EASYSLIP_API_KEY),
    thunder_configured: Boolean(envNow.THUNDER_API_KEY || process.env.THUNDER_API_KEY),
    admin_pin_configured: Boolean(getAdminPin()),
    bank_api_configured: Boolean(
      ((envNow.SLIPOK_API_KEY || process.env.SLIPOK_API_KEY) && (envNow.SLIPOK_BRANCH_ID || process.env.SLIPOK_BRANCH_ID)) ||
      envNow.EASYSLIP_API_KEY || process.env.EASYSLIP_API_KEY ||
      envNow.THUNDER_API_KEY || process.env.THUNDER_API_KEY
    )
  };
}

function ensureBackupsDir() {
  fs.mkdirSync(BACKUPS_DIR, { recursive: true });
}

function defaultBuddhistYear() {
  return new Date().getFullYear() + 543;
}

function formatControlNo(seq, year) {
  const s = Math.max(0, Math.floor(Number(seq) || 0));
  const y = Number(year) || defaultBuddhistYear();
  return `${String(s).padStart(3, '0')}/${y}`;
}

function readCounterState() {
  ensureBackupsDir();
  const yr = defaultBuddhistYear();
  let st = { seq: 0, year: yr, ttl_days: BACKUP_TTL_DAYS };
  try {
    if (fs.existsSync(BACKUP_COUNTER_FILE)) {
      const raw = JSON.parse(fs.readFileSync(BACKUP_COUNTER_FILE, 'utf8'));
      st.seq = Math.max(0, Math.floor(Number(raw.seq) || 0));
      st.year = Number(raw.year) || yr;
    } else {
      fs.writeFileSync(BACKUP_COUNTER_FILE, JSON.stringify(st, null, 2), 'utf8');
    }
  } catch (_) { }
  st.control_no = formatControlNo(st.seq, st.year);
  st.ttl_days = BACKUP_TTL_DAYS;
  return st;
}

function writeCounterState(seq, year) {
  ensureBackupsDir();
  const st = {
    seq: Math.max(0, Math.floor(Number(seq) || 0)),
    year: Number(year) || defaultBuddhistYear(),
    ttl_days: BACKUP_TTL_DAYS,
    updated_at: new Date().toISOString()
  };
  fs.writeFileSync(BACKUP_COUNTER_FILE, JSON.stringify(st, null, 2), 'utf8');
  st.control_no = formatControlNo(st.seq, st.year);
  return st;
}

function stepCounterState(action, explicitSeq) {
  const cur = readCounterState();
  let nextSeq = cur.seq;
  if (action === 'inc') nextSeq = cur.seq + 1;
  else if (action === 'dec') nextSeq = Math.max(0, cur.seq - 1);
  else if (action === 'reset') nextSeq = 0;
  else if (action === 'set') nextSeq = Math.max(0, Math.floor(Number(explicitSeq) || 0));
  return writeCounterState(nextSeq, cur.year);
}

function copyDirRecursiveSync(src, dst) {
  if (!fs.existsSync(src)) return;
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, entry.name);
    const d = path.join(dst, entry.name);
    if (entry.isDirectory()) copyDirRecursiveSync(s, d);
    else fs.copyFileSync(s, d);
  }
}

function getDirSizeBytes(dirPath) {
  let total = 0;
  if (!fs.existsSync(dirPath)) return 0;
  for (const entry of fs.readdirSync(dirPath, { withFileTypes: true })) {
    const full = path.join(dirPath, entry.name);
    try {
      if (entry.isDirectory()) total += getDirSizeBytes(full);
      else total += fs.statSync(full).size;
    } catch (_) { }
  }
  return total;
}

function cleanupExpiredBackups() {
  try {
    if (!fs.existsSync(BACKUPS_DIR)) return;
    const now = Date.now();
    for (const entry of fs.readdirSync(BACKUPS_DIR, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const dirPath = path.join(BACKUPS_DIR, entry.name);
      const metaPath = path.join(dirPath, 'backup_meta.json');
      try {
        let expired = false;
        if (fs.existsSync(metaPath)) {
          const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
          if (meta.expires_at_ms && now > Number(meta.expires_at_ms)) expired = true;
        } else {
          const st = fs.statSync(dirPath);
          if (now - st.mtimeMs > BACKUP_TTL_MS) expired = true;
        }
        if (expired) {
          fs.rmSync(dirPath, { recursive: true, force: true });
        }
      } catch (e) {
        console.warn('[Backup Cleanup] dir warn:', e.message);
      }
    }
  } catch (e) {
    console.warn('[Backup Cleanup] warn:', e.message);
  }
}

function saveCaseBackupSnapshot(caseDir, cid, controlNo, statusTag, extraMeta = {}) {
  try {
    ensureBackupsDir();
    cleanupExpiredBackups();
    // Reuse existing backup entry for the same live cid so processing -> PDF updates the same customer record cleanly
    let existingId = null;
    for (const entry of fs.readdirSync(BACKUPS_DIR, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const mp = path.join(BACKUPS_DIR, entry.name, 'backup_meta.json');
      if (fs.existsSync(mp)) {
        try {
          const m = JSON.parse(fs.readFileSync(mp, 'utf8'));
          if (m.source_cid === cid) { existingId = entry.name; break; }
        } catch (_) { }
      }
    }
    const cleanCtrl = String(controlNo || '000/2569').replace(/[^A-Za-z0-9_-]+/g, '_');
    const targetId = safeCaseId(`${cleanCtrl}_${cid.slice(-6)}`);
    const targetDir = path.join(BACKUPS_DIR, targetId);
    if (existingId && existingId !== targetId) {
      fs.rmSync(path.join(BACKUPS_DIR, existingId), { recursive: true, force: true });
    }
    fs.mkdirSync(targetDir, { recursive: true });

    const filesToCopy = [
      'processed_pipeline.json',
      'intake_manifest.json',
      'LAWYER_CASE_MINDMAP.html',
      'court_dossier.html',
      'job_spec.json',
      'contract_targets.json'
    ];
    for (const fn of filesToCopy) {
      const src = path.join(caseDir, fn);
      if (fs.existsSync(src)) fs.copyFileSync(src, path.join(targetDir, fn));
    }
    const dirsToCopy = ['knowledge', 'raw', 'slips', 'dicut_pages', 'a4_webp'];
    for (const dn of dirsToCopy) {
      const srcDir = path.join(caseDir, dn);
      if (fs.existsSync(srcDir)) copyDirRecursiveSync(srcDir, path.join(targetDir, dn));
    }

    let proc = {};
    let jobSpec = {};
    try {
      const pFile = path.join(targetDir, 'processed_pipeline.json');
      if (fs.existsSync(pFile)) proc = JSON.parse(fs.readFileSync(pFile, 'utf8'));
    } catch (_) { }
    try {
      const jsFile = path.join(targetDir, 'job_spec.json');
      if (fs.existsSync(jsFile)) jobSpec = JSON.parse(fs.readFileSync(jsFile, 'utf8'));
      else if (proc.job_spec) jobSpec = proc.job_spec;
    } catch (_) { }

    const rawPw = String(extraMeta.lock_password || jobSpec.lock_password || '').trim();
    const nowMs = Date.now();
    const meta = {
      backup_id: targetId,
      source_cid: cid,
      control_no: controlNo || jobSpec.control_no || proc.case_no || '000/2569',
      control_no_assigned: Boolean(extraMeta.control_no_assigned || proc.control_no_assigned || jobSpec.control_no_assigned),
      customer_key: extraMeta.customer_key || jobSpec.customer_key || '',
      contract_id: extraMeta.contract_id || jobSpec.contract_id || '',
      queue_no: extraMeta.queue_no || jobSpec.queue_no || '',
      client_email: extraMeta.client_email || jobSpec.client_email || '',
      client_phone: extraMeta.client_phone || jobSpec.client_phone || '',
      package_id: extraMeta.package_id || jobSpec.package_id || '',
      package_name: extraMeta.package_name || jobSpec.package_name || '',
      spec_id: extraMeta.spec_id || jobSpec.spec_id || '',
      has_lock_password: Boolean(rawPw || jobSpec.has_lock_password),
      lock_password: rawPw,
      job_spec: safeJobSpecPublicView(jobSpec),
      status_tag: statusTag || 'PROCESSED_READY',
      created_at_ms: nowMs,
      created_at: new Date(nowMs).toISOString(),
      expires_at_ms: nowMs + BACKUP_TTL_MS,
      expires_at: new Date(nowMs + BACKUP_TTL_MS).toISOString(),
      plaintiff_name: (jobSpec && jobSpec.client_name) || proc.plaintiff_name || 'ผู้เสียหาย',
      defendant_name: proc.defendant_name || (proc.recipients && proc.recipients[0] && proc.recipients[0].name) || (jobSpec.target_persons && jobSpec.target_persons[0] && jobSpec.target_persons[0].name) || 'รอระบุคู่กรณี',
      tx_count: (proc.transactions || []).length,
      total_files: (proc.metrics && proc.metrics.total_files) || (proc.records || []).length || 0,
      dicut_pages: (proc.metrics && proc.metrics.dicut_pages) || (proc.dicut_pages || []).length || 0,
      net_verified_thb: (proc.metrics && proc.metrics.net_verified_thb) || 0,
      has_md: fs.existsSync(path.join(targetDir, 'knowledge', 'case_knowledge_markitdown.md')),
      has_json: fs.existsSync(path.join(targetDir, 'knowledge', 'legal_triggers.json')),
      pdf_filename: extraMeta.pdf_filename || '',
      bundle_zip_filename: extraMeta.bundle_zip_filename || '',
      size_kb: Math.round(getDirSizeBytes(targetDir) / 102.4) / 10
    };
    fs.writeFileSync(path.join(targetDir, 'backup_meta.json'), JSON.stringify(meta, null, 2), 'utf8');
    if (meta.contract_id && statusTag === 'PROCESSED_READY') {
      const cmp = path.join(CONTRACTS_DIR, safeCaseId(meta.contract_id), 'contract_meta.json');
      if (fs.existsSync(cmp)) {
        try {
          const cm = JSON.parse(fs.readFileSync(cmp, 'utf8'));
          cm.pipeline_ready = true;
          cm.backup_id = targetId;
          writeJsonAtomic(cmp, cm);
        } catch (_) { }
      }
    }
    return meta;
  } catch (e) {
    console.warn('[Backup Save] warn:', e.message);
    return null;
  }
}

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
cleanupExpiredBackups();
setInterval(() => { cleanupExpiredLiveCases(); cleanupExpiredBackups(); }, 30 * 60 * 1000).unref();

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
        const specFile = path.join(caseDir, 'job_spec.json');
        let existingSpec = null;
        if (fs.existsSync(specFile)) {
          try { existingSpec = JSON.parse(fs.readFileSync(specFile, 'utf8')); } catch (_) { }
        }
        const mergedSpec = payload.job_spec ? { ...(existingSpec || {}), ...payload.job_spec } : existingSpec;
        if (mergedSpec && !mergedSpec.lock_password) {
          const recoveredPw = resolveServerContractPassword(caseDir, mergedSpec);
          if (recoveredPw) {
            mergedSpec.lock_password = recoveredPw;
            mergedSpec.has_lock_password = true;
          }
        }
        if (mergedSpec) {
          payload.job_spec = mergedSpec;
          fs.writeFileSync(specFile, JSON.stringify(mergedSpec, null, 2), 'utf8');
        }
        fs.writeFileSync(payloadFile, JSON.stringify(payload, null, 2), 'utf8');
        const out = await runPythonFlow('lock_and_process', caseDir, ['--payload-file', payloadFile]);
        out.caseId = cid;
        const backupMeta = saveCaseBackupSnapshot(caseDir, cid, payload.case_no || out.case_no, 'PROCESSED_READY', {
          control_no_assigned: Boolean(payload.control_no_assigned || out.control_no_assigned)
        });
        if (backupMeta) {
          out.backup_id = backupMeta.backup_id;
          out.control_no = backupMeta.control_no;
        }
        if (out.job_spec) out.job_spec = safeJobSpecPublicView(out.job_spec);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(out));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  function resolveServerContractPassword(caseDir, specObj) {
    if (specObj && specObj.lock_password) return String(specObj.lock_password).trim();
    try {
      const sp = path.join(caseDir, 'job_spec.json');
      if (fs.existsSync(sp)) {
        const s = JSON.parse(fs.readFileSync(sp, 'utf8'));
        if (s && s.lock_password) return String(s.lock_password).trim();
      }
    } catch (_) { }
    try {
      const bp = path.join(caseDir, 'backup_meta.json');
      if (fs.existsSync(bp)) {
        const b = JSON.parse(fs.readFileSync(bp, 'utf8'));
        if (b && b.lock_password) return String(b.lock_password).trim();
      }
    } catch (_) { }
    const cidRef = (specObj && specObj.contract_id) || '';
    if (cidRef) {
      try {
        const cmp = path.join(CONTRACTS_DIR, safeCaseId(cidRef), 'contract_meta.json');
        if (fs.existsSync(cmp)) {
          const cm = JSON.parse(fs.readFileSync(cmp, 'utf8'));
          if (cm && cm.lock_password) return String(cm.lock_password).trim();
          if (cm && cm.job_spec && cm.job_spec.lock_password) return String(cm.job_spec.lock_password).trim();
        }
      } catch (_) { }
    }
    return '';
  }

  async function executePdfExportForCase(caseDir, cid, payload = {}) {
    const procJsonPath = path.join(caseDir, 'processed_pipeline.json');
    const specJsonPath = path.join(caseDir, 'job_spec.json');
    let pObj = null;
    if (fs.existsSync(procJsonPath)) {
      try { pObj = JSON.parse(fs.readFileSync(procJsonPath, 'utf8')); } catch (_) { }
    }
    let specObj = fs.existsSync(specJsonPath)
      ? (() => { try { return JSON.parse(fs.readFileSync(specJsonPath, 'utf8')); } catch (_) { return null; } })()
      : null;
    if (!specObj && payload.job_spec) specObj = payload.job_spec;
    else if (specObj && payload.job_spec) specObj = { ...specObj, ...payload.job_spec, lock_password: specObj.lock_password || payload.job_spec.lock_password || '' };
    if (!specObj && pObj && pObj.job_spec) specObj = pObj.job_spec;

    const alreadyAssigned = Boolean(
      (pObj && pObj.control_no_assigned) ||
      (specObj && specObj.control_no_assigned) ||
      payload.control_no_assigned
    );
    const assignedNo = String((specObj && specObj.control_no) || (pObj && pObj.case_no) || payload.case_no || '').trim();
    const isValidCtrl = /^\d{3,}\/\d{4}$/.test(assignedNo);

    let activeCounter = readCounterState();
    let officialControlNo;
    if (alreadyAssigned && isValidCtrl) {
      // Contract already received its official control_no upon owner acceptance — keep the exact same number!
      officialControlNo = assignedNo;
    } else if (payload.autoIncrementCounter === false && isValidCtrl) {
      officialControlNo = assignedNo;
    } else {
      activeCounter = stepCounterState('inc');
      officialControlNo = activeCounter.control_no;
    }

    const effectivePw = String(payload.password || resolveServerContractPassword(caseDir, specObj) || '').trim();
    const exportPayload = {
      ...payload,
      case_no: officialControlNo,
      password: effectivePw,
      job_spec: specObj || null
    };

    if (pObj) {
      pObj.case_no = officialControlNo;
      pObj.control_no_assigned = true;
      if (specObj) pObj.job_spec = specObj;
      fs.writeFileSync(procJsonPath, JSON.stringify(pObj, null, 2), 'utf8');
    }
    if (specObj && typeof specObj === 'object') {
      specObj.control_no = officialControlNo;
      specObj.control_no_assigned = true;
      fs.writeFileSync(specJsonPath, JSON.stringify(specObj, null, 2), 'utf8');
    }

    const payloadFile = path.join(caseDir, 'export_payload.json');
    fs.writeFileSync(payloadFile, JSON.stringify(exportPayload, null, 2), 'utf8');
    const out = await runPythonFlow('export_pdf', caseDir, ['--payload-file', payloadFile]);
    out.caseId = cid;
    out.counter = activeCounter;
    out.control_no = officialControlNo;
    out.control_no_assigned = true;

    const backupMeta = saveCaseBackupSnapshot(caseDir, cid, officialControlNo, 'PDF_EXPORTED', {
      pdf_filename: out.pdf_filename,
      bundle_zip_filename: out.bundle_zip_filename,
      lock_password: effectivePw,
      control_no_assigned: true,
      customer_key: (specObj && specObj.customer_key) || '',
      client_email: (specObj && specObj.client_email) || '',
      client_phone: (specObj && specObj.client_phone) || '',
      contract_id: (specObj && specObj.contract_id) || '',
      queue_no: (specObj && specObj.queue_no) || '',
      package_id: (specObj && specObj.package_id) || '',
      package_name: (specObj && specObj.package_name) || '',
      spec_id: (specObj && specObj.spec_id) || ''
    });
    if (backupMeta) out.backup_id = backupMeta.backup_id;

    const linkedContractId = (specObj && specObj.contract_id) || (backupMeta && backupMeta.contract_id) || '';
    if (linkedContractId) {
      const cmp = path.join(CONTRACTS_DIR, safeCaseId(linkedContractId), 'contract_meta.json');
      if (fs.existsSync(cmp)) {
        try {
          const cm = JSON.parse(fs.readFileSync(cmp, 'utf8'));
          cm.control_no = officialControlNo;
          cm.control_no_assigned = true;
          cm.status = 'PDF_EXPORTED';
          cm.pdf_exported_at = new Date().toISOString();
          cm.pdf_filename = out.pdf_filename;
          cm.bundle_zip_filename = out.bundle_zip_filename || '';
          if (backupMeta) cm.backup_id = backupMeta.backup_id;
          writeJsonAtomic(cmp, cm);
        } catch (_) { }
      }
    }

    out.download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.pdf_filename)}`;
    if (out.bundle_zip_filename) {
      out.bundle_download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.bundle_zip_filename)}`;
    }
    if (out.mindmap_filename) {
      out.mindmap_download_url = `/api/flow/download?caseId=${encodeURIComponent(cid)}&file=${encodeURIComponent(out.mindmap_filename)}`;
    }
    return out;
  }

  if (reqPath === '/api/flow/export-pdf' && req.method === 'POST') {
    (async () => {
      try {
        const payload = await readJsonBody(req);
        const cid = safeCaseId(payload.caseId || payload.case_no);
        const caseDir = path.join(LIVE_CASES_DIR, cid);
        const out = await executePdfExportForCase(caseDir, cid, payload);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(out));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  // =========================================================================
  // API ROUTES: /api/backup/* (Control Counter + 30-Day Customer MarkItDown/JSON Vault)
  // =========================================================================
  if (reqPath === '/api/backup/counter' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify(readCounterState()));
    return;
  }

  if (reqPath === '/api/backup/counter' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const st = stepCounterState(body.action || 'set', body.seq);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(st));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/backup/list' && req.method === 'GET') {
    cleanupExpiredBackups();
    ensureBackupsDir();
    const now = Date.now();
    const list = [];
    for (const entry of fs.readdirSync(BACKUPS_DIR, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const mp = path.join(BACKUPS_DIR, entry.name, 'backup_meta.json');
      if (!fs.existsSync(mp)) continue;
      try {
        const m = JSON.parse(fs.readFileSync(mp, 'utf8'));
        m.days_left = Math.max(0, Math.ceil(((m.expires_at_ms || (now + BACKUP_TTL_MS)) - now) / (24 * 60 * 60 * 1000)));
        const hasPw = Boolean(m.has_lock_password || (m.lock_password && String(m.lock_password).length > 0));
        delete m.lock_password;
        m.has_lock_password = hasPw;
        list.push(m);
      } catch (_) { }
    }
    list.sort((a, b) => (b.created_at_ms || 0) - (a.created_at_ms || 0));
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ ok: true, counter: readCounterState(), backups: list }));
    return;
  }

  if (reqPath === '/api/backup/detail' && req.method === 'GET') {
    const parsedUrl = new URL(req.url, `http://${req.headers.host}`);
    const id = safeCaseId(parsedUrl.searchParams.get('id'));
    const bDir = path.join(BACKUPS_DIR, id);
    if (!fs.existsSync(bDir)) {
      res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ error: 'BACKUP_NOT_FOUND' }));
      return;
    }
    const readSafe = (p, isJson = false) => {
      try {
        if (!fs.existsSync(p)) return isJson ? null : '';
        const txt = fs.readFileSync(p, 'utf8');
        return isJson ? JSON.parse(txt) : txt;
      } catch (_) { return isJson ? null : ''; }
    };
    const safeMeta = readSafe(path.join(bDir, 'backup_meta.json'), true);
    if (safeMeta) {
      safeMeta.has_lock_password = Boolean(safeMeta.has_lock_password || safeMeta.lock_password);
      delete safeMeta.lock_password;
    }
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({
      ok: true,
      meta: safeMeta,
      markitdown_text: readSafe(path.join(bDir, 'knowledge', 'case_knowledge_markitdown.md'), false),
      legal_triggers: readSafe(path.join(bDir, 'knowledge', 'legal_triggers.json'), true),
      processed: readSafe(path.join(bDir, 'processed_pipeline.json'), true)
    }));
    return;
  }

  if (reqPath === '/api/backup/restore' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const id = safeCaseId(body.id);
        const bDir = path.join(BACKUPS_DIR, id);
        if (!fs.existsSync(bDir)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ status: 'ERROR', error: 'BACKUP_NOT_FOUND' }));
          return;
        }
        const metaPath = path.join(bDir, 'backup_meta.json');
        const meta = fs.existsSync(metaPath) ? JSON.parse(fs.readFileSync(metaPath, 'utf8')) : {};
        const restoredCid = safeCaseId(`RESTORE_${id}_${Date.now().toString().slice(-5)}`);
        const dstDir = path.join(LIVE_CASES_DIR, restoredCid);
        copyDirRecursiveSync(bDir, dstDir);
        const procPath = path.join(dstDir, 'processed_pipeline.json');
        const intakePath = path.join(dstDir, 'intake_manifest.json');
        const processed = fs.existsSync(procPath) ? JSON.parse(fs.readFileSync(procPath, 'utf8')) : null;
        const intake = fs.existsSync(intakePath) ? JSON.parse(fs.readFileSync(intakePath, 'utf8')) : null;
        if (processed) {
          processed.caseId = restoredCid;
          processed.restored_from_backup = id;
          if (processed.job_spec) processed.job_spec = safeJobSpecPublicView(processed.job_spec);
        }
        const safeMeta = { ...meta };
        const metaHasPw = Boolean(safeMeta.has_lock_password || (safeMeta.lock_password && String(safeMeta.lock_password).length > 0));
        delete safeMeta.lock_password;
        safeMeta.has_lock_password = metaHasPw;
        if (safeMeta.job_spec) safeMeta.job_spec = safeJobSpecPublicView(safeMeta.job_spec);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({
          ok: true,
          caseId: restoredCid,
          backup_id: id,
          control_no: meta.control_no || (processed && processed.case_no) || '000/2569',
          meta: safeMeta,
          processed,
          intake
        }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ status: 'ERROR', error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/backup/export-pdf' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const id = safeCaseId(body.id || body.backup_id);
        const bDir = path.join(BACKUPS_DIR, id);
        if (!fs.existsSync(bDir)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'BACKUP_NOT_FOUND' }));
          return;
        }
        const metaPath = path.join(bDir, 'backup_meta.json');
        const meta = fs.existsSync(metaPath) ? JSON.parse(fs.readFileSync(metaPath, 'utf8')) : {};
        const targetCid = safeCaseId(meta.source_cid || `BK_${id}`);
        const caseDir = path.join(LIVE_CASES_DIR, targetCid);
        copyDirRecursiveSync(bDir, caseDir);
        const out = await executePdfExportForCase(caseDir, targetCid, {
          case_no: meta.control_no || '000/2569',
          control_no_assigned: Boolean(meta.control_no_assigned),
          selected_law_ids: Array.isArray(body.selected_law_ids) ? body.selected_law_ids : [],
          password: String(body.password || meta.lock_password || '').trim(),
          autoIncrementCounter: !Boolean(meta.control_no_assigned)
        });
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, ...out }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/backup/delete' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const id = safeCaseId(body.id);
        const bDir = path.join(BACKUPS_DIR, id);
        if (bDir.startsWith(BACKUPS_DIR) && fs.existsSync(bDir)) {
          fs.rmSync(bDir, { recursive: true, force: true });
        }
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, id }));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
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
  // CLIENT SERVICE CONTRACT PORTAL (/contract) + SLIP VERIFY + GMAIL ALERT
  // =========================================================================
  if ((reqPath === '/contract' || reqPath === '/contract/') && req.method === 'GET') {
    const cPath = path.join(__dirname, 'contract.html');
    if (fs.existsSync(cPath)) {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      fs.createReadStream(cPath).pipe(res);
      return;
    }
  }

  if (reqPath === '/api/contract/config' && req.method === 'GET') {
    const cfg = readIntegrationConfigSnapshot();
    const cur = readCounterState();
    const nextControlNo = formatControlNo(cur.seq + 1, cur.year);
    const allContracts = listAllContracts();
    const pendingCount = allContracts.filter(x => x.status === 'PENDING_OWNER_REVIEW').length;
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({
      ok: true,
      next_control_no: nextControlNo,
      pending_queue_count: pendingCount,
      expected_bank_name: cfg.expected_bank_name,
      expected_receiver_name: cfg.expected_receiver_name,
      expected_receiver_acct: cfg.expected_receiver_acct,
      bank_api_configured: cfg.bank_api_configured,
      gmail_configured: cfg.gmail_configured
    }));
    return;
  }

  if (reqPath === '/api/contract/status' && req.method === 'GET') {
    const statusUrl = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const qId = String(statusUrl.searchParams.get('id') || '').trim();
    if (!qId) {
      res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ ok: false, error: 'MISSING_ID' }));
      return;
    }
    const all = listAllContracts();
    const match = all.find(c =>
      String(c.contract_id || '').toLowerCase() === qId.toLowerCase() ||
      String(c.queue_no || '').toLowerCase() === qId.toLowerCase() ||
      String(c.control_no || '').toLowerCase() === qId.toLowerCase() ||
      String(c.customer_key || '').toLowerCase() === qId.toLowerCase()
    );
    if (!match) {
      res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ ok: false, error: 'NOT_FOUND' }));
      return;
    }
    const pendingAhead = all.filter(c =>
      c.status === 'PENDING_OWNER_REVIEW' &&
      Number(c.queue_seq || 0) > 0 &&
      Number(c.queue_seq || 0) < Number(match.queue_seq || Number.MAX_SAFE_INTEGER)
    ).length;
    const sv = match.slip_verification || {};
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({
      ok: true,
      contract_id: match.contract_id,
      queue_no: match.queue_no || '-',
      control_no: match.control_no || 'รอออกเลขเมื่อกดรับงาน',
      customer_key: match.customer_key || '',
      customer_key_pattern: match.customer_key_pattern || (match.job_spec && match.job_spec.customer_key_pattern) || '',
      status: match.status || 'PENDING_OWNER_REVIEW',
      ahead_count: pendingAhead,
      package_name: match.package_name || '-',
      contract_fee: match.contract_fee || 0,
      rush_48h: Boolean(match.rush_48h),
      sla_started: Boolean(match.sla_started),
      submitted_date_th: match.submitted_date_th || '-',
      accepted_at_th: match.accepted_at_th || null,
      due_date_th: match.due_date_th || '-',
      slip_status_text: sv.passed ? `${sv.mode || 'QR PASS'} (${sv.ref_id || '-'})` : 'รอตรวจสอบ'
    }));
    return;
  }

  if (reqPath === '/api/contract/verify-customer-key' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const result = verifyCustomerKeyAccess({
          customer_key: body.customer_key,
          client_email: body.client_email,
          client_phone: body.client_phone
        });
        res.writeHead(result.ok ? 200 : 400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(result));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message, error_detail: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/contract/slip-image' && req.method === 'GET') {
    const slipUrl = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const cid = safeCaseId(slipUrl.searchParams.get('id') || '');
    const mp = path.join(CONTRACTS_DIR, cid, 'contract_meta.json');
    if (!fs.existsSync(mp)) {
      res.writeHead(404);
      res.end('NOT_FOUND');
      return;
    }
    try {
      const meta = JSON.parse(fs.readFileSync(mp, 'utf8'));
      const slipFile = path.join(CONTRACTS_DIR, cid, 'slip', path.basename(meta.slip_filename || ''));
      if (!fs.existsSync(slipFile)) {
        res.writeHead(404);
        res.end('SLIP_NOT_FOUND');
        return;
      }
      const ext = path.extname(slipFile).toLowerCase();
      const mime = ext === '.png' ? 'image/png' : ext === '.webp' ? 'image/webp' : 'image/jpeg';
      res.writeHead(200, { 'Content-Type': mime });
      fs.createReadStream(slipFile).pipe(res);
    } catch (_) {
      res.writeHead(500);
      res.end('ERROR');
    }
    return;
  }

  if (reqPath === '/api/contract/verify-slip' && req.method === 'POST') {
    (async () => {
      let tmpSlipPath = null;
      try {
        ensureContractsDir();
        const body = await readJsonBody(req);
        const safeSlip = path.basename(String(body.slip_name || 'slip.jpg')).replace(/[<>:"/\\|?*]+/g, '_');
        const b64 = String(body.slip_dataUrl || '').replace(/^data:[^;]+;base64,/, '');
        if (!b64) throw new Error('EMPTY_SLIP_IMAGE');
        const tmpDir = path.join(CONTRACTS_DIR, '.tmp_verify');
        fs.mkdirSync(tmpDir, { recursive: true });
        tmpSlipPath = path.join(tmpDir, `${Date.now()}_${safeSlip}`);
        fs.writeFileSync(tmpSlipPath, Buffer.from(b64, 'base64'));
        const resJson = await runPythonContractMailer('verify_slip', [
          '--slip-path', tmpSlipPath,
          '--expected-amount', String(Number(body.expected_amount || 0)),
          '--ledger-path', SLIP_LEDGER_FILE
        ]);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(resJson));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ passed: false, reasons: [err.message] }));
      } finally {
        if (tmpSlipPath) try { fs.unlinkSync(tmpSlipPath); } catch (_) { }
      }
    })();
    return;
  }

  if (reqPath === '/api/contract/scan-receivers' && req.method === 'POST') {
    (async () => {
      let tmpScanDir = null;
      try {
        ensureContractsDir();
        const body = await readJsonBody(req);
        const files = Array.isArray(body.files) ? body.files : [];
        tmpScanDir = path.join(CONTRACTS_DIR, `.tmp_scan_${Date.now()}_${Math.random().toString(16).slice(2, 6)}`);
        fs.mkdirSync(tmpScanDir, { recursive: true });
        for (const f of files.slice(0, 25)) {
          const fn = path.basename(String((f && f.name) || 'file.png')).replace(/[<>:"/\\|?*]+/g, '_');
          const fb64 = String((f && f.dataUrl) || '').replace(/^data:[^;]+;base64,/, '');
          if (fb64) fs.writeFileSync(path.join(tmpScanDir, fn), Buffer.from(fb64, 'base64'));
        }
        const args = ['--evidence-dir', tmpScanDir];
        if (Array.isArray(body.target_names) && body.target_names.length > 0) {
          args.push('--targets-json', JSON.stringify(body.target_names));
        }
        const scanRes = await runPythonContractMailer('scan_receivers', args);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(scanRes));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, receivers: [], error: err.message }));
      } finally {
        if (tmpScanDir) try { fs.rmSync(tmpScanDir, { recursive: true, force: true }); } catch (_) { }
      }
    })();
    return;
  }

  if (reqPath === '/api/contract/submit' && req.method === 'POST') {
    withContractQueueLock(async () => {
      try {
        ensureContractsDir();
        const body = await readJsonBody(req);
        const cons = body.consents || {};
        if (!cons.clause_1_single_source_sha256 || !cons.clause_2_electronic_tool_only || !cons.clause_3_analysis_and_7_days) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'CONSENT_INCOMPLETE', error_detail: 'ต้องติ๊กยอมรับเงื่อนไขท้ายสัญญาครบทั้ง 3 ข้อ' }));
          return;
        }
        const rawLockPw = String(body.lock_password || '').trim();
        if (rawLockPw && !/^[A-Za-z0-9]+$/.test(rawLockPw)) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'INVALID_LOCK_PASSWORD', error_detail: 'รหัสผ่านล็อคไฟล์อนุญาตเฉพาะตัวเลขและภาษาอังกฤษเท่านั้น' }));
          return;
        }
        const stripThaiTitleTokens = (s) => {
          let cleaned = String(s || '').trim()
            .replace(/^(?:นางสาว|น\.ส\.|นาง|นาย|ด\.ช\.|ด\.ญ\.|mr\.?|mrs\.?|ms\.?)\s*/i, '')
            .replace(/[\[\]()|,:;'"“”]+/g, ' ');
          return cleaned.split(/\s+/).filter(Boolean);
        };
        const rawTargets = Array.isArray(body.target_persons) ? body.target_persons : [];
        const targetPersons = rawTargets
          .map(t => ({
            name: String((t && t.name) || '').trim(),
            role: String((t && t.role) || 'auto').trim() || 'auto',
            role_label: String((t && t.role_label) || 'ให้ระบบวิเคราะห์อัตโนมัติ').trim()
          }))
          .filter(t => t.name.length > 0);
        if (targetPersons.length === 0) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'NO_TARGET_PERSON', error_detail: 'กรุณาระบุชื่อ–นามสกุลบุคคลเป้าหมายอย่างน้อย 1 คน (ให้ตรงกับผู้รับโอนในสลิป)' }));
          return;
        }
        const incompleteTarget = targetPersons.find(t => stripThaiTitleTokens(t.name).length < 2);
        if (incompleteTarget) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            ok: false,
            error: 'INCOMPLETE_TARGET_FULLNAME',
            error_detail: `กรุณากรอกทั้ง "ชื่อ และ นามสกุล" ของบุคคลเป้าหมาย ("${incompleteTarget.name}" ยังไม่ครบชื่อ–นามสกุล)`
          }));
          return;
        }
        const isBkUpdate = Boolean(body.is_backup_update);
        let verifiedExisting = null;
        if (isBkUpdate) {
          verifiedExisting = verifyCustomerKeyAccess({
            customer_key: body.existing_customer_key || body.existing_control_no,
            client_email: body.client_email,
            client_phone: body.client_phone
          });
          if (!verifiedExisting.ok) {
            res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({
              ok: false,
              error: verifiedExisting.error || 'CUSTOMER_KEY_INVALID',
              error_detail: verifiedExisting.error_detail || 'รหัสลูกค้า 30 วันไม่ถูกต้องหรือไม่ได้เป็นเจ้าของเคสเดิม'
            }));
            return;
          }
        }
        const pkgIdNorm = String((verifiedExisting && verifiedExisting.package_id) || body.package_id || 'standard');
        const pkgNameNorm = String((verifiedExisting && verifiedExisting.package_name) || body.package_name || 'Standard (สำนวนมาตรฐาน)');
        const targetCap = pkgIdNorm === 'starter' ? 1 : pkgIdNorm === 'standard' ? 3 : Infinity;
        if (targetPersons.length > targetCap) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'TARGET_LIMIT_EXCEEDED', error_detail: `แพ็กเกจที่เลือกระบุบุคคลเป้าหมายได้สูงสุด ${targetCap} คน` }));
          return;
        }
        const evFiles = Array.isArray(body.evidence_files) ? body.evidence_files : [];
        if (evFiles.length === 0) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'NO_EVIDENCE_FILES', error_detail: 'กรุณาแนบไฟล์หลักฐานอย่างน้อย 1 ไฟล์' }));
          return;
        }

        const contractId = `CTR_${Date.now()}_${Math.random().toString(16).slice(2, 6)}`;
        const contractDir = path.join(CONTRACTS_DIR, contractId);
        const filesDir = path.join(contractDir, 'files');
        const slipDir = path.join(contractDir, 'slip');
        fs.mkdirSync(filesDir, { recursive: true });
        fs.mkdirSync(slipDir, { recursive: true });

        const safeSlip = path.basename(String(body.slip_name || 'slip.jpg')).replace(/[<>:"/\\|?*]+/g, '_');
        const slipB64 = String(body.slip_dataUrl || '').replace(/^data:[^;]+;base64,/, '');
        if (!slipB64) {
          fs.rmSync(contractDir, { recursive: true, force: true });
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'NO_SLIP', error_detail: 'กรุณาแนบภาพสลิปค่าสัญญาจ้าง' }));
          return;
        }
        const slipPath = path.join(slipDir, safeSlip);
        fs.writeFileSync(slipPath, Buffer.from(slipB64, 'base64'));

        // Save evidence files first so receiver matching runs BEFORE recording fee slip into slip_ledger.json
        const savedEvidence = [];
        for (const f of evFiles) {
          const fn = path.basename(String(f.name || 'file.dat')).replace(/[<>:"/\\|?*]+/g, '_');
          const fb64 = String(f.dataUrl || '').replace(/^data:[^;]+;base64,/, '');
          const fBuf = Buffer.from(fb64, 'base64');
          fs.writeFileSync(path.join(filesDir, fn), fBuf);
          const realSha = crypto.createHash('sha256').update(fBuf).digest('hex');
          savedEvidence.push({
            name: fn,
            size_kb: Math.round((fBuf.length / 1024) * 10) / 10,
            mime: f.mime || 'application/octet-stream',
            sha256: realSha
          });
        }

        const scanRes = await runPythonContractMailer('scan_receivers', [
          '--evidence-dir', filesDir,
          '--targets-json', JSON.stringify(targetPersons.map(t => t.name))
        ]);
        if (
          scanRes &&
          !scanRes.has_archive_or_pdf &&
          Array.isArray(scanRes.receivers) &&
          scanRes.receivers.length > 0 &&
          Array.isArray(scanRes.unmatched_targets) &&
          scanRes.unmatched_targets.length > 0
        ) {
          fs.rmSync(contractDir, { recursive: true, force: true });
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            ok: false,
            error: 'TARGET_SLIP_MISMATCH',
            error_detail: `ชื่อ–นามสกุลบุคคลเป้าหมาย (${scanRes.unmatched_targets.join(', ')}) ไม่ตรงกับชื่อผู้รับโอนในสลิปหลักฐานที่สแกนพบ (${scanRes.receivers.join(', ')})`,
            detected_receivers: scanRes.receivers,
            unmatched_targets: scanRes.unmatched_targets
          }));
          return;
        }

        // Verify fee slip and record in slip_ledger.json ONLY after all target & file checks pass!
        const fee = Number(body.contract_fee || 0);
        const slipRes = await runPythonContractMailer('verify_slip', [
          '--slip-path', slipPath,
          '--expected-amount', String(fee),
          '--ledger-path', SLIP_LEDGER_FILE,
          '--record',
          '--contract-id', contractId
        ]);
        if (!slipRes.passed) {
          fs.rmSync(contractDir, { recursive: true, force: true });
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            ok: false,
            error: 'SLIP_VERIFICATION_FAILED',
            error_detail: (slipRes.reasons || []).join(' | ') || 'สลิปไม่ผ่านการตรวจสอบ',
            slip_verification: slipRes
          }));
          return;
        }

        const qTicket = reserveNextQueueTicket();
        const now = new Date();
        const isRush48h = Boolean(body.rush_48h);
        const keyPattern = buildCustomerKeyPattern(pkgIdNorm, isBkUpdate, isRush48h);

        const contractMeta = {
          contract_id: contractId,
          queue_seq: qTicket.queue_seq,
          queue_no: qTicket.queue_no,
          control_no: `รอตรวจรับงาน (${qTicket.queue_no})`,
          customer_key: '',
          customer_key_pattern: keyPattern,
          client_name: String(body.client_name || '').trim(),
          client_phone: String(body.client_phone || '').trim(),
          client_email: String(body.client_email || '').trim(),
          lock_password: rawLockPw,
          evidence_kind: String(body.evidence_kind || 'แชทสนทนา + สลิปโอนเงิน'),
          package_id: pkgIdNorm,
          package_name: isBkUpdate ? `อัปเดตเคสเดิม 30 วัน (${pkgNameNorm})` : pkgNameNorm,
          package_deliverables: Array.isArray(body.package_deliverables) ? body.package_deliverables : [],
          rush_48h: isRush48h,
          is_backup_update: isBkUpdate,
          existing_control_no: (verifiedExisting && verifiedExisting.control_no) || String(body.existing_control_no || '').trim(),
          existing_customer_key: (verifiedExisting && verifiedExisting.customer_key) || '',
          existing_backup_id: (verifiedExisting && verifiedExisting.backup_id) || '',
          estimated_file_count: Number(body.estimated_file_count || evFiles.length || 0),
          fee_breakdown: String(body.fee_breakdown || '').trim(),
          contract_fee: fee,
          submitted_date: body.submitted_date || now.toISOString().slice(0, 10),
          due_date: null,
          submitted_date_th: now.toLocaleDateString('th-TH', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' น.',
          due_date_th: `เริ่มนับเมื่อผู้จัดทำตรวจสลิปตรงกันและกดรับงาน (${isRush48h ? 'ไม่เกิน 48 ชม.' : 'ไม่เกิน 7 วัน'})`,
          sla_started: false,
          accepted_at: null,
          accepted_at_th: null,
          client_signature: String(body.client_signature || '').trim(),
          target_persons: targetPersons,
          notes: String(body.notes || '').trim(),
          consents: cons,
          consent_timestamp: now.toISOString(),
          evidence_files: savedEvidence,
          slip_filename: safeSlip,
          slip_verification: slipRes,
          control_no_assigned: false,
          status: 'PENDING_OWNER_REVIEW'
        };
        contractMeta.job_spec = buildCanonicalJobSpec(contractMeta, body.job_spec);

        const metaFile = path.join(contractDir, 'contract_meta.json');
        const specFile = path.join(contractDir, 'job_spec.json');
        writeJsonAtomic(metaFile, contractMeta);
        writeJsonAtomic(specFile, contractMeta.job_spec);

        let emailRes = { email_sent: false, email_status: 'NOT_SENT' };
        try {
          emailRes = await runPythonContractMailer('send_email', [
            '--contract-dir', contractDir,
            '--meta-file', metaFile
          ]);
        } catch (eMail) {
          emailRes = { email_sent: false, email_status: 'ERROR', email_reason: eMail.message };
        }
        contractMeta.email_alert = emailRes;
        writeJsonAtomic(metaFile, contractMeta);

        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, contract: safeContractPublicView(contractMeta), email: emailRes }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    });
    return;
  }

  if (reqPath === '/api/contract/accept' && req.method === 'POST') {
    withContractQueueLock(async () => {
      try {
        const body = await readJsonBody(req);
        const contractId = safeCaseId(body.contract_id);
        const contractDir = path.join(CONTRACTS_DIR, contractId);
        const mp = path.join(contractDir, 'contract_meta.json');
        if (!fs.existsSync(mp)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'CONTRACT_NOT_FOUND' }));
          return;
        }
        const meta = JSON.parse(fs.readFileSync(mp, 'utf8'));
        if (meta.status === 'ACCEPTED_IN_PROGRESS' && meta.sla_started) {
          res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: true, contract: safeContractPublicView(meta), already_accepted: true }));
          return;
        }
        const now = new Date();
        const isRush = Boolean(meta.rush_48h);
        const due = new Date(now.getTime() + (isRush ? 2 : 7) * 24 * 60 * 60 * 1000);
        const counterRes = stepCounterState('inc');

        meta.control_no = counterRes.control_no;
        meta.control_no_assigned = true;
        meta.customer_key = generateCustomerKey(
          counterRes.seq,
          now,
          meta.package_id,
          Boolean(meta.is_backup_update),
          Boolean(meta.rush_48h)
        );
        meta.customer_key_expires_ms = now.getTime() + BACKUP_TTL_MS;
        meta.status = 'ACCEPTED_IN_PROGRESS';
        meta.sla_started = true;
        meta.accepted_at = now.toISOString();
        meta.accepted_at_th = now.toLocaleDateString('th-TH', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' น.';
        meta.due_date = due.toISOString().slice(0, 10);
        meta.due_date_th = due.toLocaleDateString('th-TH', { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) + ' น.';
        meta.job_spec = buildCanonicalJobSpec(meta, meta.job_spec);
        writeJsonAtomic(mp, meta);
        writeJsonAtomic(path.join(contractDir, 'job_spec.json'), meta.job_spec);

        let acceptEmail = { email_sent: false, email_status: 'NOT_SENT' };
        try {
          acceptEmail = await runPythonContractMailer('send_accept_email', [
            '--contract-dir', contractDir,
            '--meta-file', mp
          ]);
        } catch (eMail) {
          acceptEmail = { email_sent: false, email_status: 'ERROR', email_reason: eMail.message };
        }
        meta.accept_email_alert = acceptEmail;
        writeJsonAtomic(mp, meta);

        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, contract: safeContractPublicView(meta), accept_email: acceptEmail }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    });
    return;
  }

  if (reqPath === '/api/contract/reject' && req.method === 'POST') {
    withContractQueueLock(async () => {
      try {
        const body = await readJsonBody(req);
        const contractId = safeCaseId(body.contract_id);
        const contractDir = path.join(CONTRACTS_DIR, contractId);
        const mp = path.join(contractDir, 'contract_meta.json');
        if (!fs.existsSync(mp)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'CONTRACT_NOT_FOUND' }));
          return;
        }
        const meta = JSON.parse(fs.readFileSync(mp, 'utf8'));
        meta.status = 'REJECTED_SLIP_MISMATCH';
        meta.sla_started = false;
        meta.reject_reason = String(body.reason || 'สลิปหรือยอดเงินไม่ตรงกับรายการในบัญชีธนาคาร').trim();
        meta.rejected_at = new Date().toISOString();
        writeJsonAtomic(mp, meta);

        let rejectEmail = { email_sent: false, email_status: 'NOT_SENT' };
        try {
          rejectEmail = await runPythonContractMailer('send_reject_email', [
            '--contract-dir', contractDir,
            '--meta-file', mp
          ]);
        } catch (eMail) {
          rejectEmail = { email_sent: false, email_status: 'ERROR', email_reason: eMail.message };
        }
        meta.reject_email_alert = rejectEmail;
        writeJsonAtomic(mp, meta);

        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, contract: meta, reject_email: rejectEmail }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    });
    return;
  }

  if (reqPath === '/api/contract/list' && req.method === 'GET') {
    const list = listAllContracts().map(safeContractPublicView);
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ ok: true, contracts: list }));
    return;
  }

  if (reqPath === '/api/contract/reveal-password' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const contractId = safeCaseId(body.contract_id);
        const mp = path.join(CONTRACTS_DIR, contractId, 'contract_meta.json');
        if (!fs.existsSync(mp)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'CONTRACT_NOT_FOUND' }));
          return;
        }
        const expectedPin = getAdminPin();
        if (!expectedPin) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            ok: false,
            error: 'ADMIN_PIN_NOT_CONFIGURED',
            message: 'กรุณาตั้งค่า Admin PIN ในกล่อง ⚙️ ตั้งค่าด้านบนก่อน เพื่อปลดล็อคดูรหัสผ่านลูกค้า'
          }));
          return;
        }
        const pin = body.pin || req.headers['x-admin-pin'] || '';
        if (!verifyAdminPin(pin)) {
          res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'INVALID_ADMIN_PIN', message: 'รหัส Admin PIN ไม่ถูกต้อง' }));
          return;
        }
        const meta = JSON.parse(fs.readFileSync(mp, 'utf8'));
        const pw = String(meta.lock_password || (meta.job_spec && meta.job_spec.lock_password) || '').trim();
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, contract_id: contractId, has_lock_password: Boolean(pw), lock_password: pw }));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/contract/load-into-app' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const contractId = safeCaseId(body.contract_id);
        const contractDir = path.join(CONTRACTS_DIR, contractId);
        const mp = path.join(contractDir, 'contract_meta.json');
        if (!fs.existsSync(mp)) {
          res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({ ok: false, error: 'CONTRACT_NOT_FOUND' }));
          return;
        }
        const meta = JSON.parse(fs.readFileSync(mp, 'utf8'));
        if (!['ACCEPTED_IN_PROGRESS', 'PDF_EXPORTED'].includes(meta.status) || !meta.sla_started) {
          res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(JSON.stringify({
            ok: false,
            error: 'CONTRACT_NOT_ACCEPTED_YET',
            message: 'กรุณากด "✅ ยืนยันสลิปตรง & รับงาน" ก่อนโหลดใบสเป็คเข้าแอป'
          }));
          return;
        }
        const newCid = safeCaseId(`${meta.control_no || 'CTR'}_${Date.now().toString().slice(-6)}`);
        const caseDir = path.join(LIVE_CASES_DIR, newCid);
        const rawDir = path.join(caseDir, 'raw');
        fs.mkdirSync(rawDir, { recursive: true });
        const filesDir = path.join(contractDir, 'files');
        if (fs.existsSync(filesDir)) copyDirRecursiveSync(filesDir, rawDir);
        if (Array.isArray(meta.target_persons) && meta.target_persons.length > 0) {
          writeJsonAtomic(path.join(caseDir, 'contract_targets.json'), {
            contract_id: meta.contract_id,
            queue_no: meta.queue_no || '',
            target_persons: meta.target_persons
          });
        }
        const jobSpec = buildCanonicalJobSpec(meta, meta.job_spec);
        writeJsonAtomic(path.join(caseDir, 'job_spec.json'), jobSpec);
        meta.loaded_case_id = newCid;
        writeJsonAtomic(mp, meta);

        const intake = await runPythonFlow('intake_ocr', caseDir, ['--engine', 'auto']);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({
          ok: true,
          caseId: newCid,
          control_no: meta.control_no,
          control_no_assigned: Boolean(meta.control_no_assigned),
          contract: safeContractPublicView(meta),
          job_spec: safeJobSpecPublicView(jobSpec),
          intake
        }));
      } catch (err) {
        res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    })();
    return;
  }

  if (reqPath === '/api/settings/integrations' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ ok: true, ...readIntegrationConfigSnapshot() }));
    return;
  }

  if (reqPath === '/api/settings/integrations' && req.method === 'POST') {
    (async () => {
      try {
        const body = await readJsonBody(req);
        const allowed = [
          'GMAIL_USER', 'GMAIL_APP_PASSWORD', 'ALERT_TO_EMAIL',
          'EXPECTED_BANK_NAME', 'EXPECTED_RECEIVER_NAME', 'EXPECTED_RECEIVER_ACCT',
          'SLIPOK_API_KEY', 'SLIPOK_BRANCH_ID', 'EASYSLIP_API_KEY', 'THUNDER_API_KEY',
          'ADMIN_PIN'
        ];
        const updates = {};
        for (const k of allowed) {
          if (typeof body[k] === 'string' && body[k].trim() !== '') {
            if (k === 'ADMIN_PIN' && getAdminPin()) {
              const curPin = body.current_admin_pin || req.headers['x-admin-pin'] || '';
              if (!verifyAdminPin(curPin)) {
                res.writeHead(403, { 'Content-Type': 'application/json; charset=utf-8' });
                res.end(JSON.stringify({ ok: false, error: 'INVALID_ADMIN_PIN', message: 'กรุณายืนยันรหัส Admin PIN เดิมให้ถูกต้องก่อนเปลี่ยน PIN ใหม่' }));
                return;
              }
            }
            updates[k] = k === 'GMAIL_APP_PASSWORD' ? body[k].replace(/\s+/g, '').trim() : body[k].trim();
          }
        }
        updateDotEnvSettings(updates);
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: true, ...readIntegrationConfigSnapshot() }));
      } catch (err) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ ok: false, error: err.message }));
      }
    })();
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
    lowerRel === 'knowledge/live_cases' ||
    lowerRel.startsWith('knowledge/backups/') ||
    lowerRel === 'knowledge/backups' ||
    lowerRel.startsWith('knowledge/contracts/') ||
    lowerRel === 'knowledge/contracts' ||
    lowerRel.startsWith('edok_nui/') ||
    lowerRel === 'edok_nui' ||
    lowerRel.startsWith('compatibility_handoff/') ||
    lowerRel === 'compatibility_handoff'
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
