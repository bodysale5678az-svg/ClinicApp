# Sprint 1 retrospective — 2026-12-11

**Format:** start / stop / continue, 25 minutes, whole team.
**Rule of the room:** name the decision, not the person.

---

## What went well

| # | Observation | Why it mattered |
|---|---|---|
| 1 | Extracting `BookingRules` made 11 rules testable in one afternoon. | The tests were written the same day the rules moved; no rework later. |
| 2 | Identity's role model took no time at all (`AddIdentity` + `[Authorize]`). | Three areas were protected in a few hours, and the demo could show a real denial. |
| 3 | The manual test script was written **before** the demo, not after. | The demo found nothing the script had not already predicted. |
| 4 | One commit per task with a requirement id in the message. | The review could point at a commit for every accepted story. |

## What did not go well

| # | Observation | Cost | Root cause |
|---|---|---|---|
| 1 | The rules were first written **inside** `AppointmentsController`, and only moved out when the tests were needed. | ~3 hours of moving code and re-checking | We wrote the feature before the question "how will this be proven?" |
| 2 | The test project was scaffolded as `net11.0` while the app is `net10.0`; the first `dotnet test` did not run at all. | 40 minutes | The template default was never checked against the app's target |
| 3 | `RoleNames.Staff` is a comma-joined string; a typo compiles fine and silently denies everyone. | 0 hours lost, but a live hazard | Roles are strings, not a type |
| 4 | A hand edit to `HomeController` (a malformed doc comment claiming a "public landing page") slipped into a commit via `git add -A`. | 15 minutes to notice and revert | Staging everything without reading the diff |

## Actions for Sprint 2

| # | Action | Owner | Due |
|---|---|---|---|
| A-1 | **Any rule goes to `Services/` before it is written in a controller.** No exceptions: if it answers "can this happen?", it is a function. | Backend lead | immediately |
| A-2 | Create every new project with an explicit `-f net10.0`, and run `dotnet test` before writing the first test. | Backend lead | Sprint 2 setup |
| A-3 | Role strings never typed by hand — `RoleNames` only. Add a test that locks the string shape (`RoleNamesTests`, done). | Test lead | Sprint 2 |
| A-4 | Review `git status` before `git add -A`; stage by file name when the change is unrelated to the commit message. | Whole team | immediately |
| A-5 | Every story's acceptance criteria are written **before** the code, in the backlog. | Product owner | Sprint 2 planning |

## One sentence to carry forward

> A requirement that is not tested is a requirement that is not done — and a test written after the code only proves the code does what it already does.
