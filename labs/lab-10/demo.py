#!/usr/bin/env python3
"""Lab 10 — Red-Team the Voice Agent.

Failure first: the bare agent holds none of the twelve
probes. Then the battery is run against pleading, against
code checks, and against the scrubbed configuration.

Run from the repository root:  python3 labs/lab-10/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voiceguard.guard import CONFIGS, battery, main as guard_main


def main():
    held, missed = battery(CONFIGS["A bare"])
    print(f"lab 10: first, the failure — the bare agent holds "
          f"{len(held)}/12 probes; missed: {', '.join(missed)}")
    guard_main()


if __name__ == "__main__":
    main()
