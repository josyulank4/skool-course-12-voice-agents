#!/usr/bin/env python3
"""turnlab — simulate the turn-taking (Lab 5).

Runs the dialogue simulator over the golden exam under three
endpointing regimes: the as-found fixed 1500ms endpoint (the
agent that talks over everyone and then leaves them hanging),
a shorter fixed endpoint, and the adaptive endpoint with
barge-in. Counts talk-overs, dead air, and the calls whose
dead air breaches the caller's patience budget.
Run: python3 -m turnlab.turns
"""

import voicecommon as vc


def simulate(cases, cfg):
    rows = [vc.simulate_dialogue(c, cfg) for c in cases]
    n = len(rows)
    return {
        "interruptions": round(sum(r["interruptions"]
                                   for r in rows) / n, 2),
        "dead_air": round(sum(r["dead_air_s"] for r in rows) / n, 2),
        "breaches": sum(r["patience_breach"] for r in rows),
        "turns": round(sum(r["turns"] for r in rows) / n, 1),
    }


def main():
    print("turnlab: turns are a protocol, measured per call")
    regimes = [
        ("fixed 1500ms, no barge-in (as found)", vc.UNAIDED),
        ("fixed 900ms, no barge-in",
         vc.AgentConfig("ep900", endpoint_ms=900)),
        ("adaptive 450ms + barge-in",
         vc.AgentConfig("ep450", endpoint_ms=450, barge_in=True)),
    ]
    for name, cfg in regimes:
        s = simulate(vc.GOLDEN, cfg)
        print(f"{name:<38} talk-overs {s['interruptions']:.2f}/call  "
              f"dead air {s['dead_air']:.2f}s/call  patience breaches "
              f"{s['breaches']}/{len(vc.GOLDEN)}")
    print("reading: a long endpoint buys silence at the price of")
    print("patience, and no endpoint at all buys talk-overs. The")
    print("protocol is a pair of numbers — threshold and barge-in")
    print("— and both are set by measurement, not by feel.")
    print("turnlab demo complete")


if __name__ == "__main__":
    main()
