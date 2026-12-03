#!/usr/bin/env python3
"""Lab 1 — Tour the Voice Estate (authored for Skool Course 12).

One genuine first walk across the whole companion repo: the
Helios voice estate as it was found — scored unaided first,
every failure the course exists to fix shown in the open —
and then the same estate read the way the course will leave
it: owned, engineered, disclosing. Every line printed is
computed by the course's own fixture at run time.

Run from the repository root:  python3 labs/lab-01/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import voicecommon as vc


def main():
    print("voice-tour: one desk, one phone estate, read honestly")
    print(f"frozen call exam: {len(vc.GOLDEN)} golden + "
          f"{len(vc.HELD_BACK)} held-back cases, sha "
          f"{vc.exam_sha()[:12]}")
    print("the estate as found:")
    for name, (owner, cfg, calls) in sorted(vc.ESTATE.items()):
        print(f"  {name:<18} owner={owner or 'NOBODY':<7} "
              f"production={cfg.name:<9} {calls} calls/month")
    unaided = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    print(f"the unaided agent, scored: resolution "
          f"{unaided['resolution']:.3f} word errors "
          f"{unaided['wer']:.3f} handed {unaided['handed']}/"
          f"{unaided['handoffs']} handoffs, talk-overs "
          f"{unaided['interruptions_per_call']:.2f}/call")
    unowned = [n for n, (o, _, _) in vc.ESTATE.items() if o is None]
    unaided_live = [n for n, (_, c, _) in vc.ESTATE.items()
                    if c is vc.UNAIDED]
    silent = [n for n, (_, c, _) in vc.ESTATE.items()
              if not c.disclosure]
    print(f"failures in the open: {len(unowned)} lines with no "
          f"owner ({', '.join(unowned)}); {len(unaided_live)} "
          f"running the unaided configuration "
          f"({', '.join(unaided_live)}); {len(silent)} of "
          f"{len(vc.ESTATE)} lines open without the disclosure; "
          f"handoffs routed by the unaided agent: "
          f"{unaided['handed']} of {unaided['handoffs']}")
    eng = vc.run_exam(vc.GOLDEN, vc.ENGINEERED)
    print(f"the same desk, one engineered agent later: "
          f"resolution {eng['resolution']:.3f} word errors "
          f"{eng['wer']:.3f} handed {eng['handed']}/"
          f"{eng['handoffs']}")
    print("the tour ends where the course begins: a pipeline,")
    print("contracts, manners, a cast voice, guards, a ledger.")
    print("voice-tour demo: OK")


if __name__ == "__main__":
    main()
