#!/usr/bin/env python3
"""Lab 9 — Fit the Agent to the Channel.

Failure first: one configuration for every channel routes
none of the exam's handoffs on any of them. Then each
channel gets its fitted configuration, and the transfer
drill separates routing from warmth.

Run from the repository root:  python3 labs/lab-09/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from channelfit.channel import main as channel_main


def main():
    print("lab 9: first, the failure — one agent, three "
          "physics, no fit")
    channel_main()


if __name__ == "__main__":
    main()
