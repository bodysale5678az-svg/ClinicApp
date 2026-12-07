# Class Diagram

**Scope:** the domain model + the Identity extensions + the services the controllers call.

```mermaid
classDiagram
    direction LR

    class Specialization {
        +int Id
        +string Name
        +string? Description
        +List~Doctor~ Doctors
    }

    class Doctor {
        +int Id
        +string Name
        +string Phone
        +decimal ConsultationFee
        +string? ImageUrl
        +int SpecializationId
        +Specialization? Specialization
        +List~Appointment~ Appointments
    }

    class Patient {
        +int Id
        +string Name
        +string Phone
        +int Age
        +string Gender
        +List~Appointment~ Appointments
    }

    class Appointment {
        +int Id
        +DateTime AppointmentDate
        +string Status
        +string? Notes
        +string? Diagnosis
        +int DoctorId
        +Doctor? Doctor
        +int PatientId
        +Patient? Patient
    }

    class ClinicSettings {
        +int Id
        +string ClinicName
        +TimeSpan OpenTime
        +TimeSpan CloseTime
        +TimeSpan? BreakStart
        +TimeSpan? BreakEnd
        +string WorkingDays
        +int SlotMinutes
    }

    class ApplicationUser {
        +string FullName
        +string Address
        +int? DoctorId
        +Doctor? Doctor
        +int? PatientId
        +Patient? Patient
    }

    class IdentityUser {
        +string Id
        +string? UserName
        +string? Email
        +string? PasswordHash
        +string? PhoneNumber
    }

    class BookingRules {
        <<static service>>
        +Validate(candidate, settings, existing, now, ignoreAppointmentId) IReadOnlyList~FieldError~
        +IsWorkingDay(settings, day) bool
        +Format(time) string
    }

    class CancellationRules {
        <<static service>>
        +WhyCannotCancel(appointment, currentPatientId) string?
    }

    class FieldError {
        <<record>>
        +string Field
        +string Message
    }

    class RoleNames {
        <<static>>
        +string Admin
        +string Doctor
        +string Patient
        +string Staff
        +ToArabic(role) string
    }

    class ApplicationDbContext {
        <<IdentityDbContext>>
        +DbSet~Specialization~ Specializations
        +DbSet~Doctor~ Doctors
        +DbSet~Patient~ Patients
        +DbSet~Appointment~ Appointments
        +DbSet~ClinicSettings~ ClinicSettings
        #OnModelCreating(modelBuilder)
    }

    Specialization "1" --> "0..*" Doctor : doctors
    Doctor "1" --> "0..*" Appointment : appointments
    Patient "1" --> "0..*" Appointment : appointments
    IdentityUser <|-- ApplicationUser
    ApplicationUser "0..1" --> "0..1" Doctor : DoctorId
    ApplicationUser "0..1" --> "0..1" Patient : PatientId

    ApplicationDbContext ..> Specialization
    ApplicationDbContext ..> Doctor
    ApplicationDbContext ..> Patient
    ApplicationDbContext ..> Appointment
    ApplicationDbContext ..> ClinicSettings

    BookingRules ..> ClinicSettings : reads
    BookingRules ..> FieldError : returns
    CancellationRules ..> BookingRules : shares the "ملغي" status
```

## Design notes the reviewer will ask about

| Decision | Why | Where enforced |
|---|---|---|
| `Specialization → Doctor` is **Restrict** on delete | A specialty with doctors must not vanish from under them | `OnModelCreating` |
| `Patient → Appointment` is **Cascade** | A patient's history has no meaning without the file | same |
| `Doctor → Appointment` is **Restrict** | Deleting a doctor must not silently delete bookings | same |
| `ApplicationUser.DoctorId` / `PatientId` are **unique when not null** | One account per doctor/patient, many accounts with no link | filtered unique indexes |
| Deleting a **user** keeps the master row (`SetNull`) | The appointment history is the clinic's record, not the account's | `DeleteBehavior.SetNull` |
| `Status` is `string`, not an `enum` | Values are Arabic labels shown directly; storing them as text keeps the database readable for staff — at the cost of a typo being possible (see R-2) | `Appointment` |
| Rules live in `Services`, not in the controller | Pure functions → testable without SQL Server → 30 tests in 0.1 s (NFR-01) | `BookingRules`, `CancellationRules` |
| `ClinicSettings` is a **single row** | A mono-clinic; `FirstOrDefaultAsync()` is the convention everywhere | controllers |
| `ApplicationDbContext` inherits `IdentityDbContext<ApplicationUser>` | Identity's tables live in the same database, one connection string | `ApplicationDbContext` |

## Multiplicity reading

- `Doctor "1" --> "0..*" Appointment` — a doctor has zero or more appointments; an appointment has exactly one doctor.
- `ApplicationUser "0..1" --> "0..1" Doctor` — an account may be linked to a doctor row, and a doctor row may have at most one account. Both sides are optional.
