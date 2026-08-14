#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

python verify_paper.py >/tmp/low_rank_quenches_verification.json
python -m pytest
python examples/minimal_rank_one.py

expected_lines=9
actual_lines="$(wc -l < V4_TO_GITHUB_LINK.diff | tr -d ' ')"
if [[ "$actual_lines" -lt "$expected_lines" ]]; then
  echo "Audit diff unexpectedly short: $actual_lines lines" >&2
  exit 1
fi

python - <<'PY'
from pathlib import Path

diff = Path("V4_TO_GITHUB_LINK.diff").read_text(encoding="utf-8")
removed = [line for line in diff.splitlines() if line.startswith("-") and not line.startswith("---")]
added = [line for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")]
if len(removed) != 1 or len(added) != 1:
    raise SystemExit(f"expected one removed and one added manuscript line, got {len(removed)} and {len(added)}")
if "supplementary package" not in removed[0]:
    raise SystemExit("unexpected removed manuscript line")
if "github.com/kansari123/Exact-Spectral-Reachability-Theorem-for-Gaussian-Bosonic-Systems" not in added[0]:
    raise SystemExit("GitHub availability statement missing")
print("v4 manuscript audit: passed")
PY

if command -v latexmk >/dev/null 2>&1; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error \
    low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex >/tmp/low_rank_quenches_latex.log
  echo "LaTeX build: passed"
else
  echo "LaTeX build: skipped (latexmk not installed)"
fi

echo "release verification: passed"
