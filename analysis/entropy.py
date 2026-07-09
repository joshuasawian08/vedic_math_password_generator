import math

from generator.password_generator import CHARACTER_SET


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


if __name__ == "__main__":
    display_entropy(16)