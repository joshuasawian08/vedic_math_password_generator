from __future__ import annotations

import hashlib
import secrets
import string

from vedic.state import (
    generate_state,
    split_state,
    merge_state,
)

from vedic.rounds import run_rounds
from vedic.urdhva import urdhva_model

# Character set used for password generation.
SYMBOLS = "!@#$%^&*()-_=+[]{};:,."

CHARACTER_SET = (
    string.ascii_lowercase
    + string.ascii_uppercase
    + string.digits
    + SYMBOLS
)

CHARSET_SIZE = len(CHARACTER_SET)

# Rejection sampling limit to eliminate modulo bias.
LIMIT = (256 // CHARSET_SIZE) * CHARSET_SIZE

# Minimum password length, matching the research model's security floor.
MIN_LENGTH = 12

# Block size (in bytes) drawn from the SHAKE-256 stream per iteration.
BLOCK_SIZE = 64

# Domain-separation tag, matching the research model exactly.
DOMAIN_TAG = b"VEDIC-PASSWORD-GENERATOR-V1"


def _create_conditioned_seed() -> bytes:
    """
    Obtain fresh entropy and condition it using SHA3-512.

    Two independent 32-byte draws are taken: ``raw_seed``, which feeds
    the Vedic diffusion network, and ``additional_randomness``, which
    never passes through the diffusion network at all. Both are hashed
    together with the diffused output and a domain-separation tag, so
    the final password's security does not depend solely on the custom
    Vedic diffusion network being correct.
    """
    raw_seed = generate_state()
    additional_randomness = generate_state()

    words = split_state(raw_seed)
    words = run_rounds(words, raw_seed)
    diffused_seed = merge_state(words)

    return hashlib.sha3_512(
        raw_seed
        + additional_randomness
        + diffused_seed
        + DOMAIN_TAG
    ).digest()


def _vedic_mix(value: int, position: int) -> int:
    """
    Apply a byte-level Urdhva-Tiryagbhyam mixing step.

    A position-dependent odd multiplier is derived deterministically
    and combined with the input byte using 8-bit Urdhva-Tiryagbhyam
    multiplication. Only the low byte of the 16-bit product is kept.

    Forcing the multiplier to be odd is what makes this step a
    bijection modulo 256 (see ``tests/test_bijection.py``): taking the
    low byte of ``value * odd_multiplier`` is invertible, so no
    information or uniformity is lost. Folding the high byte in with
    XOR, by contrast, is not guaranteed to be a bijection and would
    reintroduce exactly the kind of skew this project's chi-square
    tests are meant to catch - so the low byte alone is used.

    This is the toggleable mixing stage referenced by
    ``generate_password(..., vedic_mixing=...)``. Disabling it lets the
    chi-square analysis compare raw conditioned output against output
    that has passed through the Vedic multiplier, which is required to
    support the project's uniformity/hardware-efficiency claims.
    """
    multiplier = ((position * 37 + 11) % 256) | 1

    product = urdhva_model(value & 0xFF, multiplier, bits=8)

    return product & 0xFF


def _extract_characters(
    digest: bytes,
    length: int,
    vedic_mixing: bool,
) -> str:
    """
    Convert a conditioned digest into password characters using
    unbiased rejection sampling.

    Additional bytes are drawn from a SHAKE-256 stream keyed on the
    digest and a monotonically increasing counter, so the generator
    never has to reseed itself from empty/predictable input.
    """
    password: list[str] = []
    position = 0
    counter = 0

    while len(password) < length:
        block = hashlib.shake_256(
            digest + counter.to_bytes(8, "big")
        ).digest(BLOCK_SIZE)
        counter += 1

        for raw_value in block:
            value = (
                _vedic_mix(raw_value, position)
                if vedic_mixing
                else raw_value
            )
            position += 1

            if value >= LIMIT:
                continue

            password.append(CHARACTER_SET[value % CHARSET_SIZE])

            if len(password) == length:
                break

    return "".join(password)


def generate_password(length: int = 16, vedic_mixing: bool = True) -> str:
    """
    Generate a password using the Vedic diffusion engine.

    Parameters
    ----------
    length : int
        Number of characters in the generated password. Must be at
        least ``MIN_LENGTH``.
    vedic_mixing : bool
        Whether to pass conditioned bytes through the byte-level
        Urdhva-Tiryagbhyam mixing step (`_vedic_mix`) before rejection
        sampling. Set to ``False`` to obtain an unmixed baseline, e.g.
        for chi-square comparison against the mixed output.
    """
    if length < MIN_LENGTH:
        raise ValueError(
            f"Use a password length of at least {MIN_LENGTH}"
        )

    # Obtain and condition the seed (raw + additional randomness +
    # diffused output + domain tag).
    digest = _create_conditioned_seed()

    # Produce password.
    return _extract_characters(digest, length, vedic_mixing)


if __name__ == "__main__":
    password = generate_password(20)
    print(password)