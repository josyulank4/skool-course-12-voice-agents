#!/usr/bin/env python3
"""Lab 12 — Build the Full Voice Agent.

The whole course in one running build: census, exam,
latency, battery, ledger — composed from the labs' own
tools, with the estate's blemishes named in its own report.

Run from the repository root:  python3 labs/lab-12/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voicestack.stack import main as stack_main


def main():
    print("lab 12: the whole course in one running build")
    stack_main()


if __name__ == "__main__":
    main()
