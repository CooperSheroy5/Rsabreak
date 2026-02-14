"""Curve generation for classical and quantum RSA scaling visualizations."""

from __future__ import annotations

import math
from dataclasses import dataclass

from .quantum_model import estimate_required_logical_qubits


@dataclass(slots=True)
class ScalingData:
    """Container for all chart-ready arrays."""

    key_sizes: list[int]
    classical_days: list[float]
    quantum_days: list[float]
    years: list[int]
    projected_logical_qubits: list[int]
    projected_breakable_key_bits: list[int]
    longevity_by_key_size: dict[int, int | None]


def _classical_time_days(key_size: int) -> float:
    """
    Educational classical scaling model.

    The curve is intentionally exponential-like to reflect rapidly increasing
    effort for larger RSA moduli under classical factoring.
    """
    return 0.001 * math.exp((key_size - 512) / 180.0)


def _quantum_time_days(key_size: int, available_logical_qubits: int) -> float:
    """
    Educational quantum scaling model with polynomial growth plus resource penalty.

    If available logical qubits are below estimated requirement, a steep penalty
    is applied to reflect limited practical feasibility.
    """
    required = estimate_required_logical_qubits(key_size)
    resource_ratio = required / max(available_logical_qubits, 1)
    resource_penalty = max(1.0, resource_ratio**2.2)
    polynomial_runtime = 0.08 * (key_size / 512.0) ** 2.4
    return polynomial_runtime * resource_penalty


def build_scaling_data(available_logical_qubits: int) -> ScalingData:
    """Generate all datasets required by the summit UI charts."""
    key_sizes = [512, 1024, 1536, 2048, 3072, 4096]
    classical_days = [_classical_time_days(bits) for bits in key_sizes]
    quantum_days = [
        _quantum_time_days(bits, available_logical_qubits) for bits in key_sizes
    ]

    years = list(range(2026, 2046))
    projected_logical_qubits = [
        int(max(1, available_logical_qubits) * (1.21 ** (year - 2026)))
        for year in years
    ]

    assessed_keys = [512, 1024, 2048, 4096]
    projected_breakable = []
    for qubits in projected_logical_qubits:
        breakable = 0
        for key in assessed_keys:
            if qubits >= estimate_required_logical_qubits(key):
                breakable = key
        projected_breakable.append(breakable)

    longevity: dict[int, int | None] = {}
    for key in assessed_keys:
        required = estimate_required_logical_qubits(key)
        break_year = next((year for year, q in zip(years, projected_logical_qubits) if q >= required), None)
        longevity[key] = None if break_year is None else break_year - years[0]

    return ScalingData(
        key_sizes=key_sizes,
        classical_days=classical_days,
        quantum_days=quantum_days,
        years=years,
        projected_logical_qubits=projected_logical_qubits,
        projected_breakable_key_bits=projected_breakable,
        longevity_by_key_size=longevity,
    )
