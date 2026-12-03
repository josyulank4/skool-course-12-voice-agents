#!/usr/bin/env python3
"""Lab 13 — Capstone Review: Ship, Hold, Cut.

The built system is graded line by line against the
capstone bar, and the readiness verdict is computed from
the grades — never asserted. Absent evidence caps a grade
at MID.

Run from the repository root:  python3 labs/lab-13/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voicestack.stack import review


def main():
    print("lab 13: the review — every grade earned from evidence")
    review()


if __name__ == "__main__":
    main()
