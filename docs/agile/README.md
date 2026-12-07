# Agile evidence

This folder holds the artefacts a sprint review produces, not the plan (the plan is in `../agile/PLAN.md`).

Before you push, create the folders and drop the captures in:

```
docs/agile/
├── PLAN.md                     ← the plan: epics, stories, sprints, tasks
├── SPRINT-1-REVIEW.md          ← what was demoed, what was accepted, what was not
├── SPRINT-1-RETRO.md           ← what went well / what did not / actions
├── SPRINT-2-REVIEW.md
├── SPRINT-2-RETRO.md
├── ...
└── screenshots/
    ├── s1-dashboard-1366.png
    ├── s1-booking-form-1366.png
    ├── s1-booking-errors-1366.png
    ├── s1-dashboard-360.png
    └── ...
```

## Template — sprint review

```markdown
# Sprint N review — YYYY-MM-DD

**Sprint goal:** …
**Attended by:** …

## Demoed (accepted)
| Story | Evidence | Accepted? |
|---|---|---|

## Not accepted / carried over
| Story | Why | Carried to |
|---|---|---|

## Metrics
- Planned points / delivered points
- Build: 0 warnings
- Tests: N passed, 0 failed
```

## Template — retrospective

```markdown
# Sprint N retrospective — YYYY-MM-DD

## What went well
## What did not
## Action for the next sprint (one, with an owner and a deadline)
```

## Screenshot rules

- 1366×768 for the reception desk, 360×800 for the phone.
- Arabic UI only, because it is the default.
- File name: `s<sprint>-<page>-<width>.png`.
- One capture per page that the review will talk about. No annotated screenshots — the annotation goes in the review text.
