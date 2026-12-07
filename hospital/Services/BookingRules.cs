using hospital.Models;

namespace hospital.Services;

/// <summary>One message attached to one form field of the booking form.</summary>
public sealed record FieldError(string Field, string Message);

/// <summary>
/// FR-09, FR-10: every booking rule, as a pure function.
/// <para>
/// No DbContext, no HTTP, no clock: the caller passes the existing appointments and
/// "now", so the rules are testable without a server and behave the same everywhere.
/// The controller turns this list into <c>ModelState</c> entries; the tests assert on it directly.
/// </para>
/// </summary>
public static class BookingRules
{
    public const string CancelledStatus = "ملغي";

    /// <summary>
    /// Returns every broken rule, not just the first, so the form shows all errors at once.
    /// </summary>
    /// <param name="candidate">The appointment being created or edited (its DoctorId and AppointmentDate are read).</param>
    /// <param name="settings">Clinic hours, break and working days.</param>
    /// <param name="existingAppointments">The doctor's appointments already in the database, including <paramref name="candidate"/> when editing.</param>
    /// <param name="now">"Now" in the clinic's local time zone.</param>
    /// <param name="ignoreAppointmentId">The row being edited, so it does not conflict with itself.</param>
    public static IReadOnlyList<FieldError> Validate(
        Appointment candidate,
        ClinicSettings? settings,
        IEnumerable<Appointment> existingAppointments,
        DateTime now,
        int? ignoreAppointmentId = null)
    {
        var errors = new List<FieldError>();
        var slot = candidate.AppointmentDate;

        if (slot < now)
        {
            errors.Add(Error("لا يمكن الحجز في وقت ماضي"));
        }

        // A missing settings row means "not configured yet", not "closed": skip the rules
        // the settings would have supplied and keep the ones that do not depend on them.
        if (settings is not null)
        {
            var time = slot.TimeOfDay;

            if (time < settings.OpenTime || time >= settings.CloseTime)
            {
                errors.Add(Error($"مواعيد العمل من {Format(settings.OpenTime)} إلى {Format(settings.CloseTime)}"));
            }

            if (!IsWorkingDay(settings, slot.DayOfWeek))
            {
                errors.Add(Error("العيادة مغلقة في هذا اليوم"));
            }

            if (settings.BreakStart is { } breakStart && settings.BreakEnd is { } breakEnd
                && time >= breakStart && time < breakEnd)
            {
                errors.Add(Error($"هذا وقت الراحة ({Format(breakStart)} - {Format(breakEnd)})"));
            }
        }

        var conflict = existingAppointments.Any(other =>
            other.DoctorId == candidate.DoctorId
            && other.AppointmentDate == slot
            && other.Status != CancelledStatus
            && other.Id != ignoreAppointmentId);

        if (conflict)
        {
            errors.Add(Error("هذا الموعد محجوز بالفعل لهذا الطبيب"));
        }

        return errors;

        static FieldError Error(string message) => new(nameof(Appointment.AppointmentDate), message);
    }

    /// <summary>
    /// <c>WorkingDays</c> is a comma-separated list of <see cref="DayOfWeek"/> names.
    /// An empty list is treated as "every day open" so a half-filled settings row cannot lock the clinic.
    /// </summary>
    public static bool IsWorkingDay(ClinicSettings settings, DayOfWeek day)
    {
        var days = settings.WorkingDays
            .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

        if (days.Length == 0)
        {
            return true;
        }

        var name = day.ToString();
        return days.Any(d => string.Equals(d, name, StringComparison.OrdinalIgnoreCase));
    }

    /// <summary>
    /// Formats a clock value for a message.
    /// <para>
    /// <c>TimeSpan.ToString(@"hh\:mm")</c> uses the active culture's time separator, which throws
    /// <see cref="FormatException"/> on Arabic whose separator is not ':'. Invariant formatting
    /// keeps the message readable in every culture the app is switched to.
    /// </para>
    /// </summary>
    public static string Format(TimeSpan time) => time.ToString(@"hh\:mm", System.Globalization.CultureInfo.InvariantCulture);
}
