from __future__ import annotations
from typing import Tuple

MASK_64 = (1 << 64) - 1

def rotate_left(value: int, shift: int)-> int:

    shift %= 64

    value &= MASK_64

    return (
        ((value << shift) |
    (value >> (64 - shift)))
        & MASK_64
    )

def fold_product(product: int) -> int:
    low = product & MASK_64
    high = (product >> 64) & MASK_64

    return high ^ low
