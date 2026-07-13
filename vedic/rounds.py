from __future__ import annotations

from vedic.diffusion import diffuse_state

DEFAULT_ROUNDS = 8


def run_rounds(
    words: tuple[int, int, int, int],
    seed: bytes,
    rounds: int = DEFAULT_ROUNDS,
) -> tuple[int, int, int, int]:

    if rounds <= 0:
        raise ValueError("Number of rounds must be positive.")

    state = words

    for round_number in range(rounds):
        state = diffuse_state(state, seed, round_number)

    return state