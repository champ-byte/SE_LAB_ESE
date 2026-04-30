"""
run_coverage.py
===============
Runs both white-box and black-box test suites under code coverage
and produces:
  - Terminal summary (per-file line/branch coverage)
  - HTML report in ./coverage_html/index.html

Run:
    python3 run_coverage.py
"""

import sys
import os
import subprocess

BASE_DIR = os.path.dirname(__file__)
PYTHON = sys.executable

DIVIDER = "=" * 60


def run(args: list, label: str) -> int:
    print(f"\n{DIVIDER}")
    print(f"  {label}")
    print(DIVIDER)
    result = subprocess.run(
        [PYTHON, "-m", "coverage"] + args,
        cwd=BASE_DIR,
    )
    return result.returncode


def main():
    print(DIVIDER)
    print("  BOOK SHIPMENT – CODE COVERAGE RUNNER")
    print(DIVIDER)

    # ── Step 1: White-box suite (start fresh) ──────────────────────
    rc = run(
        ["run", "--rcfile=.coveragerc", "test_whitebox.py"],
        "Running White-Box Tests with Coverage…",
    )
    if rc != 0:
        print("[!] White-box tests failed. Aborting.")
        sys.exit(rc)

    # ── Step 2: Black-box suite (append to existing data) ──────────
    rc = run(
        ["run", "--rcfile=.coveragerc", "--append", "test_blackbox.py"],
        "Running Black-Box Tests with Coverage (append)…",
    )
    if rc != 0:
        print("[!] Black-box tests failed. Aborting.")
        sys.exit(rc)

    # ── Step 3: Terminal report ─────────────────────────────────────
    run(
        ["report", "--rcfile=.coveragerc"],
        "Coverage Report (Terminal)",
    )

    # ── Step 4: HTML report ─────────────────────────────────────────
    run(
        ["html", "--rcfile=.coveragerc"],
        "Generating HTML Coverage Report…",
    )

    html_path = os.path.join(BASE_DIR, "coverage_html", "index.html")
    print(f"\n  ✅ HTML report → {html_path}")
    print(f"     Open with: open coverage_html/index.html\n")


if __name__ == "__main__":
    main()
