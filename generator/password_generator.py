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


# ============================================================
# CHARACTER SET CONFIGURATION
# ============================================================

# Symbols used for password generation.
SYMBOLS = "!@#$%^&*()-_=+[]{};:,."

# Complete character set:
# - lowercase letters
# - uppercase letters
# - digits
# - symbols
CHARACTER_SET = (
    string.ascii_lowercase
    + string.ascii_uppercase
    + string.digits
    + SYMBOLS
)

# Number of available password characters.
CHARSET_SIZE = len(CHARACTER_SET)


# ============================================================
# REJECTION SAMPLING CONFIGURATION
# ============================================================

# Rejection-sampling limit used to eliminate modulo bias.
#
# Values greater than or equal to LIMIT are rejected before
# mapping a byte into CHARACTER_SET.
LIMIT = (256 // CHARSET_SIZE) * CHARSET_SIZE


# ============================================================
# PASSWORD CONFIGURATION
# ============================================================

# Minimum password length required by the research model.
MIN_LENGTH = 12

# Maximum password length used by the web/GUI interfaces.
MAX_LENGTH = 128

# Number of bytes drawn from SHAKE-256 during each iteration.
BLOCK_SIZE = 64

# Domain-separation tag used during cryptographic conditioning.
DOMAIN_TAG = b"VEDIC-PASSWORD-GENERATOR-V1"


# ============================================================
# CRYPTOGRAPHIC CONDITIONING
# ============================================================

def _create_conditioned_seed() -> bytes:
    """
    Generate fresh cryptographically secure entropy and condition it
    using the Vedic diffusion network followed by SHA3-512.

    Two independent 32-byte entropy values are generated:

    1. raw_seed
       Passed through the Vedic diffusion network.

    2. additional_randomness
       Remains independent of the custom Vedic transformation.

    The following values are combined:

        raw_seed
        + additional_randomness
        + diffused_seed
        + DOMAIN_TAG

    The result is processed using SHA3-512.

    This ensures that password unpredictability does not depend only
    on the correctness or security of the custom Vedic diffusion layer.
    """

    # First independent 256-bit entropy source.
    raw_seed = generate_state()

    # Second independent 256-bit entropy source.
    additional_randomness = generate_state()

    # Split the raw 256-bit state into four 64-bit words.
    words = split_state(raw_seed)

    # Apply the Vedic multi-round diffusion network.
    words = run_rounds(words, raw_seed)

    # Convert the transformed words back into bytes.
    diffused_seed = merge_state(words)

    # Cryptographically condition all entropy and diffusion data.
    conditioned_seed = hashlib.sha3_512(
        raw_seed
        + additional_randomness
        + diffused_seed
        + DOMAIN_TAG
    ).digest()

    return conditioned_seed


# ============================================================
# BIJECTIVE VEDIC BYTE MIXING
# ============================================================

def _vedic_mix(value: int, position: int) -> int:
    """
    Apply byte-level Urdhva-Tiryagbhyam-inspired mixing.

    A position-dependent odd multiplier is generated:

        multiplier = ((position * 37 + 11) % 256) | 1

    The final '| 1' forces the multiplier to be odd.

    Multiplication by an odd integer modulo 256 is bijective because
    every odd number has a multiplicative inverse modulo 2^8.

    Therefore:

        output = value * odd_multiplier mod 256

    produces a one-to-one permutation of all 256 possible byte values.

    The multiplication itself is performed using the project's
    Urdhva-Tiryagbhyam model.
    """

    # Generate a deterministic position-dependent odd multiplier.
    multiplier = ((position * 37 + 11) % 256) | 1

    # Apply 8-bit Urdhva-Tiryagbhyam multiplication.
    product = urdhva_model(
        value & 0xFF,
        multiplier,
        bits=8,
    )

    # Keep only the low byte.
    #
    # Because the multiplier is odd, this transformation is bijective
    # modulo 256.
    return product & 0xFF


# ============================================================
# UNBIASED PASSWORD EXTRACTION
# ============================================================

def _extract_characters(
    digest: bytes,
    length: int,
    vedic_mixing: bool,
) -> str:
    """
    Convert the conditioned digest into password characters.

    Pipeline:

        Conditioned seed
            ↓
        SHAKE-256 output stream
            ↓
        Optional bijective Vedic byte mixing
            ↓
        Rejection sampling
            ↓
        CHARACTER_SET mapping

    Rejection sampling prevents modulo bias when mapping the
    256 possible byte values to the password character set.
    """

    password: list[str] = []

    # Tracks the absolute position of every processed byte.
    position = 0

    # Counter used to generate independent SHAKE-256 blocks.
    counter = 0

    while len(password) < length:

        # Generate a new SHAKE-256 block.
        block = hashlib.shake_256(
            digest + counter.to_bytes(8, "big")
        ).digest(BLOCK_SIZE)

        counter += 1

        for raw_value in block:

            # Optionally apply the bijective Vedic transformation.
            if vedic_mixing:
                value = _vedic_mix(
                    raw_value,
                    position,
                )
            else:
                value = raw_value

            position += 1

            # Reject values outside the unbiased mapping range.
            if value >= LIMIT:
                continue

            # Safely map the accepted byte to the character set.
            character_index = value % CHARSET_SIZE

            password.append(
                CHARACTER_SET[character_index]
            )

            # Stop immediately when the requested length is reached.
            if len(password) == length:
                break

    return "".join(password)


# ============================================================
# PUBLIC PASSWORD GENERATION FUNCTION
# ============================================================

def generate_password(
    length: int = 16,
    vedic_mixing: bool = True,
) -> str:
    """
    Generate a secure password using the complete research pipeline.

    Parameters
    ----------
    length : int
        Desired number of characters.

        Minimum:
            MIN_LENGTH = 12

        Maximum used by the application:
            MAX_LENGTH = 128

    vedic_mixing : bool
        If True, conditioned SHAKE-256 bytes pass through the
        byte-level bijective Urdhva-Tiryagbhyam transformation.

        If False, the Vedic diffusion network is still used during
        seed conditioning, but the final byte-level Urdhva mixing
        stage is disabled.

        This option is useful for statistical comparison between:

            Vedic-mixed output

        and:

            unmixed baseline output

    Returns
    -------
    str
        The generated password.

    Raises
    ------
    ValueError
        If the requested password length is outside the supported
        range.
    """

    # Validate input type.
    if not isinstance(length, int):
        raise ValueError(
            "Password length must be an integer."
        )

    # Enforce minimum research-model length.
    if length < MIN_LENGTH:
        raise ValueError(
            f"Use a password length of at least {MIN_LENGTH}."
        )

    # Enforce application maximum.
    if length > MAX_LENGTH:
        raise ValueError(
            f"Password length cannot exceed {MAX_LENGTH}."
        )

    # Step 1:
    # Obtain secure entropy, apply Vedic diffusion, and condition
    # everything using SHA3-512.
    digest = _create_conditioned_seed()

    # Step 2:
    # Expand with SHAKE-256, optionally apply bijective Urdhva
    # mixing, and extract characters using rejection sampling.
    password = _extract_characters(
        digest=digest,
        length=length,
        vedic_mixing=vedic_mixing,
    )

    return password


# ============================================================
# COMMAND-LINE TEST
# ============================================================

if __name__ == "__main__":

    password = generate_password(
        length=20,
        vedic_mixing=True,
    )

    print("\nVedic Mathematics Password Generator")
    print("-" * 45)
    print(f"Generated Password : {password}")
    print(f"Length             : {len(password)}")
    print(f"Character Set Size : {CHARSET_SIZE}")
    print(f"Vedic Mixing       : Enabled")