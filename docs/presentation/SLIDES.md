# Final presentation — نظام إدارة عيادة

**15 minutes + 5 questions.** Printed copy of `docs/agile/PLAN.md` on the desk, laptop on the clinic database.
Rule for the whole talk: **never say a word you cannot point at in the code or in a test.**

---

## Slide 1 — The problem (1 min)

> A two-doctor clinic books by phone. The receptionist writes in a paper diary. Two patients show up for the same 12:00 slot because the phone rang twice, and the doctor sees the last patient at 23:30 because nobody noticed the 17:00 break was booked through.

**Say out loud:** "The problem is not the diary. It is that the diary has no rules."

---

## Slide 2 — What we built (1 min)

One ASP.NET Core MVC application, one SQL Server database, three roles, Arabic RTL.

| | |
|---|---|
| Stack | .NET 10 · EF Core · ASP.NET Core Identity · Razor · Bootstrap 5 RTL |
| Size | 9 controllers · 37 views · 7 tables |
| Tests | **30 automated**, all green, no database needed |
| Offline | yes — no internet dependency at runtime |

---

## Slide 3 — The scope we chose, and what we refused (1 min)

State the out-of-scope list in one breath: billing, lab, SMS, payments, mobile apps, cloud.
Then the sentence that earns the mark:

> "Every one of those is a real feature. None of them makes the booking rule correct. We spent the term on the rules."

---

## Slide 4 — Requirements (2 min)

Open `docs/requirements/SRS.md` §4 on the projector.

- **39 functional** requirements, each with an ID used by tests, commits and the retrospective.
- **12 non-functional**, each with a way to check it: NFR-01 testability, NFR-06 500 ms at 5 000 appointments, NFR-05 360 px RTL.

Point at the row that carries the whole project: **FR-09 / FR-10**.

---

## Slide 5 — The design (2 min)

Three diagrams, 20 seconds each, from `docs/uml/`:

1. **Use case** — three actors, and the «include» arrows: booking *always* validates and *always* checks the conflict.
2. **Class** — seven tables, and the two delete behaviours that matter: `Restrict` on doctors, `Cascade` on patients.
3. **Sequence** — the 20-second version: route → cookie → anti-forgery → bind → rules → one `SaveChanges`.

**The line to memorise:** *"Authorization at the door proves who you are. The `PatientId` filter proves the row is yours. Both are required; neither substitutes for the other."*

---

## Slide 6 — The architecture decision that mattered (2 min)

The rules used to live inside the controller. They now live in `hospital/Services/BookingRules.cs` — a pure static function with no database and no clock: the caller passes "now".

```csharp
BookingRules.Validate(appointment, settings, sameDayRows, DateTime.Now, ignoreAppointmentId)
```

Show `BookingRulesTests.cs` and run:

```bash
dotnet test
```

30 tests. One second. No SQL Server.

> "This is the difference between 'we tested it' and 'we can prove it'. A rule inside a controller can only be tested by starting a server and seeding a database. A rule that is a function is tested by calling it."

---

## Slide 7 — Live demo (4 min, scripted — do not improvise)

| Step | Action | What the audience should see |
|---|---|---|
| 1 | Log in as reception | Lands on `/Home`, today's list |
| 2 | Book a valid slot, next working day 12:00 | Green banner, row appears |
| 3 | **F5** | No duplicate row — POST→redirect→GET |
| 4 | Book the same doctor, same slot | "محجوز بالفعل" |
| 5 | Book **Friday 17:15** | **Three** messages at once: day off, break, and conflict |
| 6 | Log in as the patient, open `/Admin` | `AccessDenied`, not a 404 |
| 7 | Cancel an appointment owned by another patient | 404 — same answer as "does not exist" |

If the demo fails: switch to the recorded screenshots in `docs/` and say so. Do not debug live.

---

## Slide 8 — Testing and the honest gap (1.5 min)

- 30 tests, grouped: booking (15), cancellation (6), roles (5 automation + manual TCs).
- Manual script: `docs/testing/test-cases.md`, 40+ cases with columns for initials and date.
- **Say the gap first:** two reception desks booking the same millisecond. The rule is checked, not enforced by an index. Sprint 4. Anyone can ask; nobody can surprise us.

---

## Slide 9 — The Agile trail (1.5 min)

`docs/agile/PLAN.md`:

- 4 sprints, velocity ~20 points, story points per story.
- Each sprint: goal → backlog → tasks with estimates → demo script → retrospective with **what did not go well**.
- The Sprint 1 retrospective says: "the rules were written in the controller before the tests existed" — and the action item is the rule we then applied: *any `if` that answers "can this happen?" goes to `Services/` before it is written in a controller.*

> "The retrospective is the only place a team can be honest in public. Ours has a failed decision in it. That is the point."

---

## Slide 10 — What I would do next (1 min)

| Order | Item | Why |
|---|---|---|
| 1 | Unique index `(DoctorId, AppointmentDate)` | closes R-2 for real |
| 2 | Password policy ≥ 8 + digit | FR-31, `SECURITY.md` |
| 3 | Doctor writes the diagnosis from `/DoctorArea` | FR-12 is documented but not built |
| 4 | Server-side filters with URL state | FR-37 |
| 5 | Integration tests with `WebApplicationFactory` + LocalDB | covers controllers, not just rules |

---

## Anticipated questions

| Question | Answer |
|---|---|
| "Why MVC and not an API + React?" | The clinic runs on one desk, offline. Server-rendered Razor needs no build chain, and every rule stays server-side by construction. An API would add a front-end build and CORS for zero benefit at this size. |
| "Why `string` for status and not an enum?" | The values are shown to staff verbatim. An enum would need a translation layer. The cost is that a typo is possible — which is why the tests assert on the exact literals. |
| "What happens if two staff book at once?" | Today: both may pass the check and one row is still saved twice. Known gap, Sprint 4, unique index. |
| "Is the password policy acceptable?" | No, and it is documented as a risk in `SECURITY.md`. It was a demo decision and it is scheduled for Sprint 4. |
| "Why does `[Required]` on `int DoctorId` matter?" | It never fires: a value type cannot be null, so `0` passes. The real guard is the `AnyAsync` check in the action. This is in the docs on purpose. |
| "How do you know the rules are right?" | A rule that is a function is tested with a fixed clock: 15 cases, including Friday, the break boundary at 17:00 and 18:00, a cancelled row not blocking a slot, and the row not conflicting with itself while editing. |
