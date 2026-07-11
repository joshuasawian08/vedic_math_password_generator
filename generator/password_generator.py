import secrets
import string

from vedic.diffusion import vedic_mix


CHARACTER_SET = (
    string.ascii_lowercase
    + string.ascii_uppercase
    + string.digits
    + "!@#$%^&*()-_=+[]{}<>?/"
)

LIMIT = (256 // len(CHARACTER_SET)) * len(CHARACTER_SET)


def generate_password(
    length: int = 16,
    vedic_mixing: bool = True,
) -> str:

    if length <= 0:
        raise ValueError(
            "Password length must be positive."
        )

    password = []

    while len(password) < length:

        value = secrets.randbits(8)

        if vedic_mixing:
            value = vedic_mix(
                value,
                len(password),
            )

        if value >= LIMIT:
            continue

        password.append(
            CHARACTER_SET[
                value % len(CHARACTER_SET)
            ]
        )

    secrets.SystemRandom().shuffle(password)

    return "".join(password)


if __name__ == "__main__":
    print(generate_password())