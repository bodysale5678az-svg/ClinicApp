using System.Globalization;
using hospital.Models;
using hospital.Services;

namespace hospital.Tests;

/// <summary>
/// FR-09 / FR-10: every booking rule the reception form enforces lives in
/// <see cref="BookingRules"/> and is proven here, with no database and no HTTP.
/// The fixed clock is Monday 2026-12-07 10:00 (a working day).
/// </summary>
public sealed class BookingRulesTests
{
    private static readonly DateTime Clock = new(2026, 12, 7, 10, 0, 0);

    private static ClinicSettings Settings() => new()
    {
        Id = 1,
        ClinicName = "عيادات آل صالح التخصصي",
        OpenTime = new TimeSpan(9, 0, 0),
        CloseTime = new TimeSpan(23, 0, 0),
        BreakStart = new TimeSpan(17, 0, 0),
        BreakEnd = new TimeSpan(18, 0, 0),
        WorkingDays = "Saturday,Sunday,Monday,Tuesday,Wednesday,Thursday",
        SlotMinutes = 30,
    };

    private static Appointment At(int day, int hour, int minute = 0) => new()
    {
        DoctorId = 1,
        PatientId = 1,
        AppointmentDate = new DateTime(2026, 12, day, hour, minute, 0),
        Status = "قيد الانتظار",
    };

    private static IReadOnlyList<FieldError> Validate(
        Appointment appointment,
        IEnumerable<Appointment>? existing = null,
        int? ignoreAppointmentId = null)
        => BookingRules.Validate(appointment, Settings(), existing ?? [], Clock, ignoreAppointmentId);

    // ---------- FR-09: no booking in the past ----------

    [Fact]
    public void SlotBeforeNow_IsRejected()
        => Assert.Contains(Validate(At(7, 9)), e => e.Field == nameof(Appointment.AppointmentDate) && e.Message.Contains("ماضي"));

    [Fact]
    public void SlotExactlyNow_IsAccepted_ButOneMinuteEarlierIsNot()
    {
        // "Now" is 10:00:00; the form has minute precision, so 10:00 today is the edge.
        Assert.Empty(Validate(At(7, 10)));
        Assert.Contains(Validate(new Appointment
        {
            DoctorId = 1,
            PatientId = 1,
            AppointmentDate = Clock.AddMinutes(-1),
        }), e => e.Message.Contains("ماضي"));
    }

    [Fact]
    public void SlotInTheFuture_IsAccepted()
        => Assert.Empty(Validate(At(7, 11)));

    // ---------- FR-09: working hours, break, days off ----------

    [Theory]
    [InlineData(8, 30)]   // before opening
    [InlineData(23, 0)]   // at closing
    [InlineData(23, 30)]  // after closing
    public void SlotOutsideWorkingHours_IsRejected(int hour, int minute)
        => Assert.Contains(Validate(At(10, hour, minute)), e => e.Message.Contains("مواعيد العمل"));

    [Theory]
    [InlineData(17, 0)]
    [InlineData(17, 30)]
    public void SlotDuringBreak_IsRejected(int hour, int minute)
    {
        var errors = Validate(At(10, hour, minute));
        Assert.Contains(errors, e => e.Message.Contains("وقت الراحة"));
        Assert.DoesNotContain(errors, e => e.Message.Contains("مواعيد العمل"));
    }

    [Fact]
    public void SlotRightAfterBreak_IsAccepted()
        => Assert.Empty(Validate(At(10, 18)));

    [Fact]
    public void Friday_IsRejected()
    {
        // 2026-12-11 is a Friday.
        var date = new DateTime(2026, 12, 11);
        Assert.Equal(DayOfWeek.Friday, date.DayOfWeek);

        var appointment = At(11, 12);
        var errors = BookingRules.Validate(appointment, Settings(), [], Clock);
        Assert.Contains(errors, e => e.Message.Contains("مغلقة في هذا اليوم"));
    }

    // ---------- FR-10: no double booking for the same doctor ----------

    [Fact]
    public void SameDoctorSameSlot_IsRejected()
    {
        var existing = new[] { At(8, 12) };
        Assert.Contains(Validate(At(8, 12), existing), e => e.Message.Contains("محجوز بالفعل"));
    }

    [Fact]
    public void SameDoctorDifferentSlot_IsAccepted()
        => Assert.Empty(Validate(At(8, 12), [At(8, 13)]));

    [Fact]
    public void OtherDoctorSameSlot_IsAccepted()
    {
        var otherDoctor = At(8, 12);
        otherDoctor.DoctorId = 2;
        Assert.Empty(Validate(At(8, 12), [otherDoctor]));
    }

    [Fact]
    public void CancelledAppointment_DoesNotBlockTheSlot()
    {
        var cancelled = At(8, 12);
        cancelled.Status = "ملغي";
        Assert.Empty(Validate(At(8, 12), [cancelled]));
    }

    [Fact]
    public void CompletedAppointment_StillBlocksTheSlot()
    {
        var completed = At(8, 12);
        completed.Status = "مكتمل";
        Assert.Contains(Validate(At(8, 12), [completed]), e => e.Message.Contains("محجوز بالفعل"));
    }

    // ---------- Order and shape of the result ----------

    [Fact]
    public void EveryBrokenRule_IsReportedAtOnce_SoTheFormShowsAllOfThem()
    {
        // Friday 17:30 — the clinic is closed that day, the slot is inside the break, and the
        // doctor already has that slot booked. Three separate rules, three separate messages.
        var friday = new DateTime(2026, 12, 11, 17, 30, 0);
        Assert.Equal(DayOfWeek.Friday, friday.DayOfWeek);

        var booked = new Appointment { Id = 99, DoctorId = 1, PatientId = 1, AppointmentDate = friday };
        var candidate = new Appointment { DoctorId = 1, PatientId = 1, AppointmentDate = friday };

        var errors = BookingRules.Validate(candidate, Settings(), [booked], Clock);

        Assert.Equal(3, errors.Count);
        Assert.Contains(errors, e => e.Message.Contains("مغلقة في هذا اليوم"));
        Assert.Contains(errors, e => e.Message.Contains("وقت الراحة"));
        Assert.Contains(errors, e => e.Message.Contains("محجوز بالفعل"));
        Assert.All(errors, e => Assert.Equal(nameof(Appointment.AppointmentDate), e.Field));
    }

    [Fact]
    public void EditingTheSameRow_DoesNotConflictWithItself()
    {
        var slot = At(9, 14);
        slot.Id = 42;

        // Ignoring nothing: the row conflicts with itself, which is why Edit passes the id.
        Assert.Contains(Validate(slot, [slot]), e => e.Message.Contains("محجوز بالفعل"));

        // Edit passes ignoreAppointmentId: appointment.Id, so the same row is clean.
        Assert.Empty(Validate(slot, [slot], ignoreAppointmentId: 42));

        // A different row in the same slot still conflicts.
        var other = At(9, 14);
        other.Id = 43;
        Assert.Contains(Validate(slot, [slot, other], ignoreAppointmentId: 42), e => e.Message.Contains("محجوز بالفعل"));
    }

    [Fact]
    public void WorkingHoursMessage_IsFormattedTheSameInEveryCulture()
    {
        // The controller interpolated a TimeSpan with `:hh\:mm` inside an Arabic string.
        // Verified on .NET 10: that does not throw here, but it does follow the culture's
        // time separator. Formatting through BookingRules.Format pins it to 09:00 everywhere,
        // so the message cannot change shape when the UI language changes.
        var settings = new ClinicSettings { OpenTime = new TimeSpan(9, 0, 0), CloseTime = new TimeSpan(23, 0, 0), WorkingDays = "Monday" };
        var saturday = new Appointment { DoctorId = 1, PatientId = 1, AppointmentDate = new DateTime(2026, 12, 12, 8, 0, 0) };

        foreach (var culture in new[] { "en-US", "ar", "ar-SA", "ar-EG" })
        {
            var previous = CultureInfo.CurrentCulture;
            try
            {
                CultureInfo.CurrentCulture = new CultureInfo(culture);
                var errors = BookingRules.Validate(saturday, settings, [], Clock);

                Assert.Contains(errors, e => e.Message.Contains("09:00") && e.Message.Contains("23:00"));
            }
            finally
            {
                CultureInfo.CurrentCulture = previous;
            }
        }
    }
}
