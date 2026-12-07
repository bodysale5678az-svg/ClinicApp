# Activity Diagram

**Use case:** UC-03 — كتابة كشف جديد (Book appointment), including the two alternates and the POST→redirect→GET ending.

```mermaid
flowchart TD
    Start((Start)) --> A1[Reception opens<br/>حجز كشف جديد]
    A1 --> A2[System loads:<br/>- doctor list<br/>- clinic hours / break / working days]
    A2 --> A3[Reception types patient data<br/>and picks doctor + slot]
    A3 --> A4{Submit}

    A4 --> B1[Server: doctor valid and exists?]
    B1 -- No --> E1[Add error on doctor field]
    B1 -- Yes --> B2

    E1 --> B2[Server: validate every slot rule<br/>past · hours · break · day off]
    B2 --> B3{Any rule broken?}
    B3 -- Yes --> E2[Collect messages<br/>do not stop at the first]
    B3 -- No --> B4[Server: same doctor + same slot<br/>with a non-cancelled row?]
    B4 --> B5{Conflict?}
    B5 -- Yes --> E3[Add 'محذوز بالفعل' message]
    B5 -- No --> C1

    E2 --> C2{ModelState valid?}
    E3 --> C2
    C2 -- No --> R1[Rebuild doctor + patient selects<br/>re-fill typed values<br/>return the same view, HTTP 200]
    R1 --> A4

    C2 -- Yes --> D1[Look up Patients by phone]
    D1 --> D2{Patient found?}
    D2 -- No --> D3[Create Patient row]
    D2 -- Yes --> D4[Update name / age / sex]
    D3 --> D5
    D4 --> D5[Attach Appointment]

    D5 --> D6[(One transaction:<br/>SaveChangesAsync)]
    D6 --> D7[TempData Success<br/>new patient or existing?]
    D7 --> D8[302 RedirectToAction Index]

    D8 --> G1[Browser: fresh GET /Appointments]
    G1 --> G2[Authorize + anti-forgery pipeline runs again]
    G2 --> G3[Read appointments with Doctor + Patient<br/>newest first]
    G3 --> G4[Render list + green banner<br/>TempData read once and cleared]
    G4 --> End((End))
```

## Notes

- **One terminal state per decision.** Every diamond in the drawing has exactly two exits and both are drawn; there is no fall-through.
- **The loop back** from the error path to `Submit` is the only cycle, and it is bounded by the user: nothing in the server re-submits on its own.
- **The transaction boundary** is the single `SaveChangesAsync`: a patient created for this booking disappears again if the appointment insert fails (NFR-04).
- **POST → redirect → GET** (drawn as `D8 → G1`) is what makes a browser refresh safe (FR-08).
