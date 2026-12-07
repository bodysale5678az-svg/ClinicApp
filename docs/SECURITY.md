# Security notes

**Status of this file:** honest inventory, not a compliance claim.
Reviewed 2026-12-08 against the code as it stands.

---

## 1. What is already right

| Control | Where | Evidence |
|---|---|---|
| Every POST carries an anti-forgery token | all `[HttpPost]` actions | `[ValidateAntiForgeryToken]` ×N |
| Over-posting blocked | every POST action | `[Bind("…")]` whitelist |
| Role authorization on the server | 37 `[Authorize]` attributes | `Program.cs` + controllers |
| Ownership filtering on patient data | `PatientAreaController` | `.Where(a => a.PatientId == me.PatientId)` and the id filter inside the cancel query |
| Login redirect only to local URLs | `RedirectByRole` | `Url.IsLocalUrl(returnUrl)` |
| Admin registration restricted to configured e-mails | `AccountController` | `AdminSettings:AdminEmails` |
| No stack trace to the user in production | `Program.cs` | `if (!env.IsDevelopment()) UseExceptionHandler("/Home/Error")` |
| Logout is POST-only | `AccountController.Logout` | `[HttpPost] [ActionName("Logout")]` |

---

## 2. Known weaknesses — with the fix and the sprint

| # | Weakness | Impact | Fix | Sprint |
|---|---|---|---|---|
| S-1 | Password policy: length 6, no digit / case / symbol requirement | A clinic password like `123456` is accepted | Raise to ≥ 8 + digit; keep lockout on for repeated failures | S4 |
| S-2 | No lockout (`lockoutOnFailure: false` on login) | Unlimited password guessing | `lockoutOnFailure: true`, 5 attempts / 5 minutes | S4 |
| S-3 | No unique index on `(DoctorId, AppointmentDate)` | Two desks can double-book in a race | Migration with a unique filtered index | S4 |
| S-4 | `AccountController.CreateRoles` writes to the database on a **GET** and uses `.Result` / `.Wait()` | A GET mutates state; a deadlock is possible under load. It is redundant — the migration already seeds the three roles | Delete the action | S4 |
| S-5 | Cookies have no `Secure` flag over plain HTTP | Session can be sniffed on an open Wi-Fi | Deploy behind HTTPS only; `CookieSecurePolicy.Always` | S4 |
| S-6 | No audit trail of who changed an appointment | A booking cannot be traced to a user | `CreatedBy` / `LastModifiedBy` columns + a log table | S5+ (out of scope for the term) |
| S-7 | `RoleNames.Staff` is the literal `"Admin,Doctor,Patient"` | Anyone signed in passes a "staff" check — by design, but easy to misread | Documented; `RoleNamesTests` locks the string | done (documented) |
| S-8 | Patient registration creates a patient file with `Phone = "غير محدد"` | Two self-registered patients have the same placeholder phone; it is not a key, so nothing breaks — but the phone-reuse lookup in booking can match the placeholder | The booking lookup uses the typed phone, not the placeholder; acceptable. Revisit if self-registration grows | monitor |
| S-9 | `[Required]` on non-nullable `int` never fails | `DoctorId = 0` slips past validation; the real guard is the `AnyAsync` check | Kept, with the guard; a nullable `int?` would be cleaner | S4 (cosmetic) |
| S-10 | No HTTPS redirect in Development | Intended: the dev profile is HTTP-only so F5 does not hit an untrusted certificate | Production template keeps `UseHttpsRedirection` | by design |

---

## 3. What is **not** a weakness, and why

| Thing that looks wrong | Why it is right |
|---|---|
| Patient cancellation returns **404** for someone else's row | Returning 403 would confirm the row exists. Identical answers for "not yours" and "does not exist" is the correct behaviour. |
| A cancelled appointment is kept, not deleted | It is the clinic's history, and deleting it would free the slot silently. Status is the right tool. |
| The admin can reset any password | Single-clinic internal tool with a physical owner; the admin is the clinic owner. |
| Diagnostics are in Arabic inside the controller | They depend on data (clinic hours, existing bookings) the view cannot see. Documented in the SRS. |

---

## 4. Data at rest

- Patient data lives in `AlSalehClinicsDb` on the clinic machine. **No backup job exists yet** — this is the largest real risk in the project (R-4), larger than any of S-1 … S-6.
- Restore rehearsal is a Sprint 4 deliverable: take a `.bak`, drop the database, restore it, prove the dashboard still lists today's appointments.
