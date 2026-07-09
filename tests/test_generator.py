from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
    _vedic_mix,
)

from analysis.chi_square import chi_square_test
from analysis.entropy import password_entropy


def test_default_length():
    password = generate_password()

    assert len(password) == 16


def test_custom_length():
    password = generate_password(32)

    assert len(password) == 32


def test_invalid_length():
    try:
        generate_password(7)
        assert False
    except ValueError:
        pass


def test_character_set():
    password = generate_password(64)

    for character in password:
        assert character in CHARACTER_SET


def test_vedic_mixing_enabled():
    password = generate_password(
        length=16,
        vedic_mixing=True
    )

    assert len(password) == 16


def test_vedic_mixing_disabled():
    password = generate_password(
        length=16,
        vedic_mixing=False
    )

    assert len(password) == 16


def test_odd_multiplier_generation():
    for position in range(256):
        multiplier = ((position * 37 + 11) % 256) | 1

        assert multiplier % 2 == 1


def test_vedic_mix_output_range():
    for position in range(64):
        for value in range(256):
            mixed = _vedic_mix(value, position)

            assert 0 <= mixed <= 255


def test_chi_square_runs():
    passwords = [
        generate_password(
            vedic_mixing=True
        )
        for _ in range(10000)
    ]

    chi_square, observed, expected = chi_square_test(
        passwords,
        CHARACTER_SET
    )

    assert chi_square >= 0
    assert expected > 0
    assert len(observed) > 0


def test_entropy():
    entropy = password_entropy(16)

    assert entropy >= 100


def test_password_uniqueness():
    passwords = {
        generate_password()
        for _ in range(1000)
    }

    assert len(passwords) > 990


if __name__ == "__main__":
    test_default_length()
    test_custom_length()
    test_invalid_length()
    test_character_set()
    test_vedic_mixing_enabled()
    test_vedic_mixing_disabled()
    test_odd_multiplier_generation()
    test_vedic_mix_output_range()
    test_chi_square_runs()
    test_entropy()
    test_password_uniqueness()

    print("All password generator tests passed.")