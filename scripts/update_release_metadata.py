#!/usr/bin/env python3
"""Regenerate the manuscript audit, manifest, and SHA-256 integrity file."""

from __future__ import annotations

import difflib
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "MANIFEST.txt"
CHECKSUMS = ROOT / "CHECKSUMS.sha256"
AUDIT = ROOT / "V4_FINAL_AUDIT.diff"

EXCLUDED_DIRS = {".git", ".pytest_cache", ".venv", "__pycache__"}
EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_SUFFIXES = {
    ".aux",
    ".fdb_latexmk",
    ".fls",
    ".log",
    ".out",
    ".synctex.gz",
    ".toc",
}


def is_release_file(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_DIRS for part in relative.parts):
        return False
    if path.name in EXCLUDED_NAMES:
        return False
    if any(path.name.endswith(suffix) for suffix in EXCLUDED_SUFFIXES):
        return False
    if path.suffix == ".zip":
        return False
    return path.is_file()


def release_files() -> list[str]:
    return sorted(path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*") if is_release_file(path))


def write_audit() -> None:
    baseline = (ROOT / "original_v4_before_github_link.tex").read_text(encoding="utf-8").splitlines(keepends=True)
    final = (ROOT / "low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex").read_text(
        encoding="utf-8"
    ).splitlines(keepends=True)
    diff = difflib.unified_diff(
        baseline,
        final,
        fromfile="a/original_v4_before_github_link.tex",
        tofile="b/low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex",
    )
    AUDIT.write_text("".join(diff), encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    write_audit()
    files = release_files()
    MANIFEST.write_text("\n".join(files) + "\n", encoding="utf-8")

    # Recompute after writing MANIFEST so its checksum covers the final content.
    files = release_files()
    lines = [f"{sha256(ROOT / relative)}  {relative}" for relative in files if relative != CHECKSUMS.name]
    CHECKSUMS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"release metadata updated: {len(files)} files, {len(lines)} checksums")


if __name__ == "__main__":
    main()
