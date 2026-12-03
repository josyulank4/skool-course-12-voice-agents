#!/usr/bin/env python3
"""Lab 8 — Profile and Cut the Latency.

Failure first: the as-found pipeline breaches the latency
budget on every turn of the golden exam. Then the cuts are
applied one at a time and the p95 is re-measured after each.

Run from the repository root:  python3 labs/lab-08/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from latencylab.latency import main as latency_main


def main():
    print("lab 8: first, the failure — every turn over budget")
    latency_main()


if __name__ == "__main__":
    main()
