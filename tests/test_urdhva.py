import random

from vedic.urdhva import urdhva_model


def test_basic_cases():
    assert urdhva_model(20, 20) == 400
    assert urdhva_model(15, 15) == 225
    assert urdhva_model(0, 200) == 0
    assert urdhva_model(1, 173) == 173
    assert urdhva_model(255, 255) == 65025


def test_invalid_bit_width():
    try:
        urdhva_model(10, 10, bits=7)
        assert False
    except ValueError:
        pass

    try:
        urdhva_model(10, 10, bits=0)
        assert False
    except ValueError:
        pass


def test_input_masking():
    assert urdhva_model(256, 5) == urdhva_model(0, 5)
    assert urdhva_model(511, 3) == urdhva_model(255, 3)


def test_all_8bit_pairs():
    for a in range(256):
        for b in range(256):
            assert urdhva_model(a, b) == a * b


def test_random_16bit_cases():
    for _ in range(500):
        a = random.randint(0, 65535)
        b = random.randint(0, 65535)

        assert urdhva_model(a, b, bits=16) == a * b


if __name__ == "__main__":
    test_basic_cases()
    test_invalid_bit_width()
    test_input_masking()
    test_all_8bit_pairs()
    test_random_16bit_cases()

    print("All Urdhva multiplier tests passed.")