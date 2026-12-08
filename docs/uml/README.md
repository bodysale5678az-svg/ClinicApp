# UML diagrams

Four views of the same system, in the order a reader should meet them. Each one exists twice:

- **`.md`** — the Mermaid source, readable and diffable in git.
- **`.png`** — the rendered diagram (2400 × 1350), for the Word report and the slides.

| # | Diagram | Source | Image | Slide |
|---|---|---|---|---|
| 1 | Use case | [`use-case.md`](use-case.md) | ![](png/use-case.png) | 6 |
| 2 | Class | [`class-diagram.md`](class-diagram.md) | ![](png/class-diagram.png) | 7 |
| 3 | Activity | [`activity.md`](activity.md) | ![](png/activity.png) | 8 |
| 4 | Sequence | [`sequence.md`](sequence.md) | ![](png/sequence.png) | 9 |

The Agile evidence page is exported alongside them: [`png/agile-evidence.png`](png/agile-evidence.png).

---

## 1. Use case

![](png/use-case.png)

**Reading it:** the actors sit outside the system boundary; the boxes are the use cases they can start. The one dashed arrow is «include» — booking **always** performs the slot validation. Authorization is not drawn as an actor; it is a server-side check on every endpoint (37 `[Authorize]` attributes).

## 2. Class

![](png/class-diagram.png)

**Reading it:** six persisted classes. The multiplicities and the delete behaviour are the parts that matter: `Restrict` on doctor and specialization, `Cascade` on patient, `SetNull` when an account is deleted. `ClinicSettings` hangs off nothing — it is a single configuration row.

## 3. Activity

![](png/activity.png)

**Reading it:** the only cycle is the error return (red), and it is bounded by the user — nothing on the server re-submits on its own. Every decision diamond has exactly two drawn exits.

## 4. Sequence

![](png/sequence.png)

**Reading it:** sign-in, showing why later requests need no database call: the role is inside the encrypted cookie.

---

## Regenerating

The PNGs come from the presentation slides, so there is one source of truth for the drawing:

```bash
python tools/build_pptx.py
# then export slides 6–9 and 14 as PNG (PowerPoint: File > Export, or the COM script used in the build)
```

The Mermaid files are the textual specification; the slide shapes are the drawing. If they disagree, **the Mermaid file wins** and the slide is corrected.
