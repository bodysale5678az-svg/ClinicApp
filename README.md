# يوجا — نظام إدارة عيادة · Clinic Management System

ASP.NET Core MVC clinic system for a single multi-specialty clinic: reception books and reschedules, the doctor sees the day, the patient sees only their own history, the admin controls users and clinic hours. Arabic UI, right-to-left, no internet needed at runtime.

> **Software Engineering final project.** The evidence the assignment asks for — SRS with functional and non-functional requirements, user stories, UML (use case, class, activity, sequence), an Agile plan with sprints/tasks/milestones/deliverables, test cases, and the implemented application — is linked in the table below. Nothing here is a placeholder.

---

## 1. Quick start

**Requirements**

| Tool | Version used | Check |
|---|---|---|
| .NET SDK | **10.0.x** | `dotnet --version` |
| SQL Server | 2019+ / Express / LocalDB | service `MSSQLSERVER` running |
| `dotnet-ef` | 10.0.x | `dotnet tool install --global dotnet-ef` |

```bash
git clone <this repo> clinic && cd clinic

# 1. connection string — edit hospital/appsettings.json if your instance differs
#    default: Server=.;Database=AlSalehClinicsDb;Trusted_Connection=True;…

# 2. schema + seed (specializations, doctors, clinic hours, roles)
dotnet ef database update --project hospital

# 3. run
dotnet run --project hospital     # http://localhost:5177
```

**LocalDB instead of a full instance** — change `DefaultConnection` to:

```
Server=(localdb)\\MSSQLLocalDB;Database=AlSalehClinicsDb;Trusted_Connection=True;TrustServerCertificate=True
```

**No SQL Server at all?** The rules, the model and all 30 tests still run:

```bash
dotnet test
```

That is the point of NFR-01: nothing that decides a booking needs a database.

---

## 2. First login

1. Open `/Account/RegisterAdmin`.
2. Use an e-mail listed in `hospital/appsettings.json` → `AdminSettings:AdminEmails`.
   The shipped list is `admin@hospital.test`, `mina@hospital.test`, `sale@hospital.test`.
   *(The first account ever registered is also accepted as admin.)*
3. Password: **≥ 6 characters**, no other rule (see `docs/SECURITY.md` S-1).
4. You land on `/Admin`. From there you can create doctor and patient accounts, link them to doctor/patient rows, reset passwords.

> **Do not change `AdminEmails` to a real address and commit it.** It is configuration, not a secret, but it decides who may create an administrator.

---

## 3. What is where

| Folder | Purpose |
|---|---|
| `hospital/` | The application: controllers, views, models, EF Core, migrations, `wwwroot` |
| `hospital/Services/` | **The business rules** — `BookingRules`, `CancellationRules`. Pure functions, no EF, no HTTP |
| `hospital.Tests/` | xUnit. 30 tests over the rules. No database, no web server |
| `docs/requirements/SRS.md` | FR-01 … FR-39, NFR-01 … NFR-12, traceability, risks |
| `docs/agile/PLAN.md` | Epics, user stories with acceptance criteria, 4 sprints, tasks, estimates, retrospective |
| `docs/agile/SPRINT-1-REVIEW.md` | What was demoed, what was accepted, what carried over |
| `docs/agile/SPRINT-1-RETRO.md` | What went well, what did not, five actions with owners |
| `docs/uml/` | Use case, class, activity, sequence — `.md` source **and** rendered `.png` |
| `docs/testing/test-cases.md` | The automated suite mapped to FRs, plus 40 manual cases with sign-off columns |
| `docs/SECURITY.md` | Honest inventory of what is right and what is not yet |
| `docs/presentation/ClinicApp.pptx` | The 15-slide final deck (built by `tools/build_pptx.py`) |
| `tools/capture-docs.mjs` | Regenerates the screenshots in `docs/agile/screenshots/` |

## Screenshots

Captured from the running app with `tools/capture-docs.mjs`, Arabic UI, at the two widths the project commits to (NFR-05):

| Page | 1366 × 768 | 360 × 800 |
|---|---|---|
| Dashboard | ![dashboard](docs/agile/screenshots/s1-dashboard-1366.png) | ![dashboard phone](docs/agile/screenshots/s1-dashboard-360.png) |
| Appointments | ![appointments](docs/agile/screenshots/s1-appointments-1366.png) | ![appointments phone](docs/agile/screenshots/s1-appointments-360.png) |
| Booking form | ![booking](docs/agile/screenshots/s1-booking-form-1366.png) | — |
| Doctors | ![doctors](docs/agile/screenshots/s2-doctors-1366.png) | — |
| Admin console | ![admin](docs/agile/screenshots/s3-admin-1366.png) | — |

---

## 4. The one architectural decision worth knowing

Booking rules used to live inside `AppointmentsController`. They now live in a pure function:

```csharp
// hospital/Services/BookingRules.cs
BookingRules.Validate(appointment, settings, sameDayRows, DateTime.Now, ignoreAppointmentId)
// → IReadOnlyList<FieldError>   (every broken rule, not just the first)
```

The caller supplies **the clock** and **the existing rows**, so a test can say "it is Monday 10:00 and the doctor already has 12:00 booked" and assert the exact messages — in one millisecond, without SQL Server.

The controller keeps only what a controller should: read the data, map errors onto `ModelState`, return the view.

---

## 5. Roles

| Role | Lands on | Can |
|---|---|---|
| `Admin` | `/Admin` | Everything: masters CRUD, users, roles, password resets |
| `Doctor` | `/DoctorArea` | Today's list (read-only today — writing the diagnosis is Sprint 4) |
| `Patient` | `/PatientArea` | Own history, own profile, cancel own future appointment |
| *staff group* | — | `“Admin,Doctor,Patient”` — booking is open to any signed-in role |

Role isolation is enforced by 37 `[Authorize]` attributes, never by hiding a button.

---

## 6. Tests

```bash
dotnet build     # 0 warnings, 0 errors
dotnet test      # Passed! Failed: 0, Passed: 30, Skipped: 0
```

| Suite | Covers | Executed tests |
|---|---|---|
| `BookingRulesTests` | FR-09, FR-10, FR-12, FR-15 | 20 |
| `CancellationRulesTests` | FR-11 | 6 |
| `RoleNamesTests` | FR-34 | 4 |

The manual suite and the known gaps are in [`docs/testing/test-cases.md`](docs/testing/test-cases.md).

---

## 7. Database

One database, seven tables, one migration (`InitialCreate`). Seeded on first migrate: 7 specializations, 8 doctors, the three Identity roles, and one `ClinicSettings` row (09:00–23:00, break 17:00–18:00, Saturday–Thursday, 30-minute slots).

**Backup** (do this; there is no job yet — R-4):

```sql
BACKUP DATABASE AlSalehClinicsDb
TO DISK = 'D:\backup\clinics.bak'
WITH INIT, COMPRESSION, CHECKSUM;
```

Restoring onto a fresh instance and seeing today's appointments is a Sprint 4 deliverable, not a claim.

---

## 8. Status

| | |
|---|---|
| Build | ✅ 0 warnings |
| Tests | ✅ 30 / 30 |
| Sprints 1–2 | Done |
| **Sprint 3** | In progress (filters, empty states, 360 px pass) |
| Sprint 4 | Planned (unique index on slot, password policy, Serilog, backup rehearsal) |

The gaps are written down on purpose: `docs/testing/test-cases.md` §5 and `docs/SECURITY.md` §2. A project with no listed gaps has not been reviewed.

---

## 9. License

MIT — see [LICENSE](LICENSE).

Mahmoud Saleh · Software Engineering, final project · 2026
