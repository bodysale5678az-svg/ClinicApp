# Software Engineering final project — requirements coverage

The assignment asks for a specific set of deliverables. This table says where each one is, so the marker does not have to hunt.

| Requirement | Deliverable | Location | Evidence it exists |
|---|---|---|---|
| **Analyse** | Problem statement, stakeholders, context | `docs/requirements/SRS.md` §1–§3 | Scope decision written down, out-of-scope list explicit |
| **Functional requirements** | 39 identified, IDed, with priority and verification | `docs/requirements/SRS.md` §4 | FR-01 … FR-39 |
| **Non-functional requirements** | 12, each with a measurement | `docs/requirements/SRS.md` §5 | NFR-01 … NFR-12 |
| **User stories** | 12 stories, each with acceptance criteria | `docs/agile/PLAN.md` §2 | "As a … I want … so that", criteria as checkboxes |
| **Agile methodology** | 4 sprints × 1 week, velocity, retrospectives | `docs/agile/PLAN.md` §3, §5 | Sprint goal, backlog, tasks with estimates, demo script, retro incl. a failed decision |
| **Agile evidence** | Sprint review and retrospective, burndown, delivered points | `docs/agile/SPRINT-1-REVIEW.md`, `docs/agile/SPRINT-1-RETRO.md`, `docs/uml/png/agile-evidence.png` | accepted/not-accepted table, metrics, 5 retrospective actions with owners |
| **Tasks** | 6 tasks for Sprint 1 with owner and estimate | `docs/agile/PLAN.md` §3 | table with hours |
| **Milestones** | Sprint exit criteria | `docs/agile/PLAN.md` §3 "DoD" rows | build 0 warnings, tests green, manual TCs signed |
| **Deliverables** | What ships each sprint | `docs/agile/PLAN.md` §3 "Deliverables" rows | per sprint |
| **UML — Use Case** | Actors, system boundary, «include», preconditions | `docs/uml/png/use-case.png` + source in `docs/uml/use-case.md` | rendered image, and slide 6 |
| **UML — Class** | 7 persisted classes + Identity + services, multiplicities, delete rules | `docs/uml/png/class-diagram.png` + `class-diagram.md` | rendered image, and slide 7 |
| **UML — Activity** | Booking flow with every decision branch and the error loop | `docs/uml/png/activity.png` + `activity.md` | rendered image, and slide 8 |
| **UML — Sequence** | 3 conversations: booking, cancellation, login | `docs/uml/png/sequence.png` + `sequence.md` | rendered image, and slide 9 |
| **Implementation** | Working app, three roles, Arabic RTL | `hospital/` | `dotnet run` → `http://localhost:5177` |
| **Framework + database** | ASP.NET Core MVC, EF Core, SQL Server | `hospital/*.csproj`, `Migrations/` | one migration, seven tables |
| **Version control** | git history, branch rules, commit convention | `.git`, `CONTRIBUTING.md` | branch naming, conventional commits, PR checklist |
| **Collaborative development** | PR-only `main`, review checklist, CI | `.github/workflows/ci.yml`, `CONTRIBUTING.md` | CI builds with `-warnaserror` and runs the tests |
| **Modular design** | Rules isolated from transport and storage | `hospital/Services/`, `hospital/Data/` | tests run with no database |
| **Software testing** | 30 automated + 40 manual cases, traceable | `hospital.Tests/`, `docs/testing/test-cases.md` | `dotnet test` → 30 passed |
| **Project documentation** | README, SRS, plan, security, test cases | root + `docs/` | this table |
| **Final presentation** | 10 slides, demo script, Q&A | `docs/presentation/SLIDES.md` | — |

---

## The 60-second version, if you are asked in the corridor

> "Nine controllers, 37 views, seven tables. The thing I would defend is that the booking rules are a pure function with a test around every branch — fifteen of them — and the controllers can't decide anything. The thing I would fix first is that two reception desks booking the same slot in the same millisecond still get two rows, because the rule is checked, not indexed. That's Sprint 4, and it's written down."
