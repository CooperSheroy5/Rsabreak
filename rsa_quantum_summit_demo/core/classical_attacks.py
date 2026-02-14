"""Educational demonstrations of classical RSA implementation mistakes."""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from typing import Callable

from sympy import integer_nthroot, nextprime, randprime

ProgressCallback = Callable[[int, str], None] | None


@dataclass(slots=True)
class AttackResult:
    """Structured output consumed by the UI and event log."""

    attack_name: str
    key_size: int
    elapsed_seconds: float
    success: bool
    explanation: str
    why_it_worked: str
    mitigation: str
    details: str


def _emit_progress(callback: ProgressCallback, value: int, message: str) -> None:
    if callback is not None:
        callback(max(0, min(100, value)), message)


def small_key_factorization_demo(
    progress_callback: ProgressCallback = None,
    modulus_bits: int = 32,
) -> AttackResult:
    """
    Factor a deliberately tiny RSA modulus with trial division.

    This demonstrates why very small keys are classically breakable.
    """
    start = time.perf_counter()
    _emit_progress(progress_callback, 3, "Generating intentionally tiny primes")

    half_bits = max(8, modulus_bits // 2)
    low = 1 << (half_bits - 1)
    high = (1 << half_bits) - 1
    p = int(randprime(low, high))
    q = int(randprime(low, high))
    while p == q:
        q = int(randprime(low, high))
    n = p * q

    _emit_progress(progress_callback, 10, "Starting trial-division factorization")
    limit = math.isqrt(n)
    checkpoint = max(11, limit // 120)

    found_factor = None
    for divisor in range(3, limit + 1, 2):
        if n % divisor == 0:
            found_factor = divisor
            break
        if divisor % checkpoint == 1:
            percent = 10 + int((divisor / limit) * 84)
            _emit_progress(
                progress_callback,
                percent,
                f"Testing candidate divisor {divisor:,} of {limit:,}",
            )

    _emit_progress(progress_callback, 100, "Factorization completed")
    elapsed = time.perf_counter() - start

    success = found_factor is not None
    details = (
        f"n = {n} ({n.bit_length()} bits), factors found: "
        f"{found_factor} and {n // found_factor}"
        if success
        else f"n = {n} ({n.bit_length()} bits), factor not found in trial range"
    )

    return AttackResult(
        attack_name="Small Key Factorization",
        key_size=n.bit_length(),
        elapsed_seconds=elapsed,
        success=success,
        explanation="Trial division against an intentionally tiny RSA modulus.",
        why_it_worked="Small keys make brute-force style factoring feasible.",
        mitigation="Use modern key sizes (>=2048-bit) with vetted crypto libraries.",
        details=details,
    )


def fermat_close_primes_demo(
    progress_callback: ProgressCallback = None,
    prime_bits: int = 32,
) -> AttackResult:
    """
    Factor n using Fermat's method when p and q are too close.

    This demonstrates weak prime generation, not an RSA structural failure.
    """
    start = time.perf_counter()
    _emit_progress(progress_callback, 4, "Constructing weak key with close primes")

    low = 1 << (prime_bits - 1)
    high = (1 << prime_bits) - 1
    p = int(randprime(low, high))
    gap = random.randint(32, 420)
    q = int(nextprime(p + gap))
    n = p * q

    a = math.isqrt(n)
    if a * a < n:
        a += 1

    _emit_progress(progress_callback, 12, "Running Fermat factorization")
    max_iter = 250_000
    iterations = 0
    factor_pair = None

    while iterations < max_iter:
        b2 = a * a - n
        b = math.isqrt(b2)
        if b * b == b2:
            factor_pair = (a - b, a + b)
            break

        a += 1
        iterations += 1
        if iterations % 60 == 0:
            percent = 12 + min(82, int((iterations / max_iter) * 82))
            _emit_progress(
                progress_callback,
                percent,
                f"Fermat iterations: {iterations:,}",
            )

    _emit_progress(progress_callback, 100, "Fermat process completed")
    elapsed = time.perf_counter() - start
    success = factor_pair is not None and factor_pair[0] * factor_pair[1] == n

    details = (
        f"n = {n} ({n.bit_length()} bits), |p-q| = {abs(p - q)}, "
        f"iterations = {iterations}"
    )

    return AttackResult(
        attack_name="Fermat Factorization (Close Primes)",
        key_size=n.bit_length(),
        elapsed_seconds=elapsed,
        success=success,
        explanation="Fermat attack is efficient when p and q are chosen too close together.",
        why_it_worked="Close primes make n = p*q near a perfect square.",
        mitigation="Use robust random prime generation from trusted crypto libraries.",
        details=details,
    )


def low_exponent_misuse_demo(progress_callback: ProgressCallback = None) -> AttackResult:
    """
    Demonstrate textbook RSA misuse with e = 3 and no padding.

    If m^3 < n, then c = m^3 and cube-root extraction recovers m directly.
    """
    start = time.perf_counter()
    _emit_progress(progress_callback, 5, "Generating weak textbook-RSA parameters")

    e = 3
    prime_bits = 128
    low = 1 << (prime_bits - 1)
    high = (1 << prime_bits) - 1

    while True:
        p = int(randprime(low, high))
        q = int(randprime(low, high))
        if p != q and math.gcd(e, (p - 1) * (q - 1)) == 1:
            break

    n = p * q
    _emit_progress(progress_callback, 25, "Preparing small plaintext with m^3 < n")

    plaintext = b"QSAFE"
    m = int.from_bytes(plaintext, byteorder="big")
    if m**e >= n:
        # Keep demonstration deterministic if random n ends up too small.
        m = 42_042
        plaintext = b"42042"

    _emit_progress(progress_callback, 45, "Encrypting using textbook RSA (no padding)")
    c = pow(m, e, n)

    _emit_progress(progress_callback, 70, "Attacker performs integer cube root on ciphertext")
    recovered_m, exact = integer_nthroot(c, 3)
    success = bool(exact and recovered_m == m)

    recovered_len = max(1, (recovered_m.bit_length() + 7) // 8)
    recovered_plaintext = recovered_m.to_bytes(recovered_len, byteorder="big")

    _emit_progress(progress_callback, 100, "Cube-root recovery completed")
    elapsed = time.perf_counter() - start

    details = (
        f"n = {n.bit_length()} bits, ciphertext = {c}, "
        f"recovered plaintext = {recovered_plaintext!r}"
    )

    return AttackResult(
        attack_name="Low Public Exponent Misuse (e=3, no padding)",
        key_size=n.bit_length(),
        elapsed_seconds=elapsed,
        success=success,
        explanation="Textbook RSA used with e=3 and no OAEP/PKCS#1 v1.5 padding.",
        why_it_worked="When m^3 < n, ciphertext leaks plaintext through cube-root extraction.",
        mitigation="Always use modern randomized padding (OAEP) and vetted APIs.",
        details=details,
    )
