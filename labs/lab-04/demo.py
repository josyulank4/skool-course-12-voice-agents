#!/usr/bin/env python3
"""Lab 4 — Benchmark Recognition in Noise.

Failure first: the bare recogniser's word errors climb with
the noise until the car profile is a different instrument.
Then suppression is measured against it, profile by profile,
and the confidence scores are graded as measurements
themselves.

Run from the repository root:  python3 labs/lab-04/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from asrbench.bench import main as bench_main


def main():
    print("lab 4: first, the failure — ears that guess in the car")
    bench_main()


if __name__ == "__main__":
    main()
