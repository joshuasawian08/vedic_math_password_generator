import math

from generator.password_generator import CHARACTER_SET


def calculate_entropy(length: int) -> float:
    charset_size = len(CHARACTER_SET)

    if charset_size <= 1:
        return 0.0

    return length * math.log2(charset_size)


def get_rating(entropy_bits: float) -> str:
    if entropy_bits < 60:
        return "Weak"

    if entropy_bits < 80:
        return "Moderate"

    if entropy_bits < 128:
        return "Strong"

    return "Very Strong"


def calculate_grover_estimate(entropy_bits: float) -> float:
    return entropy_bits / 2