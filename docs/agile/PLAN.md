# User stories and Agile artefacts

**Project:** Clinic management system · **Product owner role:** the clinic owner (played by the team lead)
**Planning:** 4 sprints × 1 week. Sprint length was chosen because the term allows four working weeks after the baseline.

---

## 1. Epics

| Epic | What it covers | FR |
|---|---|---|
| **E1 — Reception desk** | Booking, validation, rescheduling, cancellation | FR-01 … FR-12 |
| **E2 — Clinic schedule** | Hours, break, working days as data | FR-13 … FR-16 |
| **E3 — Patient** | Own history, own profile, own cancellation | FR-17 … FR-21, FR-11 |
| **E4 — Masters** | Specializations, doctors, patients CRUD | FR-22 … FR-26, FR-19 |
| **E5 — Accounts** | Login, roles, admin console | FR-27 … FR-34 |
| **E6 — Work surfaces** | Dashboard, lists, filters, empty states | FR-35 … FR-39 |

---

## 2. Product backlog

Format: **ID · Title** — *As a `<role>`, I want `<capability>`, so that `<benefit>`.*
Acceptance criteria are the executable definition of done. A story is only "done" when its criteria pass **and** the sprint build is green.

### E1 — Reception desk

**US-01 · Book an appointment** — FR-01 … FR-08
*As a receptionist, I want to book a patient into a doctor's slot in one form, so that a walk-in does not have to wait.*
- [x] The form takes name, phone, age, sex, doctor and date-time.
- [x] Phone `01012345678` and `+20 101 234 5678` are both accepted; `abc` is rejected with an Arabic message.
- [x] Submitting with no doctor selected is rejected; the select is rebuilt with the typed values kept.
- [x] The same phone entered twice reuses the patient row instead of creating a duplicate.
- [x] After success, the list shows a green banner and the URL is `/Appointments` (POST→redirect→GET).
- [x] Refreshing that page does **not** create a second appointment.

**US-02 · Refuse impossible slots** — FR-09, FR-13, FR-16
*As the clinic owner, I want the system to refuse a slot that is in the past, outside hours, on a day off or in the break, so that nobody has to argue about it at the desk.*
- [x] Every broken rule appears at once under the date field.
- [x] Hours come from the database; changing them changes the rule without a build.
- [x] A slot exactly at "now" is accepted; one minute earlier is refused.

**US-03 · Refuse a double booking** — FR-10
*As a doctor, I want two appointments for the same slot to be impossible, so that I never have two patients waiting for one chair.*
- [x] Same doctor + same slot → refused.
- [x] Same doctor + different slot → accepted.
- [x] Different doctor + same slot → accepted.
- [x] A cancelled appointment does not block its slot; a completed one does.

**US-04 … US-09** are listed in the backlog table below; their acceptance criteria are the corresponding tests in `/docs/testing/test-cases.md`.

### E6 — Work surfaces

**US-10 · Reception dashboard** — FR-35, FR-36
*As a receptionist at 8:55, I want today's list and counters on the first screen, so that I know what the day looks like.*
- [x] Today's count, today's list ordered by time, last five bookings.
- [x] Counters: patients, doctors, specializations.

**US-11 · Filter the lists** — FR-37, FR-38
*As a receptionist, I want to type a name or phone and see only matching rows, so that I find a patient among 5 000 in seconds.*
- [ ] Appointments filter by patient name, doctor name and date.
- [ ] Doctors and patients filter by name and phone.
- [ ] Filters keep the URL query so the state survives refresh and can be shared.

**US-12 · Production guardrails** — FR-31, FR-39, NFR-06, NFR-09
*As the clinic owner, I want the system to be safe enough to sit on a clinic network, so that patient data is not lost or leaked.*
- [ ] Password policy raised to ≥ 8 with a digit.
- [ ] Unique database index on `(DoctorId, AppointmentDate)` so a race cannot double-book.
- [ ] Serilog: request id + elapsed time logged; `/health` endpoint.
- [ ] Daily database backup job documented and tested (restore once).

---

## 3. Sprint plan

### Sprint 1 — "A booking that cannot be wrong" (baseline → 2026-12-11)

| | |
|---|---|
| **Goal** | A receptionist can book a valid appointment end to end, and an invalid one is refused by the server. |
| **Sprint backlog** | US-01, US-02, US-03, US-04, US-05, US-10 |
| **Deliverables** | Working booking flow, `BookingRules` extracted and tested, `RoleNames` tested, dashboard counters |
| **Definition of done** | `dotnet build` 0 warnings, `dotnet test` green, manual TC-001 … TC-017 signed |

**Tasks**

| # | Task | Estimate | Owner |
|---|---|---|---|
| 1.1 | Move FR-09/FR-10 rules out of the controller into `Services/BookingRules.cs` | 3 h | Backend lead |
| 1.2 | Same for FR-11 into `Services/CancellationRules.cs` | 1 h | Backend lead |
| 1.3 | Write `BookingRulesTests` (11 cases incl. Friday, break, past, self-edit) | 2 h | Test lead |
| 1.4 | Write `CancellationRulesTests` (6 cases) and `RoleNamesTests` (5) | 1 h | Test lead |
| 1.5 | Fix launch profile so F5 opens the app | 0.25 h | Backend lead |
| 1.6 | Dashboard counters + today list | 2 h | Frontend |

**Sprint 1 demo script** — 4 minutes:
1. Log in as reception → book a valid slot on a working day → green banner.
2. Book the same slot again → refused, one message.
3. Book on Friday at 17:15 → **two** messages at once.
4. `/Appointments/CancelAppointment/999` as another patient → 404, not "forbidden" (no probing).

### Sprint 2 — "Everybody sees only what is theirs" (2026-12-12 → 2026-12-18)

| | |
|---|---|
| **Goal** | Doctor and patient areas are correct and closed to the other roles; admissions mastered. |
| **Sprint backlog** | US-06, US-07, US-08, US-09 |
| **Deliverables** | Doctor area (today + diagnosis), patient area (history + cancel + profile), masters CRUD, admin console |
| **DoD** | TC-018 … TC-032 signed; every area reachable only by its role (TC-012). |

### Sprint 3 — "A desk that is pleasant to work at" (2026-12-19 → 2026-12-25)

| | |
|---|---|
| **Goal** | Filtering, search, empty states, RTL on a phone, and the polish the screenshots exposed. |
| **Sprint backlog** | US-11, usability fixes from the Sprint 2 review, `#P-1`, `#P-2` |
| **Deliverables** | Filterable lists with URL state, empty-state copy, 360 px screenshots |
| **DoD** | Screenshots at 1366 and 360 px in `agile/screenshots/`; no horizontal scroll on a phone. |

**Polish items found by the baseline capture** (filed from `docs/agile/screenshots/README.md`):

| # | Item | Where | Size |
|---|---|---|---|
| P-1 | Doctors table header reads `Specialization` in Latin script inside the Arabic page | `Views/Doctor/Index.cshtml` | S |
| P-2 | `Doctor` form labels use `Specialization` as the display name (`[Display(Name = "Specialization")]`) | `Models/Doctor.cs` | S |

### Sprint 4 — "Safe enough to live on a clinic network" (2026-12-26 → 2027-01-01)

| | |
|---|---|
| **Goal** | Close the security and integrity gaps found in Sprint 3 review; ship the final presentation. |
| **Sprint backlog** | US-12 |
| **Deliverables** | Unique index migration, password policy, Serilog + `/health`, backup/restore rehearsal, final slides |
| **DoD** | Restore from backup demonstrated; `SECURITY.md` remediation items closed or explicitly accepted. |

---

## 4. Backlog table (single view for the report)

| ID | Story | Epic | FR | Sprint | Points | Status |
|---|---|---|---|---|---|---|
| US-01 | Book an appointment | E1 | FR-01 … 08 | S1 | 5 | Done |
| US-02 | Refuse impossible slots | E1, E2 | FR-09, 13, 16 | S1 | 5 | Done |
| US-03 | Refuse a double booking | E1 | FR-10 | S1 | 3 | Done |
| US-04 | Sign in and land on my area | E5 | FR-27, 34 | S1 | 3 | Done |
| US-05 | Stay out of other roles | E5 | FR-28, 32, 33 | S1 | 3 | Done |
| US-06 | See and cancel only my appointments | E3 | FR-11, 17, 18 | S2 | 5 | Done |
| US-07 | Write the diagnosis | E1 | FR-12 | S2 | 2 | Done |
| US-08 | Manage masters | E4 | FR-19, 22 … 26 | S2 | 8 | Done |
| US-09 | Manage accounts and roles | E5 | FR-29, 30 | S2 | 5 | Done |
| US-10 | Reception dashboard | E6 | FR-35, 36 | S1 | 3 | Done |
| US-11 | Filter the lists | E6 | FR-37, 38 | S3 | 5 | In progress |
| US-12 | Production guardrails | E5, E6 | FR-31, 39 | S4 | 8 | Planned |

**Velocity:** Sprint 0 (baseline, partial) 14 points; planned Sprint 1 22 points. This is a plan, not a recorded result — it is corrected in the retrospective every week.

---

## 5. Sprint retrospective — Sprint 1 (template, filled at review)

| What went well | What did not | Action for Sprint 2 |
|---|---|---|
| Extracting `BookingRules` made 11 rules testable in one afternoon | The rules were first written inside the controller; they were only extracted after the tests were needed | Rule: any `if` that answers "can this happen?" goes to `Services/` before it is written in a controller |
| Identity roles took no time thanks to `AddIdentity` | `RoleNames.Staff` is a string, so a typo compiles | Add `RoleNamesTests` (done) and never build role strings by hand again |
| | Test project was created with `net11.0` while the app was `net10.0` | Always create the test project with `-f net10.0` |

---

## 6. Evidence this repository provides

| Required by the assignment | Where |
|---|---|
| Functional requirements | `docs/requirements/SRS.md` §4 |
| Non-functional requirements | `docs/requirements/SRS.md` §5 |
| User stories | this file §2, §4 |
| Sprints, tasks, milestones, deliverables | this file §3 |
| UML diagrams (use case, class, activity, sequence) | `docs/uml/` |
| Test cases | `docs/testing/test-cases.md` + `hospital.Tests` |
| Implemented application | `hospital/` |
| Version control / collaborative development | git history, `CONTRIBUTING.md`, sprint tags |
| Final presentation | `docs/presentation/` (Sprint 4) |
