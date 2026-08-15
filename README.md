<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <img alt="A single localized quadratic element branching into many canonical squeezing channels" src="docs/assets/banner-light.svg" width="100%">
</picture>

<h1 align="center">Maximal-Rank Squeezing from Rank-One Quenches</h1>
<p align="center"><b>An exact spectral-reachability theorem for Gaussian bosonic systems</b></p>

<p align="center">
  <a href="https://kansari123.github.io/Exact-Spectral-Reachability-Theorem-for-Gaussian-Bosonic-Systems/"><img alt="Project page" src="https://img.shields.io/badge/project_page-live-6c5ce7"></a>
  <a href="low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.pdf"><img alt="Paper PDF" src="https://img.shields.io/badge/paper-PDF-b31b1b"></a>
  <img alt="Numerical verification" src="https://img.shields.io/badge/verification-250_trials_passed-15803d">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
  <a href="LICENSE"><img alt="MIT code license" src="https://img.shields.io/badge/code_license-MIT-111111"></a>
</p>

<p align="center">Kamran Ansari · Stanford University · <a href="mailto:ansarik@stanford.edu">ansarik@stanford.edu</a></p>

> [!IMPORTANT]
> **We find and prove that a single localized rank-one quadratic element can activate all `N` canonical squeezing channels in a finite `N`-mode system** at every nonzero stable coupling, provided the free spectrum is simple and the element overlaps every mode. The microscopic stiffness update has rank one; the exact anomalous Bogoliubov block has rank `N`.

## The theorem

For a free frequency matrix `Omega > 0` and a stable sign-definite stiffness quench

```text
Omega^2  ->  Omega^2 + epsilon U U^T,
```

the anomalous Bogoliubov block satisfies

```text
rank(beta_epsilon)
  = dim span{ran U, Omega ran U, Omega^2 ran U, ...}
  = sum_a rank(P_a U),
```

where `P_a` projects onto the eigenspace of each distinct free frequency. The same reachable subspace is exactly the kernel complement and range of the square-root correction and of `beta_epsilon`.

For a rank-one source, **each distinct frequency sector touched by the source contributes exactly one squeezing channel**. A simple spectrum with nonzero overlap in every mode therefore gives maximal rank at every stable nonzero coupling.

```mermaid
flowchart LR
  A["One localized quadratic element\nrank(U Uᵀ) = 1"] --> B["Free spectrum repeatedly separates\nthe coupling direction"]
  B --> C["Spectral-reachable subspace\nC(Omega,U)"]
  C --> D["Exact anomalous response\nrank(beta) = dim C"]
  D --> E["Up to N nonzero canonical\nsqueezing channels"]
```

## Why this matters

A common hardware intuition says that producing many canonical squeezing channels requires many independent quadratic elements. The theorem separates **physical perturbation rank** from **simultaneous response rank**. One local element can have broad exact support across a finite multimode system, so actuator geometry and spectral overlap—not the raw number of actuators alone—determine which channels exist.

The result is a support theorem, not a strength theorem. Full algebraic rank can coexist with sharply decaying singular values, and one scalar control does not independently tune all active channels. A practical design therefore has two stages:

1. maximize exact spectral support by removing dark sectors and degeneracy bottlenecks;
2. optimize the useful singular values, pulse sequence, loss tolerance, and independent control.

## Numerical verification

The repository contains the complete deterministic reproduction used by the paper.

| Case | Modes | Bare rank | Predicted | Observed | Smallest active / largest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rank-one, simple spectrum | 8 | 1 | 8 | 8 | `1.72e-9` |
| Rank-three, mixed profiles | 10 | 3 | 10 | 10 | `3.97e-5` |
| Degenerate, partial support | 9 | 2 | 5 | 5 | `4.08e-4` |

The additional suite runs 250 positive and negative stable quenches with seed `20260812`. It reports zero rank failures, and all monitored factorization and Lyapunov residuals remain below `2e-14` in the archived runs. Exact values and execution-environment metadata are recorded in `results/verification_results.json`.

<p align="center">
  <img src="figures/rank_one_singular_spectrum.png" alt="Eight nonzero singular values of the anomalous Bogoliubov block for a rank-one quench" width="680">
</p>

## Minimal example

```python
import numpy as np
from spectral_reachability import bogoliubov_blocks, numerical_rank, spectral_reachability

omega = np.diag(np.logspace(0.0, 1.0, 8))
u = np.ones(8)                         # one rank-one element
epsilon = 1.0

predicted = spectral_reachability(omega, u).rank
_, beta, _ = bogoliubov_blocks(omega, u, epsilon)
observed = numerical_rank(beta)

print(predicted, observed)              # 8 8
```

Run the included version directly:

```bash
python examples/minimal_rank_one.py
```

## Reproduce the release

```bash
git clone https://github.com/kansari123/Exact-Spectral-Reachability-Theorem-for-Gaussian-Bosonic-Systems.git
cd Exact-Spectral-Reachability-Theorem-for-Gaussian-Bosonic-Systems

python -m venv .venv
source .venv/bin/activate               # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt

./VERIFY_RELEASE.sh
```

`VERIFY_RELEASE.sh` checks release integrity, reruns the deterministic paper reproduction, executes the regression tests and minimal example, and recompiles the manuscript when LaTeX is available. `V4_TO_GITHUB_LINK.diff` preserves the original rollback audit; `V4_FINAL_AUDIT.diff` records every deliberate manuscript edit relative to the restored v4 baseline, including the revised title and introduction, the clarified update-rank sentence, the public repository link, and the platform-robust residual wording.

To compile the paper:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex
```

## Repository map

- `low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.pdf` — publication-ready paper
- `low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex` — LaTeX source
- `verify_paper.py` — canonical figure and numerical-result reproduction
- `src/spectral_reachability.py` — small reusable implementation of the theorem-side calculations
- `examples/minimal_rank_one.py` — one-element/eight-channel demonstration
- `tests/` — core mathematical regression tests
- `results/` — exact machine-readable verification records
- `figures/` — vector and PNG manuscript figure
- `docs/` — interactive project page
- `V4_TO_GITHUB_LINK.diff` — historical rollback audit showing the original Data and Code Availability-only edit
- `V4_FINAL_AUDIT.diff` — exact final manuscript diff relative to the restored v4 baseline

## Scope and novelty boundary

The paper does not claim that localized elements coupling many modes, Bogoliubov theory, matrix square roots, Lyapunov equations, controllability Gramians, or Cauchy kernels are new. The candidate-new contribution is the exact all-coupling kernel, range, and rank law for stable sign-definite quenches, together with its one-element/full-rank, degeneracy, and actuator-position consequences. Absolute priority still warrants specialist review.

The theorem is finite-dimensional, Gaussian, instantaneous, stable, and sign-definite. It does not by itself establish particle number, entanglement, metrological gain, experimental resolvability, or arbitrary independent control.

## Cite

```bibtex
@misc{ansari2026lowrankquenches,
  title  = {Maximal-Rank Squeezing from Rank-One Quenches: An Exact Spectral-Reachability Theorem for Gaussian Bosonic Systems},
  author = {Ansari, Kamran},
  year   = {2026},
  url    = {https://github.com/kansari123/Exact-Spectral-Reachability-Theorem-for-Gaussian-Bosonic-Systems}
}
```

The numerical code, tests, automation, and website source are MIT licensed. The manuscript remains © 2026 Kamran Ansari; see `NOTICE.md`.
