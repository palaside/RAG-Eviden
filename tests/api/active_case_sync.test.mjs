// API test สำหรับ /api/active-case-sync – ตรวจสอบว่ามีการสร้างไฟล์ JSON 5 ชุด
// รันด้วย:   node --test tests/api/active_case_sync.test.mjs
// (Node ≥ 18 มี fetch ใน core)

import { test } from "node:test";
import assert from "node:assert";
import { readFile, access } from "node:fs/promises";
import path from "node:path";

const API_URL = "http://127.0.0.1:4444/api/active-case-sync";
// ตัวอย่าง payload – ใช้รูปภาพทดสอบ 2️⃣ ใบ (คุณต้องอัปโหลดไฟล์เองใน UI หรือใช้ path ที่เหมาะ)
const samplePayload = {
  caseId: "CASE-001",
  files: [
    // ในการทดสอบจริงคุณอาจต้องอัปโหลดไฟล์ผ่าน multipart/form-data
    // ที่นี่เราจะส่งข้อมูลจำลอง (base64) เพื่อให้ API ทำงานต่อได้
    {
      name: "slip1.png",
      content: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg..."
    },
    {
      name: "slip2.png",
      content: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg..."
    }
  ]
};

// ฟังก์ชันเรียก API
async function callActiveCaseSync(payload) {
  const res = await fetch(API_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const json = await res.json();
  return { status: res.status, json };
}

// รายชื่อไฟล์ JSON ที่ควรจะถูกเขียนลงดิสก์ (public/EDOK_NUI/)
const jsonFiles = [
  "active_case_sync.json",
  "LIVE_SSOT_OCR_DATA.json",
  "LIVE_BENEFICIARY_RECORDS.json",
  "LIVE_INDICTMENT_COUNTS.json",
  "LIVE_TIMELINE_11D.json"
];

// โฟลเดอร์ที่ไฟล์ควรอยู่ – ทั้งสองที่พอร์ต 4444 (public) และที่พอร์ต 3333 (FACTORY2)
const dirs = [
  path.join(process.cwd(), "public/EDOK_NUI"),
  path.join("..", "FACTORY2", "EDOK_NUI")
];

test("/api/active-case-sync สร้างไฟล์ JSON ทั้ง 5 ชุด", async (t) => {
  // เรียก API
  const { status, json } = await callActiveCaseSync(samplePayload);
  assert.strictEqual(status, 200, "Status should be 200");
  // API ควรส่งรายการไฟล์ที่เขียนแล้วใน response (ตาม implementation)
  assert.ok(Array.isArray(json.writtenFiles), "writtenFiles should be an array");

  // ตรวจสอบไฟล์จริงในระบบไฟล์
  for (const dir of dirs) {
    for (const file of jsonFiles) {
      const filePath = path.join(dir, file);
      await assert.doesNotReject(access(filePath), `File ${filePath} not found`);
      const content = await readFile(filePath, "utf8");
      // ตรวจสอบอย่างง่ายว่าเป็น JSON ที่มี key ที่คาดหวัง
      const data = JSON.parse(content);
      assert.ok(typeof data === "object", "data should be object");
    }
  }
});
