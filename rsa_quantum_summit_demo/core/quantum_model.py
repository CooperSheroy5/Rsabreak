"""Educational quantum threat model for RSA (no circuit implementation)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class QuantumSimulationResult:
    """Result object displayed by the quantum panel and event log."""

    key_size: int
    available_logical_qubits: int
    required_logical_qubits: int
    classical_complexity: str
    quantum_complexity: str
    result: str
    feasibility_ratio: float
    estimated_runtime_hours: float | None
    walkthrough: list[str]


_QUBIT_ANCHORS = {
    512: 1700,
    1024: 3200,
    2048: 6200,
    4096: 11800,
}


def estimate_required_logical_qubits(key_size: int) -> int:
    """Estimate logical qubits required for large-scale Shor factoring."""
    if key_size in _QUBIT_ANCHORS:
        return _QUBIT_ANCHORS[key_size]

    ordered = sorted(_QUBIT_ANCHORS.items())
    if key_size < ordered[0][0]:
        scale = key_size / ordered[0][0]
        return max(256, int(ordered[0][1] * scale))

    for (x1, y1), (x2, y2) in zip(ordered, ordered[1:]):
        if x1 < key_size < x2:
            ratio = (key_size - x1) / (x2 - x1)
            return int(y1 + ratio * (y2 - y1))

    # Above highest anchor: continue near-linear trend.
    x1, y1 = ordered[-2]
    x2, y2 = ordered[-1]
    slope = (y2 - y1) / (x2 - x1)
    return int(y2 + slope * (key_size - x2))


def simulate_shor_threat(
    key_size: int,
    available_logical_qubits: int,
) -> QuantumSimulationResult:
    """
    Provide a high-level feasibility estimate for Shor-based factoring.

    This is an educational model only and intentionally avoids quantum circuits.
    """
    required = estimate_required_logical_qubits(key_size)
    ratio = available_logical_qubits / required if required else 0.0

    if ratio >= 1.0:
        result = "Structurally Breakable"
        runtime_hours = max(
            0.4,
            (key_size / 512) ** 2.4 * (required / max(available_logical_qubits, 1)),
        )
    elif ratio >= 0.75:
        result = "Feasibility Approaching"
        runtime_hours = None
    else:
        result = "Not currently feasible at this qubit budget"
        runtime_hours = None

    walkthrough = [
        "1) RSA security reduces to hardness of factoring n = p x q.",
        "2) Shor maps factoring to order/period finding for modular exponentiation.",
        "3) Quantum phase estimation extracts that period efficiently.",
        "4) Recovered period yields factors with high probability.",
        "5) Impact is algorithmic: polynomial-time asymptotics versus sub-exponential classical methods.",
    ]

    return QuantumSimulationResult(
        key_size=key_size,
        available_logical_qubits=available_logical_qubits,
        required_logical_qubits=required,
        classical_complexity="Sub-exponential (Number Field Sieve)",
        quantum_complexity="Polynomial-time (Shor's algorithm)",
        result=result,
        feasibility_ratio=ratio,
        estimated_runtime_hours=runtime_hours,
        walkthrough=walkthrough,
    )


def mlkem_comparison_summary() -> str:
    """Educational conceptual comparison used in the bonus panel."""
    return (
        "RSA relies on integer factoring. Shor's algorithm directly targets that structure.\n\n"
        "ML-KEM (lattice-based) relies on problems such as Module-LWE, where no Shor-like "
        "polynomial-time quantum attack is known. Quantum speedups are currently believed to be "
        "more limited (e.g., Grover-style square-root search effects on some parameters), which "
        "is why NIST selected lattice-based schemes for post-quantum standardization."
    )
