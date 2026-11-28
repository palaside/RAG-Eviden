# แผนวิเคราะห์สถาปัตยกรรม Data Flow & User Journey สำหรับ Frontend UI Testing
**โครงการ:** DIGITAL EVIDENCE SUITE V.2 (โรงงานที่ 2 - พอร์ต 3333)  
**มาตรฐานอ้างอิง:** ISO/IEC 27037 Digital Evidence Handling & Forensic Data Integrity  
**ระบบทดสอบ:** Frontend UI Testing ผ่าน Chrome DevTools Protocol (CDP)

---

## 1. ภาพรวม User Journey (เส้นทางการใช้งานของผู้ใช้และพนักงานสอบสวน)

เส้นทางของผู้ใช้งาน (User Journey) แบ่งออกเป็น 4 ขั้นตอนหลัก (4-Phase Stepper) บนหน้าจอแอพจริง:

```mermaid
flowchart LR
    Step1["Step 1: อัพโหลดข้อมูล<br/>(Upload & Intake)"] --> Step2["Step 2: ตรวจสอบและประมวลผล<br/>(Process & Match)"]
    Step2 --> Step3["Step 3: สร้างเอกสารหลักฐาน<br/>(Document & Audit)"]
    Step3 --> Step4["Step 4: ส่งออกและบรรจุแพ็กเกจ<br/>(Export & Packaging)"]
```

1. **Step 1: อัพโหลดข้อมูล (Upload & Intake)**
   - ผู้ใช้เข้าสู่ระบบที่ `http://localhost:3333/`
   - ระบบเริ่มต้นที่สถานะ **PURE ZERO STATE** (ไม่มีขยะข้อมูลตกค้าง)
   - ผู้ใช้ลากไฟล์พยานหลักฐาน (Drag & Drop) หรือเลือกไฟล์ภาพสลิป/ภาพแชทเข้าสู่ Staging Buffer
   - ฝั่งเบราว์เซอร์คำนวณค่า **SHA-256 Cryptographic Hash** ทันที เพื่อล็อกห่วงโซ่การครอบครอง (Chain of Custody)

2. **Step 2: ตรวจสอบและประมวลผล (Process & Match)**
   - ระบบตรวจสอบประเภทไฟล์อัตโนมัติ (Intelligent Gateway):
     - `TYPE_CHAT` (ภาพแชทขนาดยาว หรือสัดส่วน > 2.0)
     - `TYPE_SLIP_SOLO` (สลิปโอนเงินเดี่ยว สัดส่วน 0.9 – 1.9)
     - `TYPE_CHAT_WITH_SLIP` (ภาพแชทที่มีภาพสลิปแนบอยู่)
   - เรียกใช้งาน **Gemini 2.5 Flash / 3.1 Pro Multimodal OCR (ค่าเริ่มต้น)** เพื่อดึงข้อความ, วันเวลา, ยอดเงิน, เลขบัญชี, และชื่อคู่กรณี
   - ผู้ใช้ตรวจสอบความถูกต้องผ่านจอแสดงผล **Dual-Layer Canvas** (ภาพต้นฉบับ + เลเยอร์พิกัดข้อความ)

3. **Step 3: สร้างเอกสารหลักฐานและวิเคราะห์ 6 เอเจนต์ (Document & Audit)**
   - ข้อมูลไหลเข้าสู่ **สายพาน 6 Agents Deep Analyzer**:
     - **Agent 1:** ถักทอเรื่องราวและไทม์ไลน์บทสนทนา (Chrono-Story Weaver)
     - **Agent 2:** สร้างแผนผังเครือข่ายบัญชีและการไหลของเงิน (Beneficiary Network)
     - **Agent 3:** ถอดรหัสภาษาและเจตนาการสนทนา (Forensic Linguistics)
     - **Agent 4:** ปรับบทลงโทษและจัดทำแฟ้มสำนวนฟ้องรายบุคคล (Individual Indictment)
     - **Agent 5:** สร้างไทม์ไลน์ 11 มิติ และชุดคำถามซักค้านพยาน (11D Timeline & Cross-Examination)
     - **Agent 6:** ศูนย์บัญชาการประธานศาลฎีกา คุม 30 กรรม และตรวจสารบบวัตถุพยาน จ.๑ - จ.๓๐
   - ผู้ใช้ตรวจสอบการร้อยเรียงภาพแชทแบบเส้นเดียว (Single Source of Truth) ผ่าน **Master SSOT Stitch Viewer**

4. **Step 4: ส่งออกและบรรจุแพ็กเกจส่งศาล (Export & Packaging)**
   - ระบบประมวลผลงบการเงินสุทธิ (Net Loss Reconciliation) ตัดยอดนับซ้ำออก 100%
   - ออกรายงานเอกสารหลักฐานมาตรฐานศาลขนาด A4 (Court A4 Evidence Dossier)
   - บรรจุไฟล์ทั้งหมดเข้าสู่ **Forensic SFX Legal Vault (.exe -hp)** ล็อกรหัสผ่านมาตรฐานศาล

---

## 2. ไดอะแกรม Data Flow & User Journey เต็มระบบ (End-to-End Diagram)

```mermaid
flowchart TD
    subgraph UI_Client ["1. Frontend UI Layer (Browser / Chrome DevTools)"]
        UserAction["ผู้ใช้ลาก/เลือกไฟล์ภาพ (Dropzone)"] --> IntakeJS["Client JS: อ่าน File Array"]
        IntakeJS --> HashCalc["คำนวณ SHA-256 (Web Crypto API)"]
        HashCalc --> AspectCalc["คำนวณ Aspect Ratio & สัดส่วนภาพ"]
        
        AspectCalc --> DetectUI{"จำแนกประเภทเบื้องต้น"}
        DetectUI -->|Aspect > 2.0| TypeChatUI["กำหนด: TYPE_CHAT"]
        DetectUI -->|Aspect 0.9-1.9| TypeSlipUI["กำหนด: TYPE_SLIP_SOLO"]
        DetectUI -->|มีบับเบิ้ลสลิป| TypeMixedUI["กำหนด: TYPE_CHAT_WITH_SLIP"]
        
        TypeChatUI & TypeSlipUI & TypeMixedUI --> RegEntry["ลงทะเบียน Task0EvidenceRegistry"]
        RegEntry --> TriggerOCR{"กดเรียกสแกน OCR หรือ<br/>Auto-scan dropped files"}
    end

    subgraph Server_Node ["2. Server Backend (Node.js Port 3333)"]
        TriggerOCR -->|POST /api/gemini-ocr| ApiGemini["/api/gemini-ocr Router"]
        ApiGemini --> ReadKey["โหลด GEMINI_API_KEY จาก .env"]
        
        PipelineBtn["ผู้ใช้กดปุ่ม 'รัน Master Pipeline'"] -->|POST /api/run-pipeline| ApiPipeline["/api/run-pipeline Router"]
        
        ImgReq["Viewer ขอภาพหลักฐาน"] -->|GET /api/evidence-image| ApiImg["/api/evidence-image Router"]
        ApiImg --> MultiSearch["findEvidenceFile():<br/>ค้นหาข้าม 8 โฟลเดอร์"]
    end

    subgraph External_AI ["3. Cloud AI Engine"]
        ReadKey --> GeminiCloud["Google Generative Language API<br/>(Gemini 2.5 Flash / 3.1 Pro)"]
        GeminiCloud -->|ส่งกลับ JSON ผลการสกัด| ApiGemini
        ApiGemini -->|ส่งผลลัพธ์กลับ UI| UpdateUI["อัพเดตค่าใน Registry & Toast Notification"]
    end

    subgraph Python_Engine ["4. Python Core Forensic Engine (Tasks 0-9)"]
        ApiPipeline --> Orchestrator["MasterPipelineOrchestrator"]
        
        Orchestrator --> Task0["Task 0: Image Intake Gateway"]
        Task0 --> Task1["Task 1: Feature Normalization"]
        Task1 --> Task2["Task 2: Staging Buffer & Isolation"]
        Task2 --> Task3["Task 3: Recipient & POI Target Matrix"]
        
        Task3 --> Task4["Task 4: Six Agents Deep Analyzer"]
        subgraph Six_Agents ["6 Agents Pipeline"]
            Task4 --> A1["Agent 1: Chrono-Story Weaver"]
            A1 --> A2["Agent 2: Beneficiary Network"]
            A2 --> A3["Agent 3: Forensic Linguistics"]
            A3 --> A4["Agent 4: Individual Indictment"]
            A4 --> A5["Agent 5: 11D Timeline & Cross-Exam"]
            A5 --> A6["Agent 6: Supreme Court President"]
        end
        
        Task4 --> Task5["Task 5: Pure Slip SOT Engine"]
        Task5 --> Task7["Task 7: Net Loss & Summary Reconciliation"]
        Task7 --> Task8["Task 8: Court Dossier Assembler (A4 Print Engine)"]
        Task8 --> Task9["Task 9: SFX Legal Vault Exporter"]
        
        Task9 --> GenJSON["สร้าง MASTER_PIPELINE_OUTPUT.json<br/>และ Artifacts ประจำเอเจนต์"]
    end

    subgraph UI_Viewers ["5. Frontend Dashboards & Visualizers (Verification Layer)"]
        GenJSON --> Viewer1["🏛️ MASTER_SSOT_STITCH_VIEWER.html"]
        GenJSON --> Viewer2["👑 AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html"]
        GenJSON --> Viewer3["📅 TIMELINE_11D_DASHBOARD.html"]
        GenJSON --> Viewer4["⚖️ INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html"]
        GenJSON --> Viewer5["🌐 BENEFICIARY_NETWORK_DASHBOARD.html"]
        GenJSON --> Viewer6["📄 COURT_A4_EVIDENCE_DOSSIER.html"]
    end

    MultiSearch -->|Stream Image File| Viewer1
```

---

## 3. วิเคราะห์จุดที่โฟลว์อาจติดขัด (Bottlenecks) หรือซ้ำซ้อน (Redundancies)

จากการตรวจสอบ Source Code, โครงสร้างไฟล์ และการทดสอบผ่าน Chrome DevTools พบจุดวิกฤต 5 ประการที่ควรปรับปรุง:

| ลำดับ | จุดที่พบปัญหา | พฤติกรรมที่เกิดขึ้น | ผลกระทบ (Impact) | แนวทางแก้ไข (Poka-Yoke Solution) |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **ความซ้ำซ้อนของกระบวนการ Detect & Classification (Dual Path Redundancy)** | ฝั่ง Client (`index.html`) มีโค้ดคำนวณ Aspect Ratio เพื่อเดาประเภทเอง ขณะที่ฝั่ง Python (`detect_gateway.py`) ก็มีลอจิกเดียวกันอีกรอบ | หากผู้ใช้อัปโหลดภาพบนหน้าเว็บ ข้อมูลประเภทภาพที่แสดงใน UI อาจไม่ตรงกับที่ Python Engine ประมวลผลจริง เกิดภาวะ Inconsistent State | ยึด Python Engine เป็น SSOT โดยส่งข้อมูลเข้า `/api/detect` ครั้งเดียว แล้วนำผลลัพธ์มาเรนเดอร์ใน UI |
| **2** | **คอขวดขนาด Payload และเวลาประมวลผล OCR (OCR Latency & Memory Spike)** | เมื่อผู้ใช้ลากไฟล์ภาพความละเอียดสูง (6,000+ px) ส่งเข้า `/api/gemini-ocr` เป็น Base64 ขนาดใหญ่ 5-10MB ต่อภาพ | เบราว์เซอร์ค้างชั่วขณะ (UI Freeze) จากการแปลง Base64 และเสี่ยงต่อ Request Timeout (30s) หากรันหลายไฟล์พร้อมกัน | ปรับใช้ Client-side Pre-compression (บีบอัดลงไม่เกิน 1,600px ก่อนส่ง) หรือส่งเป็น FormData Multipart Stream แทน Base64 |
| **3** | **ความกระจัดกระจายของแดชบอร์ด (Navigation Fragmentation)** | ระบบแยกแดชบอร์ดออกเป็น 7 ไฟล์ HTML เดี่ยว (`index.html`, `MASTER_SSOT_...`, `AGENT6_...`, ฯลฯ) | ผู้ใช้ต้องคลิกลิงก์เปิดแท็บใหม่ หรือพิมพ์ URL เปลี่ยนหน้าไปมา ทำให้การทดสอบ E2E หลุดโฟลว์ และต้องคอยจำ Port/URL | รวมศูนย์ (Unified Workspace) โดยสร้าง Tab Bar นำทางด้านบนสุด เชื่อมโยงแดชบอร์ดทั้ง 7 ให้อยู่ในกรอบ UI เดียวกัน |
| **4** | **คอขวดการค้นหาไฟล์ภาพของเซิร์ฟเวอร์ (Multi-Directory Fallback Overhead)** | ฟังก์ชัน `findEvidenceFile()` ใน `server.js` ต้องวน Loop ตรวจสอบความมีอยู่ของไฟล์ (`fs.existsSync`) ข้าม 8 โฟลเดอร์ทุกครั้งที่ขอภาพ | เมื่อหน้าจอ SSOT Viewer โหลดภาพ 400+ ภาพพร้อมกัน เซิร์ฟเวอร์จะทำ Disk I/O ซ้ำซ้อนนับพันครั้งจนการตอบสนองช้าลง | สร้าง **In-Memory File Map Cache** ตั้งแต่เซิร์ฟเวอร์เริ่มทำงาน บูตครั้งเดียวรู้ตำแหน่งไฟล์ทันทีระดับ O(1) |
| **5** | **การคำนวณ SHA-256 แบบ Sequential บน Main Thread** | ใน `index.html` เมื่อผู้ใช้เลือกไฟล์จำนวนมาก ระบบรัน `crypto.subtle.digest` ทีละไฟล์บน Main UI Thread | หน้าเว็บกระตุก (UI Lag / Frame Drop) ไม่สามารถกดปุ่มอื่นได้จนกว่าจะสแกนครบ | ใช้ **Web Worker** หรือจำกัด Concurrency การคำนวณแฮชเบื้องหลัง เพื่อให้ UI ตอบสนองได้ลื่นไหลตลอดเวลา |

---

## 4. แผนภาพแสดงจุดคอขวดและความเสี่ยง (Risk & Bottleneck Heatmap)

```mermaid
flowchart TD
    subgraph Bottleneck_Map ["🔴 จุดติดขัดและซ้ำซ้อนในสายพาน (Bottlenecks & Duplications)"]
        B1["⚠️ จุดที่ 1: Dual Path Redundancy<br/>(Client JS แยกคิดประเภท ไม่ตรงกับ Python Engine)"]
        B2["🔥 จุดที่ 2: Base64 OCR Payload Spike<br/>(ภาพ 10MB แปลง Base64 ส่ง HTTP เสี่ยง Timeout 30s)"]
        B3["⚠️ จุดที่ 3: Navigation Fragmentation<br/>(กระจัดกระจาย 7 หน้าต่าง ขาด Tab รวมศูนย์)"]
        B4["🔥 จุดที่ 4: Disk I/O Multi-Dir Search<br/>(วนลูปค้นหา 8 โฟลเดอร์ทุก Request ภาพ)"]
        B5["⚠️ จุดที่ 5: Main-Thread SHA-256 Freeze<br/>(ประมวลผลแฮชขัดขวางการเรนเดอร์ UI)"]
    end

    B1 -.->|ส่งผลให้| R1["ข้อมูลประเภทหลักฐานสับสน ไม่ตรงกับผลคดี"]
    B2 -.->|ส่งผลให้| R2["การสกัด OCR ล้มเหลว หรือหน้าต่างเบราว์เซอร์ค้าง"]
    B3 -.->|ส่งผลให้| R3["UX ติดขัด ผู้ใช้หลุดจากโฟลว์สำนวนคดี"]
    B4 -.->|ส่งผลให้| R4["หน้า Viewer แสดงภาพช้า โหลดรูปไม่ทัน"]
    B5 -.->|ส่งผลให้| R5["เกิดความรู้สึกว่าแอพแฮงก์ (Unresponsive)"]
```

---

## 5. บทสรุปและข้อเสนอแนะในการทดสอบ Frontend UI Testing ผ่าน Chrome DevTools

1. **ลำดับการทดสอบ UI แบบ Seamless (Golden Path Testing):**
   - ควรทดสอบแบบครบวงจรจาก `index.html` ➔ เรียกใช้ `/api/gemini-ocr` (Gemini Default) ➔ รัน Pipeline ➔ ตรวจสอบผลลัพธ์บน `MASTER_SSOT_STITCH_VIEWER.html` และ `AGENT6_...` โดยบันทึกภาพถ่ายหน้าจอจริงทุกขั้นตอน
2. **การเฝ้าระวัง Console Errors ผ่าน Chrome DevTools:**
   - จากการทดสอบล่าสุด พบ 404 Error ของทรัพยากรบางส่วน (`favicon.ico`, static assets) ซึ่งเกิดจากการเสิร์ฟพาธสัมพัทธ์ การใส่ In-Memory Map Cache ใน `server.js` จะช่วยขจัดข้อผิดพลาดนี้ได้ 100%
3. **การรับรองความถูกต้องของพยานหลักฐาน:**
   - การคงสถานะ **Google Gemini Multimodal เป็นค่าเริ่มต้น** ช่วยลดความผิดพลาดในการสะกดชื่อ-นามสกุลภาษาไทยของผู้เสียหาย ("นาย ณัฐชัย รักษาวงษ์") และผู้รับโอนเงินในสลิป ทำให้ข้อมูลที่ส่งเข้าสู่ Agent 1 – 6 มีความแม่นยำระดับ Forensic ปลอดความหลอน (Anti-Hallucination) อย่างแท้จริง
