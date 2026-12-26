Check one saved Bankgiro number for the modulus-10 digit on a 7-digit or 8-digit account.

[![Checks](https://github.com/bde-labs/bankgiro-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/bankgiro-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![MIT](https://img.shields.io/badge/license-MIT-blue)

## Quickstart

Run directly with uvx:

```sh
uvx --from git+https://github.com/bde-labs/bankgiro-check bankgiro-check samples/clean.txt
```

Or install with pipx:

```sh
pipx install git+https://github.com/bde-labs/bankgiro-check
```

From a checkout, run:

```sh
python3 -B -m bankgiro_check samples/clean.txt
```

Output:

```text
bankgiro-check 9912346
```

A failing file prints `error bad-check` on stderr and exits 1.

## What it checks

The last digit is the check digit. It is ignored. From the right, the other digits are multiplied by 2, then 1, then 2, and so on. A product above 9 is replaced by the sum of its two digits. The check digit is the distance from that sum up to the next multiple of 10. A sum that is already a multiple of 10 has check digit 0.

The file may be the digits alone, or the printed form with one hyphen after the third digit of a 7-digit number (`991-2346`) or after the fourth digit of an 8-digit number (`5555-5551`). The success line always prints the digits with no hyphen. Leading zeros stay.

| Code | Meaning |
| --- | --- |
| bad-char | a byte other than a digit or a hyphen, after one trailing line feed |
| bad-hyphen | more than one hyphen, or one hyphen that is not in the only printed place |
| bad-length | not 7 or 8 digits |
| bad-check | the last digit is not the modulus-10 digit |
| too-large | more than 64 raw bytes |
| unreadable | the path could not be opened or read |

Exit 2 is usage: no path, an extra path, or an unknown flag. The usage line does not repeat the argument.

## Scope and non-goals

The tool checks one saved number. It does not check an OCR reference, a length digit, a civic number, a PlusGiro number, or an amount. It does not use the network. It does not look up whether a number is assigned.

## Contributing

Issues, fixtures, and pull requests are welcome. Run `bash check` before submitting changes.
