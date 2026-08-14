"""Core numerical routines for spectral reachability in Gaussian bosonic quenches.

The paper proves that, for a stable sign-definite stiffness update

    Omega^2 -> Omega^2 + epsilon U U^T,

the rank of the anomalous Bogoliubov block equals

    sum_a rank(P_a U),

where P_a are the spectral projectors of the free frequency matrix Omega.
This module provides small, transparent routines for evaluating both sides.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]
DEFAULT_RANK_RTOL = 1.0e-12
DEFAULT_EIGENSPACE_RTOL = 1.0e-11


@dataclass(frozen=True)
class ReachabilityResult:
    """Spectral-sector decomposition of the reachable subspace."""

    rank: int
    sector_ranks: tuple[int, ...]
    distinct_frequencies: tuple[float, ...]


def _as_real_matrix(name: str, value: Array | Iterable[float]) -> Array:
    matrix = np.asarray(value, dtype=np.float64)
    if not np.isfinite(matrix).all():
        raise ValueError(f"{name} must contain only finite real values")
    return matrix


def _validate_symmetric(name: str, matrix: Array, atol: float = 1.0e-12) -> None:
    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError(f"{name} must be a square matrix")
    if not np.allclose(matrix, matrix.T, atol=atol, rtol=0.0):
        raise ValueError(f"{name} must be symmetric")


def principal_spd_power(matrix: Array | Iterable[float], power: float) -> Array:
    """Return the principal real power of a symmetric positive-definite matrix."""

    a = _as_real_matrix("matrix", matrix)
    _validate_symmetric("matrix", a)
    eigenvalues, eigenvectors = np.linalg.eigh(a)
    if float(eigenvalues.min()) <= 0.0:
        raise ValueError("matrix must be positive definite")
    return (eigenvectors * (eigenvalues**power)) @ eigenvectors.T


def numerical_rank(matrix: Array | Iterable[float], rtol: float = DEFAULT_RANK_RTOL) -> int:
    """Count singular values strictly greater than ``rtol * sigma_max``."""

    if rtol < 0.0:
        raise ValueError("rtol must be nonnegative")
    a = _as_real_matrix("matrix", matrix)
    if a.ndim == 1:
        a = a[:, None]
    if a.ndim != 2:
        raise ValueError("matrix must be one- or two-dimensional")
    singular_values = np.linalg.svd(a, compute_uv=False)
    if singular_values.size == 0 or float(singular_values[0]) == 0.0:
        return 0
    return int(np.count_nonzero(singular_values > rtol * singular_values[0]))


def _eigenspace_slices(eigenvalues: Array, rtol: float) -> list[slice]:
    groups: list[slice] = []
    start = 0
    for stop in range(1, eigenvalues.size + 1):
        if stop == eigenvalues.size:
            groups.append(slice(start, stop))
            break
        scale = max(1.0, abs(float(eigenvalues[start])))
        if abs(float(eigenvalues[stop] - eigenvalues[start])) > rtol * scale:
            groups.append(slice(start, stop))
            start = stop
    return groups


def spectral_reachability(
    omega: Array | Iterable[float],
    coupling: Array | Iterable[float],
    *,
    rank_rtol: float = DEFAULT_RANK_RTOL,
    eigenspace_rtol: float = DEFAULT_EIGENSPACE_RTOL,
) -> ReachabilityResult:
    """Compute ``sum_a rank(P_a U)`` from the eigenspaces of ``Omega``."""

    omega_matrix = _as_real_matrix("omega", omega)
    _validate_symmetric("omega", omega_matrix)
    eigenvalues, eigenvectors = np.linalg.eigh(omega_matrix)
    if float(eigenvalues.min()) <= 0.0:
        raise ValueError("omega must be positive definite")

    u = _as_real_matrix("coupling", coupling)
    if u.ndim == 1:
        u = u[:, None]
    if u.ndim != 2 or u.shape[0] != omega_matrix.shape[0]:
        raise ValueError("coupling must have shape (N,) or (N, r)")

    sector_ranks: list[int] = []
    frequencies: list[float] = []
    for block in _eigenspace_slices(eigenvalues, eigenspace_rtol):
        projected_coordinates = eigenvectors[:, block].T @ u
        sector_ranks.append(numerical_rank(projected_coordinates, rtol=rank_rtol))
        frequencies.append(float(np.mean(eigenvalues[block])))

    return ReachabilityResult(
        rank=int(sum(sector_ranks)),
        sector_ranks=tuple(sector_ranks),
        distinct_frequencies=tuple(frequencies),
    )


def bogoliubov_blocks(
    omega: Array | Iterable[float],
    coupling: Array | Iterable[float],
    epsilon: float,
) -> tuple[Array, Array, Array]:
    """Return ``(W_epsilon, beta_direct, beta_factored)`` for a stable quench."""

    omega_matrix = _as_real_matrix("omega", omega)
    _validate_symmetric("omega", omega_matrix)
    eigenvalues = np.linalg.eigvalsh(omega_matrix)
    if float(eigenvalues.min()) <= 0.0:
        raise ValueError("omega must be positive definite")

    u = _as_real_matrix("coupling", coupling)
    if u.ndim == 1:
        u = u[:, None]
    if u.ndim != 2 or u.shape[0] != omega_matrix.shape[0]:
        raise ValueError("coupling must have shape (N,) or (N, r)")
    if not np.isfinite(epsilon) or epsilon == 0.0:
        raise ValueError("epsilon must be finite and nonzero")

    stiffness = omega_matrix @ omega_matrix + float(epsilon) * (u @ u.T)
    w_epsilon = principal_spd_power(stiffness, 0.5)

    beta_direct = 0.5 * (
        principal_spd_power(w_epsilon, 0.5) @ principal_spd_power(omega_matrix, -0.5)
        - principal_spd_power(w_epsilon, -0.5) @ principal_spd_power(omega_matrix, 0.5)
    )
    beta_factored = 0.5 * (
        principal_spd_power(w_epsilon, -0.5)
        @ (w_epsilon - omega_matrix)
        @ principal_spd_power(omega_matrix, -0.5)
    )
    return w_epsilon, beta_direct, beta_factored


def predicted_and_observed_rank(
    omega: Array | Iterable[float],
    coupling: Array | Iterable[float],
    epsilon: float,
    *,
    rtol: float = DEFAULT_RANK_RTOL,
) -> tuple[int, int]:
    """Return the theorem-predicted rank and thresholded numerical rank of beta."""

    predicted = spectral_reachability(omega, coupling, rank_rtol=rtol).rank
    _, beta, _ = bogoliubov_blocks(omega, coupling, epsilon)
    observed = numerical_rank(beta, rtol=rtol)
    return predicted, observed
