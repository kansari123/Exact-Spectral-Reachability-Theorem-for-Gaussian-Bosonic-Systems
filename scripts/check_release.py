#!/usr/bin/env python3
"""Static integrity checks for the paper, code, website, and handoff metadata."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

from update_release_metadata import CHECKSUMS, MANIFEST, ROOT, release_files


class AssetParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[tuple[str, str]] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(str(values["id"]))
        for key in ("src", "href"):
            value = values.get(key)
            if value:
                self.references.append((key, value))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_summary(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            result[key] = value
    return result


def check_sources(errors: list[str]) -> None:
    paper = "".join(path.read_text(encoding="utf-8") for path in sorted((ROOT / "source_parts/paper").glob("part-*.tex")))
    final_path = ROOT / "low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex"
    if paper != final_path.read_text(encoding="utf-8"):
        errors.append("root LaTeX source does not equal source_parts/paper concatenation")

    original = "".join(
        path.read_text(encoding="utf-8") for path in sorted((ROOT / "source_parts/original").glob("part-*.tex"))
    )
    original_path = ROOT / "original_v4_before_github_link.tex"
    if original != original_path.read_text(encoding="utf-8"):
        errors.append("original v4 source does not equal source_parts/original concatenation")

    expected_diff = "".join(
        difflib.unified_diff(
            original.splitlines(keepends=True),
            paper.splitlines(keepends=True),
            fromfile="a/original_v4_before_github_link.tex",
            tofile="b/low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.tex",
        )
    )
    audit_path = ROOT / "V4_FINAL_AUDIT.diff"
    if not audit_path.exists() or audit_path.read_text(encoding="utf-8") != expected_diff:
        errors.append("V4_FINAL_AUDIT.diff is missing or stale")

    final_source = final_path.read_text(encoding="utf-8")
    baseline_source = original_path.read_text(encoding="utf-8")
    required_final = (
        "Maximal-Rank Squeezing from Rank-One Quenches",
        "Gaussian bosonic systems provide a common framework",
        "The question addressed here is therefore an exact support question",
        r"The stiffness update $UU^T$ has rank $d:=\dim\ran U\le r$",
        r"below $2\times10^{-14}$",
        "publicly available at",
    )
    for token in required_final:
        if token not in final_source:
            errors.append(f"final manuscript is missing required editorial token: {token!r}")

    forbidden_final = (
        "Low-Rank Quenches, Maximal-Rank Squeezing:",
        "We find that a single localized rank-one quadratic element can activate all $N$ canonical squeezing channels in a finite $N$-mode system.",
        r"Writing $d:=\rank U$, the bare stiffness update has rank $\rank(UU^T)=d\le r$",
    )
    for token in forbidden_final:
        if token in final_source:
            errors.append(f"superseded manuscript wording remains: {token!r}")

    required_baseline = (
        "Low-Rank Quenches, Maximal-Rank Squeezing:",
        "We find that a single localized rank-one quadratic element can activate all $N$ canonical squeezing channels in a finite $N$-mode system.",
        "supplementary package",
    )
    for token in required_baseline:
        if token not in baseline_source:
            errors.append(f"restored v4 baseline is missing expected provenance token: {token!r}")


def check_results(errors: list[str]) -> None:
    payload = json.loads((ROOT / "results/verification_results.json").read_text(encoding="utf-8"))
    summary = parse_summary(ROOT / "results/verification_summary.txt")
    suite = payload["random_verification_suite"]
    examples = payload["examples"]

    expected = {
        "all_checks_passed": str(bool(payload["all_checks_passed"])).lower(),
        "named_examples_passed": str(all(item["predicted_rank"] == item["observed_rank"] for item in examples)).lower(),
        "random_trials": str(suite["trials"]),
        "random_seed": str(suite["seed"]),
        "rank_failures": str(suite["rank_failures"]),
        "stability_failures": str(suite["stability_failures"]),
        "suite_passed": str(bool(suite["passed"])).lower(),
        "python_version": str(payload["environment"]["python"]),
        "numpy_version": str(payload["environment"]["numpy"]),
        "matplotlib_version": str(payload["environment"]["matplotlib"]),
        "platform": str(payload["environment"]["platform"]),
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            errors.append(f"verification summary mismatch for {key}: {summary.get(key)!r} != {value!r}")

    float_expected = {
        "max_named_factorization_relative_residual": max(item["factorization_relative_residual"] for item in examples),
        "max_named_lyapunov_relative_residual": max(item["lyapunov_relative_residual"] for item in examples),
        "max_named_path_integral_relative_residual": max(item["path_integral_relative_residual"] for item in examples),
        "max_random_factorization_relative_residual": suite["max_factorization_relative_residual"],
        "max_random_lyapunov_relative_residual": suite["max_lyapunov_relative_residual"],
    }
    for key, value in float_expected.items():
        try:
            actual = float(summary[key])
        except (KeyError, ValueError):
            errors.append(f"verification summary missing numeric field {key}")
            continue
        if actual != float(f"{value:.16e}"):
            errors.append(f"verification summary mismatch for {key}: {actual:.16e} != {value:.16e}")

    if not payload["all_checks_passed"]:
        errors.append("verification_results.json reports all_checks_passed=false")
    if suite["rank_failures"] != 0 or suite["stability_failures"] != 0:
        errors.append("random verification suite reports rank or stability failures")
    if max(
        suite["max_factorization_relative_residual"],
        suite["max_lyapunov_relative_residual"],
        *(item["factorization_relative_residual"] for item in examples),
        *(item["lyapunov_relative_residual"] for item in examples),
        *(item["path_integral_relative_residual"] for item in examples),
    ) >= 2.0e-14:
        errors.append("an archived residual exceeds the 2e-14 manuscript bound")


def check_website(errors: list[str]) -> None:
    docs = ROOT / "docs"
    parser = AssetParser()
    html = (docs / "index.html").read_text(encoding="utf-8")
    parser.feed(html)
    if "Maximal-Rank Squeezing from Rank-One Quenches" not in html:
        errors.append("website does not use the current paper title")

    external_prefixes = ("http://", "https://", "mailto:", "data:", "javascript:")
    for kind, reference in parser.references:
        if reference.startswith("#"):
            target = reference[1:]
            if target and target not in parser.ids:
                errors.append(f"website anchor {reference!r} has no matching id")
            continue
        if reference.startswith(external_prefixes):
            if reference.endswith("/assets/social-card.png") and not (docs / "assets/social-card.png").exists():
                errors.append("Open Graph social-card.png is referenced but missing")
            continue
        local = reference.split("#", 1)[0].split("?", 1)[0]
        if local and not (docs / local).exists():
            errors.append(f"website {kind} target is missing: {reference}")

    root_pdf = ROOT / "low_rank_quenches_maximal_rank_squeezing_publication_ready_v4.pdf"
    docs_pdf = docs / "paper.pdf"
    if not root_pdf.exists() or not docs_pdf.exists():
        errors.append("root or project-page paper PDF is missing")
    elif digest(root_pdf) != digest(docs_pdf):
        errors.append("docs/paper.pdf is not byte-identical to the root publication PDF")

    node = shutil.which("node")
    if node:
        result = subprocess.run([node, "--check", str(docs / "app.js")], capture_output=True, text=True)
        if result.returncode != 0:
            errors.append(f"docs/app.js syntax check failed: {result.stderr.strip()}")


def check_citation(errors: list[str]) -> None:
    text = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    top_level_year = any(line.startswith("year:") for line in text.splitlines())
    required = (
        "cff-version: 1.2.0",
        "Maximal-Rank Squeezing from Rank-One Quenches: An Exact Spectral-Reachability Theorem for Gaussian Bosonic Systems",
        "type: software",
        'date-released: "2026-08-15"',
        "preferred-citation:",
        "  status: preprint",
    )
    for token in required:
        if token not in text:
            errors.append(f"CITATION.cff is missing {token!r}")
    if top_level_year:
        errors.append("CITATION.cff contains invalid top-level year; use date-released")


def check_secrets(errors: list[str]) -> None:
    patterns = [
        "github" + "_pat_",
        "gh" + "p_",
        "gh" + "o_",
        "gh" + "u_",
        "gh" + "s_",
        "gh" + "r_",
    ]
    text_suffixes = {".py", ".md", ".tex", ".yml", ".yaml", ".html", ".css", ".js", ".json", ".txt", ".cff", ".diff", ".sh", ".toml"}
    for relative in release_files():
        path = ROOT / relative
        if path == Path(__file__).resolve() or (path.suffix not in text_suffixes and path.name not in {"LICENSE"}):
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern in patterns:
            if pattern in content:
                errors.append(f"possible GitHub credential pattern found in {relative}")


def check_manifest_and_checksums(errors: list[str], *, skip_checksums: bool) -> None:
    actual_files = release_files()
    manifest_files = [line for line in MANIFEST.read_text(encoding="utf-8").splitlines() if line]
    if actual_files != manifest_files:
        missing = sorted(set(actual_files) - set(manifest_files))
        extra = sorted(set(manifest_files) - set(actual_files))
        errors.append(f"MANIFEST.txt is stale (missing={missing}, extra={extra})")

    if skip_checksums:
        return
    recorded: dict[str, str] = {}
    for line in CHECKSUMS.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        checksum, relative = line.split("  ", 1)
        recorded[relative] = checksum
    expected_names = [name for name in actual_files if name != CHECKSUMS.name]
    if sorted(recorded) != sorted(expected_names):
        errors.append("CHECKSUMS.sha256 file list does not match MANIFEST.txt (excluding itself)")
    for relative, expected in recorded.items():
        path = ROOT / relative
        if not path.exists():
            errors.append(f"checksummed file missing: {relative}")
        elif digest(path) != expected:
            errors.append(f"checksum mismatch: {relative}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-checksums", action="store_true", help="skip byte-integrity checks after regeneration")
    args = parser.parse_args()

    errors: list[str] = []
    check_sources(errors)
    check_results(errors)
    check_website(errors)
    check_citation(errors)
    check_secrets(errors)
    check_manifest_and_checksums(errors, skip_checksums=args.skip_checksums)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(f"release check failed with {len(errors)} error(s)")
    print("release check: passed")


if __name__ == "__main__":
    main()
