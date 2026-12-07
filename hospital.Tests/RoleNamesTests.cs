using hospital;

namespace hospital.Tests;

/// <summary>
/// The role constants are concatenated into <c>[Authorize(Roles = ...)]</c>.
/// Splitting the string back is the framework's job, so the only thing worth
/// asserting is that it still means "all three roles" and never "no roles".
/// </summary>
public sealed class RoleNamesTests
{
    [Fact]
    public void Staff_ContainsEveryRole()
    {
        var split = RoleNames.Staff.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

        Assert.Equal(3, split.Length);
        Assert.Contains(RoleNames.Admin, split);
        Assert.Contains(RoleNames.Doctor, split);
        Assert.Contains(RoleNames.Patient, split);
    }

    [Fact]
    public void RoleNames_HaveNoWhitespace_SoTheAttributeMatchesThem()
    {
        foreach (var role in new[] { RoleNames.Admin, RoleNames.Doctor, RoleNames.Patient })
        {
            Assert.Equal(role.Trim(), role);
            Assert.DoesNotContain(",", role);
        }
    }

    [Theory]
    [InlineData(RoleNames.Admin, "مدير")]
    [InlineData(RoleNames.Doctor, "طبيب")]
    [InlineData(RoleNames.Patient, "مريض")]
    [InlineData("Unknown", "بدون دور")]
    public void ToArabic_IsBilingual_AndNeverReturnsTheDatabaseValue(string role, string expected)
        => Assert.Equal(expected, RoleNames.ToArabic(role));
}
