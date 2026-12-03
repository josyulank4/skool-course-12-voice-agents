#!/usr/bin/env python3
"""pipebuild — build the voice pipeline (Lab 3).

Assembles the pipeline stage by stage and enforces the
contract each stage owes the next: a transcript must carry
its confidence, and a low-confidence hearing must be met by
a policy — confirmation — never by silence. First the batch
pipeline as found, which breaks the latency contract on
every turn and leaves its low-confidence failures where they
fall; then the streaming pipeline, held to the same
contracts. Run: python3 -m pipebuild.pipe
"""

import voicecommon as vc

CONFIDENCE_FLOOR = 0.78


def contract_report(cases, cfg):
    """Check the confidence contract over a case list: of the
    hearings that arrive below the confidence floor, how many
    the configuration recovers by confirmation, and how many
    it leaves unrecovered on the call-room floor."""
    low, recovered, unrecovered = 0, 0, 0
    for case in cases:
        h = vc.hear(case, cfg)
        if h["conf"] >= CONFIDENCE_FLOOR:
            continue
        low += 1
        if h["retries"] and h["heard"]:
            recovered += 1
        elif not h["heard"] and not h["retries"]:
            unrecovered += 1
    return {"low_confidence": low, "recovered": recovered,
            "unrecovered": unrecovered}


def main():
    print("pipebuild: four stages, three contracts, one pipeline")
    for name, cfg in (("batch (as found)", vc.UNAIDED),
                      ("streaming (built)", vc.ENGINEERED)):
        stages = vc.stage_latency_ms(cfg)
        total = sum(stages.values())
        parts = " + ".join(f"{k} {v}ms" for k, v in stages.items())
        print(f"{name}: {parts} = {total}ms per turn")
        print(f"  latency contract ({vc.LATENCY_BUDGET_MS}ms p95): "
              f"{'HELD' if total <= vc.LATENCY_BUDGET_MS else 'BROKEN'}")
        rep = contract_report(vc.GOLDEN, cfg)
        print(f"  confidence contract over the golden exam: "
              f"{rep['low_confidence']} low-confidence hearings, "
              f"{rep['recovered']} recovered by confirmation, "
              f"{rep['unrecovered']} left unrecovered")
    ex = vc.run_exam(vc.GOLDEN, vc.ENGINEERED)
    print(f"the built pipeline on the golden exam: resolution "
          f"{ex['resolution']:.3f}, p95 response "
          f"{ex['p95_response_ms']:.0f}ms")
    print("reading: a pipeline is its contracts. The batch build")
    print("breaks the caller's patience before it breaks a rule,")
    print("and drops its worst hearings in silence; the streaming")
    print("build holds latency and confidence both.")
    print("pipebuild demo complete")


if __name__ == "__main__":
    main()
