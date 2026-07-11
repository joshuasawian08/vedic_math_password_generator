import hashlib

from vedic.urdhva import urdhva_model


def derive_multiplier(position: int) -> int:
    """
    Derive a deterministic odd multiplier from the
    character position using SHA3-256.
    """

    digest = hashlib.sha3_256(
        position.to_bytes(4, "big")
        + b"VEDIC-MULTIPLIER"
    ).digest()

    multiplier = digest[0]

    return multiplier | 1


def vedic_mix(value: int, position: int) -> int:
    """
    Apply deterministic Vedic diffusion to one byte.

    This function does not create entropy.
    It simply transforms an already-random byte.
    """

    multiplier = derive_multiplier(position)

    product = urdhva_model(
        value,
        multiplier,
        bits=8,
    )

    return (product ^ (product >> 8)) & 0xFF