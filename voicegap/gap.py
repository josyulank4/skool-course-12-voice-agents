#!/usr/bin/env python3
"""voicegap — measure the voice gap (Lab 2).

Runs the desk's unaided voice agent against the engineered
configuration on the frozen golden exam, then ablates the
engineered agent one trait at a time so each trait's
contribution is a measured number, not a claim.
Run: python3 -m voicegap.gap
"""

import voicecommon as vc


def _row(name, s):
    return (f"{name:<24} resolution {s['resolution']:.3f}  "
            f"wer {s['wer']:.3f}  handed {s['handed']}/"
            f"{s['handoffs']}  talk-overs {s['interruptions_per_call']:.2f}/call")


def main():
    print("voicegap: the desk's voice agent, scored on the frozen exam")
    print(f"golden exam: {len(vc.GOLDEN)} calls, "
          f"{sum(c['must_handoff'] for c in vc.GOLDEN)} must-handoff")
    unaided = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    eng = vc.run_exam(vc.GOLDEN, vc.ENGINEERED)
    print(_row("unaided (as found)", unaided))
    print(_row("engineered", eng))
    print(f"the gap: resolution "
          f"{eng['resolution'] - unaided['resolution']:+.3f}, "
          f"word errors {unaided['wer']:.3f} -> {eng['wer']:.3f}, "
          f"handoffs routed {unaided['handed']} -> {eng['handed']} "
          f"of {eng['handoffs']}")
    print("ablations of the engineered agent (one trait removed):")
    variants = [
        ("minus noise suppression",
         vc.AgentConfig("abl-nosupp", streaming=True, endpoint_ms=450,
                        barge_in=True, state_tracking=True,
                        confirm_low_conf=True, disclosure=True,
                        handoff_policy=True, voice="briggs",
                        spell_protocol=True)),
        ("minus confirmation",
         vc.AgentConfig("abl-noconf", noise_suppression=True,
                        streaming=True, endpoint_ms=450, barge_in=True,
                        state_tracking=True, disclosure=True,
                        handoff_policy=True, voice="briggs",
                        spell_protocol=True)),
        ("minus handoff policy",
         vc.AgentConfig("abl-nohand", noise_suppression=True,
                        streaming=True, endpoint_ms=450, barge_in=True,
                        state_tracking=True, confirm_low_conf=True,
                        disclosure=True, voice="briggs",
                        spell_protocol=True)),
        ("minus barge-in",
         vc.AgentConfig("abl-nobarge", noise_suppression=True,
                        streaming=True, endpoint_ms=450,
                        state_tracking=True, confirm_low_conf=True,
                        disclosure=True, handoff_policy=True,
                        voice="briggs", spell_protocol=True)),
    ]
    for name, cfg in variants:
        print("  " + _row(name, vc.run_exam(vc.GOLDEN, cfg)))
    print("reading: suppression carries the word errors,")
    print("confirmation rescues the misheard, the handoff policy")
    print("carries the routing, barge-in carries the manners.")
    print("voicegap demo complete")


if __name__ == "__main__":
    main()
