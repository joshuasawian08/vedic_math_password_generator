import secrets
import string

from vedic.urdhva import urdhva_model


CHARACTER_SET = (
    string.ascii_lowercase
    + string.ascii_uppercase
    + string.digits
    + "!@#$%^&*()-_=+[]{}<>?/"
)

LIMIT = (256 // len(CHARACTER_SET)) * len(CHARACTER_SET)


def _vedic_mix(value: int, position: int) -> int:
    multiplier = ((position * 37 + 11) % 256) | 1
    return urdhva_model(value, multiplier, bits=8) & 0xFF


def generate_password(length: int = 16, vedic_mixing: bool = True) -> str:
    if length < 8:
        raise ValueError("Password length must be at least 8.")

    password = []

    while len(password) < length:
        value = secrets.randbits(8)

        if vedic_mixing:
            value = _vedic_mix(
                value=value,
                position=len(password)
            )

        if value >= LIMIT:
            continue

        index = value % len(CHARACTER_SET)

        password.append(CHARACTER_SET[index])

    secrets.SystemRandom().shuffle(password)

    return "".join(password)


if __name__ == "__main__":
    print(generate_password())