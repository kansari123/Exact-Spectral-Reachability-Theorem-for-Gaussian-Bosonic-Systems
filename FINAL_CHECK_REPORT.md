# Final Check Report

**Project:** Maximal-Rank Squeezing from Rank-One Quenches: An Exact Spectral-Reachability Theorem for Gaussian Bosonic Systems  
**Release:** v4.1  
**Check date:** 2026-08-15

## Overall result

The mathematical core, manuscript build, numerical verification, code tests, project page, citation metadata, and release integrity checks pass. The latest revision changes only the title, introductory background, and one setup sentence; the theorem, assumptions, proof, corollaries, examples, and numerical claims are unchanged.

## Manuscript audit

The final source is compared against the archived pre-GitHub v4 source in `V4_FINAL_AUDIT.diff`. The deliberate manuscript changes are:

1. the new title, **Maximal-Rank Squeezing from Rank-One Quenches**;
2. removal of the abstract-like first paragraph of the Introduction and replacement with fuller background on Gaussian bosonic systems, Bloch--Messiah channels, localized controls, matrix-square-root updates, and the exact support gap;
3. a simplified statement that $UU^T$ has rank $d:=\dim\ran U\le r$;
4. the platform-robust numerical residual bound; and
5. the public GitHub Data and Code Availability statement.

The theorem, assumptions, proof, corollaries, cavity law, numerical examples, and exact-versus-effective-rank interpretation are unchanged. The earlier one-line GitHub-link audit remains in `V4_TO_GITHUB_LINK.diff` for provenance.

## Mathematical checks

The following were rechecked directly:

- noncommutative Bogoliubov factorization;
- equivalence of squeezing rank and the rank of the square-root correction;
- spectral-sector decomposition of the reachable subspace;
- differentiability of the principal square-root path;
- Lyapunov integral representation and its sign for positive and negative stable quenches;
- kernel and range argument at finite coupling;
- rank-one, degeneracy, and square-root-update corollaries;
- one-dimensional Dirichlet cavity placement count;
- strict effective-rank convention at threshold zero.

No mathematical error was found in the final v4.1 theorem or proof.

## Numerical and code checks

- Deterministic examples: 3/3 passed.
- Random stable-quench trials: 250/250 passed.
- Rank failures: 0.
- Stability failures: 0.
- Mathematical regression tests: 6/6 passed.
- Minimal rank-one example: passed.
- Python byte-compilation: passed.
- JavaScript syntax check: passed.

Archived residual maxima for this build:

- named-example factorization: `5.5086619683989030e-15`;
- named-example Lyapunov equation: `2.1058777793307361e-15`;
- named-example path integral: `1.5015902914514212e-14`;
- random-suite factorization: `9.7022278331529306e-15`;
- random-suite Lyapunov equation: `3.4761444568860308e-15`.

The full arrays, singular values, tolerances, residuals, random seed, and software environment are stored in `results/verification_results.json` and summarized consistently in `results/verification_summary.txt`.

## PDF checks

- Page count: 12.
- Page size: US Letter.
- Encryption: none.
- Text/searchability: passed; the document is not image-only.
- Cross-references and citations: resolved after the final `latexmk` build.
- Overfull boxes: none.
- Embedded fonts: all embedded/subset; no Type 3 fonts.
- PDF structure/preflight: passed.
- Visual inspection: all 12 rendered pages inspected; no clipping, overlap, broken glyphs, misplaced figures, or unreadable tables.
- `docs/paper.pdf`: byte-identical to the root publication PDF.

The only remaining typesetting diagnostic is a harmless underfull box in one bibliography entry.

## Website and metadata checks

- All local HTML anchors resolve.
- All local assets referenced by the landing page exist.
- The singular-value figure path is valid.
- Open Graph and Twitter card assets are present, including a 1200 x 630 PNG social card.
- `docs/app.js` passes Node syntax checking.
- `CITATION.cff` is structured as a software record with the manuscript as the preferred preprint citation.
- Code and website licensing are separated from manuscript copyright through `LICENSE` and `NOTICE.md`.

## Release-integrity checks

- `MANIFEST.txt` matches the packaged release tree.
- `CHECKSUMS.sha256` verifies every listed release file except the checksum file itself.
- Static credential scan found no GitHub token pattern in the release.
- `scripts/check_release.py` reports `release check: passed`.
- `VERIFY_RELEASE.sh` provides the complete local verification entry point.

## Reproduction

```bash
python -m pip install -r requirements-dev.txt
./VERIFY_RELEASE.sh
```

For a clean source rebuild of the paper:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex
```
