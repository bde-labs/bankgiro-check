"""Check a single saved Bankgiro number."""

import os
import sys
from typing import Optional, Sequence

USAGE = "usage: bankgiro-check <path>\n"
HELP = (
    USAGE + "\n"
    "Check one saved Bankgiro number from a file. Seven or eight digits, last digit "
    "modulus 10 from the right. One hyphen is allowed after the third digit of a "
    "7-digit number or after the fourth digit of an 8-digit number. Exit 0 prints "
    "the digits. Exit 1 prints an error code. Exit 2 is usage.\n"
)


def verdict(data: bytes) -> str:
    if len(data) > 64:
        return "too-large"
    if data.endswith(b"\n"):
        data = data[:-1]
    if any(not (48 <= byte <= 57 or byte == 45) for byte in data):
        return "bad-char"
    if data.count(b"-") > 1:
        return "bad-hyphen"
    digits = data.replace(b"-", b"")
    if len(digits) not in (7, 8):
        return "bad-length"
    if b"-" in data and data.index(b"-") != len(digits) - 4:
        return "bad-hyphen"
    total = 0
    for index, byte in enumerate(reversed(digits[:-1])):
        product = (byte - 48) * (2 if index % 2 == 0 else 1)
        total += product if product < 10 else product - 9
    if digits[-1] - 48 != (-total) % 10:
        return "bad-check"
    return digits.decode("ascii")


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args in (["-h"], ["--help"]):
        sys.stdout.write(HELP)
        return 0
    if len(args) != 1 or (args[0].startswith("-") and args[0] != "-"):
        sys.stderr.write(USAGE)
        return 2
    fd = None
    try:
        fd = 0 if args[0] == "-" else os.open(args[0], os.O_RDONLY)
        data = os.read(fd, 65)
    except OSError:
        sys.stderr.write("error unreadable\n")
        return 1
    finally:
        if fd is not None and args[0] != "-":
            os.close(fd)
    result = verdict(data)
    if result.startswith("bad-") or result == "too-large":
        sys.stderr.write("error " + result + "\n")
        return 1
    sys.stdout.write("bankgiro-check " + result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
