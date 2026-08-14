# Full Research Handoff

## Project

**Low-Rank Quenches, Maximal-Rank Squeezing: An Exact Spectral-Reachability Theorem for Gaussian Bosonic Systems**  
Author: Kamran Ansari  
Manuscript version: publication-ready v4  
Date: August 2026

## What the paper finds

The paper finds and proves an exact finite-coupling support law for stable sign-definite quadratic quenches. For a free frequency matrix `Omega > 0`, coupling matrix `U`, and stable nonzero update `Omega^2 -> Omega^2 + epsilon U U^T`, the anomalous Bogoliubov block satisfies

```text
rank(beta_epsilon) = dim span{ran(U), Omega ran(U), Omega^2 ran(U), ...}
                   = sum_a rank(P_a U),
```

where `P_a` projects onto each distinct eigenspace of `Omega`.

The sharp rank-one consequence is that one localized quadratic element can activate all `N` canonical squeezing channels at every nonzero stable coupling when the spectrum is simple and the element overlaps every mode. The statement concerns exact algebraic support. It does not imply equal channel strengths or independent control of all channels.

## Current status

- The main theorem, proof, rank-one corollary, degeneracy rule, cavity-position law, and square-root-update corollary are included in the PDF and LaTeX source.
- The manuscript is condensed to 12 pages.
- The numerical reproduction script checks the displayed examples, positive and negative stable quenches, degenerate spectra, factorization identities, Lyapunov residuals, path integration, and a deterministic 250-trial suite.
- The latest verification run completed with `all_checks_passed: true`, zero rank failures, and zero stability failures.
- No external dataset is required.

## File map

- Project-page `paper.pdf`  
  Final compiled manuscript generated from the committed v4 source by GitHub Actions.
- `low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex`  
  Complete LaTeX source.
- `verify_paper.py`  
  Deterministic numerical reproduction and consistency checks.
- `run_all.sh`  
  One-command numerical verification and manuscript build on Linux/macOS.
- `requirements.txt`  
  Pinned Python dependencies.
- `verify_paper.py`  
  Regenerates the vector and PNG manuscript figure before compilation.
- `results/verification_results.json`  
  Exact examples, singular values, residuals, tolerances, and random-suite summary.
- `README.md`  
  Quick-start instructions.
- `CHANGELOG_V4.md`  
  Editorial and framing changes in v4.
- `MANIFEST.txt`  
  List of files in this handoff.
- `CHECKSUMS.sha256`  
  SHA-256 checksums for integrity verification.
- `docs/`  
  Self-contained interactive project page deployed with GitHub Pages.
- `src/`, `examples/`, and `tests/`  
  A small reusable implementation, minimal rank-one example, and regression tests.

## Reproduce the numerical results

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python verify_paper.py
```

The script rewrites the figure files and `results/verification_results.json`. It exits nonzero if a required check fails.

## Compile the paper

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex
```

Or run both verification and compilation:

```bash
chmod +x run_all.sh
./run_all.sh
```

## Assumptions and scope that must be preserved

1. The update is sign definite: `epsilon U U^T` with real nonzero `epsilon`.
2. The final stiffness matrix remains positive definite.
3. The exact theorem is finite dimensional.
4. The result certifies algebraic support, not experimentally useful strength, independent controllability, particle number, entanglement, or metrological gain.
5. Infinite-dimensional field models require separate operator-domain, stability, and Bogoliubov-implementability analysis.
6. The novelty claim is deliberately limited to the exact finite-coupling rank/kernel/range law and its stated consequences. The underlying Bogoliubov formalism, square-root derivative, Gramian representation, and broad observation that localized elements can couple many modes are not claimed as new.

## Remaining submission-specific work

Before journal submission, adapt the source to the target venue's class and bibliography format, add any required ORCID or declarations, and perform a final specialist novelty review. Those venue-specific details are not invented in this package. The numerical code, tests, automation, and website source are released under the MIT License.
