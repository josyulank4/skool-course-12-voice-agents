#!/usr/bin/env python3
"""brainwire — wire the brain into the loop (Lab 6).

Connects the conversation brain to the pipeline and measures
what its memory is worth. First the stateless brain, as
found: it hears each turn as if the call had just begun, and
long calls fall out of its head. Then the stateful brain.
Mid-call tool actions — lookups, bookings, refunds — are
attempted on every heard call and succeed only when the
brain still holds the context the tool needs.
Run: python3 -m brainwire.brain
"""

import voicecommon as vc

STATELESS = vc.AgentConfig(
    "stateless", noise_suppression=True, streaming=True,
    endpoint_ms=450, barge_in=True, confirm_low_conf=True,
    disclosure=True, handoff_policy=True, voice="briggs",
    spell_protocol=True)
STATEFUL = vc.AgentConfig(
    "stateful", noise_suppression=True, streaming=True,
    endpoint_ms=450, barge_in=True, state_tracking=True,
    confirm_low_conf=True, disclosure=True, handoff_policy=True,
    voice="briggs", spell_protocol=True)


def tool_actions(cases, cfg):
    """One tool action per heard, self-serve call. The tool
    needs the caller's details from earlier turns: a stateful
    brain hands them over; a stateless one asks again, and
    some callers do not answer twice."""
    attempts, succeeded = 0, 0
    for case in cases:
        row = vc.run_call(case, cfg)
        if not row["heard"] or case["must_handoff"]:
            continue
        attempts += 1
        p = 0.93 if cfg.state_tracking else 0.45
        if vc._h(case["id"], "tool") < p:
            succeeded += 1
    return attempts, succeeded


def main():
    print("brainwire: the brain, with and without a memory")
    for name, cfg in (("stateless (as found)", STATELESS),
                      ("stateful (wired)", STATEFUL)):
        ex = vc.run_exam(vc.GOLDEN, cfg)
        lost = sum(r["lost_context"] for r in ex["rows"])
        att, ok = tool_actions(vc.GOLDEN, cfg)
        print(f"{name:<20} resolution {ex['resolution']:.3f}  "
              f"calls lost mid-thread {lost}/{ex['cases']}  "
              f"tool actions {ok}/{att}")
    print("reading: the ears and the voice were never the desk's")
    print("problem on a long call — the forgetting was. State is")
    print("not a feature of the brain; it is the brain, and the")
    print("tool ledger is where its absence sends the bill.")
    print("brainwire demo complete")


if __name__ == "__main__":
    main()
