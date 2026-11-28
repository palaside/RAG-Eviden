# รายงานการวิเคราะห์ Data Flow & User Journey เจาะจงรายหน้า (Master SSOT Viewer + 6 Agents)
**ระบบ:** DIGITAL EVIDENCE SUITE V.2 (โรงงานที่ 2 - พอร์ต 3333)  
**มาตรฐานการวิเคราะห์:** ISO/IEC 27037 Digital Evidence Forensics & W3C High-Performance Web Architecture

---

## สารบัญการวิเคราะห์
1. [หน้าที่ 1: Master SSOT Stitch Viewer (การร้อยเรียงภาพแชท 577 โหนด)](#1-หน้าที่-1-master-ssot-stitch-viewer)
2. [Agent 1: Chrono-Story Weaver & Target Selector (สารบบเรื่องราวและบุคคลเป้าหมาย)](#2-agent-1-chrono-story-weaver--target-selector)
3. [Agent 2: Beneficiary & Financial Flow Network (ผังเครือข่ายบัญชีและการเงิน)](#3-agent-2-beneficiary--financial-flow-network)
4. [Agent 3: Forensic Linguistics & Vector Explorer (นิติวิทยาศาสตร์ทางภาษาและเวกเตอร์)](#4-agent-3-forensic-linguistics--vector-explorer)
5. [Agent 4: Individual Court Indictment Engine (สำนวนฟ้องร้องคดีแยกรายบุคคล)](#5-agent-4-individual-court-indictment-engine)
6. [Agent 5: Chronological 11D Timeline & Cross-Exam (ไทม์ไลน์ 11 มิติและคำถามซักค้าน)](#6-agent-5-chronological-11d-timeline--cross-exam)
7. [Agent 6: Supreme Court Cockpit (ศูนย์บัญชาการสูงสุดคุม 5 เอเจนต์ & บัญชีวัตถุพยาน)](#7-agent-6-supreme-court-cockpit)
8. [ตารางเปรียบเทียบจุดคอขวดและความซ้ำซ้อนทั้ง 7 หน้า (Matrix Comparison)](#8-ตารางเปรียบเทียบจุดคอขวดและความซ้ำซ้อนทั้ง-7-หน้า)

---

## 1. หน้าที่ 1: Master SSOT Stitch Viewer
* **URL:** `http://localhost:3333/EDOK_NUI/MASTER_SSOT_STITCH_VIEWER.html`
* **บทบาทหลัก:** ร้อยเรียงภาพแชททั้งหมดเป็นสายพานเส้นเดียว (Single Strip SSOT) กำกับพิกัด Focal Point Y-Axis จุดตายคดี 577 โหนด

### 1.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph BuildTime ["ขั้นตอนสร้างหน้า (Python Engine: build_ssot_viewer.py)"]
        FocalJSON["SSOT_FOCAL_POINTS_577.json"] & OcrJSON["MASTER_SSOT_OCR_DATA.json"] --> StitchEngine["Stitch Compiler: คำนวณ Quiet Zone & Y-Offset"]
        StitchEngine --> MonolithicHTML["สร้าง MASTER_SSOT_STITCH_VIEWER.html (2.5 MB)"]
    end

    subgraph BrowserRuntime ["ขั้นตอนการทำงานบนหน้าเบราว์เซอร์จริง (User Journey)"]
        MonolithicHTML --> LoadPage["1. ผู้ใช้เปิดหน้าเว็บ (โหลด DOM 577 การ์ด)"]
        LoadPage --> FilterAction{"2. ผู้ใช้เลือกกรองสถานะ<br/>(ALL, START, GAP, HAS_DUP)"}
        FilterAction --> DisplayCards["3. ซ่อน/แสดง Node Card ตามสถานะ"]
        
        DisplayCards --> ClickFocal["4. ผู้ใช้กดปุ่ม '🎯 ส่องประเด็นสำคัญ (Focal Jump Pill)'"]
        ClickFocal --> AutoScroll["5. JavaScript สั่ง scrollToFocal(): เลื่อน scrollTop กล่องภาพสู่พิกัด Y (เช่น 2,280px)"]
        
        AutoScroll --> ZoomImg["6. ผู้ใช้กด '🔍 ดูรูปเต็ม' เพื่อเปิดดูหลักฐานความละเอียดสูง"]
    end

    subgraph ServerStream ["การเสิร์ฟภาพหลักฐาน (Node.js Port 3333)"]
        DisplayCards -->|ร้องขอไฟล์ภาพ| ImgReq["GET /api/evidence-image?name=LINE_capture_...jpg"]
        ImgReq --> FindFile["findEvidenceFile(): ตรวจสอบ 8 โฟลเดอร์"]
        FindFile --> StreamOut["ส่งคืนไฟล์ภาพ JPEG/PNG พร้อม Cache-Control"]
        StreamOut --> DisplayCards
    end
```

### 1.2 จุดติดขัดและซ้ำซ้อนเฉพาะของหน้าที่ 1
* **จุดติดขัด (Bottleneck 1: DOM Bloat & Memory Footprint):** หน้าเว็บมีขนาดไฟล์ใหญ่ถึง **2.5 MB** เรนเดอร์การ์ดโหนด 577 ใบพร้อมกันลงใน DOM ตั้งแต่เริ่มต้น ส่งผลให้เบราว์เซอร์ใช้แรมสูง และคะแนน First Contentful Paint (FCP) ช้า
* **จุดติดขัด (Bottleneck 2: Network Waterfall on Images):** การที่กล่องพรีวิว 577 กล่องเรียกโหลดรูปพร้อมกัน ทำให้คิวการเชื่อมต่อ HTTP (จำกัด 6 connections ต่อโดเมน) เกิดการรอคอยคิวยาว (Stalled / Queued)
* **จุดซ้ำซ้อน (Redundancy):** ภายในการ์ดโหนดเดียวกัน มีการใส่ปุ่ม "ส่องจุดนี้" ซ้ำซ้อน 2 จุด คือ บนหัวการ์ด (Header) และในแถบล่าง (Scroll Guide Tag) ซึ่งทำงานเหมือนกันทุกประการ

---

## 2. Agent 1: Chrono-Story Weaver & Target Selector
* **URL:** `http://localhost:3333/EDOK_NUI/TARGET_FOCUS_SELECTOR.html`
* **บทบาทหลัก:** สรุปสารบบไทม์ไลน์เรื่องราวดิบ และคัดกรองบุคคลเป้าหมาย (POI Selection) 34 รายชื่อ

### 2.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph Engine1 ["Agent 1 Engine (build_master_transcript.py & scan_transcript_targets.py)"]
        RawChat["106 ภาพแชทต้นฉบับ"] --> TranscriptEng["ถอดคำพูดและร้อยเรียงไทม์ไลน์ต่อเนื่อง"]
        TranscriptEng --> MasterMD["MASTER_TRANSCRIPT_CHRONOLOGICAL.md (1.31 MB)"]
        TranscriptEng --> TargetJSON["สกัดรายชื่อ 34 บุคคลเป้าหมาย ➔ TARGET_FOCUS_SELECTOR.html"]
    end

    subgraph UserJourney1 ["User Journey บนหน้าเว็บ"]
        TargetJSON --> Land1["1. ผู้ใช้เข้าหน้าเลือกบุคคลเป้าหมาย"]
        Land1 --> InspectNames["2. ตรวจสอบชื่อคู่กรณี, ผู้สั่งการ, และบัญชีม้า"]
        InspectNames --> SelectPOI["3. ตรวจสอบสถานะการเชื่อมโยงกับสลิปเงิน"]
        SelectPOI --> SaveState["4. บันทึกการเลือกเก็บลงใน localStorage (selectedTargetIds)"]
    end
```

### 2.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 1
* **จุดติดขัด (Bottleneck):** เอกสารไทม์ไลน์หลัก (`MASTER_TRANSCRIPT_CHRONOLOGICAL.md`) มีขนาดถึง 1.31 MB แต่แสดงผลเป็นไฟล์ Static Markdown ดิบ ขาดฟังก์ชัน Interactive Search ที่ผูกกับตัวเลือกบุคคลเป้าหมายบนหน้า HTML
* **จุดซ้ำซ้อน (Redundancy):** รายชื่อบุคคล 34 คนถูกสกัดและเก็บแยกกันหลายไฟล์ (`ALL_DISCOVERED_INDIVIDUALS.json`, `BENEFICIARY_ALL_RECIPIENTS.json`) ทำให้เมื่อมีการแก้ชื่อ-นามสกุล เช่น การแก้ตัวสะกด "รักษาวงษ์" ต้องตามแก้หลายจุด

---

## 3. Agent 2: Beneficiary & Financial Flow Network
* **URL:** `http://localhost:3333/EDOK_NUI/BENEFICIARY_NETWORK_DASHBOARD.html`
* **บทบาทหลัก:** จัดทำผังเส้นทางการเงิน 4 เลน และทะเบียนบัญชีผู้รับผลประโยชน์แห่งคดี

### 3.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph DataInput2 ["ฐานข้อมูลการเงิน (JSON)"]
        IndJSON["ALL_DISCOVERED_INDIVIDUALS.json"] & MoneyJSON["EXPLICIT_MONEY_ROWS.json"] --> Build2["build_beneficiary_dashboard.py"]
    end

    subgraph UI2 ["User Journey: แดชบอร์ดเส้นทางการเงิน"]
        Build2 --> RenderNet["1. เรนเดอร์ผังเครือข่าย 4 เลน (ผู้เสียหาย ➔ ตัวกลาง ➔ บัญชีม้า ➔ ตัวการหลัก)"]
        RenderNet --> FilterPOI["2. ผู้ใช้เลือกดูเฉพาะบุคคลเป้าหมาย (Strict Target Focus)"]
        FilterPOI --> TraceFlow["3. ตรวจสอบเส้นทางเงินแต่ละยอด พร้อมดูความเชื่อมโยงกับธนาคาร"]
        TraceFlow --> ViewSlip["4. กดเปิดส่องภาพสลิปจริงที่ถูกจับคู่"]
    end
```

### 3.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 2
* **จุดติดขัด (Bottleneck):** โหนดกราฟ (Node-Edge Graph) ถูกวาดขึ้นด้วย Canvas 2D/DOM Box ซึ่งหากมีจำนวนบัญชีและเส้นทางโอนเงินเกิน 50 รายการ การจัดวางเลย์เอาต์ (Auto-layout) จะเกิดการซ้อนทับกันของเส้นลูกศร
* **จุดซ้ำซ้อน (Redundancy):** มีหน้าจอแสดงผลเครือข่ายถึง 3 ไฟล์ที่ทำหน้าที่คล้ายกัน ได้แก่ `BENEFICIARY_NETWORK_DASHBOARD.html`, `BENEFICIARY_NETWORK_TABLE.html`, และ `FORENSIC_FRAUD_NETWORK_SYSTEM.html`

---

## 4. Agent 3: Forensic Linguistics & Vector Explorer
* **URL:** `http://localhost:3333/EDOK_NUI/CHAT_FORENSIC_VECTOR_EXPLORER.html`
* **บทบาทหลัก:** ถอดรหัสภาษา วิเคราะห์เจตนาทางอาญา (Mens Rea) และขุดค้นเวกเตอร์แชท

### 4.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph DataInput3 ["ฐานข้อมูลภาษาและเวกเตอร์"]
        OcrWords["REAL_IMAGE_OCR_WORDS.json"] & ChatVector["FORENSIC_CHAT_EVIDENCE_DATA.json"] --> Build3["agent3_forensic_linguistics_miner.py"]
    end

    subgraph UI3 ["User Journey: สำรวจคำพูดและเวกเตอร์แชท"]
        Build3 --> RenderVectors["1. เรนเดอร์คลังคำพูดสั่งโอนเงินและบับเบิ้ลแชท"]
        RenderVectors --> SearchPhase["2. ผู้ใช้ค้นหาหรือเลือกแท็กเจตนา (PHASE_DEMAND, PHASE_PROMISE ฯลฯ)"]
        SearchPhase --> MatchSlip["3. ดูผลการจับคู่ระหว่างข้อความหลอกลวงกับสลิปโอนเงิน (Smoking Gun)"]
        MatchSlip --> ReadIntent["4. ตรวจสอบบทวิเคราะห์เจตนาเพื่อนำไปใช้สืบพยาน"]
    end
```

### 4.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 3
* **จุดติดขัด (Bottleneck):** การจับคู่ระหว่างข้อความแชทกับสลิปเป็นการวิเคราะห์แบบ Batch สำเร็จรูป หากมีข้อความใหม่เข้ามาบนหน้า UI จะไม่สามารถคำนวณเวกเตอร์แบบไดนามิกบนเบราว์เซอร์ได้ทันที
* **จุดซ้ำซ้อน (Redundancy):** มีการเก็บข้อมูลข้อความแชทซ้ำซ้อนกับ Agent 1 โดย Agent 1 เก็บเป็นข้อความต่อเนื่อง ขณะที่ Agent 3 เก็บเป็นคำและบับเบิ้ลที่มีพิกัด ทำให้เสียพื้นที่จัดเก็บซ้ำสอง

---

## 5. Agent 4: Individual Court Indictment Engine
* **URL:** `http://localhost:3333/EDOK_NUI/INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html`
* **บทบาทหลัก:** จัดทำแฟ้มสำนวนฟ้องร้องแยกรายบุคคล และปรับบทกฎหมายอาญา/ฟอกเงิน/บัญชีม้า

### 5.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph DataInput4 ["ฐานข้อมูลสำนวนคดี"]
        DossierJSON["INDIVIDUAL_INDICTMENT_DOSSIER.json"] & ReportMD["INDIVIDUAL_COURT_INDICTMENT_REPORT.md"] --> Build4["agent4_court_indictment_packager.py"]
    end

    subgraph UI4 ["User Journey: แดชบอร์ดสำนวนฟ้องรายบุคคล"]
        Build4 --> RenderDossier["1. เรนเดอร์รายชื่อจำเลยและสารบบกรรมความผิด"]
        RenderDossier --> SelectAccused["2. ผู้ใช้เลือกดูสำนวนของจำเลยแต่ละคน (เช่น นางสาว อลงกรณ์ หรือ จิณห์นิภา)"]
        SelectAccused --> ReviewCharges["3. ตรวจสอบฐานความผิด (ป.อ. ฉ้อโกง, พ.ร.ก. บัญชีม้า, พ.ร.บ. ฟอกเงิน)"]
        ReviewCharges --> CopyDraft["4. กดคัดลอกร่างคำฟ้องและคำขอออกหมายเรียกรายการเดินบัญชี (Subpoena Draft)"]
    end
```

### 5.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 4
* **จุดติดขัด (Bottleneck):** หน้าสำนวนฟ้องไม่มีลิงก์แบบ Two-Way ย้อนกลับไปยังรูปสลิปหรือพิกัดแชทในหน้า SSOT Stitch Viewer ทำให้เมื่อทนายหรือพนักงานสอบสวนต้องการเปิดตรวจดูพยานต้นฉบับ ต้องสลับไปเปิดอีกแท็บหนึ่งเอง
* **จุดซ้ำซ้อน (Redundancy):** การคำนวณยอดเงินความเสียหายรายบุคคล มีการคิดแยกอิสระในสคริปต์ของ Agent 4 เอง แทนที่จะดึงยอดสรุปสุทธิ (Net Loss) มาจาก Task 7 โดยตรง เสี่ยงต่อยอดเงินคลาดเคลื่อนหากสูตรไม่ตรงกัน

---

## 6. Agent 5: Chronological 11D Timeline & Cross-Exam
* **URL:** `http://localhost:3333/EDOK_NUI/TIMELINE_11D_DASHBOARD.html`
* **บทบาทหลัก:** สร้างไทม์ไลน์ 11 มิติเชิงประจักษ์พยาน และสร้างชุดคำถามซักค้านเผด็จศึกพยาน

### 6.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph DataInput5 ["ฐานข้อมูลไทม์ไลน์ 11 มิติ"]
        TimeJSON["TIMELINE_11D_EVIDENCE_DATA.json"] & TimeMD["CHRONOLOGICAL_11D_TIMELINE_REPORT.md"] --> Build5["agent5_chronological_11d_timeline.py"]
    end

    subgraph UI5 ["User Journey: ไทม์ไลน์ 11 มิติ & ซักค้าน"]
        Build5 --> Render11D["1. เรนเดอร์เหตุการณ์เรียงตามลำดับเวลาเป๊ะ พร้อม 11 องค์ประกอบ"]
        Render11D --> FilterEvent["2. ผู้ใช้กรองดูเหตุการณ์สำคัญ (จุดขอยืม, จุดเร่งรัด, จุดส่งสลิป)"]
        FilterEvent --> ExpandCross["3. ขยายดูกล่อง 'ชุดคำถามซักค้านเผด็จศึกพยาน (Killer Cross-Examination)'"]
        ExpandCross --> PrepareCourt["4. นำข้อเท็จจริงและคำถามนำ (Leading Questions) ไปใช้ในห้องพิจารณาคดี"]
    end
```

### 6.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 5
* **จุดติดขัด (Bottleneck):** ไทม์ไลน์มีการบรรจุเนื้อหาละเอียดมากถึง 11 มิติต่อ 1 เหตุการณ์ ส่งผลให้หน้าจอมีความยาวมาก (Heavy Scrolling) และไม่มีระบบ Quick-Anchor หรือ Timeline Mini-map ด้านข้างเพื่อกระโดดข้ามช่วงเวลา
* **จุดซ้ำซ้อน (Redundancy):** มิติที่ 1 (วันเวลา), มิติที่ 2 (ผู้พูด), และมิติที่ 3 (บทสนทนา) ซ้ำซ้อนกับข้อมูลใน Agent 1 และ Agent 3

---

## 7. Agent 6: Supreme Court Cockpit
* **URL:** `http://localhost:3333/EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html`
* **บทบาทหลัก:** ศูนย์บัญชาการคุม 5 เอเจนต์, ทะเบียนคุม 30 กรรม, และบัญชีวัตถุพยาน จ.๑ ถึง จ.๓๐

### 7.1 Data Flow & User Journey Flowchart
```mermaid
flowchart TD
    subgraph DataInput6 ["รวบรวมข้อมูลจากทุกเอเจนต์"]
        ExJSON["EXHIBIT_GENERATOR_DATA.json"] & CntJSON["EVIDENCE_COUNTS_30.json"] & AgentsOutput["ผลวิเคราะห์ Agent 1-5"] --> Build6["agent6_president_supreme_court.py"]
    end

    subgraph UI6 ["User Journey: ศูนย์บัญชาการประธานศาลฎีกา"]
        Build6 --> RenderCockpit["1. เข้าสู่แดชบอร์ดสูงสุด ดู Executive KPI: 30 กรรม, ความเสียหายสุทธิ, วัตถุพยาน จ.๑-จ.๓๐"]
        RenderCockpit --> TabSwitch{"2. ผู้ใช้สลับแท็บตรวจสำนวน"}
        TabSwitch -->|แท็บที่ 1| Tab1["สารบบจำแนก 30 กรรมแห่งคดี"]
        TabSwitch -->|แท็บที่ 2| Tab2["บัญชีวัตถุพยานแห่งคดี จ.๑ - จ.๓๐ (Exhibit Manifest)"]
        TabSwitch -->|แท็บที่ 3| Tab3["คำฟ้องและสรุปสำนวนคดีฉบับประธานศาล"]
        
        Tab1 & Tab2 & Tab3 --> JumpAgent["3. คลิกการ์ดเชื่อมโยงเพื่อเปิดไปยังแดชบอร์ดเฉพาะทางของ Agent 1 ถึง 5"]
    end
```

### 7.2 จุดติดขัดและซ้ำซ้อนเฉพาะของ Agent 6
* **จุดติดขัด (Bottleneck):** การเชื่อมโยงข้ามไปยัง Agent อื่น ๆ ยังใช้การเปิดหน้าต่างใหม่แบบ Static URL (`../...`) ทำให้ไม่มีการส่งผ่าน Filter State (เช่น หากเลือกดูเฉพาะกรรมที่ 5 เมื่อกดไปดู Agent 5 หน้า Agent 5 จะไม่เลื่อนไปยังกรรมที่ 5 อัตโนมัติ)
* **จุดซ้ำซ้อน (Redundancy):** บัญชีจำแนก 30 กรรมในหน้านี้ มีการสรุปยอดเงินและข้อกล่าวหาซ้ำกับตารางใน Agent 4 และ Agent 5

---

## 8. ตารางเปรียบเทียบจุดคอขวดและความซ้ำซ้อนทั้ง 7 หน้า (Matrix Comparison)

| หน้าที่ / แดชบอร์ด | ไฟล์หลัก | Data Flow Input | จุดติดขัดในการทดสอบ UI (Bottleneck) | จุดความซ้ำซ้อน (Redundancy) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Master SSOT Stitch Viewer** | `MASTER_SSOT_STITCH_VIEWER.html` | `SSOT_FOCAL_POINTS_577.json`<br/>`MASTER_SSOT_OCR_DATA.json` | ขนาดไฟล์ HTML 2.5 MB, DOM 577 โหนดกินแรมสูง, โหลดภาพพร้อมกันเกิด Waterfall | ปุ่ม "ส่องจุดนี้" มี 2 จุดในการ์ดใบเดียวกัน |
| **2. Agent 1 (Story & Target)** | `TARGET_FOCUS_SELECTOR.html`<br/>`MASTER_TRANSCRIPT_...` | `chat_ori_cache.json`<br/>`all_scanned_slips.json` | ไทม์ไลน์ 1.31 MB อยู่ในรูป Static Markdown ขาด Interactive Search | ทะเบียนบุคคล 34 คนถูกสกัดซ้ำหลายไฟล์ |
| **3. Agent 2 (Beneficiary Flow)** | `BENEFICIARY_NETWORK_...` | `ALL_DISCOVERED_INDIVIDUALS.json`<br/>`EXPLICIT_MONEY_ROWS.json` | กราฟเส้นทางเงินซ้อนทับกันเมื่อมีธุรกรรมเยอะ | มีไฟล์แดชบอร์ดแสดงผลใกล้เคียงกันถึง 3 ไฟล์ |
| **4. Agent 3 (Linguistics & Vector)** | `CHAT_FORENSIC_VECTOR_...` | `REAL_IMAGE_OCR_WORDS.json`<br/>`FORENSIC_CHAT_EVIDENCE_DATA.json` | จับคู่แชท-สลิปแบบ Batch แข็งตัว ไม่สามารถคำนวณเวกเตอร์ไดนามิกบนเบราว์เซอร์ได้ | ข้อมูลข้อความแชทซ้ำซ้อนกับ Agent 1 |
| **5. Agent 4 (Court Indictment)** | `INDIVIDUAL_COURT_...` | `INDIVIDUAL_INDICTMENT_DOSSIER.json`<br/>`INDIVIDUAL_COURT_INDICTMENT_REPORT.md` | ขาด Two-Way Link เชื่อมโยงกลับไปดูหลักฐานภาพต้นทางในหน้า SSOT Viewer | สูตรคำนวณยอดเงินคิดแยกเอง ไม่ได้ดึงยอดสุทธิจาก Task 7 |
| **6. Agent 5 (11D Timeline)** | `TIMELINE_11D_DASHBOARD.html` | `TIMELINE_11D_EVIDENCE_DATA.json`<br/>`CHRONOLOGICAL_11D_TIMELINE_REPORT.md` | หน้ายาวมาก ขาด Timeline Mini-map ข้ามช่วงเวลา | องค์ประกอบวันเวลาและบทสนทนาซ้ำกับ Agent 1 และ 3 |
| **7. Agent 6 (Supreme Cockpit)** | `AGENT6_PRESIDENT_...` | `EXHIBIT_GENERATOR_DATA.json`<br/>`EVIDENCE_COUNTS_30.json` | ลิงก์ข้ามหน้าไม่ส่งผ่าน Parameter/State ข้ามไปหน้าอื่น | รายละเอียดกรรมซ้ำกับ Agent 4 และ 5 |
