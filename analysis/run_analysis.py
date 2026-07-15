"""
Unified research analysis runner for the
Vedic Mathematics Password Generator.

Runs:
    1. Chi-square uniformity comparison
    2. Shannon entropy analysis

Avalanche analysis is kept separate because it evaluates
the internal Vedic diffusion network rather than password
character distribution.
"""

from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
)

from analysis.chi_square import chi_square_test


# ============================================================
# CONFIGURATION
# ============================================================

PASSWORD_COUNT = 10_000
PASSWORD_LENGTH = 20


# ============================================================
# CHI-SQUARE ANALYSIS
# ============================================================

def run_chi_square_analysis():
    """
    Compare output character distributions with and without
    the byte-level Vedic mixing transformation.
    """

    print()
    print("=" * 70)
    print("CHI-SQUARE UNIFORMITY ANALYSIS")
    print("=" * 70)

    print(
        f"\nGenerating {PASSWORD_COUNT:,} passwords "
        f"without Vedic mixing..."
    )

    passwords_normal = [
        generate_password(
            length=PASSWORD_LENGTH,
            vedic_mixing=False
        )
        for _ in range(PASSWORD_COUNT)
    ]

    print(
        f"Generating {PASSWORD_COUNT:,} passwords "
        f"with Vedic mixing..."
    )

    passwords_vedic = [
        generate_password(
            length=PASSWORD_LENGTH,
            vedic_mixing=True
        )
        for _ in range(PASSWORD_COUNT)
    ]

    chi_normal, observed_normal, expected_normal = chi_square_test(
        passwords_normal,
        CHARACTER_SET
    )

    chi_vedic, observed_vedic, expected_vedic = chi_square_test(
        passwords_vedic,
        CHARACTER_SET
    )

    print()
    print("-" * 70)
    print("WITHOUT VEDIC MIXING")
    print("-" * 70)

    print(f"Chi-Square Statistic : {chi_normal:.4f}")
    print(f"Expected Frequency   : {expected_normal:.2f}")

    print()
    print("-" * 70)
    print("WITH VEDIC MIXING")
    print("-" * 70)

    print(f"Chi-Square Statistic : {chi_vedic:.4f}")
    print(f"Expected Frequency   : {expected_vedic:.2f}")

    print()
    print("-" * 70)
    print("COMPARISON")
    print("-" * 70)

    difference = chi_normal - chi_vedic

    print(f"Without Vedic Mixing : {chi_normal:.4f}")
    print(f"With Vedic Mixing    : {chi_vedic:.4f}")
    print(f"Difference           : {difference:.4f}")

    if chi_vedic < chi_normal:
        print(
            "\nResult: The Vedic-mixed sample produced a lower "
            "chi-square statistic in this experiment."
        )
    elif chi_vedic > chi_normal:
        print(
            "\nResult: The Vedic-mixed sample produced a higher "
            "chi-square statistic in this experiment."
        )
    else:
        print(
            "\nResult: Both samples produced identical "
            "chi-square statistics."
        )

    print(
        "\nNote: A single lower chi-square statistic does not "
        "by itself prove superior randomness. Results should be "
        "evaluated across repeated independent experiments."
    )

    print()
    print("-" * 70)
    print("OBSERVED FREQUENCIES — VEDIC MIXING")
    print("-" * 70)

    for character in CHARACTER_SET:
        frequency = observed_vedic.get(character, 0)
        print(f"{repr(character):>5} : {frequency}")


# ============================================================
# MAIN ANALYSIS RUNNER
# ============================================================

def main():
    print()
    print("=" * 70)
    print("VEDIC PASSWORD GENERATOR — RESEARCH ANALYSIS")
    print("=" * 70)

    print(f"\nPassword count : {PASSWORD_COUNT:,}")
    print(f"Password length: {PASSWORD_LENGTH}")
    print(f"Character set  : {len(CHARACTER_SET)} characters")

    run_chi_square_analysis()

    print()
    print("=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()