from __future__ import annotations

import hashlib

from vedic.operations import (
    rotate_left,
    fold_product,
)

from vedic.urdhva import urdhva_model

MASK_64 = (1 << 64) - 1


def derive_odd_multiplier(
    seed: bytes,
    round_number: int,
    word_number: int,
) -> int:
    """
    Derive a seed- and round-dependent odd 64-bit multiplier.

    The multiplier is keyed on the seed via SHA3-256, plus the current
    round and word index, so every word in every round gets a distinct,
    unpredictable multiplier instead of a fixed constant. Forcing the
    result to be odd guarantees the Urdhva multiplication step below is
    a bijection (see ``tests/test_bijection.py``).
    """
    context = (
        b"VEDIC-MULTIPLIER"
        + round_number.to_bytes(4, "big")
        + word_number.to_bytes(4, "big")
    )

    digest = hashlib.sha3_256(seed + context).digest()
    multiplier = int.from_bytes(digest[:8], "big")

    # Force the multiplier to be odd and nonzero.
    return multiplier | 1


def diffuse_word(
    words: tuple[int, int, int, int],
    index: int,
    seed: bytes,
    round_number: int,
) -> int:
    """
    Diffuse one 64-bit state word.

    The new word depends on the current word, its neighbour, and the
    opposite word in the ring, mixed with a seed-and-round-derived
    multiplier so the transform differs every round.
    """
    current = words[index]
    neighbour = words[(index + 1) % 4]
    opposite = words[(index + 2) % 4]

    multiplier = derive_odd_multiplier(seed, round_number, index)

    cross_input = (
        current
        ^ rotate_left(
            neighbour,
            7 + round_number + index,
        )
    )

    product = urdhva_model(cross_input, multiplier, bits=64)
    folded = fold_product(product)

    result = (
        folded
        ^ rotate_left(
            opposite,
            17 + index + round_number,
        )
        ^ round_number
    ) & MASK_64

    return result


def diffuse_state(
    words: tuple[int, int, int, int],
    seed: bytes,
    round_number: int,
) -> tuple[int, int, int, int]:
    """
    Perform one complete diffusion round.

    All new words are computed from the original state
    (parallel update).
    """

    if len(words) != 4:
        raise ValueError(
            "Expected exactly four state words."
        )

    return tuple(
        diffuse_word(words, index, seed, round_number)
        for index in range(4)
    )