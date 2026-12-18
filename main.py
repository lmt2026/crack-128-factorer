#!/usr/bin/env python3
"""Factor up to 128 integers (< 2**62) into primes, least CPU wins.

Strategy, fastest first:
  1. Strip small prime factors by trial division (primes < 1000).
  2. Deterministic Miller-Rabin for 64-bit integers (known base set),
     so primes and prime remainders finish immediately.
  3. Brent's variant of Pollard's rho for the remaining composites,
     with batched gcd to cut the constant factor.
Output is sorted prime factors, one line per input number.
"""
import os
import sys
from math import gcd

# --- small primes (< 1000) via a tiny sieve, built once at import ---
def _small_primes(limit=1000):
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i, is_p in enumerate(sieve) if is_p]

_SMALL = _small_primes()

# Deterministic Miller-Rabin bases for n < 2**64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    # Tiered deterministic bases: fewer powmods for smaller n.
    if n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = _MR_BASES
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_brent(n):
    """Return a nontrivial factor of composite n (Brent's rho)."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    # Deterministic parameter walk: same input -> same search path.
    c = 1
    while True:
        y = (c * 2654435761) % n
        m = 512
        g = 1
        r = 1
        q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r:
                ys = y
                lim = m if r - k > m else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                if g > 1:
                    break
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1  # unlucky polynomial; try the next one


def factor(n, out):
    """Append prime factors of n to out (unsorted)."""
    for p in _SMALL:
        if p * p > n:
            if n > 1:
                out.append(n)  # no divisor <= sqrt(n): n is prime
            return
        while n % p == 0:
            out.append(p)
            n //= p
        if n == 1:
            return
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out.append(m)
            continue
        d = _pollard_brent(m)
        stack.append(d)
        stack.append(m // d)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    count = nums[0]
    values = nums[1 : 1 + count]
    lines = []
    cache = {}
    for value in values:
        line = cache.get(value)
        if line is None:
            factors = []
            factor(value, factors)
            factors.sort()
            line = " ".join(map(str, factors))
            cache[value] = line
        lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


def main(argv):
    # Grader: read the only file in MAKEFUN_INPUT_DIR (default /input),
    # write the matching .out in MAKEFUN_OUTPUT_DIR (default /output).
    # Local sample check: pipe via stdin when no input dir exists.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(solve(data))
            return
    if len(argv) > 1:
        with open(argv[1], "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main(sys.argv)
