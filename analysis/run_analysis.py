from generator.password_generator import generate_password, CHARACTER_SET
from analysis.chi_square import chi_square_test


passwords_normal = [
    generate_password(vedic_mixing=False)
    for _ in range(10000)
]

passwords_vedic = [
    generate_password(vedic_mixing=True)
    for _ in range(10000)
]

chi_normal, observed_normal, expected_normal = chi_square_test(
    passwords_normal,
    CHARACTER_SET
)

chi_vedic, observed_vedic, expected_vedic = chi_square_test(
    passwords_vedic,
    CHARACTER_SET
)

print("WITHOUT VEDIC MIXING")
print(f"Chi-Square Statistic : {chi_normal:.4f}")
print(f"Expected Frequency   : {expected_normal:.2f}")

print("\nWITH VEDIC MIXING")
print(f"Chi-Square Statistic : {chi_vedic:.4f}")
print(f"Expected Frequency   : {expected_vedic:.2f}")

print("\nObserved Frequencies\n")

for character in CHARACTER_SET:
    print(f"{character}: {observed_vedic.get(character, 0)}")