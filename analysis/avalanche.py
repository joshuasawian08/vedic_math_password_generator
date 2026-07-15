from __future__ import annotations

import random

from vedic.rounds import run_rounds
from vedic.state import generate_state, split_state

WORD_BITS = 64
WORD_COUNT = 4
TOTAL_OUTPUT_BITS = WORD_BITS * WORD_COUNT


def flip_single_bit(
    words: tuple[int, int, int, int],
    word_index: int,
    bit_index: int,
) -> tuple[int, int, int, int]:
    mutated_words = list(words)
    mutated_words[word_index] = mutated_words[word_index] ^ (1 << bit_index)

    return tuple(mutated_words)


def count_differing_bits(
    first_words: tuple[int, int, int, int],
    second_words: tuple[int, int, int, int],
) -> int:
    differing_bit_count = 0

    for first_word, second_word in zip(first_words, second_words):
        xor_result = first_word ^ second_word
        differing_bit_count += bin(xor_result).count("1")

    return differing_bit_count


def run_avalanche_test(trial_count: int = 1000) -> dict:
    total_differing_bits = 0
    minimum_differing_bits = TOTAL_OUTPUT_BITS
    maximum_differing_bits = 0

    for _ in range(trial_count):
        seed = generate_state()
        original_words = split_state(generate_state())

        word_index = random.randrange(WORD_COUNT)
        bit_index = random.randrange(WORD_BITS)
        mutated_words = flip_single_bit(original_words, word_index, bit_index)

        original_output = run_rounds(original_words, seed)
        mutated_output = run_rounds(mutated_words, seed)

        differing_bits = count_differing_bits(original_output, mutated_output)

        total_differing_bits += differing_bits
        minimum_differing_bits = min(minimum_differing_bits, differing_bits)
        maximum_differing_bits = max(maximum_differing_bits, differing_bits)

    average_differing_bits = total_differing_bits / trial_count
    average_differing_percentage = (average_differing_bits / TOTAL_OUTPUT_BITS) * 100

    return {
        "trial_count": trial_count,
        "total_output_bits": TOTAL_OUTPUT_BITS,
        "average_differing_bits": average_differing_bits,
        "average_differing_percentage": average_differing_percentage,
        "minimum_differing_bits": minimum_differing_bits,
        "maximum_differing_bits": maximum_differing_bits,
    }


def display_avalanche_results(results: dict) -> None:
    print("AVALANCHE EFFECT ANALYSIS")
    print("--------------------------")
    print(f"Trials Run              : {results['trial_count']}")
    print(f"Output Bits Per Trial   : {results['total_output_bits']}")
    print(f"Average Bits Changed    : {results['average_differing_bits']:.2f}")
    print(f"Average Percentage      : {results['average_differing_percentage']:.2f}%")
    print(f"Minimum Bits Changed    : {results['minimum_differing_bits']}")
    print(f"Maximum Bits Changed    : {results['maximum_differing_bits']}")


if __name__ == "__main__":
    results = run_avalanche_test()
    display_avalanche_results(results)