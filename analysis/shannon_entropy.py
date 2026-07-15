from __future__ import annotations

import math
from collections import Counter

from generator.password_generator import generate_password, CHARACTER_SET


def password_entropy(length: int) -> float:
    if length <= 0:
        raise ValueError("Password length must be greater than zero.")

    return length * math.log2(len(CHARACTER_SET))


def display_entropy(length: int) -> None:
    entropy = password_entropy(length)

    print("PASSWORD ENTROPY ANALYSIS")
    print("-------------------------")
    print(f"Password Length : {length}")
    print(f"Character Set   : {len(CHARACTER_SET)}")
    print(f"Entropy         : {entropy:.2f} bits")


def calculate_shannon_entropy(character_stream: str) -> float:
    character_frequencies = Counter(character_stream)
    total_character_count = len(character_stream)

    entropy_in_bits = 0.0

    for character_count in character_frequencies.values():
        character_probability = character_count / total_character_count
        entropy_in_bits -= character_probability * math.log2(character_probability)

    return entropy_in_bits


def run_shannon_entropy_test(password_length: int = 20, sample_count: int = 100_000) -> dict:
    all_characters: list[str] = []

    for _ in range(sample_count):
        password = generate_password(length=password_length)
        all_characters.extend(password)

    character_stream = "".join(all_characters)

    measured_entropy = calculate_shannon_entropy(character_stream)
    unique_character_count = len(set(character_stream))
    theoretical_maximum_entropy = math.log2(len(CHARACTER_SET))

    return {
        "sample_count": sample_count,
        "password_length": password_length,
        "characters_tested": len(character_stream),
        "character_set_size": len(CHARACTER_SET),
        "unique_characters_observed": unique_character_count,
        "measured_entropy": measured_entropy,
        "theoretical_maximum_entropy": theoretical_maximum_entropy,
        "efficiency_percentage": (measured_entropy / theoretical_maximum_entropy) * 100,
    }


def display_shannon_entropy_results(results: dict) -> None:
    print("SHANNON ENTROPY ANALYSIS")
    print("-------------------------")
    print(f"Passwords Generated  : {results['sample_count']}")
    print(f"Password Length      : {results['password_length']}")
    print(f"Characters Tested    : {results['characters_tested']}")
    print(f"Character Set Size   : {results['character_set_size']}")
    print(f"Unique Chars Seen    : {results['unique_characters_observed']}")

    if results["unique_characters_observed"] != results["character_set_size"]:
        missing_count = results["character_set_size"] - results["unique_characters_observed"]
        print(f"WARNING: {missing_count} character(s) in CHARACTER_SET never appeared in the sample.")

    print(f"Measured Entropy     : {results['measured_entropy']:.6f} bits/character")
    print(f"Theoretical Maximum  : {results['theoretical_maximum_entropy']:.6f} bits/character")
    print(f"Efficiency           : {results['efficiency_percentage']:.2f}%")


if __name__ == "__main__":
    results = run_shannon_entropy_test()
    display_shannon_entropy_results(results)