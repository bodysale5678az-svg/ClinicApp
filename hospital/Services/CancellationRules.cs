using hospital.Models;

namespace hospital.Services;

/// <summary>
/// FR-11: may this patient cancel this appointment?
/// <para>
/// Authorization at the door proves who the caller is; this proves the row is theirs.
/// The ownership test deliberately returns the same answer as a missing row, so the
/// endpoint cannot be used to discover whether an appointment id exists.
/// </para>
/// </summary>
public static class CancellationRules
{
    public const string NotFound = "الموعد غير موجود.";
    public const string AlreadyCancelled = "الموعد ملغي بالفعل.";
    public const string Completed = "مش ممكن إلغاء موعد مكتمل.";

    /// <summary>
    /// Returns <c>null</c> when the cancellation is allowed, otherwise the reason to show.
    /// </summary>
    public static string? WhyCannotCancel(Appointment? appointment, int currentPatientId)
    {
        if (appointment is null || appointment.PatientId != currentPatientId)
        {
            return NotFound;
        }

        return appointment.Status switch
        {
            BookingRules.CancelledStatus => AlreadyCancelled,
            "مكتمل" => Completed,
            _ => null,
        };
    }
}
