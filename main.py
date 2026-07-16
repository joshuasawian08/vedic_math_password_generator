"""
VedicPassGen
------------

Command-Line Interface for the Vedic Mathematics Password Generator.

This CLI uses the same research implementation as:

    • api/index.py
    • gui.py
    • generator/password_generator.py

Research Pipeline

    CSPRNG Entropy
            ↓
      256-bit Internal State
            ↓
     8 Vedic Diffusion Rounds
            ↓
      SHA3-512 Conditioning
            ↓
       SHAKE-256 Expansion
            ↓
  Bijective Urdhva Byte Mixing
            ↓
     Rejection Sampling
            ↓
       Secure Password Output
"""

from __future__ import annotations

import math
import sys

from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
    MIN_LENGTH,
    MAX_LENGTH,
)


# ==========================================================
# RESEARCH METRICS
# ==========================================================

VERSION = "2.0"

PIPELINE = [
    "CSPRNG Entropy",
    "256-bit Internal State",
    "8 Vedic Diffusion Rounds",
    "SHA3-512 Conditioning",
    "SHAKE-256 Expansion",
    "Bijective Urdhva Mixing",
    "Rejection Sampling",
]


# ==========================================================
# ENTROPY
# ==========================================================

def calculate_entropy(length: int) -> float:
    """Calculate theoretical password entropy."""

    charset_size = len(CHARACTER_SET)

    if charset_size <= 1:
        return 0.0

    return length * math.log2(charset_size)


# ==========================================================
# STRENGTH
# ==========================================================

def get_strength(entropy: float) -> str:

    if entropy < 60:
        return "Weak"

    if entropy < 80:
        return "Moderate"

    if entropy < 128:
        return "Strong"

    return "Very Strong"


# ==========================================================
# HEADER
# ==========================================================

def print_header():

    print()
    print("=" * 72)
    print("                     VedicPassGen")
    print("      Vedic Mathematics Password Generator")
    print(f"                    Version {VERSION}")
    print("=" * 72)

    print("\nResearch Architecture\n")

    for stage in PIPELINE:
        print(f"  • {stage}")

    print("\n" + "=" * 72)


# ==========================================================
# RESULT
# ==========================================================

def display_results(password: str):

    entropy = calculate_entropy(len(password))

    grover = entropy / 2

    strength = get_strength(entropy)

    print("\nGenerated Password")
    print("-" * 72)
    print(password)

    print("\nSecurity Metrics")
    print("-" * 72)

    print(f"{'Length':30}: {len(password)}")
    print(f"{'Character Set Size':30}: {len(CHARACTER_SET)}")
    print(f"{'Theoretical Entropy':30}: {entropy:.2f} bits")
    print(f"{'Strength Rating':30}: {strength}")
    print(f"{'Grover Estimate':30}: {grover:.2f} bits")

    print("\nResearch Parameters")
    print("-" * 72)

    print(f"{'Secure Entropy Source':30}: Yes")
    print(f"{'Internal State':30}: 256 bits")
    print(f"{'Vedic Diffusion':30}: Enabled")
    print(f"{'Diffusion Rounds':30}: 8")
    print(f"{'SHA3 Conditioning':30}: SHA3-512")
    print(f"{'Output Expansion':30}: SHAKE-256")
    print(f"{'Byte Mixing':30}: Bijective Urdhva")
    print(f"{'Character Extraction':30}: Rejection Sampling")

    print("\nPipeline Summary")
    print("-" * 72)

    print(
        "CSPRNG → 256-bit State → "
        "8 Diffusion Rounds → "
        "SHA3-512 → "
        "SHAKE-256 → "
        "Bijective Mixing → "
        "Rejection Sampling"
    )

    print("=" * 72)


# ==========================================================
# MAIN LOOP
# ==========================================================

def main():

    print_header()

    while True:

        try:

            print()

            user = input(
                f"Password Length ({MIN_LENGTH}-{MAX_LENGTH}) "
                "or Q to quit : "
            ).strip()

            if user.lower() == "q":

                print("\nThank you for using VedicPassGen.\n")
                sys.exit(0)

            length = int(user)

            if length < MIN_LENGTH or length > MAX_LENGTH:

                print(
                    f"\nLength must be between "
                    f"{MIN_LENGTH} and {MAX_LENGTH}.\n"
                )

                continue

            password = generate_password(
                length=length,
                vedic_mixing=True,
            )

            display_results(password)

        except ValueError as exc:

            print(f"\nInput Error : {exc}")

        except KeyboardInterrupt:

            print("\n\nInterrupted.")
            break

        except Exception as exc:

            print(f"\nGeneration Failed : {exc}")


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()