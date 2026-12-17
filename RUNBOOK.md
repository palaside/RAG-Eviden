# 🛠️ RUNBOOK — คู่มือปฏิบัติการและกู้คืนระบบ (DIGITAL EVIDENCE V.2)

## 1. ขั้นตอนรับงานจาก Cloud (Render) ➔ ประมวลผลบน Local (`index.html`)
1. ลูกค้ากรอกสัญญาบน `https://digital-evidence-contract.onrender.com/contract.html`
2. ตรวจสอบอีเมลแจ้งเตือนที่ `palaside@gmail.com` (เช็ค `slip_ref_id` และยอดโอนให้ตรงกับสลิป)
3. กดปุ่ม **Approve** ในอีเมล (รองรับทั้งบนคอมและมือถือ, ใช้ `ADMIN_PIN=1453` หากระบบถาม)
4. เปิดหน้า Admin Local ที่ `http://localhost:3333/index.html` (รัน `node server.js` ใน `d:\Project\ชวกม.2`)
5. โหลดใบสเป็คเข้าเคส ➔ รันสายพาน `DETECT -> TASK 9` ➔ ตรวจสถานะ **"เรียบร้อย"** ใน BackUp ➔ กดออก **PDF & ZIP ล็อกรหัส**

---

## 2. การแก้ปัญหาเฉพาะหน้า (Incident Response)

### กรณี A: Render เข้าช้า 20–30 วินาที
- **สาเหตุ:** Render Free Tier พักการทำงานหลังไม่มีคนเข้าเกิน 15 นาที
- **วิธีแก้:** รอ 20–30 วินาทีแล้ว Refresh หน้าใหม่ (หรือตั้ง UptimeRobot Ping `https://digital-evidence-contract.onrender.com/contract.html` ทุก 10 นาที)

### กรณี B: พอร์ต `3333` ค้าง หรือเปิด `http://localhost:3333/` ไม่ขึ้น
```powershell
Set-Location "d:\Project\ชวกม.2"
Get-Process node -ErrorAction SilentlyContinue | Stop-Process -Force
node server.js
```

### กรณี C: ระบบตอบกลับ `429 Too Many Requests`
- **สาเหตุ:** IP ยิงคำขอเกินโควตา Rate Limit (`20 ครั้ง/นาที` สำหรับ API หรือ `150 ครั้ง/นาที` สำหรับหน้าเว็บ)
- **วิธีแก้:** รอ 60 วินาทีแล้วลองใหม่

### กรณี D: ตรวจสอบความสมบูรณ์ไฟล์ก่อนส่งศาล
- ตรวจไฟล์ `Forensic Hash Manifest (SHA-256)` ในหมวด 6
- ตรวจรหัสผ่าน PDF/ZIP ให้ตรงกับ PIN ที่ลูกค้าตั้งไว้ในใบสเป็ค
