from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from spectral_reachability import (  # noqa: E402
    bogoliubov_blocks,
    numerical_rank,
    predicted_and_observed_rank,
    spectral_reachability,
)


def test_rank_one_simple_spectrum_is_full_rank() -> None:
    omega = np.diag(np.logspace(0.0, 1.0, 8))
    coupling = np.ones(8)
    predicted, observed = predicted_and_observed_rank(omega, coupling, 1.0)
    assert predicted == 8
    assert observed == 8


def test_degenerate_sector_bottleneck() -> None:
    omega = np.diag([1.0, 1.0, 1.0, 2.0, 2.0, 3.0, 3.0, 3.0, 3.0])
    coupling = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
            [1.0, 2.0],
            [2.0, 4.0],
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, -1.0],
            [2.0, 1.0],
        ]
    )
    result = spectral_reachability(omega, coupling)
    assert result.sector_ranks == (2, 1, 2)
    assert result.rank == 5
    _, beta, _ = bogoliubov_blocks(omega, coupling, 0.5)
    assert numerical_rank(beta) == 5


def test_direct_and_factored_bogoliubov_blocks_agree() -> None:
    omega = np.diag([1.0, 1.4, 2.2, 3.7])
    coupling = np.array([1.0, -0.7, 0.4, 1.2])
    _, beta, beta_factored = bogoliubov_blocks(omega, coupling, 0.8)
    relative = np.linalg.norm(beta - beta_factored) / np.linalg.norm(beta)
    assert relative < 1.0e-11


def test_stability_is_enforced() -> None:
    omega = np.eye(2)
    coupling = np.ones(2)
    try:
        bogoliubov_blocks(omega, coupling, -1.0)
    except ValueError as exc:
        assert "positive definite" in str(exc)
    else:
        raise AssertionError("unstable quench should be rejected")


def test_rotated_negative_quench_is_full_rank_and_has_correct_sign() -> None:
    rng = np.random.default_rng(20260814)
    q, _ = np.linalg.qr(rng.normal(size=(5, 5)))
    omega = q @ np.diag([0.9, 1.2, 1.8, 2.7, 4.1]) @ q.T
    eigenvectors = np.linalg.eigh(omega)[1]
    coupling = eigenvectors @ np.array([1.0, -0.8, 0.6, 1.1, -0.5])

    epsilon = -0.08
    predicted, observed = predicted_and_observed_rank(omega, coupling, epsilon)
    assert predicted == observed == 5

    w_epsilon, _, _ = bogoliubov_blocks(omega, coupling, epsilon)
    signed_correction = -(w_epsilon - omega)
    assert float(np.linalg.eigvalsh(signed_correction).min()) > -1.0e-12


def test_zero_coupling_has_zero_reachable_and_response_rank() -> None:
    omega = np.diag([1.0, 1.5, 2.5])
    coupling = np.zeros(3)
    predicted, observed = predicted_and_observed_rank(omega, coupling, 0.7)
    assert predicted == observed == 0

