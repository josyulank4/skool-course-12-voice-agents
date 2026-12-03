#!/usr/bin/env python3
"""Lab 11 — The Voice Cost Ledger.

Failure first: an estate with no prices — five lines, real
call volumes, and no figure anywhere for what a resolved
call costs. Then the stack is priced, the ledger is built,
and the cheaper paths are re-measured.

Run from the repository root:  python3 labs/lab-11/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from costminute.ledger import main as ledger_main


def main():
    print("lab 11: first, the failure — an estate with no prices")
    ledger_main()


if __name__ == "__main__":
    main()
