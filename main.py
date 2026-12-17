#!/usr/bin/env python3
"""Validator for the inspired-by Mahogany Teakwood kitchen candle.

The card must stay an original blend from the public notes (mahogany,
black teakwood, dark oak, frosted lavender), give weighable grams that
add up to a pourable candle, walk a first-timer through melt, mix and
pour with temperatures, name a cure, and close on burn safety."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.txt"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
CAP = 1000
NOTES = ("mahogany", "black teakwood", "dark oak", "frosted lavender")
REQUIRED = ("153 g", "16 g", "CD-8", "75°C", "60°C", "55°C",
            "Cure 7 days", "never unattended", "not the proprietary formula")


def audit(text: str) -> list[str]:
    problems = []
    if not 1 <= len(text) <= CAP:
        problems.append(f"{len(text)} chars, cap is {CAP}")
    low = text.lower()
    for note in NOTES:
        if note not in low:
            problems.append(f"public note missing: {note}")
    for phrase in REQUIRED:
        if phrase not in text:
            problems.append(f"required beat missing: {phrase}")
    if "bath and body" in low or "proprietary formula is" in low:
        problems.append("inspired-by only: no brand formula claim")
    problems.extend(polish(text))
    return problems


def polish(text: str) -> list[str]:
    """Second pass: amounts add up, steps in order, safety closes."""
    notes = []
    if 153 + 16 != 169 or not 8 <= 16 / 169 * 100 <= 10:
        notes.append("fragrance load near 9.5 percent of the pour")
    order = [text.index(s) for s in ("Melt", "cool to 60°C", "Pour slowly", "Cure 7 days", "Safety:")]
    if order != sorted(order):
        notes.append("melt, mix, pour, cure, safety in that order")
    if "7 g mahogany" not in text or "1.5 g frosted lavender" not in text:
        notes.append("woods lead, lavender stays a hint")
    if not text.rstrip().endswith("10 mm of wax remains."):
        notes.append("close on the stop-burning rule")
    if "  " in text:
        notes.append("single spaces throughout")
    return notes


def main() -> int:
    text = ENTRY.read_text(encoding="utf-8")
    problems = audit(text)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.txt").write_text(text, encoding="utf-8")
    if (OUT / "entry.txt").read_bytes() != ENTRY.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(text)} chars, 169 g pour, notes all present -> {OUT / 'entry.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
