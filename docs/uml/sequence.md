# Sequence Diagrams

Three diagrams, one per interesting conversation. Participants are the real types.

---

## 1. Book an appointment — the happy path and the refusal path together

```mermaid
sequenceDiagram
    autonumber
    actor R as Reception (browser)
    participant K as Kestrel / Middleware
    participant Auth as Auth(entication/​orization)
    participant C as AppointmentsController
    participant Rules as BookingRules
    participant DB as SQL Server (EF Core)

    R->>K: POST /Appointments/Create (form + anti-forgery)
    K->>Auth: route matches [HttpPost]
    Auth->>Auth: cookie → principal, [Authorize(Staff)] ok
    K->>K: anti-forgery token valid?
    alt token missing / invalid
        K-->>R: 400, action never runs
    end
    K->>C: Create(appointment, patientName, patientPhone, …)
    C->>DB: Doctors.AnyAsync(DoctorId)
    DB-->>C: true
    C->>DB: ClinicSettings.FirstOrDefaultAsync()
    DB-->>C: hours, break, working days
    C->>DB: Appointments of this doctor, this day
    DB-->>C: same-day rows
    C->>Rules: Validate(candidate, settings, sameDay, now)
    Rules-->>C: [] (no errors)

    alt any rule broken
        C->>C: ModelState.AddModelError per FieldError
        C->>DB: rebuild doctor + patient selects
        C-->>R: 200 same view, typed values kept, red messages
    else all rules pass
        C->>DB: Patients.FirstOrDefaultAsync(Phone)
        DB-->>C: null (new patient)
        C->>DB: Add(Patient) + Add(Appointment)
        C->>DB: SaveChangesAsync()  ⟵ one transaction
        DB-->>C: ids assigned
        C->>C: TempData["Success"] = …
        C-->>R: 302 Location: /Appointments
    end
```

**What to point at in the demo:** steps 12–14 are the whole business rule, and they are a pure function — the tests call exactly that line with a fixed clock.

---

## 2. A patient cancels their own appointment (and is stopped when it is not theirs)

```mermaid
sequenceDiagram
    autonumber
    actor P as Patient (browser)
    participant C as PatientAreaController
    participant U as UserManager
    participant DB as SQL Server (EF Core)
    participant Rules as CancellationRules

    P->>C: POST /PatientArea/CancelAppointment/7 (+ token)
    C->>U: GetUserAsync(User)
    U-->>C: me { PatientId = 5 }
    C->>DB: Appointments.FirstOrDefault(a => a.Id == 7 && a.PatientId == 5)
    DB-->>C: row or null
    C->>Rules: WhyCannotCancel(row, currentPatientId: 5)

    alt row is null OR belongs to another patient
        Rules-->>C: "الموعد غير موجود."
        C-->>P: 404 (identical answer for both cases)
    else status is مكتمل
        Rules-->>C: "مش ممكن إلغاء موعد مكتمل."
        C-->>P: 302 back with a red banner
    else status is ملغي
        Rules-->>C: "الموعد ملغي بالفعل."
        C-->>P: 302 back with a red banner
    else cancellable
        Rules-->>C: null
        C->>DB: Status = "ملغي"; SaveChangesAsync()
        C-->>P: 302 with a green banner
    end
```

**The line that matters:** the `PatientId` filter is inside the query, not after it. Filtering after loading would still leak the existence of the row through a different error path.

---

## 3. Login and landing on the right area

```mermaid
sequenceDiagram
    autonumber
    actor V as Visitor
    participant C as AccountController
    participant S as SignInManager / UserManager
    participant DB as Identity tables
    participant Home as Admin / DoctorArea / PatientArea

    V->>C: POST /Account/Login (email, password, token)
    C->>S: PasswordSignInAsync(email, password)
    S->>DB: find user by normalized e-mail
    DB-->>S: user + hash
    S-->>C: Succeeded, cookie issued (claims = sub, email, role)
    C->>S: IsInRoleAsync(Admin) / Doctor / Patient
    S-->>C: first matching role

    alt admin
        C-->>V: 302 /Admin
    else doctor
        C-->>V: 302 /DoctorArea
    else patient
        C-->>V: 302 /PatientArea
    else no role
        C-->>V: 302 /Home
    end

    V->>Home: GET (cookie only, no DB call for authentication)
    Home-->>V: page for that role
```

**Why the cookie matters:** after step 6 the role is inside the encrypted cookie. `UseAuthentication` decrypts it on every request; there is no session table and no per-request user query.
