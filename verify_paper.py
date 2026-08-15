#!/usr/bin/env python3
"""Reproduce the numerical checks in the paper.

This script is intentionally self-contained apart from NumPy and Matplotlib.
It creates:
  * results/verification_results.json
  * results/verification_summary.txt
  * figures/rank_one_singular_spectrum.pdf
  * figures/rank_one_singular_spectrum.png

Run from the manuscript directory with
    python verify_paper.py
"""
from __future__ import annotations

import json
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

# Embed TrueType outlines rather than Type 3 glyphs in publication figures.
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42
from numpy.typing import NDArray

ROOT = Path(__file__).resolve().parent
FIGURES = ROOT / "figures"
RESULTS = ROOT / "results"
SEED = 20260812
RNG = np.random.default_rng(SEED)
RANK_RTOL = 1.0e-12
CHECK_RTOL = 2.0e-10

Array = NDArray[np.float64]


def sym_power(a: Array, power: float) -> Array:
    """Principal power of a real symmetric positive-definite matrix."""
    values, vectors = np.linalg.eigh(a)
    if float(values.min()) <= 0.0:
        raise ValueError("matrix must be positive definite")
    return (vectors * (values**power)) @ vectors.T


def relative_residual(lhs: Array, rhs: Array) -> float:
    scale = max(
        float(np.linalg.norm(lhs, ord="fro")),
        float(np.linalg.norm(rhs, ord="fro")),
        float(np.finfo(np.float64).tiny),
    )
    return float(np.linalg.norm(lhs - rhs, ord="fro") / scale)


def numerical_rank(a: Array, rtol: float = RANK_RTOL) -> int:
    singular = np.linalg.svd(a, compute_uv=False)
    if singular.size == 0 or float(singular[0]) == 0.0:
        return 0
    return int(np.count_nonzero(singular > rtol * singular[0]))


def group_eigenspaces(values: Array, rtol: float = 1.0e-11) -> list[slice]:
    groups: list[slice] = []
    start = 0
    for j in range(1, values.size + 1):
        if j == values.size or abs(float(values[j] - values[start])) > rtol * max(1.0, abs(float(values[start]))):
            groups.append(slice(start, j))
            start = j
    return groups


def spectral_rank(omega: Array, u: Array, rtol: float = RANK_RTOL) -> tuple[int, list[int]]:
    """Compute sum_a rank(P_a U) from eigenspaces of Omega."""
    if u.ndim == 1:
        u = u[:, None]
    values, vectors = np.linalg.eigh(omega)
    contributions: list[int] = []
    for block in group_eigenspaces(values):
        coordinates = vectors[:, block].T @ u
        contributions.append(numerical_rank(coordinates, rtol=rtol))
    return int(sum(contributions)), contributions


def beta_blocks(omega: Array, u: Array, eps: float) -> dict[str, Array]:
    if u.ndim == 1:
        u = u[:, None]
    k_eps = omega @ omega + eps * (u @ u.T)
    w = sym_power(k_eps, 0.5)
    beta_direct = 0.5 * (sym_power(w, 0.5) @ sym_power(omega, -0.5) - sym_power(w, -0.5) @ sym_power(omega, 0.5))
    beta_factored = 0.5 * sym_power(w, -0.5) @ (w - omega) @ sym_power(omega, -0.5)
    return {"K": k_eps, "W": w, "beta_direct": beta_direct, "beta_factored": beta_factored}


def solve_lyapunov_spd(w: Array, q: Array) -> Array:
    """Solve W X + X W = Q for symmetric positive-definite W."""
    values, vectors = np.linalg.eigh(w)
    transformed = vectors.T @ q @ vectors
    solution = transformed / (values[:, None] + values[None, :])
    return vectors @ solution @ vectors.T


def path_integral(omega: Array, u: Array, eps: float, nodes: int = 160) -> Array:
    """Gauss-Legendre integration of dW_t/dt on t in [0,1]."""
    if u.ndim == 1:
        u = u[:, None]
    x, weights = np.polynomial.legendre.leggauss(nodes)
    ts = 0.5 * (x + 1.0)
    weights = 0.5 * weights
    q = eps * (u @ u.T)
    integral = np.zeros_like(omega)
    for t, weight in zip(ts, weights, strict=True):
        w_t = sym_power(omega @ omega + t * q, 0.5)
        integral += weight * solve_lyapunov_spd(w_t, q)
    return integral


@dataclass(frozen=True)
class Example:
    name: str
    omega: Array
    u: Array
    eps: float


def paper_examples() -> list[Example]:
    # Example 1: an explicit full-rank rank-one response with severe conditioning.
    omega_1 = np.diag(np.logspace(0.0, 1.0, 8))
    u_1 = np.ones((8, 1))

    # Example 2: three independent coupling profiles touching ten simple sectors.
    j = np.arange(1, 11, dtype=float)[:, None]
    k = np.arange(1, 4, dtype=float)[None, :]
    omega_2 = np.diag(np.logspace(0.0, 1.0, 10))
    u_2 = np.sin(j * k) + 0.3 * np.cos((j + 1.0) * (k + 2.0))

    # Example 3: sector multiplicities (3,2,4) with projected ranks (2,1,2).
    omega_3 = np.diag(np.array([1.0, 1.0, 1.0, 2.0, 2.0, 3.0, 3.0, 3.0, 3.0]))
    u_3 = np.array(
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

    return [
        Example("rank-one, simple spectrum", omega_1, u_1, 1.0),
        Example("rank-three, mixed profiles", omega_2, u_2, 1.0),
        Example("degenerate, partial support", omega_3, u_3, 0.5),
    ]


def evaluate_example(example: Example) -> dict[str, Any]:
    blocks = beta_blocks(example.omega, example.u, example.eps)
    beta = blocks["beta_direct"]
    singular = np.linalg.svd(beta, compute_uv=False)
    predicted, sector_contributions = spectral_rank(example.omega, example.u)
    observed = numerical_rank(beta)
    active = singular[:predicted]
    ratio = float(active[-1] / active[0]) if predicted else 0.0

    q = example.eps * (example.u @ example.u.T)
    derivative_midpoint = solve_lyapunov_spd(sym_power(example.omega @ example.omega + 0.37 * q, 0.5), q)
    w_midpoint = sym_power(example.omega @ example.omega + 0.37 * q, 0.5)
    lyapunov_residual = relative_residual(w_midpoint @ derivative_midpoint + derivative_midpoint @ w_midpoint, q)

    integrated = path_integral(example.omega, example.u, example.eps)
    path_residual = relative_residual(integrated, blocks["W"] - example.omega)

    return {
        "name": example.name,
        "N": int(example.omega.shape[0]),
        "column_count": int(example.u.shape[1]),
        "bare_rank": int(np.linalg.matrix_rank(example.u)),
        "epsilon": float(example.eps),
        "frequencies": np.diag(example.omega).tolist() if np.allclose(example.omega, np.diag(np.diag(example.omega))) else None,
        "U": example.u.tolist(),
        "sector_contributions": sector_contributions,
        "predicted_rank": predicted,
        "observed_rank": observed,
        "active_sigma_min_over_sigma_max": ratio,
        "singular_values": singular.tolist(),
        "factorization_relative_residual": relative_residual(blocks["beta_direct"], blocks["beta_factored"]),
        "lyapunov_relative_residual": lyapunov_residual,
        "path_integral_relative_residual": path_residual,
    }


def random_verification_suite(trials: int = 250) -> dict[str, Any]:
    max_factor_residual = 0.0
    max_lyapunov_residual = 0.0
    rank_failures = 0
    stability_failures = 0

    for trial in range(trials):
        n = int(RNG.integers(2, 8))
        rank_columns = int(RNG.integers(1, min(4, n) + 1))
        frequencies = np.geomspace(0.8, 4.0, n)
        frequencies *= 1.0 + RNG.uniform(-0.02, 0.02, size=n)
        frequencies = np.sort(frequencies)
        omega = np.diag(frequencies)
        u = RNG.normal(size=(n, rank_columns))
        u += 0.3 * np.sign(u + 1.0e-15)

        if trial % 2 == 0:
            eps = float(RNG.uniform(0.4, 1.2))
        else:
            gram = u.T @ np.diag(frequencies ** -2) @ u
            limit = 1.0 / float(np.linalg.eigvalsh(gram).max())
            eps = -float(RNG.uniform(0.3, 0.65)) * limit

        try:
            blocks = beta_blocks(omega, u, eps)
        except ValueError:
            stability_failures += 1
            continue

        predicted, _ = spectral_rank(omega, u)
        observed = numerical_rank(blocks["beta_direct"], rtol=1.0e-12)
        if observed != predicted:
            rank_failures += 1

        max_factor_residual = max(max_factor_residual, relative_residual(blocks["beta_direct"], blocks["beta_factored"]))

        q = eps * (u @ u.T)
        t = float(RNG.uniform(0.0, 1.0))
        w_t = sym_power(omega @ omega + t * q, 0.5)
        dot_w = solve_lyapunov_spd(w_t, q)
        max_lyapunov_residual = max(max_lyapunov_residual, relative_residual(w_t @ dot_w + dot_w @ w_t, q))

    passed = stability_failures == 0 and rank_failures == 0 and max(
        max_factor_residual, max_lyapunov_residual
    ) < CHECK_RTOL
    return {
        "trials": trials,
        "seed": SEED,
        "rank_relative_threshold": 1.0e-12,
        "check_relative_tolerance": CHECK_RTOL,
        "rank_failures": rank_failures,
        "stability_failures": stability_failures,
        "max_factorization_relative_residual": max_factor_residual,
        "max_lyapunov_relative_residual": max_lyapunov_residual,
        "passed": passed,
    }


def make_figure(example_result: dict[str, Any]) -> None:
    singular = np.array(example_result["singular_values"], dtype=float)
    indices = np.arange(1, singular.size + 1)
    fig, ax = plt.subplots(figsize=(6.8, 4.1))
    ax.semilogy(indices, singular, marker="o", linewidth=1.8)
    ax.set_xticks(indices)
    ax.set_xlabel("canonical squeezing-channel index")
    ax.set_ylabel(r"singular value of $\beta_\varepsilon$")
    ax.set_title("Rank-one quench: eight nonzero squeezing channels")
    ax.grid(True, which="both", alpha=0.3)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "rank_one_singular_spectrum.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / "rank_one_singular_spectrum.png", dpi=240, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)

    examples = [evaluate_example(example) for example in paper_examples()]
    suite = random_verification_suite(trials=250)
    make_figure(examples[0])

    all_examples_passed = all(
        item["predicted_rank"] == item["observed_rank"] for item in examples
    )
    payload = {
        "script": Path(__file__).name,
        "seed": SEED,
        "paper_rank_relative_threshold": RANK_RTOL,
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "matplotlib": matplotlib.__version__,
            "platform": platform.platform(),
            "executable": sys.executable,
        },
        "examples": examples,
        "random_verification_suite": suite,
        "all_checks_passed": suite["passed"] and all_examples_passed,
    }
    output = RESULTS / "verification_results.json"
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    max_named_factor = max(item["factorization_relative_residual"] for item in examples)
    max_named_lyapunov = max(item["lyapunov_relative_residual"] for item in examples)
    max_named_path = max(item["path_integral_relative_residual"] for item in examples)
    summary = "\n".join(
        [
            "Verification summary",
            "====================",
            f"all_checks_passed: {str(payload['all_checks_passed']).lower()}",
            f"named_examples_passed: {str(all_examples_passed).lower()}",
            f"random_trials: {suite['trials']}",
            f"random_seed: {suite['seed']}",
            f"rank_failures: {suite['rank_failures']}",
            f"stability_failures: {suite['stability_failures']}",
            f"max_named_factorization_relative_residual: {max_named_factor:.16e}",
            f"max_named_lyapunov_relative_residual: {max_named_lyapunov:.16e}",
            f"max_named_path_integral_relative_residual: {max_named_path:.16e}",
            f"max_random_factorization_relative_residual: {suite['max_factorization_relative_residual']:.16e}",
            f"max_random_lyapunov_relative_residual: {suite['max_lyapunov_relative_residual']:.16e}",
            f"suite_passed: {str(suite['passed']).lower()}",
            f"python_version: {payload['environment']['python']}",
            f"numpy_version: {payload['environment']['numpy']}",
            f"matplotlib_version: {payload['environment']['matplotlib']}",
            f"platform: {payload['environment']['platform']}",
            "",
        ]
    )
    (RESULTS / "verification_summary.txt").write_text(summary, encoding="utf-8")

    print(json.dumps(payload, indent=2))
    if not payload["all_checks_passed"]:
        raise SystemExit("one or more verification checks failed")


if __name__ == "__main__":
    main()
