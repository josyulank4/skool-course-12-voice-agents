#!/usr/bin/env python3
"""channelfit — fit the agent to the channel (Lab 9).

The same agent meets three different physics: the phone
network (narrowband, a fixed recognition tax on every word),
the web widget (a clean microphone), and the car kit (the
exam's car noise, whatever the caller is actually doing).
First one configuration for all three channels — the
as-found policy — then a configuration fitted per channel.
The transfer drill at the end separates routing from
warmth: a handoff policy without state routes the call and
still makes the caller start again; with state, the human
picks up mid-story. Run: python3 -m channelfit.channel
"""

import voicecommon as vc

# channel -> (wer bonus, force the car noise profile)
CHANNELS = {
    "pstn phone": (0.05, False),
    "web widget": (0.00, False),
    "car kit": (0.00, True),
}

FITTED = {
    "pstn phone": vc.AgentConfig(
        "fit-pstn", noise_suppression=True, streaming=True,
        endpoint_ms=600, barge_in=True, state_tracking=True,
        confirm_low_conf=True, disclosure=True,
        handoff_policy=True, voice="briggs", spell_protocol=True),
    "web widget": vc.AgentConfig(
        "fit-web", noise_suppression=True, streaming=True,
        endpoint_ms=450, barge_in=True, state_tracking=True,
        confirm_low_conf=True, disclosure=True,
        handoff_policy=True, voice="briggs", spell_protocol=True),
    "car kit": vc.ENGINEERED,
}

POLICY_NO_STATE = vc.AgentConfig(
    "policy-nostate", noise_suppression=True, streaming=True,
    endpoint_ms=450, barge_in=True, confirm_low_conf=True,
    disclosure=True, handoff_policy=True, voice="briggs",
    spell_protocol=True)


def channel_cases(channel):
    _bonus, force_car = CHANNELS[channel]
    if not force_car:
        return vc.EXAM
    return [dict(c, noise="car") for c in vc.EXAM]


def transfers(cases, cfg):
    """Handoffs routed, and of those, how many callers the
    human makes repeat themselves: all of them, when the
    agent kept no state to hand over."""
    rows = [vc.run_call(c, cfg) for c in cases]
    handed = sum(r["handed_off"] for r in rows)
    repeats = 0 if cfg.state_tracking else handed
    return handed, repeats


def main():
    print("channelfit: one agent, three physics (full exam)")
    for channel, (bonus, _fc) in CHANNELS.items():
        cases = channel_cases(channel)
        one = vc.run_exam(cases, vc.PARTIAL, bonus)
        fit = vc.run_exam(cases, FITTED[channel], bonus)
        print(f"{channel:<11} one-config wer {one['wer']:.3f} "
              f"resolution {one['resolution']:.3f} handoffs "
              f"{one['handed']}/{one['handoffs']} -> fitted wer "
              f"{fit['wer']:.3f} resolution {fit['resolution']:.3f} "
              f"handoffs {fit['handed']}/{fit['handoffs']}")
    h1, r1 = transfers(vc.GOLDEN, POLICY_NO_STATE)
    h2, r2 = transfers(vc.GOLDEN, vc.ENGINEERED)
    print(f"transfer drill: policy without state routes {h1} "
          f"handoffs and makes {r1} callers repeat themselves; "
          f"with state, {h2} routed and {r2} repeats")
    print("reading: the channel is part of the agent. The phone")
    print("network taxes every word before the recogniser hears")
    print("it, the car taxes them again, and a cold transfer")
    print("taxes the caller's patience most of all.")
    print("channelfit demo complete")


if __name__ == "__main__":
    main()
