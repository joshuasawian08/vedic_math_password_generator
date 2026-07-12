from __future__ import annotations

from vedic.diffusion import diffuse_state

DEFAULT_ROUNDS = 8


def run_rounds(
    words: tuple[int, int, int, int],
    rounds: int = DEFAULT_ROUNDS,
) -> tuple[int, int, int, int]:
    """
    Run the Vedic diffusion network for a fixed number of rounds.

    Parameters
    ----------
    words : tuple[int, int, int, int]
        Initial 256-bit state represented as four 64-bit words.

    rounds : int
        Number of diffusion rounds to perform.

    Returns
    -------
    tuple[int, int, int, int]
        The final diffused state.
    """

    if rounds <= 0:
        raise ValueError("Number of rounds must be positive.")

    state = words

    for _ in range(rounds):
        state = diffuse_state(state)

    return state