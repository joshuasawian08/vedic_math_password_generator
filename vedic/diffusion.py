from __future__ import annotations

from vedic.operations import (
    rotate_left,
    fold_product,
)

from vedic.urdhva import urdhva_model

MASK_64 = (1 << 64) - 1

ROT_A = 13
ROT_B = 29


def diffuse_word(
    current: int,
    neighbour1: int,
    neighbour2: int,
    neighbour3: int,
) -> int:
    """
    Diffuse one 64-bit state word.

    The new word depends on the current word and all three
    neighbouring words.
    """

    # Rotate the first neighbour.
    rotated = rotate_left(neighbour1, ROT_A)

    # Temporary multiplier.
    multiplier = (current ^ rotated) & MASK_64

    # Force odd.
    multiplier |= 1

    # Urdhva multiplication.
    product = urdhva_model(
        current,
        multiplier,
        bits=64,
    )

    # Fold the 128-bit product.
    mixed = fold_product(product)

    # Rotate again.
    mixed = rotate_left(mixed, ROT_B)

    # Mix the remaining neighbours.
    mixed ^= neighbour2
    mixed ^= neighbour3

    return mixed & MASK_64


def diffuse_state(
    words: tuple[int, int, int, int],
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

    w0, w1, w2, w3 = words

    n0 = diffuse_word(w0, w1, w2, w3)

    n1 = diffuse_word(w1, w2, w3, w0)

    n2 = diffuse_word(w2, w3, w0, w1)

    n3 = diffuse_word(w3, w0, w1, w2)

    return (
        n0,
        n1,
        n2,
        n3,
    )