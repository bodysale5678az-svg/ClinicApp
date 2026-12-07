# Screenshot index

Captured 2026-12-08 from the running app (`http://localhost:5177`) against a fresh demo database (`ClinicDemo`) seeded through the **real booking form** — six bookings, five distinct patients, so the phone-reuse rule (FR-02) is visible in the data, not staged in SQL.

Regenerate with:

```bash
node tools/capture-docs.mjs <admin-email> <password>
```

(The committed script uses Playwright's installed Chrome channel first, so no 150 MB browser download is needed.)

| File | Page | What it proves |
|---|---|---|
| `s1-dashboard-1366.png` / `-360.png` | `/` | FR-35, FR-36 counters and today's list; **FR-38 empty state** ("لا توجد مواعيد مسجلة اليوم") is visible because no booking was made for today; NFR-05 at 360 px: cards stack, no horizontal scroll |
| `s1-appointments-1366.png` / `-360.png` | `/Appointments` | The six bookings, ordered newest first |
| `s1-booking-form-1366.png` | `/Appointments/Create` | FR-06: the clinic-hours banner (09:00–23:00, break 17:00–18:00, Saturday–Thursday) is shown **before** submitting |
| `s2-doctors-1366.png` / `-360.png` | `/Doctor` | FR-23: eight doctors with fee, phone and specialization |
| `s2-specializations-1366.png` / `-360.png` | `/Specialization` | FR-22 |
| `s2-patients-1366.png` / `-360.png` | `/Patient` | FR-19 |
| `s3-admin-1366.png` / `-360.png` | `/Admin` | FR-29: user list with role control and the password-management link |
| `s1-login-1366.png` / `-360.png` | `/Account/Login` | FR-27 |

## What the captures exposed

Two cosmetic defects are visible in `s2-doctors-1366.png` and are **not** fixed at this baseline, on purpose: they are Sprint 3 usability items, not correctness items.

1. The doctors table header says **Specialization** in Latin script inside an Arabic RTL page.
2. The specialization cell has the same issue (`طب الأسنان` is Arabic, the column title is not).

Neither breaks a rule or leaks data. They are logged in the Sprint 3 backlog as polish.
