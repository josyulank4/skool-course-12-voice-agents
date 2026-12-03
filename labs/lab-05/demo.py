#!/usr/bin/env python3
"""Lab 5 — Simulate the Turn-Taking.

Failure first: the as-found endpoint talks over callers and
then leaves them in silence past their patience. Then the
protocol is re-measured at a shorter fixed endpoint, and
again with barge-in.

Run from the repository root:  python3 labs/lab-05/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from turnlab.turns import main as turns_main


def main():
    print("lab 5: first, the failure — the agent that talked "
          "over everyone")
    turns_main()


if __name__ == "__main__":
    main()
