from __future__ import annotations

MASK_64 = (1 << 64) - 1

def fold_product(product : int) -> int:
    low = product & MASK_64
    high = (product >> 64) & MASK_64
    return high ^ low