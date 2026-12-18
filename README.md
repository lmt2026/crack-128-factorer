# Crack 128 Big Numbers: Fastest Python Factorer

![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)
![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/lmt2026/crack-128-factorer/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/lmt2026/crack-128-factorer/reward.svg)

Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb): factor batches of up to 128 integers below 2^62 into primes in pure Python, least CPU time wins.

## Approach

- Trial division by all primes below 1000 (batched via one gcd against their product)
- Deterministic Miller-Rabin for < 2^62 with a tiered known base set
- Brent's variant of Pollard's Rho with batched gcd and fixed parameters, so output is deterministic
- Cache for repeated inputs

`main.py` reads the single `.in` file from `MAKEFUN_INPUT_DIR` (default `/input`) and writes the matching `.out` file to `MAKEFUN_OUTPUT_DIR` (default `/output`); with no input directory it falls back to stdin/stdout for local samples.
