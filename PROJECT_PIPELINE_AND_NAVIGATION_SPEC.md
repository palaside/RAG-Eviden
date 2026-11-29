# 🏛️ DIGITAL EVIDENCE REVISION 02
## UNIFIED PIPELINE & NAVIGATION ARCHITECTURE SPECIFICATION (กฎบัตรสถาปัตยกรรมระบบและสายพานนำทางฉบับสมบูรณ์)

> **มาตรฐาน:** Court Forensic Aligned (ISO/IEC 27037 & พ.ร.บ.ธุรกรรมทางอิเล็กทรอนิกส์ พ.ศ. ๒๕๔๔)  
> **สถานะ:** 🔒 **LOCKED SPECIFICATION (ห้ามแก้ไขโครงสร้างหลักโดยไม่ได้รับอนุมัติ)**  
> **พิกัดโครงสร้าง:** Root Entry (`index.html`) ⟷ Command Center Hub (`EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html`)

---

## 📌 ๑. กฎเหล็กพื้นฐานของระบบ (Foundational Invariant Axioms)

ทุกการพัฒนา, อัปเดต, หรือการประมวลผลโดย AI / วิศวกร จะต้องยึดเหนี่ยวกฎเหล็ก ๖ ประการนี้อย่างเคร่งครัด (Zero Tolerance Protocol):

1. **Axiom 1: หน้าหลักมีเพียงไฟล์เดียวที่ Root (`index.html`)**  
   - [index.html](file:///d:/Project/ชวกม.2/index.html) คือแดชบอร์ดหลักของโครงการ (Production Court Dossier UI 9,720+ บรรทัด)
   - **ข้อห้ามเด็ดขาด:** ห้ามลบ, ห้ามแทนที่ด้วยไฟล์จำลอง (Mock / Skeleton Stub), ห้ามย่อไฟล์จนเหลือแต่โครงข้อความเปล่าๆ เด็ดขาด การแก้ไขใดๆ ต้องเป็นการแก้ไขเฉพาะจุด (Surgical Edit) เท่านั้น

2. **Axiom 2: สายพานนำทาง ๒ ทางไร้เงื่อนไข (Direct 2-Way Master Pipeline)**  
   - **ทางไป:** จากหน้า [index.html](file:///d:/Project/ชวกม.2/index.html) เมื่อกดปุ่ม **“Timeline” (งานที่ ๔: MASTER SSOT STITCH VIEWER / SSOT ↗)** ระบบต้องนำทางตรงไปยัง `EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html#ssot` ทันที
   - **ทางกลับ:** ในหน้า [AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html](file:///d:/Project/ชวกม.2/EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html) เมื่อกดปุ่ม **`📊 DASHBOARD` (`#dashboardReturnBtn`)** ระบบต้องนำทางตรงกลับมาที่ `../index.html` ทันที โดยไม่มีเงื่อนไขขัดขวาง

3. **Axiom 3: หน้าแรกของศูนย์บัญชาการต้องเป็น SSOT Stream (`#ssot`)**  
   - เมื่อกดเข้ามายัง `AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html` จากปุ่ม Timeline หน้าแรกที่แสดงผลจะต้องเป็น **[1] SSOT Stream (Master Stitch Viewer)** เพื่อให้ตรวจสอบหลักฐานแชท ๕๗๗ ภาพสู่แกนเวลาเดียวทันที

4. **Axiom 4: กฎปลอดเครื่องหมาย Slash นำหน้า (Zero Leading-Slash for 100% Offline Forensic)**  
   - เพื่อให้ระบบเปิดทำงานแบบออฟไลน์ผ่านโปรโตคอล `file:///` ได้ 100% ตามมาตรฐานศาล ห้ามใช้พาธที่มี `/` นำหน้า เช่น `/EDOK_NUI/...` หรือ `/artifacts/...` เด็ดขาด เพราะจะทำให้ระบบหาไฟล์ไม่เจอ (`ERR_FILE_NOT_FOUND`)
   - **บังคับใช้:** พาธสัมพัทธ์ตรง (Relative Path) เท่านั้น เช่น `EDOK_NUI/...`, `../index.html`, `task4_six_agents_dashboard.html`

5. **Axiom 5: กฎความถูกต้องของแท็ก HTML และการแยก Event (Tag Integrity & Event Isolation)**  
   - แท็ก Anchor ทุกตัวต้องปิดอย่างสมบูรณ์ (`<a ...>...</a>`) ห้ามปิดผิดเป็น `</button>` เพราะจะทำให้แท็ก `<a>` กลืนคอนเทนเนอร์ข้างใต้และเกิดการเด้งเปลี่ยนหน้าผิดพลาด
   - ปุ่มในแถบย่อย (Subtabs / Tooltabs) ทุกปุ่มต้องระบุ `type="button"` และมี `e.stopPropagation()` เพื่อป้องกันการส่งต่อ Event ขึ้นสู่ลิงก์ภายนอก

---

## 🗺️ ๒. แผนผังระบบนำทางและสถาปัตยกรรมหน้าจอ (Site Tree & Navigation Architecture)

```
[D:\Project\ชวกม.2\index.html] (Main Dashboard / Court Dossier Production Console)
    │
    │── [ปุ่ม Timeline / งานที่ ๔ SSOT ↗]
    ▼
[D:\Project\ชวกม.2\EDOK_NUI\AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html#ssot]
    │
    ├── Tier 1.1: Master Crown Header & Dynamic Meta
    │     ├── 🏛️ Dynamic Title & Status Badge
    │     ├── 📜 เปิดอ่าน The Ultimate Blueprint (.md) (เฉพาะ Agent 6)
    │     └── 📊 DASHBOARD (#dashboardReturnBtn -> ../index.html) [คลิกเพื่อกลับหน้าหลัก]
    │
    ├── Tier 1.2: Supreme Command Nav (7 Agents Grid)
    │     ├── [🏛️ ssot]   : MASTER_SSOT_STITCH_VIEWER.html (แชท 577 ภาพ สู่แกนเวลาเดียว)
    │     ├── [🎯 agent1] : TARGET_FOCUS_SELECTOR.html (คลัง 59 รายชื่อบุคคล & ไทม์ไลน์)
    │     ├── [🕸️ agent2] : BENEFICIARY_NETWORK_DASHBOARD.html (ผังเส้นทางเงิน 4 เลน 10 บัญชี)
    │     ├── [🧠 agent3] : CHAT_FORENSIC_VECTOR_EXPLORER.html (นิติภาษาศาสตร์ & สลิป 300 DPI)
    │     ├── [⚖️ agent4] : INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html (สำนวนฟ้อง 6 จำเลย 26+ กระทง)
    │     ├── [⏱️ agent5] : VECTOR_EVIDENCE_DASHBOARD.html & TIMELINE_11D_DASHBOARD.html (ไทม์ไลน์ 11 มิติ & ซักค้าน)
    │     └── [👑 agent6] : AGENT6 Native Command Center (ประธานศาลฎีกา คุม 5 เอเจนต์)
    │
    ├── Tier 2: Contextual Sub-tabs (แถบย่อยตามบริบทของแต่ละเอเจนต์)
    │     ├── สำหรับ ssot   : [⚡ แถบลื่นไหลพิเศษ] | [📜 แถบแสดงทั้งหมด]
    │     ├── สำหรับ agent1 : [🎯 แถบคลังสารบบรายชื่อบุคคล]
    │     ├── สำหรับ agent2 : [🕸️ แถบสารบบบัญชีผู้รับโอนเงิน]
    │     ├── สำหรับ agent3 : [🧠 แถบผังความเชื่อมโยงบุคคล] | [📜 แถบแฟ้มชุดเหตุการณ์พยาน]
    │     ├── สำหรับ agent4 : [📁 สำนวนฟ้องร้อง] | [⚖️ บัญชีกระทง] | [📜 หมายเรียก Statement] | [🏛️ คำร้อง ปปง.]
    │     └── สำหรับ agent5 : [📑 แฟ้มสารบบพยานหลักฐาน] | [⏱️ สารบบไทม์ไลน์ 11 มิติ]
    │
    └── Tier 3 & Tier 4 (เฉพาะ Agent 6 Native):
          ├── 🎭 ๑. Cross-Exam Simulator (ห้องจำลองซักค้านพยาน ๓ สเต็ป)
          ├── 🔄 ๒. Civil-to-Criminal Flip Engine (พลิกคดีแพ่งเป็นอาญา)
          ├── 🌊 ๓. Urgency Heatmap (คลื่นจิตวิทยา ๔ ระลอก)
          ├── 🛡️ ๔. Defense-Buster Matrix (ตารางทำลาย ๕ ข้อต่อสู้อมตะ)
          ├── 📑 ๕. 1-Click Court Exhibit Generator (หมาย จ.๑ ถึง จ.๓๐)
          └── 🛡️ ๖. 6-Agent Deep Forensic Suite (task4_six_agents_dashboard.html)
```

---

## 📋 ๓. ตารางควบคุมการเชื่อมโยงระบบ (Navigation Routing Control Matrix)

| # | ตำแหน่งเริ่มต้น | ปุ่ม / ทริกเกอร์ที่กด | เป้าหมายที่ระบบต้องไป | ค่า Hash / Action | หมายเหตุ |
|---|---|---|---|---|---|
| **1** | `index.html` | ปุ่ม Timeline (งานที่ ๔ SSOT ↗) | `EDOK_NUI/AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html#ssot` | `#ssot` | วิ่งตรงข้ามไฟล์แบบ Direct Navigation |
| **2** | หน้า 6 Agents | ปุ่ม `📊 DASHBOARD` (`#dashboardReturnBtn`) | `../index.html` | - | เด้งกลับมาที่หน้าหลัก `index.html` ตัวเต็ม |
| **3** | หน้า 6 Agents | การ์ด `[1] SSOT Stream` | `frame_ssot` (MASTER_SSOT_STITCH_VIEWER.html) | `#ssot` | แสดงสตรีมแชท ๕๗๗ ภาพ |
| **4** | หน้า 6 Agents (SSOT) | ปุ่ม `⚡ แถบลื่นไหลพิเศษ` | `switchPage1Tab('PAGE')` | `page1_page` | สลับโหมดแบ่งหน้าลื่นไหล |
| **5** | หน้า 6 Agents (SSOT) | ปุ่ม `📜 แถบแสดงทั้งหมด` | `switchPage1Tab('ALL')` | `page1_all` | สลับโหมดแสดงภาพทั้งหมด |
| **6** | หน้า 6 Agents | การ์ด `Agent 3: นิติภาษา` | `frame_agent3` (CHAT_FORENSIC_VECTOR_EXPLORER.html) | `#agent3` | แสดงแดชบอร์ด Agent 3 |
| **7** | หน้า 6 Agents (Agent 3) | ปุ่ม `🧠 แถบผังความเชื่อมโยงบุคคล` | `switchP3Tab('matrix')` | `p3_matrix` | สลับดูเมทริกซ์ความสัมพันธ์บุคคล |
| **8** | หน้า 6 Agents (Agent 3) | ปุ่ม `📜 แถบแฟ้มชุดเหตุการณ์พยาน` | `switchP3Tab('incidents')` | `p3_incidents` | สลับดูรายการ ๒๔ เหตุการณ์สมบูรณ์ |
| **9** | หน้า 6 Agents | การ์ด `Agent 4: สำนวนฟ้อง` | `frame_agent4` (INDIVIDUAL_COURT_INDICTMENT_DASHBOARD.html) | `#agent4` | แสดงแดชบอร์ดสำนวนฟ้อง ๖ จำเลย |
| **10** | หน้า 6 Agents (Agent 4) | ปุ่ม `📁 สำนวนฟ้องร้องแยกบุคคล` | `switchTab('defendants')` | `p4_defendants` | สลับดูสำนวนรายบุคคล |
| **11** | หน้า 6 Agents (Agent 4) | ปุ่ม `⚖️ แถบบัญชีกระทงความผิด` | `switchTab('counts')` | `p4_counts` | สลับดู ๒๖ กระทง ป.อ. ม.๙๑ |
| **12** | หน้า 6 Agents (Agent 4) | ปุ่ม `📜 คำขอออกหมายเรียก Statement` | `switchTab('subpoena')` | `p4_subpoena` | สลับดูแบบคำขอหมายเรียกบัญชี |
| **13** | หน้า 6 Agents (Agent 4) | ปุ่ม `🛡️ หนังสือคำร้องขออายัดทรัพย์ ปปง.` | `switchTab('amlc')` | `p4_amlc` | สลับดูแบบคำร้องอายัดทรัพย์ |
| **14** | หน้า 6 Agents | การ์ด `👑 Agent 6: ประธานศาลฎีกา` | `nativeAgent6Container` | `#agent6` | แสดงศูนย์บัญชาการสูงสุด |
| **15** | หน้า 6 Agents (Agent 6) | แท็บ `🛡️ ๖. 6-Agent Deep Forensic` | `btab-task4` ➔ `task4_six_agents_dashboard.html` | `task4` | โหลด Task 4 Iframe ปลอดข้อผิดพลาด |

---

## 🛡️ ๔. ข้อกำหนดการตรวจสอบก่อนคอมมิต (Pre-Commit Verification Checklist)

ก่อนที่จะทำการคอมมิตโค้ดหรือปิดงาน ให้ตรวจสอบ ๔ ขั้นตอนตามลำดับเสมอ:
1. **[ ] ตรวจสอบความสมบูรณ์ของ `index.html`:** จำนวนบรรทัดต้องไม่ต่ำกว่า 9,700 บรรทัด (ห้ามเหลือแค่หลักร้อย)
2. **[ ] ตรวจสอบพาธสัมพัทธ์:** ค้นหา `href="/` และ `src="/` หากพบพาธขึ้นต้นด้วย slash นอกเหนือจากโปรโตคอลภายนอก ต้องแก้เป็นพาธสัมพัทธ์ทันที
3. **[ ] ตรวจสอบแท็ก HTML ปิด:** ตรวจสอบ `#dashboardReturnBtn` ต้องปิดด้วย `</a>` ไม่ใช่ `</button>`
4. **[ ] ตรวจสอบการทำงานแบบ 2-Way บน Browser จริง:**
   - เปิด `index.html` กด Timeline ➔ วิ่งเข้าสู่ `AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html#ssot` สำเร็จ
   - กดปุ่ม `📊 DASHBOARD` ➔ เด้งกลับมาที่ `index.html` สำเร็จ
   - กดปุ่มแถบย่อย SSOT, Agent 3, Agent 4, Task 4 ➔ สลับเนื้อหาได้โดยไม่เด้งหลุด
