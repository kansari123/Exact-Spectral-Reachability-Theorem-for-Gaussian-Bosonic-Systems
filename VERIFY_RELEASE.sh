#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

python scripts/render_social_card.py
python scripts/update_release_metadata.py
python scripts/check_release.py
python verify_paper.py >/tmp/low_rank_quenches_verification.json
python -m pytest
python examples/minimal_rank_one.py

if command -v latexmk >/dev/null 2>&1; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error     low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex     >/tmp/low_rank_quenches_latex.log
  cp low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.pdf docs/paper.pdf
  echo "LaTeX build: passed"
else
  echo "LaTeX build: skipped (latexmk not installed)"
fi

python scripts/check_release.py --skip-checksums

echo "release verification: passed"
