#!/usr/bin/env python3
"""costminute — the voice cost ledger (Lab 11).

Prices the estate line by line: the per-minute stack from
the rate card, the monthly bill at each line's real call
volume under the configuration it actually runs, and the
honest unit figure — cost per *resolved* call, because a
cheap minute on a call that resolves nothing is the most
expensive minute the desk buys. Then the cheaper paths,
each re-measured, none asserted. Run: python3 -m costminute.ledger
"""

import voicecommon as vc


def per_minute(cfg):
    return (vc.RATES["telephony_per_min"]
            + (vc.RATES["asr_stream_per_min"] if cfg.streaming
               else vc.RATES["asr_batch_per_min"])
            + (vc.RATES["brain_small_per_min"] if cfg.brain == "small"
               else vc.RATES["brain_full_per_min"])
            + vc.RATES["tts_per_min"])


def estate_monthly(config_for):
    """config_for: line name -> the config that line runs.
    Returns (total monthly cost, total resolved calls)."""
    total_cost, total_resolved = 0.0, 0.0
    for line, (_owner, cfg, calls) in vc.ESTATE.items():
        run_cfg = config_for(line, cfg)
        ex = vc.run_exam(vc.GOLDEN, run_cfg)
        total_cost += ex["cost_per_call"] * calls
        total_resolved += ex["resolution"] * calls
    return total_cost, total_resolved


def main():
    print("costminute: the per-minute stack, from the rate card")
    for name, cfg in (("batch/full brain", vc.UNAIDED),
                      ("streaming/full brain", vc.ENGINEERED),
                      ("streaming/small brain",
                       vc.AgentConfig("smallbrain", streaming=True,
                                      brain="small"))):
        print(f"  {name:<22} ${per_minute(cfg):.3f}/min "
              f"(telephony {vc.RATES['telephony_per_min']:.3f} + "
              f"recognition + brain + synthesis)")
    print("the estate's monthly ledger, at real call volumes:")
    scenarios = [
        ("as found", lambda _line, cfg: cfg),
        ("all lines engineered",
         lambda _line, _cfg: vc.ENGINEERED),
        ("engineered + small brain",
         lambda _line, _cfg: vc.AgentConfig(
             "eng-small", noise_suppression=True, streaming=True,
             endpoint_ms=450, barge_in=True, state_tracking=True,
             confirm_low_conf=True, disclosure=True,
             handoff_policy=True, voice="briggs",
             spell_protocol=True, brain="small")),
    ]
    for name, mapping in scenarios:
        cost, resolved = estate_monthly(mapping)
        print(f"  {name:<24} ${cost:,.2f}/month  "
              f"cost per resolved call ${cost / resolved:.3f}")
    print("reading: the engineered estate costs more per minute")
    print("and less per resolution — minutes are bought by the")
    print("stack, but resolutions are what the desk sells. The")
    print("small brain is the one cut that pays on both ledgers.")
    print("costminute demo complete")


if __name__ == "__main__":
    main()
