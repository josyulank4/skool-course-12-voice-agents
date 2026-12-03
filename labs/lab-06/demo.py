#!/usr/bin/env python3
"""Lab 6 — Wire the Brain Into the Loop.

Failure first: the stateless brain hears every turn as the
start of a new call, loses long calls mid-thread, and its
tool actions fail for want of the caller's own details. Then
the stateful brain is wired in and re-measured.

Run from the repository root:  python3 labs/lab-06/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from brainwire.brain import main as brain_main


def main():
    print("lab 6: first, the failure — a brain that forgets "
          "the call")
    brain_main()


if __name__ == "__main__":
    main()
