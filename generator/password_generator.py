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


def _condition_state(state: bytes) -> bytes:
    """
    Condition the final state using SHA3-512.

    SHA3 is used only as a deterministic conditioning stage.
    It does not add entropy.
    """
    return hashlib.sha3_512(state).digest()


def _extract_characters(data: bytes, length: int) -> str:
    """
    Convert conditioned bytes into password characters using
    rejection sampling.
    """

    password = []

    while len(password) < length:

        if not data:
            data = hashlib.sha3_512(data).digest()

        value = data[0]
        data = data[1:]

        if value >= LIMIT:
            continue

        password.append(
            CHARACTER_SET[value % CHARSET_SIZE]
        )

    secrets.SystemRandom().shuffle(password)

    return "".join(password)


def generate_password(length: int = 16) -> str:
    """
    Generate a password using the Vedic diffusion engine.
    """

    if length <= 0:
        raise ValueError(
            "Password length must be positive."
        )

    # Generate initial 256-bit state.
    state = generate_state()

    # Split into four 64-bit words.
    words = split_state(state)

    # Run the diffusion network.
    words = run_rounds(words)

    # Merge back into a 256-bit state.
    state = merge_state(words)

    # Condition with SHA3.
    digest = _condition_state(state)

    # Produce password.
    return _extract_characters(
        digest,
        length,
    )