# Vigenère breaker

Finds the key of a Vigenère cipher from English ciphertext alone, which shows why the cipher is not safe to use.

It works in two steps:

1. Split the letters into columns for each possible key length. At the right length, the letters in each column repeat about as often as they do in English.
2. Each column is now a Caesar cipher, so try all 26 shifts and keep the one closest to normal English letter counts.

## Run it

```
python vigenere_breaker.py sample_ciphertext.txt
```

The first line of the output is `Key: FORENSIC`, followed by the decrypted text.

## Limits

- It needs at least 100 letters, and more for long keys. The result can be wrong on short texts.
- It tries keys of up to 20 letters.
- It only works on English text.
