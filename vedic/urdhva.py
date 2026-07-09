def urdhva_model(a : int, b : int, bits : int = 8)->int:
    if bits < 2 or bits % 2 != 0:
        raise ValueError("Bit size must be even and greater or equal to 2")

    half = bits // 2
    full_mask = (1 << bits) - 1
    half_mask = (1 << half) - 1

    a = a & full_mask
    b = b & full_mask

    a_hi = a >> half
    b_hi = b >> half

    a_lo = a & half_mask
    b_lo = b & half_mask

    verticle_lo = a_lo * b_lo
    verticle_hi = a_hi * b_hi
    crosswise = ((a_hi * b_lo) + (a_lo * b_hi))
    product = (
    (verticle_hi << bits) +
    (crosswise << half) +
    verticle_lo
    )

    return product

