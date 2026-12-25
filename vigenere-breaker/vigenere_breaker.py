"""Find the key of a Vigenere cipher from English ciphertext alone.

Usage: python vigenere_breaker.py sample_ciphertext.txt
"""
import argparse
from collections import Counter

# How often each letter A-Z appears in English, in percent.
ENGLISH = [8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2.0, 6.1, 7.0, 0.15, 0.77, 4.0, 2.4,
           6.7, 7.5, 1.9, 0.095, 6.0, 6.3, 9.1, 2.8, 0.98, 2.4, 0.15, 2.0, 0.074]


def letters_only(text):
    return [ord(c) - 65 for c in text.upper() if "A" <= c <= "Z"]


def coincidence(letters):
    """Chance that two random letters match: about 0.067 in English, 0.038 if random."""
    total = len(letters)
    if total < 2:
        return 0.0
    return sum(n * (n - 1) for n in Counter(letters).values()) / (total * (total - 1))


def key_length(letters, longest=20):
    """Split the text into columns. At the right length each column looks like English."""
    scores = {}
    for size in range(1, min(longest, len(letters) // 2) + 1):
        columns = [letters[i::size] for i in range(size)]
        scores[size] = sum(coincidence(column) for column in columns) / size
    best = max(scores.values())
    # Multiples of the real length score well too, so take the shortest good one.
    return min(size for size, score in scores.items() if score >= best * 0.9)


def best_shift(column):
    """Undo each of the 26 shifts and keep the one closest to English (chi-squared)."""
    counts = Counter(column)

    def distance(shift):
        total = 0
        for letter, percent in enumerate(ENGLISH):
            expected = len(column) * percent / 100
            total += (counts[(letter + shift) % 26] - expected) ** 2 / expected
        return total

    return min(range(26), key=distance)


def shift_text(text, key, direction):
    """Use direction 1 to encrypt and -1 to decrypt. Other characters are kept."""
    output, position = [], 0
    for char in text:
        if char.isascii() and char.isalpha():
            base = 65 if char.isupper() else 97
            shift = ord(key[position % len(key)]) - 65
            output.append(chr((ord(char) - base + direction * shift) % 26 + base))
            position += 1
        else:
            output.append(char)
    return "".join(output)


def break_cipher(text):
    letters = letters_only(text)
    if len(letters) < 100:
        raise ValueError("at least 100 letters are needed")
    size = key_length(letters)
    key = "".join(chr(best_shift(letters[i::size]) + 65) for i in range(size))
    return key, shift_text(text, key, -1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as handle:
        text = handle.read()
    try:
        key, plain = break_cipher(text)
    except ValueError as error:
        raise SystemExit(f"Error: {error}")
    print(f"Key: {key}\n\n{plain}")


if __name__ == "__main__":
    main()
