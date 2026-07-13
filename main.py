"""
Command-line interface for the Vedic Mathematics Password Generator.

The actual password-generation logic remains in:
    generator/password_generator.py
"""

import math

from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
    MIN_LENGTH,
    MAX_LENGTH,
)


def calculate_entropy(length: int) -> float:
    """
    Calculate theoretical password entropy based on the actual
    character set used by the research generator.
    """

    charset_size = len(CHARACTER_SET)

    if charset_size <= 1:
        return 0.0

    return length * math.log2(charset_size)


def get_rating(entropy_bits: float) -> str:
    """
    Return a simple password strength rating based on
    theoretical entropy.
    """

    if entropy_bits < 60:
        return "Weak"

    if entropy_bits < 80:
        return "Moderate"

    if entropy_bits < 128:
        return "Strong"

    return "Very Strong"


def main():

    print()
    print("=" * 60)
    print("       VEDIC MATHEMATICS PASSWORD GENERATOR")
    print("=" * 60)

    print("\nResearch pipeline:")

    print(
        "CSPRNG -> 256-bit State -> 8 Vedic Diffusion Rounds "
        "-> SHA3-512 Conditioning -> SHAKE-256 Expansion "
        "-> Bijective Urdhva Mixing -> Rejection Sampling"
    )

    while True:

        print("\n" + "-" * 60)

        user_input = input(
            f"Enter password length "
            f"({MIN_LENGTH}-{MAX_LENGTH}), or Q to quit: "
        ).strip()

        if user_input.lower() == "q":
            print("\nExiting Vedic Password Generator.")
            break

        try:
            length = int(user_input)

            if length < MIN_LENGTH or length > MAX_LENGTH:
                print(
                    f"Error: Length must be between "
                    f"{MIN_LENGTH} and {MAX_LENGTH}."
                )
                continue

            # Generate password using the actual research implementation.
            password = generate_password(
                length=length,
                vedic_mixing=True,
            )

            # Calculate theoretical entropy based on actual charset.
            entropy = calculate_entropy(len(password))

            # Idealized generic quantum-search estimate.
            grover_estimate = entropy / 2

            # Determine simple strength rating.
            rating = get_rating(entropy)

            print("\nGenerated Password:")
            print(password)

            print("\nSecurity Information:")
            print(f"  Length              : {len(password)}")
            print(f"  Theoretical Entropy : {entropy:.2f} bits")
            print(f"  Strength Rating     : {rating}")
            print(
                f"  Grover Estimate     : "
                f"{grover_estimate:.2f} bits"
            )

            print("\nArchitecture:")
            print("  Secure Entropy      : Yes")
            print("  Fixed State         : 256 bits")
            print("  Vedic Diffusion     : 8 rounds")
            print("  Conditioning        : SHA3-512")
            print("  Output Expansion    : SHAKE-256")
            print("  Vedic Byte Mixing   : Bijective Urdhva-Tiryagbhyam")
            print("  Character Mapping   : Rejection Sampling")

        except ValueError as exc:
            print(f"Error: {exc}")

        except Exception as exc:
            print(f"Generation failed: {exc}")


if __name__ == "__main__":
    main()