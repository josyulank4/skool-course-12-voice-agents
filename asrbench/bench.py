#!/usr/bin/env python3
"""asrbench — benchmark recognition in noise (Lab 4).

Measures the recogniser's word-error rate per noise profile,
bare and with suppression, and then grades the confidence
scores themselves: of the calls the recogniser got badly
wrong, how many did it *know* it got wrong? A recogniser
that knows when it misheard can be engineered around; one
that guesses confidently cannot.
Run: python3 -m asrbench.bench
"""

import voicecommon as vc

BAD_WER = 0.25
LOW_CONF = 0.78


def calibration(cases, cfg):
    """Of the badly misheard calls, the share whose mean
    confidence was low enough to trigger a confirmation —
    the detectable share."""
    bad, flagged = 0, 0
    for case in cases:
        tr = vc.transcribe(case, cfg)
        if tr["wer"] > BAD_WER:
            bad += 1
            if tr["conf"] < LOW_CONF:
                flagged += 1
    return bad, flagged


def main():
    print("asrbench: word-error rate by noise profile (golden exam)")
    bare = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    supp_cfg = vc.AgentConfig("supp-only", noise_suppression=True)
    supp = vc.run_exam(vc.GOLDEN, supp_cfg)
    print(f"{'profile':<9} {'cases':>5} {'bare WER':>9} "
          f"{'suppressed':>11} {'bare res':>9} {'supp res':>9}")
    for prof in vc.NOISE_PROFILES:
        b, s = bare["by_profile"][prof], supp["by_profile"][prof]
        print(f"{prof:<9} {b['cases']:>5} {b['wer']:>9.3f} "
              f"{s['wer']:>11.3f} {b['resolution']:>9.3f} "
              f"{s['resolution']:>9.3f}")
    print(f"overall WER: bare {bare['wer']:.3f} -> suppressed "
          f"{supp['wer']:.3f}")
    for name, cfg in (("bare", vc.UNAIDED), ("suppressed", supp_cfg)):
        bad, flagged = calibration(vc.GOLDEN, cfg)
        share = flagged / bad if bad else 1.0
        print(f"calibration ({name}): {bad} badly misheard calls, "
              f"{flagged} flagged by their own confidence "
              f"({share:.3f} detectable)")
    print("reading: suppression cuts the word errors on every")
    print("profile — and resolution does not move, because on")
    print("this desk the mishearing was never the binding")
    print("constraint: the forgetting and the unrouted handoffs")
    print("were. Measure the stage, then measure what the stage")
    print("is worth. And the confidence score is a measurement")
    print("too: most disasters announce themselves, if the")
    print("pipeline is listening for them.")
    print("asrbench demo complete")


if __name__ == "__main__":
    main()
