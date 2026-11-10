#!/usr/bin/env python3
"""Convert pi into an arbitrary base (defaults: base 25 and base 68).

Pi is computed with the Chudnovsky series using exact integer arithmetic
(binary splitting + integer square root), so every printed digit is correct.
Nothing beyond the Python standard library is needed.

Examples:
    python3 pi_base.py                  # 100 digits in base 25 and base 68
    python3 pi_base.py -n 500 -b 25     # 500 fractional digits in base 25
    python3 pi_base.py -b 68 --values   # base-68 digits as decimal numbers
    python3 pi_base.py -b 10 -n 50      # sanity check against base 10
"""

import argparse
import math
import sys

# Digit symbols: 0-9, A-Z, a-z (62) followed by 6 punctuation marks = 68.
# Base 25 uses 0-9 then A-O; base 68 uses the whole table.
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&*"
GUARD_DIGITS = 10


def _bs(a, b):
    """Binary splitting for the Chudnovsky series terms a..b-1."""
    if b - a == 1:
        if a == 0:
            p = q = 1
        else:
            p = (6 * a - 5) * (2 * a - 1) * (6 * a - 1)
            q = a * a * a * 10939058860032000  # 640320^3 / 24
        t = p * (13591409 + 545140134 * a)
        return p, q, -t if a & 1 else t
    m = (a + b) // 2
    p1, q1, t1 = _bs(a, m)
    p2, q2, t2 = _bs(m, b)
    return p1 * p2, q1 * q2, q2 * t1 + p1 * t2


def pi_scaled(scale):
    """Return floor(pi * scale) (to within a few units) as an integer."""
    # Each Chudnovsky term adds ~14.18 decimal digits.
    terms = int(math.log10(scale) / 14.18) + 2
    _, q, t = _bs(0, terms)
    sqrt_10005 = math.isqrt(10005 * scale * scale)
    return (426880 * sqrt_10005 * q) // t


def pi_digits(base, n):
    """Return (integer_part, [fractional digits]) of pi in `base`."""
    if base < 2:
        raise ValueError("base must be at least 2")
    scale = base ** (n + GUARD_DIGITS)
    value = pi_scaled(scale) // base ** GUARD_DIGITS  # floor(pi * base^n)
    digits = []
    for _ in range(n):
        value, d = divmod(value, base)
        digits.append(d)
    digits.reverse()
    return value, digits  # value is now the integer part (3)


def format_pi(base, n, values=False):
    integer, frac = pi_digits(base, n)
    if values or base > len(ALPHABET):
        return f"{integer}." + " ".join(str(d) for d in frac)
    return ALPHABET[integer] + "." + "".join(ALPHABET[d] for d in frac)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print pi in another base.")
    parser.add_argument("-b", "--base", type=int, action="append",
                        help="target base (repeatable; default: 25 and 68)")
    parser.add_argument("-n", "--digits", type=int, default=100,
                        help="number of digits after the point (default 100)")
    parser.add_argument("--values", action="store_true",
                        help="print each digit as a decimal number instead of a symbol")
    args = parser.parse_args(argv)

    if args.digits < 0:
        parser.error("--digits must be non-negative")
    bases = args.base or [25, 68]
    for base in bases:
        if base < 2:
            parser.error("base must be at least 2")
        print(f"pi in base {base}:")
        print(format_pi(base, args.digits, args.values))
        if not args.values and base <= len(ALPHABET):
            print(f"(digits: {ALPHABET[:base]})")
        print()


if __name__ == "__main__":
    sys.exit(main())
