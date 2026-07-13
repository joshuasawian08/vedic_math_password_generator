from collections import Counter


def chi_square_test(passwords, character_set):
    observed = Counter()

    total_characters = 0

    for password in passwords:
        observed.update(password)
        total_characters += len(password)

    expected = total_characters / len(character_set)

    chi_square = 0.0

    for character in character_set:
        O = observed.get(character, 0)
        E = expected

        chi_square += ((O - E) ** 2) / E

    return chi_square, observed, expected