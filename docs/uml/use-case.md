# Use Case Diagram

**Scope:** the whole clinic system, all three roles plus the anonymous visitor.
Actors are drawn outside the system boundary. Relations: solid line = association, dashed = «include», arrow = generalization of the reception role onto the admin.

```mermaid
flowchart LR
    classDef actor fill:#fff7e6,stroke:#b8860b,stroke-width:2px
    classDef uc fill:#eef4ff,stroke:#2f5fa8
    classDef sys fill:#ffffff,stroke:#2f5fa8,stroke-width:2px,stroke-dasharray:6 4

    subgraph actors_left[" "]
        direction TB
        A1(("زائر<br/>Visitor")):::actor
        A2(("مريض<br/>Patient")):::actor
    end

    subgraph sys["نظام إدارة العيادة"]
        direction TB
        U1["تسجيل الدخول<br/>Log in"]:::uc
        U2["إنشاء حساب<br/>Register"]:::uc
        U3["عرض ملفي<br/>View my profile"]:::uc
        U4["تعديل ملفي<br/>Edit my profile"]:::uc
        U5["عرض مواعيدي<br/>My appointments"]:::uc
        U6["إلغاء موعد<br/>Cancel appointment"]:::uc
        U7["عرض قائمة الأطباء<br/>Browse doctors"]:::uc

        U8["حجز كشف<br/>Book appointment"]:::uc
        U9["التحقق من المواعيد<br/>Validate schedule"]:::uc
        U10["منع التعارض<br/>Prevent double booking"]:::uc
        U11["تعديل وحذف الحجز<br/>Edit / delete appointment"]:::uc
        U12["كتابة التشخيص<br/>Write diagnosis"]:::uc

        U13["إدارة التخصصات<br/>Manage specializations"]:::uc
        U14["إدارة الأطباء<br/>Manage doctors"]:::uc
        U15["إدارة المرضى<br/>Manage patients"]:::uc
        U16["إدارة المستخدمين والأدوار<br/>Manage users & roles"]:::uc
        U17["إعادة تعيين كلمة المرور<br/>Reset password"]:::uc
        U18["عرض لوحة الاستقبال<br/>Dashboard"]:::uc
    end

    subgraph actors_right[" "]
        direction TB
        A3(("استقبال<br/>Reception")):::actor
        A4(("طبيب<br/>Doctor")):::actor
        A5(("مدير<br/>Admin")):::actor
    end

    A1 --- U1
    A1 --- U2
    A1 --- U7
    A2 --- U3
    A2 --- U4
    A2 --- U5
    A2 --- U6
    A3 --- U8
    A3 --- U11
    A3 --- U18
    A3 --- U5
    A4 --- U12
    A4 --- U7
    A4 --- U18
    A5 --- U13
    A5 --- U14
    A5 --- U15
    A5 --- U16
    A5 --- U16 -.->|«include»| U17
    A5 --- U11

    U8 -.->|«include»| U9
    U8 -.->|«include»| U10
    U11 -.->|«include»| U9

    A3 -.->|generalization| A5

    class sys sys
```

## Reading notes

- **«include»** means "always performs". Booking *always* validates the schedule and *always* checks for a conflict, so both are included, never optional.
- **Generalization** — Reception is drawn as a specialization of Admin only in the sense that the same staff member may hold both; the system does not grant admin rights by role inheritance. The extra line exists so the reviewer sees the overlap explicitly; the code enforces the roles separately (`RoleNames.Admin` vs the staff group).
- **`Cancel appointment`** belongs to the patient and is guarded by ownership (FR-11): a patient can cancel only a row whose `PatientId` is their own. This is a **precondition**, not a use-case actor relation, so it is written under the use case, not drawn.
- **`Browse doctors`** is open to every signed-in role, including patients.

## Use case descriptions (the two that carry the most rules)

### UC-03 · Book appointment

| Field | Content |
|---|---|
| **Actor** | Reception |
| **Precondition** | Signed in with any of the three roles. The doctor list is non-empty. |
| **Trigger** | Taps "حجز كشف جديد". |
| **Main flow** | 1. System shows the form with the clinic's hours and break. 2. Reception types name, phone, age, sex and picks a doctor and a slot. 3. System checks the doctor exists. 4. System validates the slot (FR-09) and the conflict (FR-10). 5. System looks up the phone; creates the patient if new. 6. System adds the appointment and saves once. 7. Redirects to the list with a success banner. |
| **Alternate A** | Slot rules broken → stay on the form, show every message, keep the typed values, rebuild the select lists. |
| **Alternate B** | Doctor missing → message on the doctor field; the other rules still run. |
| **Postcondition** | One patient (new or updated) and one appointment exist, or neither does. |
| **Business rules** | BR-1 past slot refused · BR-2 outside hours refused · BR-3 break refused · BR-4 day off refused · BR-5 same doctor + same slot refused unless cancelled · BR-6 phone reused. |

### UC-06 · Cancel appointment

| Field | Content |
|---|---|
| **Actor** | Patient |
| **Precondition** | Signed in with role `Patient`; the account is linked to a patient file. |
| **Main flow** | 1. Patient opens their appointment list. 2. System lists only rows where `PatientId` is theirs. 3. Patient presses "إلغاء". 4. System re-reads the row **with the ownership filter**. 5. System refuses if the status is ملغي or مكتمل. 6. Sets status ملغي, saves, shows a banner. |
| **Alternate** | Id belongs to someone else, or does not exist → **404**, the same answer for both, so ids cannot be probed. |
| **Postcondition** | The row still exists (history), its status is ملغي, and its slot is free for future bookings. |
