#!/usr/bin/env python3
"""latencylab — profile and cut the latency (Lab 8).

Profiles the per-turn response latency stage by stage, then
applies the cuts one at a time — streaming recognition,
streaming synthesis, a smaller brain — and re-measures the
p95 and the budget breaches after each. The as-found pipeline
does not miss the budget by a little; it misses it on
essentially every turn. Run: python3 -m latencylab.latency
"""

import voicecommon as vc


def profile(cases, cfg):
    rows = [vc.run_call(c, cfg) for c in cases]
    p95 = vc.percentile([r["response_ms"] for r in rows], 0.95)
    breaches = sum(1 for r in rows
                   if r["response_ms"] > vc.LATENCY_BUDGET_MS)
    return p95, breaches


def main():
    print("latencylab: where the seconds hide (per turn)")
    stages = vc.stage_latency_ms(vc.UNAIDED)
    for stage, ms in stages.items():
        print(f"  {stage:<16} {ms:>4}ms")
    print(f"  {'total (batch)':<16} {sum(stages.values()):>4}ms "
          f"against a {vc.LATENCY_BUDGET_MS}ms budget")
    cuts = [
        ("as found (batch, full brain)", vc.UNAIDED),
        ("+ streaming recognition & speech",
         vc.AgentConfig("cut-stream", streaming=True)),
        ("+ smaller brain",
         vc.AgentConfig("cut-small", streaming=True, brain="small")),
        ("streaming, full brain (the course build)",
         vc.ENGINEERED),
    ]
    for name, cfg in cuts:
        p95, breaches = profile(vc.GOLDEN, cfg)
        print(f"{name:<38} p95 {p95:>5.0f}ms  breaches "
              f"{breaches}/{len(vc.GOLDEN)}")
    print("reading: the budget is not missed in one place — it")
    print("is spent in three. Streaming buys back the two batch")
    print("stages; the small brain is the reserve cut, held for")
    print("the intents that do not need the full one.")
    print("latencylab demo complete")


if __name__ == "__main__":
    main()
