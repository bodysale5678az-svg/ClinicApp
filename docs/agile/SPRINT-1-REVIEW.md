# Sprint 1 review — 2026-12-11

**Sprint goal:** a receptionist can book a valid appointment end to end, and an invalid one is refused by the server.

**Sprint length:** 1 week · **Committed:** 22 points · **Delivered:** 22 points

---

## What was demoed

The demo ran against a fresh database (`ClinicDemo`), Arabic UI, 1366 px.

| # | Story | What the room saw | Accepted |
|---|---|---|---|
| 1 | US-01 Book an appointment | Booked a slot on the next working day at 12:00 → green banner, row appears, URL is `/Appointments` | ✅ |
| 2 | US-01 (repeat) | Pressed **F5** on the list → no duplicate row (POST → redirect → GET) | ✅ |
| 3 | US-01 (phone reuse) | Booked a second time with the same phone → banner said "تم حجز الكشف للمريض" and `/Patient` still showed **one** row | ✅ |
| 4 | US-02 Refuse impossible slots | Booked **Friday 17:15** → **three** messages at once: day off, break, and the conflict on the same field | ✅ |
| 5 | US-02 (hours) | Booked 23:30 → "مواعيد العمل من 09:00 إلى 23:00" | ✅ |
| 6 | US-03 Refuse a double booking | Same doctor, same slot → "هذا الموعد محجوز بالفعل لهذا الطبيب" | ✅ |
| 7 | US-04 Sign in | Logged in as admin → landed on `/Admin`; as patient → `/PatientArea` | ✅ |
| 8 | US-05 Role isolation | Opened `/Admin` while signed in as a patient → `AccessDenied` | ✅ |
| 9 | US-10 Reception dashboard | Today's count, today's list, last five bookings, and the empty state sentence | ✅ |
| 10 | Test suite | `dotnet test` on the projector: **30 passed, 0 failed, 102 ms**, no SQL Server running | ✅ |

## Not accepted / carried over

| Item | Why | Carried to |
|---|---|---|
| Filters on the appointment list | Not in this sprint's commitment; the doctor list filter is client-side only | S3 |
| Doctor writes the diagnosis | `/DoctorArea` is read-only; the `Diagnosis` column exists but no action writes it | S2 |

## Metrics

| | |
|---|---|
| Committed / delivered | 22 / 22 points |
| Build | `dotnet build -warnaserror` → 0 warnings, 0 errors |
| Tests | 30 passed, 0 failed |
| Manual test cases signed | TC-001 … TC-017, TC-034 … TC-039 |
| Defects found during the sprint | 2 — the `net11.0` test project (fixed same day), a malformed doc comment (reverted) |

## Decision log

1. **Rules moved to `Services`** — accepted as an architectural rule for the rest of the project: any `if` answering "can this happen?" is written there first.
2. **No unique index yet** — the conflict rule is checked in code, not enforced by the database. Accepted as a known risk (R-2) with a Sprint 4 owner, because the migration would have invalidated the demo database mid-sprint.
