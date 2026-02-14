# RSA Quantum Summit Demo (AI Summit 2026)

Professional educational desktop application that demonstrates:

1. **Why RSA is classically secure when implemented correctly**
2. **How poor engineering choices break RSA in practice**
3. **Why scalable quantum computing creates a structural risk for RSA**

> Educational use only.  
> This software demonstrates intentionally weak configurations and conceptual security models for defense-oriented training and executive education.

---

## Core message

**RSA security relies on one central hardness assumption:**  
Given a large semiprime `n = p x q`, factoring `n` should be computationally infeasible for classical adversaries.

- With robust key generation and modern padding, RSA remains practical against classical computing.
- Poor implementations can still fail (small keys, close primes, textbook low-exponent misuse).
- Even perfect implementation does **not** remove RSA's structural quantum exposure:
  Shor's algorithm changes asymptotic cost from sub-exponential to polynomial-time.

---

## Stage flow

### Step 1 - RSA Today
- Generate RSA key sizes: 512 / 1024 / 2048 / 4096
- Display modulus details, exponent, and classical security profile
- Encrypt/decrypt demonstration using OAEP padding
- Clear reminder:
  **"Security depends on difficulty of factoring n = p x q."**

### Step 2 - Classical Weaknesses (Implementation mistakes)
- Small key factorization demo
- Close primes (Fermat attack) demo
- Low public exponent misuse (`e = 3` without padding)
- Each demo includes:
  - Explanation
  - Progress indicator
  - Timing
  - Success/failure result
  - Mitigation guidance

These are presented explicitly as **engineering failures**, not RSA's core mathematical failure.

### Step 3 - Structural Vulnerability (Quantum model)
- High-level Shor model (factoring -> period finding)
- Complexity contrast:
  - Classical: sub-exponential (Number Field Sieve)
  - Quantum: polynomial (Shor)
- Logical qubit slider to model feasibility for 512/1024/2048/4096-bit keys
- Live charts update with projected quantum capability growth

---

## Bonus concept panel

**RSA (factoring-based) vs ML-KEM (lattice-based)**

- Shor directly attacks factoring structure.
- No equivalent polynomial-time Shor-style attack is known for lattice problems used by ML-KEM.
- This is a conceptual comparison only; no ML-KEM implementation is included.

---

## Technical stack

- Python 3.11+
- `cryptography` for RSA key generation and OAEP operations
- `sympy` for integer math in educational attacks
- `PyQt6` for desktop GUI
- `matplotlib` embedded in Qt for live visualization

---

## Project layout

```text
rsa_quantum_summit_demo/
    main.py
    core/
        rsa_engine.py
        classical_attacks.py
        quantum_model.py
        scaling_analysis.py
    ui/
        main_window.py
        charts.py
        attack_panel.py
    assets/
    README.md
```

---

## Run instructions

From repository root:

```bash
python -m pip install --upgrade cryptography sympy PyQt6 matplotlib
python rsa_quantum_summit_demo/main.py
```

---

## Why post-quantum migration is happening

NIST is standardizing post-quantum algorithms because organizations need cryptography whose security assumptions remain credible in a future with fault-tolerant quantum computers.

For long-lived data and infrastructure planning, transition strategy should include:
- crypto inventory,
- algorithm agility,
- hybrid deployments where appropriate,
- roadmap alignment with NIST PQC standards and sector regulation.

---

## Disclaimer

This demo is intentionally constrained to educational, defensive explanations.
It is not a penetration framework and does not target real systems.
