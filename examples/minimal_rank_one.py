#!/usr/bin/env python3
"""Minimal demonstration: one rank-one element activates all eight channels."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from spectral_reachability import (  # noqa: E402
    bogoliubov_blocks,
    numerical_rank,
    spectral_reachability,
)


def main() -> None:
    omega = np.diag(np.logspace(0.0, 1.0, 8))
    coupling = np.ones(8)
    epsilon = 1.0

    reachable = spectral_reachability(omega, coupling)
    _, beta, beta_factored = bogoliubov_blocks(omega, coupling, epsilon)
    singular_values = np.linalg.svd(beta, compute_uv=False)

    print(f"bare quench rank:       {np.linalg.matrix_rank(coupling[:, None])}")
    print(f"predicted squeezing rank: {reachable.rank}")
    print(f"observed squeezing rank:  {numerical_rank(beta)}")
    print(f"factorization residual:   {np.linalg.norm(beta - beta_factored):.3e}")
    print("singular values:")
    print(np.array2string(singular_values, precision=6, suppress_small=False))


if __name__ == "__main__":
    main()
