#!/usr/bin/env python3
"""Lab 3 — Build the Voice Pipeline.

Failure first: the batch pipeline as found breaks the
latency contract on every turn and leaves its low-confidence
hearings unrecovered. Then the streaming pipeline is built
and held to the same contracts.

Run from the repository root:  python3 labs/lab-03/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pipebuild.pipe import main as pipe_main


def main():
    print("lab 3: first, the failure — a pipeline that breaks "
          "its contracts")
    pipe_main()


if __name__ == "__main__":
    main()
