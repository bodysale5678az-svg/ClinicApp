using System.Globalization;
using hospital.Models;
using hospital.Services;

namespace hospital.Tests;

/// <summary>
/// FR-11: a patient can only cancel an appointment that is theirs, and only while
/// it is still open. The ownership check is the one the old controller got right;
/// the status rules are the ones it missed.
/// </summary>
public sealed class CancellationRulesTests
{
    private static Appointment AppointmentOwnedBy(int patientId, string status = "قيد الانتظار") => new()
    {
        Id = 7,
        DoctorId = 1,
        PatientId = patientId,
        AppointmentDate = new DateTime(2026, 12, 9, 12, 0, 0),
        Status = status,
    };

    [Fact]
    public void OwnPendingAppointment_CanBeCancelled()
        => Assert.Null(CancellationRules.WhyCannotCancel(AppointmentOwnedBy(patientId: 5), currentPatientId: 5));

    [Fact]
    public void OwnConfirmedAppointment_CanBeCancelled()
        => Assert.Null(CancellationRules.WhyCannotCancel(AppointmentOwnedBy(5, "مؤكد"), 5));

    [Fact]
    public void SomeoneElsesAppointment_IsNotVisibleAndNotCancellable()
    {
        var reason = CancellationRules.WhyCannotCancel(AppointmentOwnedBy(patientId: 5), currentPatientId: 6);

        // Same answer as a missing row, so the page cannot be used to probe for ids.
        Assert.Equal(CancellationRules.NotFound, reason);
    }

    [Fact]
    public void AlreadyCancelledAppointment_IsRefused()
        => Assert.Equal(CancellationRules.AlreadyCancelled, CancellationRules.WhyCannotCancel(AppointmentOwnedBy(5, "ملغي"), 5));

    [Fact]
    public void CompletedAppointment_IsRefused()
        => Assert.Equal(CancellationRules.Completed, CancellationRules.WhyCannotCancel(AppointmentOwnedBy(5, "مكتمل"), 5));

    [Fact]
    public void TwoReasonsTexts_AreArabicAndDistinct()
    {
        var messages = new HashSet<string>
        {
            CancellationRules.NotFound,
            CancellationRules.AlreadyCancelled,
            CancellationRules.Completed,
        };

        Assert.Equal(3, messages.Count);
        Assert.All(messages, m => Assert.False(string.IsNullOrWhiteSpace(m)));
    }
}
