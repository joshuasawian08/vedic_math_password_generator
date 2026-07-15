from __future__ import annotations

from collections import Counter

from generator.password_generator import generate_password, CHARACTER_SET


def chi_square_test(passwords, character_set):
    observed = Counter()

    total_characters = 0

    for password in passwords:
        observed.update(password)
        total_characters += len(password)

    expected = total_characters / len(character_set)

    chi_square = 0.0

    for character in character_set:
        O = observed.get(character, 0)
        E = expected

        chi_square += ((O - E) ** 2) / E

    return chi_square, observed, expected


def p_value_from_chi_square(chi_square_statistic: float, degrees_of_freedom: int):
    try:
        from scipy.stats import chi2
    except ImportError:
        return None

    return chi2.sf(chi_square_statistic, degrees_of_freedom)


def run_chi_square_test(sample_count: int = 10_000, password_length: int = 16) -> dict:
    passwords_without_mixing = [
        generate_password(length=password_length, vedic_mixing=False)
        for _ in range(sample_count)
    ]

    passwords_with_mixing = [
        generate_password(length=password_length, vedic_mixing=True)
        for _ in range(sample_count)
    ]

    chi_square_without_mixing, observed_without_mixing, expected_without_mixing = chi_square_test(
        passwords_without_mixing,
        CHARACTER_SET,
    )

    chi_square_with_mixing, observed_with_mixing, expected_with_mixing = chi_square_test(
        passwords_with_mixing,
        CHARACTER_SET,
    )

    degrees_of_freedom = len(CHARACTER_SET) - 1

    p_value_without_mixing = p_value_from_chi_square(chi_square_without_mixing, degrees_of_freedom)
    p_value_with_mixing = p_value_from_chi_square(chi_square_with_mixing, degrees_of_freedom)

    return {
        "sample_count": sample_count,
        "password_length": password_length,
        "degrees_of_freedom": degrees_of_freedom,
        "expected_frequency": expected_without_mixing,
        "chi_square_without_mixing": chi_square_without_mixing,
        "chi_square_with_mixing": chi_square_with_mixing,
        "p_value_without_mixing": p_value_without_mixing,
        "p_value_with_mixing": p_value_with_mixing,
        "observed_with_mixing": observed_with_mixing,
    }


def display_chi_square_results(results: dict) -> None:
    print("CHI-SQUARE UNIFORMITY ANALYSIS")
    print("--------------------------------")
    print(f"Samples Generated        : {results['sample_count']}")
    print(f"Password Length          : {results['password_length']}")
    print(f"Degrees Of Freedom       : {results['degrees_of_freedom']}")
    print(f"Expected Frequency       : {results['expected_frequency']:.2f}")
    print()
    print(f"Chi-Square (No Mixing)   : {results['chi_square_without_mixing']:.4f}")
    if results["p_value_without_mixing"] is not None:
        print(f"P-Value (No Mixing)      : {results['p_value_without_mixing']:.4f}")
    print()
    print(f"Chi-Square (With Mixing) : {results['chi_square_with_mixing']:.4f}")
    if results["p_value_with_mixing"] is not None:
        print(f"P-Value (With Mixing)    : {results['p_value_with_mixing']:.4f}")
    if results["p_value_with_mixing"] is None:
        print("(Install scipy to see exact p-values: pip install scipy)")
    print()
    print("Observed Frequencies (With Mixing)")
    for character, count in sorted(results["observed_with_mixing"].items()):
        print(f"  {character}: {count}")


if __name__ == "__main__":
    results = run_chi_square_test()
    display_chi_square_results(results)