# Contributing

## Branching

| Branch | Purpose |
|---|---|
| `main` | Always green. Protected: no direct pushes, PR only. |
| `feature/<short>` | New work, e.g. `feature/doctor-diagnosis` |
| `fix/<short>` | A defect, e.g. `fix/booking-break-boundary` |
| `docs/<short>` | Documents only |

## Commit format

```
type(area): short imperative message

Optional body: why, not what. Reference the requirement id.
```

`type` ∈ `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `ci`.
`area` ∈ `booking`, `auth`, `patient`, `doctor`, `admin`, `ui`, `data`, `docs`.

Examples from this project:

```
test(booking): cover the break boundary at 17:00 and 18:00
refactor(booking): move slot rules out of the controller into BookingRules
fix(patient): return 404 for another patient's appointment id
```

## Pull request checklist

- [ ] `dotnet build` → **0 warnings**, 0 errors
- [ ] `dotnet test` → all green
- [ ] Each new rule has a test in `hospital.Tests`
- [ ] No secrets, no connection strings with passwords, no `.bak` files
- [ ] If a document in `docs/` describes the change, it is updated in the same PR
- [ ] Screenshot attached for any UI change

## Definition of done

A story is done when its acceptance criteria pass **and**:

1. the build is warning-free,
2. its rules have tests that do not need a database,
3. the manual test cases for it are signed in `docs/testing/test-cases.md`,
4. the sprint demo can show it in under two minutes.

## Code rules

1. **Any `if` that answers "can this happen?" goes to `Services/` as a pure function** before it is written in a controller. Controllers map `ModelState`, they do not decide.
2. Never build a role string by hand — use `RoleNames`.
3. Every POST: `[ValidateAntiForgeryToken]` and `[Bind(...)]`.
4. Reads use `AsNoTracking()`; lists project only the columns they show.
5. No `catch` that swallows. If you cannot handle it, let `UseExceptionHandler` see it.
6. Arabic UI text lives in the view; Arabic **data-dependent** messages live in `Services/`.
