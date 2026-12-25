import unittest
from vigenere_breaker import break_cipher, shift_text

with open("sample_ciphertext.txt", encoding="utf-8") as handle:
    PLAIN = shift_text(handle.read(), "FORENSIC", -1)


class BreakerTests(unittest.TestCase):
    def test_textbook_example(self):
        self.assertEqual(shift_text("ATTACKATDAWN", "LEMON", 1), "LXFOPVEFRNHR")

    def test_keys_of_different_lengths(self):
        for key in ("KEY", "LEMON", "FORENSIC", "TIMELINES"):
            with self.subTest(key=key):
                self.assertEqual(break_cipher(shift_text(PLAIN, key, 1)), (key, PLAIN))

    def test_short_text_is_refused(self):
        with self.assertRaises(ValueError):
            break_cipher("too short")


if __name__ == "__main__":
    unittest.main()
