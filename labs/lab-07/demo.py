#!/usr/bin/env python3
"""Lab 7 — Cast and Tune the Voice.

Failure first: the default voice reads the hard items flat
and callers take down a fraction of them. Then every
candidate voice is auditioned on the same items, the winner
is cast, and the spelling protocol is measured on top.

Run from the repository root:  python3 labs/lab-07/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from voicecast.cast import comprehension, main as cast_main


def main():
    got, total = comprehension("default")
    print(f"lab 7: first, the failure — the default voice, "
          f"reading numbers flat: {got}/{total} hard items "
          f"understood")
    cast_main()


if __name__ == "__main__":
    main()
