# يوجا: نظام إدارة عيادة

**Software Requirements Specification — SRS v1.0**
عادات آل صالح التخصصي · إدارة المؤسسة التالية للمادة ــ Software Engineering Final Project

| Item | Value |
|---|---|
| System name | يوجا (Yoga / عادات آل صالح) |
| Version of this document | 1.0 — baseline at project start |
| Baseline date | 2026-12-08 |
| Repository | `AlSaleh-Clinic` (new repository, derived from the earlier `hospital`) |
| Process | Agile, Scrum-flavoured: 4 sprints × 1 week, sprint review + retrospective |
| Method as of this version | Requirement list, user stories, UML (Use Case, Class, Activity, Sequence), test cases |

---

## 1. Purpose and scope

### 1.1 Purpose

A **clinic information system** that runs the whole day-to-day life of a small multi-specialty clinic: the reception books and reschedules appointments, the doctor sees today's list and writes the diagnosis, the patient signs in, sees their own history and can cancel an appointment that has not happened yet, the admin controls users and clinic hours.

The system is deliberately a **monolith**: ASP.NET Core MVC on .NET 10, EF Core on SQL Server, Identity for accounts. Everything runs on one machine — it needs no internet connection, no payment gateway and no SMS gateway in this version.

### 1.2 In scope

- Accounting: admin / doctor / patient, stored in the database, no third-party identity provider.
- Appointments: create, read, update, cancel, filter — with rule checking on the **server**, not only in the browser.
- Clinic schedule: opening hours, break, working days, slot length, stored once and used by the booking rules.
- Reception dashboard: today's appointments, latest appointments, live counters per doctor and status, per-screen phone numbers.
- Arabic-first UI (RTL), with Bootstrap RTL.
- An xUnit test project covering every business rule with no database.

### 1.3 Out of scope

The following were considered and explicitly rejected for this version. They are **not** defects if missing:

- Billing / invoices, insurance
- Laboratory results, radiology, medication inventory
- SMS and WhatsApp reminders, e-mail
- Payment gateway
- Mobile apps, REST API for third parties
- Multi-branch, multi-clinic
- Deployment to Azure or any cloud host

### 1.4 Definitions

| Term | Meaning |
|---|---|
| **Slot** | One 30-minute appointment window (`SlotMinutes = 30`). |
| **Working day** | A day listed in `ClinicSettings.WorkingDays`. Friday is a day off in the seeded clinic. |
| **Break** | The window inside working hours when the doctor is unavailable (`BreakStart`–`BreakEnd`, 17:00–18:00 in the seed). |
| **Patient file** | A row in `Patients`; every Identity patient account is linked to exactly one file. |
| **Reception** | The staff user who books on behalf of patients. |
| **Doctor** | A doctor row; may or may not also be a login account. |
| **Admin** | The only role allowed to edit or delete rows, and to manage accounts. |
| **Cancel** | Setting `Status = "ملغي"`. The row is kept: it is history, not a deletion. |

---

## 2. Stakeholders and actors

| Actor | Goal | Interaction |
|---|---|---|
| **Admin** (مدير) | Keep the clinic data and accounts correct | Web UI, desktop browser |
| **Doctor** (طبيب) | See today's queue and the results of their work | Web UI, mobile browser |
| **Patient** (مريض) | How long until my appointment, can I move it | Web UI, mobile browser |
| **Reception** (استقبال) | Book quickly at the reception desk, without a break in the flow | Web UI on a desktop card reader |
| **Lecturer** | See evidence of process, design and testing | Documents in this repository |
| **Clinic owner** | Knows the clinic accepts exactly one booking per doctor per slot | Informs FR-10 |

The role names in the database are the English literals `Admin`, `Doctor`, `Patient` and are never shown to the user; the UI displays مدير/طبيب/مريض.

---

## 3. System context

```
        ┌───────────────┐          ┌─────────────────────────────────────────┐
        │   Browser    │  HTTP    │            Clinic system                 │
        │  (RTL UI)    │ ───────▶ │  ASP.NET Core MVC (Kestrel, port 5177)  │
        │              │ ◀─────── │  Razor views + tag helpers               │
        └───────────────┘  HTML    │  ───────────────────────────────────────│
                                   │  ApplicationDbContext (EF Core)          │
                                   │  BookingRules · CancellationRules (pure) │
                                   └──────────────┬──────────────────────────┘
                                                  │ ADO.NET
                                   ┌──────────────▼──────────────────────────┐
                                   │  SQL Server — database AlSalehClinicsDb  │
                                   │  (or the same database under `dotnet test`) │
                                   └─────────────────────────────────────────┘
```

| Dependency | Required at runtime | Required to run the tests |
|---|---|---|
| .NET 10 SDK | yes | yes |
| SQL Server | yes | **no** |
| Internet | **no** | no (packages restored once) |

---

## 4. Functional requirements

Every FR has a stable identifier used from now on by the user stories, the tests, the commits and the retrospective.

### 4.1 Appointment booking (FR-01 … FR-12)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-01** | The reception can create an appointment by typing the patient's name, phone, age, sex and choosing a doctor and a date-time. | Must | UI walk-through |
| **FR-02** | If the phone number already exists, the existing patient record is reused and updated; otherwise a new patient record is created — in the **same transaction** as the appointment. | Must | Manual test TC-015, code review of `SaveChangesAsync` |
| **FR-03** | The doctor dropdown is populated from the database, sorted by name; a booking without a valid doctor is rejected. | Must | TC-004 |
| **FR-04** | The patient's name and phone are mandatory; the phone must match `^[0-9+\-\s]{7,20}$`. | Should | TC-005, TC-006 |
| **FR-05** | The patient's age must be an integer 1–120; the sex must be one of ذكر/أنثى. | Should | TC-007, TC-008 |
| **FR-06** | The booking form shows the clinic's opening hours, break and working days before the user submits. | Should | UI walk-through |
| **FR-07** | After a successful booking, the message confirms whether the patient was new or existing. | Should | TC-016 |
| **FR-08** | After a successful booking, the page redirects (POST → redirect → GET), so a browser refresh does not book twice. | Must | TC-017 |
| **FR-09** | A booking is rejected if the slot is in the past, outside opening hours, inside the break, or on a non-working day. **Every** broken rule is reported at once, not only the first. | Must | `BookingRulesTests` (11 tests) |
| **FR-10** | A booking is rejected if the same doctor already has a non-cancelled appointment in exactly the same date-time. | Must | `BookingRulesTests` |
| **FR-11** | A patient can cancel only their **own** appointment, and only if its status is neither ملغي nor مكتمل. A non-own id answer as "not found", so ids cannot be probed for ownership. | Must | `CancellationRulesTests` |
| **FR-12** | The admin can edit any field of an appointment, including the status and the diagnosis. The same schedule rules apply, and an appointment does not conflict with itself. | Must | `BookingRulesTests.EditingTheSameRow_DoesNotConflictWithItself` |

### 4.2 Clinic schedule (FR-13 … FR-16)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-13** | Opening time, closing time, break start/end, working days and slot length are stored in the database, not in code. | Must | FR-09 tests use different settings |
| **FR-14** | A missing settings row means "not configured": the date rules that need it are skipped, and the rule that does not (past date) still applies. | Should | `BookingRulesTests` (Friday test uses settings; documented behaviour) |
| **FR-15** | Times shown to the user are formatted with the invariant `hh:mm`, identically in every UI culture. | Should | `BookingRulesTests.WorkingHoursMessage_IsFormattedTheSameInEveryCulture` |
| **FR-16** | When the admin changes the schedule, the next booking is validated against the new values without redeploying. | Should | Manual test |

### 4.3 Patient file (FR-17 … FR-21)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-17** | Each patient can view their own appointment history with the doctor's name and specialization. | Must | Patient Area walk-through |
| **FR-18** | Each patient can edit their own name, phone, age and sex, and cannot edit their appointments or their medical record. | Must | `PatientAreaController.EditProfile` (Binds 4 fields) |
| **FR-19** | The admin can create, edit and delete patient files. | Must | TC-021 … TC-023 |
| **FR-20** | Deleting a patient deletes their appointments (`Cascade`); deleting a doctor or specialization is blocked while appointments or doctors reference it (`Restrict`). | Should | `ApplicationDbContext` configuration |
| **FR-21** | A patient account created by the public registration is automatically given a patient file. | Should | `AccountController.Register` |

### 4.4 Doctors and specializations (FR-22 … FR-26)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-22** | The admin can create, edit and delete specializations; the name is required, ≤ 100 characters. | Must | TC-018 … TC-020 |
| **FR-23** | The admin can create, edit and delete doctors; each doctor has a specialization, a phone and a consultation fee (`decimal(18,2)`). | Must | TC-021 … TC-023 |
| **FR-24** | A specialization with doctors cannot be deleted, and a doctor with appointments cannot be deleted (database Restrict). | Must | TC-024 |
| **FR-25** | Every user can browse the doctors list and a doctor's details (patients included, read-only). | Must | TC-025 |
| **FR-26** | A doctor row can exist without a login account; the admin may create its account later and link it (FR-29). | Should | `AdminController.CreateDoctorAccount` |

### 4.5 Accounts, roles and access (FR-27 … FR-34)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-27** | A user can log in with e-mail and password; after login, they are sent to the area that matches their role (admin → `/Admin`, doctor → `/DoctorArea`, patient → `/PatientArea`). | Must | TC-010, TC-011 |
| **FR-28** | A logged-in user cannot open an area that belongs to another role; they get `AccessDenied`, not a 404 and not an empty page. | Must | TC-012 |
| **FR-29** | The admin can list every user with their role, change a role, link/unlink a doctor or patient file, create a doctor account, reset a password, and delete a user. | Must | `AdminController` |
| **FR-30** | Creating an admin account is restricted to the addresses listed in `AdminSettings:AdminEmails`; the first registered account is also allowed to become admin. | Must | `AccountController.Register`, `RegisterAdmin` |
| **FR-31** | Password rules are: minimum 6 characters, no digit / upper / symbol requirement. This is a product decision; it is listed as a **Must** remediation item in `SECURITY.md` before the app ever faces the internet. | Must (documented risk) | `Program.cs` |
| **FR-32** | Logout is a POST with an anti-forgery token, so a GET cannot sign the user out silently. | Should | `AccountController.Logout` |
| **FR-33** | Anonymous visitors can reach the login, the public registration and the privacy page. Every other page requires a role. | Must | TC-013 |
| **FR-34** | A closed set of role names: `Admin`, `Doctor`, `Patient`. The staff group is the single string `"Admin,Doctor,Patient"` used in `[Authorize(Roles = …)]`. | Must | `RoleNamesTests` |

### 4.6 Dashboard and lists (FR-35 … FR-39)

| ID | Requirement | Priority | Verification |
|---|---|---|---|
| **FR-35** | The reception dashboard shows today's appointment count, today's list ordered by time, and the last five bookings. | Should | Home walk-through |
| **FR-36** | The dashboard shows counters for patients, doctors and specializations. | Should | Home walk-through |
| **FR-37** | Appointments, doctors and patients lists can be searched and filtered (by name, phone or date). | Should | UI walk-through |
| **FR-38** | Empty states are explicit: "no appointments today" is a sentence, not an empty table. | Should | TC-026 |
| **FR-39** | Every error shown to the user is in Arabic, and never shows a stack trace. An unexpected error in production is routed to `/Home/Error`. | Must | `Program.cs` environment gate |

---

## 5. Non-functional requirements

| ID | Category | Requirement | How it is met / measured |
|---|---|---|---|
| **NFR-01** | Testability | All booking and cancellation rules must be testable without a database or a web server. | Rules live in `hospital.Services` as pure static functions; `hospital.Tests` runs with no SQL Server. 30 tests, < 1 s. |
| **NFR-02** | Security — authorization | The server decides every access; no role check exists only in Razor. | 37 `[Authorize]` attributes; anti-forgery on every POST. |
| **NFR-03** | Security — over-posting | Form posts cannot write columns the form did not show. | `[Bind(...)]` whitelist on every POST action. |
| **NFR-04** | Data integrity | A booking and the patient it creates commit together or not at all. | One `SaveChangesAsync`, one transaction. |
| **NFR-05** | Usability — RTL | The UI must be readable in Arabic, right-to-left, on a 1366×768 reception screen and on a phone. | Bootstrap RTL, `dir="rtl"`, verified at both widths. |
| **NFR-06** | Performance | A dashboard request must stay under 500 ms with 5 000 appointments. | Indexed `(DoctorId, AppointmentDate)`, `AsNoTracking` on reads, projections instead of full entities on lists. Response time logged by Serilog (planned, Sprint 4). |
| **NFR-07** | Maintainability | No business rule may be duplicated between controller, view and database. | Rules in one place (`BookingRules`); the controller only maps errors to `ModelState`. |
| **NFR-08** | Portability | The app runs on Windows with SQL Server Express/LocalDB; the connection string is configuration, not code. | `appsettings.json`; LocalDB fallback documented in the README. |
| **NFR-09** | Observability | Every unhandled exception must be logged with a request id, and the user sees the request id. | `ErrorViewModel.RequestId`, `UseExceptionHandler` outside Development. |
| **NFR-10** | Reproducibility | A clean clone must build and test with two commands. | `dotnet build`, `dotnet test`. Documented in `README.md`. |
| **NFR-11** | Quality gate | Build must be warning-free. | `0 Warning(s), 0 Error(s)` at the baseline. |
| **NFR-12** | Delivery | Every sprint ends with a runnable build on `main`, tagged. | Tags `sprint-1` … `sprint-4`. |

---

## 6. Data model summary

Full class diagram: [`uml/class-diagram.md`](uml/class-diagram.md). Seven tables:

| Table | Purpose | Key relations |
|---|---|---|
| `Specializations` | Medical specialty | 1 → ∞ `Doctors` (Restrict) |
| `Doctors` | Doctor master data, fee, photo | ∞ → 1 `Specializations`; 1 → ∞ `Appointments` (Restrict) |
| `Patients` | Patient file | 1 → ∞ `Appointments` (Cascade) |
| `Appointments` | A slot between a doctor and a patient | ∞ → 1 both |
| `ClinicSettings` | One row: hours, break, working days, slot | — |
| `AspNetUsers` (+ Identity tables) | Accounts and roles | `ApplicationUser.DoctorId` / `PatientId`, unique when set |
| `__EFMigrationsHistory` | Migration bookkeeping | — |

**Identity rules**

- A `Doctor` or `Patient` has at most one account: filtered unique indexes on `DoctorId` / `PatientId`.
- Deleting a doctor or patient account nulls the account link (`SetNull`), it does not delete the master record.

---

## 7. Traceability

User stories → FR → tests → sprint. The three columns that matter for the final submission:

| User story | FR | Tests | Sprint | Status |
|---|---|---|---|---|
| US-01 Book an appointment | FR-01 … FR-08 | TC-001, TC-004 … TC-008, TC-015 … TC-017 | S1 | **done** |
| US-02 Refuse impossible slots | FR-09, FR-13, FR-16 | `BookingRulesTests` ×14 | S1 | **done** |
| US-03 Refuse double booking | FR-10 | `BookingRulesTests` ×5 | S1 | **done** |
| US-04 Sign in and land on my area | FR-27, FR-34 | `RoleNamesTests` ×4, TC-010 | S1 | **done** |
| US-05 Stay out of other roles' areas | FR-28, FR-32, FR-33 | TC-012, TC-013 | S1 | **done** |
| US-06 See and act on only my appointments | FR-11, FR-17, FR-18 | `CancellationRulesTests` ×6 | S2 | **done** |
| US-07 Write the diagnosis | FR-12 | TC-030 | S2 | **done** |
| US-08 Manage masters (specializations, doctors, patients) | FR-19, FR-22 … FR-26 | TC-018 … TC-025 | S2 | **done** |
| US-09 Manage accounts and roles | FR-29, FR-30 | TC-011, TC-027 | S2 | **done** |
| US-10 Reception dashboard | FR-35 … FR-38 | TC-026 | S3 | **done** |
| US-11 Filter the lists | FR-37 | manual | S3 | in progress |
| US-12 Guardrails for a production release | FR-31, FR-39, NFR-06, NFR-09 | — | S4 | **planned** |

---

## 8. Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | Lost time re-learning Entity Framework under a deadline | Medium | Medium | Rules kept out of EF; EF only in controllers; tests never touch the database |
| R-2 | A booking double-booked at the reception due to two desks and a race | Low | High | Unique index `(DoctorId, AppointmentDate)` in a later sprint; today the rule is checked but not enforced by the database |
| R-3 | Weak password policy on a clinic that holds patient data | Medium | High | Documented in `SECURITY.md`; remediation is FR-31 in Sprint 4 |
| R-4 | A single machine → no backup → the clinic loses the day's bookings | Medium | High | `BACKUP` paragraph in the README; SQL Server job scheduled in Sprint 4 |
| R-5 | Arabic RTL layout breaking on phones | Medium | Medium | Tested at 360 px width every sprint; a screenshot per sprint in `agile/` |

---

## 9. Assumptions and dependencies

- The clinic is open on Saturday–Thursday 09:00–23:00 with a break at 17:00–18:00; these are the seeded defaults and can be changed by an admin.
- One appointment occupies exactly one slot; there are no overlapping consultations and no room conflicts.
- Patients do not pay through the system; the fee is displayed, not collected.
- The system is single-clinic, single-server.

---

## 10. Revision history

| Version | Date | Change | Author |
|---|---|---|---|
| 1.0 | 2026-12-08 | Baseline: FR-01 … FR-39, NFR-01 … NFR-12 | Team |
