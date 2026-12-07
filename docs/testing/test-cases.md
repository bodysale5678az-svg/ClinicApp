# Test cases

**Baseline:** 2026-12-08

Two kinds of evidence live here:

- **Automated** — executed by `dotnet test`. No SQL Server, no browser. **30 tests, 0 failures.**
- **Manual** — a script a human follows in the browser. Column *Run* stays "—" until someone writes their initials and the date.

---

## 1. Automated suite

Run:

```bash
dotnet build
dotnet test
```

Expected last line:

```
Passed!  - Failed: 0, Passed: 30, Skipped: 0, Total: 30
```

### 1.1 `BookingRulesTests` — FR-09, FR-10, FR-12

Clock is pinned to **Monday 2026-12-07 10:00**.

| # | Test | FR | Input → expected | Result |
|---|---|---|---|---|
| A-01 | `SlotInTheFuture_IsAccepted` | FR-09 | Mon 11:00 → 0 errors | ✅ |
| A-02 | `SlotExactlyNow_IsAccepted_ButOneMinuteEarlierIsNot` | FR-09 | Mon 10:00 → 0 errors; 09:59 → "ماضي" | ✅ |
| A-03 | `SlotBeforeNow_IsRejected` | FR-09 | Mon 09:00 → "ماضي" | ✅ |
| A-04 | `SlotOutsideWorkingHours_IsRejected` ×3 | FR-09 | 08:30, 23:00, 23:30 → "مواعيد العمل من 09:00 إلى 23:00" | ✅ |
| A-05 | `SlotDuringBreak_IsRejected` ×2 | FR-09 | 17:00, 17:30 → "وقت الراحة (17:00 - 18:00)"; **and no** working-hours error | ✅ |
| A-06 | `SlotRightAfterBreak_IsAccepted` | FR-09 | 18:00 → 0 errors | ✅ |
| A-07 | `Friday_IsRejected` | FR-09 | Fri 12:00 → "العيادة مغلقة في هذا اليوم" | ✅ |
| A-08 | `SameDoctorSameSlot_IsRejected` | FR-10 | doctor 1, two rows 12:00 → "محجوز بالفعل" | ✅ |
| A-09 | `SameDoctorDifferentSlot_IsAccepted` | FR-10 | 12:00 vs 13:00 → 0 errors | ✅ |
| A-10 | `OtherDoctorSameSlot_IsAccepted` | FR-10 | doctor 1 vs doctor 2, 12:00 → 0 errors | ✅ |
| A-11 | `CancelledAppointment_DoesNotBlockTheSlot` | FR-10 | existing status ملغي → 0 errors | ✅ |
| A-12 | `CompletedAppointment_StillBlocksTheSlot` | FR-10 | existing status مكتمل → "محجوز بالفعل" | ✅ |
| A-13 | `EveryBrokenRule_IsReportedAtOnce_SoTheFormShowsAllOfThem` | FR-09 | Fri 17:30 + booked → **exactly 3** messages | ✅ |
| A-14 | `EditingTheSameRow_DoesNotConflictWithItself` | FR-12 | ignoring nothing → conflict; ignoring id 42 → clean; another id in the slot → conflict | ✅ |
| A-15 | `WorkingHoursMessage_IsFormattedTheSameInEveryCulture` | FR-15 | en-US, ar, ar-SA, ar-EG → message always contains `09:00` and `23:00` | ✅ |

### 1.2 `CancellationRulesTests` — FR-11

Patient **5** is the signed-in patient; patient **6** is someone else.

| # | Test | Input → expected | Result |
|---|---|---|---|
| B-01 | `OwnPendingAppointment_CanBeCancelled` | owner 5, ownerId 5, status قيد الانتظار → `null` | ✅ |
| B-02 | `OwnConfirmedAppointment_CanBeCancelled` | status مؤكد → `null` | ✅ |
| B-03 | `SomeoneElsesAppointment_IsNotVisibleAndNotCancellable` | owner 5, ownerId 6 → **`NotFound`** (same as a missing row) | ✅ |
| B-04 | `AlreadyCancelledAppointment_IsRefused` | status ملغي → `AlreadyCancelled` | ✅ |
| B-05 | `CompletedAppointment_IsRefused` | status مكتمل → `Completed` | ✅ |
| B-06 | `TwoReasonsTexts_AreArabicAndDistinct` | the three reasons are distinct and non-empty | ✅ |

### 1.3 `RoleNamesTests` — FR-34

| # | Test | Expected | Result |
|---|---|---|---|
| C-01 | `Staff_ContainsEveryRole` | `"Admin,Doctor,Patient"` splits into exactly 3 | ✅ |
| C-02 | `RoleNames_HaveNoWhitespace_SoTheAttributeMatchesThem` | no role contains a comma or padding — the attribute matches literally | ✅ |
| C-03 | `ToArabic_IsBilingual_AndNeverReturnsTheDatabaseValue` ×4 | مدير / طبيب / مريض / بدون دور | ✅ |

---

## 2. Manual test cases

Prerequisites: `dotnet run` on `http://localhost:5177`. Seeded accounts must exist (see README §5 — register the first admin).

### 2.1 Authentication and access

| # | Title | Steps | Expected | FR | Run |
|---|---|---|---|---|---|
| TC-010 | Login as admin | Go to `/Account/Login`; log in with the admin e-mail/password | Redirected to `/Admin`; the "مدير" badge is visible | FR-27 | — |
| TC-011 | Login as doctor / patient | Same with a doctor account, then a patient account | `/DoctorArea`, `/PatientArea` respectively | FR-27 | — |
| TC-012 | Role isolation | While signed in as a **patient**, open `/Admin` and `/DoctorArea` | `AccessDenied` page (not a 404, not an empty list) | FR-28 | — |
| TC-013 | Anonymous access | Signed out, open `/`, `/Appointments`, `/Patient` | **302** to `/Account/Login?ReturnUrl=…` (verified 2026-12-08) | FR-33 | — |
| TC-032 | Logout is POST | Signed in, GET `/Account/Logout` in a new tab | Confirmation page; the session is **not** ended until the POST | FR-32 | — |

### 2.2 Booking

| # | Title | Steps | Expected | FR | Run |
|---|---|---|---|---|---|
| TC-001 | Valid booking | Book: name, phone `01012345678`, age 30, ذكر, any doctor, next working day 12:00 → حفظ | List opens with a green banner "تم إضافة المريض … وحجز الكشف بنجاح." | FR-01, FR-07 | — |
| TC-004 | No doctor | Same form, doctor left on "-- اختر الطبيب --" | Error on the doctor field; typed values are still there | FR-03 | — |
| TC-005 | Empty phone | Phone left empty | "رقم الهاتف مطلوب" | FR-04 | — |
| TC-006 | Bad phone | Phone `abc` | "رقم الهاتف غير صحيح" | FR-04 | — |
| TC-007 | Age out of range | Age `0` then `121` | "السن يجب أن يكون بين 1 و 120" both times | FR-05 | — |
| TC-008 | No sex | Sex left empty | "النوع مطلوب" | FR-05 | — |
| TC-015 | Phone reuse | Book again with the same phone `01012345678`, different name | Message says "تم حجز الكشف للمريض … بنجاح." (**not** "تم إضافة المريض"); `/Patient` shows one row for that phone | FR-02 | — |
| TC-016 | New vs existing | Compare the two banners from TC-001 and TC-015 | The two wordings are different and match the data | FR-07 | — |
| TC-017 | No double submit on refresh | After TC-001, press F5 | Same list, **no new row**, banner gone | FR-08 | — |
| TC-034 | Past slot | Book yesterday 12:00 | "لا يمكن الحجز في وقت ماضي" | FR-09 | — |
| TC-035 | Friday | Book the coming Friday 12:00 | "العيادة مغلقة في هذا اليوم" | FR-09 | — |
| TC-036 | Break | Book 17:15 today (or tomorrow) | "هذا وقت الراحة (17:00 - 18:00)" | FR-09 | — |
| TC-037 | Outside hours | Book 23:30 | "مواعيد العمل من 09:00 إلى 23:00" | FR-09 | — |
| TC-038 | All at once | Friday 17:15 with a doctor who already has it | **Three** messages under the date at the same time | FR-09, FR-10 | — |
| TC-039 | Double booking | Book the same doctor at the same slot twice | Second attempt → "هذا الموعد محجوز بالفعل لهذا الطبيب" | FR-10 | — |

### 2.3 Patient area

| # | Title | Steps | Expected | FR | Run |
|---|---|---|---|---|---|
| TC-040 | Own history only | Patient list shows only their rows | A booking made for patient A is invisible to patient B | FR-11, FR-17 | — |
| TC-041 | Cancel allowed | Patient cancels a pending appointment | Banner "تم إلغاء الموعد."; the row leaves the active list | FR-11 | — |
| TC-042 | Cancel forbidden | Cancel a مكتمل row | "مش ممكن إلغاء موعد مكتمل."; status unchanged | FR-11 | — |
| TC-043 | Edit own profile | Change phone, save | Saved; re-open shows the new value | FR-18 | — |
| TC-044 | Cannot edit others | Edit the URL to another patient id | 404 / redirected — no other profile is loaded | FR-11 | — |

### 2.4 Masters

| # | Title | Steps | Expected | FR | Run |
|---|---|---|---|---|---|
| TC-018 | Specialization CRUD | Create / edit / delete a specialty with no doctors | All three succeed | FR-22 | — |
| TC-024 | Specialty delete blocked | Delete a specialty that has doctors | DB error surfaced as a message; the row stays | FR-24 | — |
| TC-021 | Doctor CRUD | Create a doctor with fee `150.50` | Saves as `150.50`, not `151` | FR-23 | — |
| TC-022 | Doctor delete blocked | Delete a doctor with appointments | Refused, row stays | FR-24 | — |
| TC-023 | Patient CRUD | Create / edit / delete a patient with no appointments | All three succeed | FR-19 | — |
| TC-025 | Browse doctors as patient | Signed in as a patient, open `/Doctor` and `/Doctor/Details/1` | Read-only, no edit/delete buttons | FR-25 | — |

### 2.5 Accounts

| # | Title | Steps | Expected | FR | Run |
|---|---|---|---|---|---|
| TC-011b | Create doctor account | As admin: create an account for doctor 3 and link it | The doctor can sign in and lands on `/DoctorArea` with doctor 3's data | FR-29 | — |
| TC-027 | Admin e-mail gate | Register with a non-listed e-mail and pick مدير | Refused with "غير مصرّح لك بإنشاء حساب مدير" | FR-30 | — |
| TC-030 | Diagnosis | As doctor, open today's appointment and write a diagnosis | Saved and visible to the patient | FR-12 | — |

### 2.6 Work surfaces

| # | Title | Expected | FR | Run |
|---|---|---|---|---|
| TC-026 | Empty states | With no appointments today, the dashboard says so instead of showing an empty table | FR-38 | — |
| TC-031 | Phone layout | 360 px width, Arabic, every page | No horizontal scroll; nav cards wrap | NFR-05 | — |

---

## 3. Traceability summary

| Requirement | Automated | Manual |
|---|---|---|
| FR-01 … FR-03 | — | TC-001, TC-004 |
| FR-04 … FR-05 | — | TC-005 … TC-008 |
| FR-06 | — | UI walk-through |
| FR-07 … FR-08 | — | TC-015, TC-016, TC-017 |
| FR-09 | A-01 … A-07, A-13 | TC-034 … TC-038 |
| FR-10 | A-08 … A-12 | TC-039 |
| FR-11 | B-01 … B-06 | TC-040 … TC-044 |
| FR-12 | A-14 | TC-030 |
| FR-15 | A-15 | — |
| FR-17 … FR-19 | — | TC-040, TC-043, TC-023 |
| FR-22 … FR-25 | — | TC-018, TC-021, TC-024 |
| FR-27 … FR-30 | C-01 … C-03 | TC-010 … TC-013, TC-027 || FR-32 … FR-33 | — | TC-013, TC-032 |
| FR-34 | C-01 … C-03 | — |
| FR-38 | — | TC-026 |
| NFR-01 | the whole suite runs without SQL Server | — |
| NFR-05 | — | TC-031 |
| NFR-11 | build is 0 warnings | — |

---

## 4. What the automated suite deliberately does **not** cover

Say this before the lecturer asks:

1. **Controllers and views.** They need an ASP.NET host. The plan for Sprint 4 is integration tests with `Microsoft.AspNetCore.Mvc.Testing` against LocalDB; the shape of the controllers (DB queries in actions) makes them the wrong unit to fake with `Moq`.
2. **The database schema.** Covered by the migration, not by a test. A schema test would need a database in CI.
3. **Concurrency.** Two reception desks booking the same slot in the same millisecond is not prevented today: the rule is checked, not enforced by an index. It is a Sprint 4 item (R-2), and it is an honest gap.

---

## 5. Known gaps at this baseline

Three claims from the SRS are **not** true of the code as of 2026-12-08. They are listed here so nobody discovers them during the demo:

| Claim | Reality | Where |
|---|---|---|
| FR-12: the doctor enters the **diagnosis** for a patient | The `Diagnosis` column exists and the admin *Edit* form can write it, but there is no doctor-facing action that writes it. `/DoctorArea` is read-only today. | `DoctorAreaController` (50 lines, one `Index` action) |
| FR-37: appointment and patient lists can be filtered by name/phone/date | Only `/Doctor` has a filter, and it is **client-side** (a `data-search` attribute + JS). Server-side filtering with URL state does not exist. | `Views/Doctor/Index.cshtml`, `DoctorController` |
| FR-26/FR-29: a doctor login and a doctor record share one identity | The admin can create and link accounts, but there is no rule preventing two doctor accounts pointing at the same doctor at the *application* level — only the filtered unique index catches it at save time, after the fact. | `AdminController.LinkDoctor` |

These are the Sprint 4 remediation items alongside US-12. They are also why US-06 and US-07 are marked "done" only for the parts that have a test behind them.
