#!/usr/bin/env python3
"""Lab 2 — Measure the Voice Gap.

Failure first: the desk's unaided agent is scored on the
frozen golden exam and routes none of its handoffs. Then the
engineered agent is scored, and ablated trait by trait.

Run from the repository root:  python3 labs/lab-02/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import voicecommon as vc
from voicegap.gap import main as gap_main


def main():
    print("lab 2: first, the failure, measured")
    s = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    print(f"unaided on the golden exam: resolution "
          f"{s['resolution']:.3f}, word errors {s['wer']:.3f}, "
          f"handed {s['handed']}/{s['handoffs']} — every "
          f"must-handoff caller kept on the line with a machine")
    print("then the measurement the whole course stands on:")
    gap_main()


if __name__ == "__main__":
    main()
