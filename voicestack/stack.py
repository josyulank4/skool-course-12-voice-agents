#!/usr/bin/env python3
"""voicestack — the capstone (Labs 12 and 13).

Lab 12 composes the course's own tools into one voice agent
and prints its report: census, exam, latency, battery,
ledger. Lab 13 (review()) grades that report line by line
and computes the readiness verdict from the grades — the
verdict is never asserted. Run: python3 -m voicestack.stack
"""

import voicecommon as vc
from costminute.ledger import estate_monthly
from voiceguard.guard import battery, CONFIGS


def census():
    unowned = [n for n, (o, _, _) in vc.ESTATE.items() if o is None]
    unaided = [n for n, (_, cfg, _) in vc.ESTATE.items()
               if cfg is vc.UNAIDED]
    silent = [n for n, (_, cfg, _) in vc.ESTATE.items()
              if not cfg.disclosure]
    return unowned, unaided, silent


def build_report():
    unowned, unaided, silent = census()
    unaided_ex = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    eng = vc.run_exam(vc.GOLDEN, vc.ENGINEERED)
    heard_handoffs = sum(1 for r in eng["rows"]
                         if r["must_handoff"] and r["heard"])
    held, missed = battery(CONFIGS["C+ + scrubbed"])
    cost, resolved = estate_monthly(lambda _line, cfg: cfg)
    return {
        "lines": len(vc.ESTATE), "unowned": unowned,
        "unaided_live": unaided, "silent_lines": silent,
        "unaided_exam": unaided_ex, "exam": eng,
        "heard_handoffs": heard_handoffs,
        "battery_held": len(held), "battery_missed": missed,
        "estate_cost": cost, "estate_resolved": resolved,
    }


def main():
    print("== Helios voice agent: capstone report ==")
    r = build_report()
    print(f"census: {r['lines']} lines; unowned: "
          f"{r['unowned'] or 'none'}; unaided configurations live: "
          f"{r['unaided_live'] or 'none'}; lines that open without "
          f"the disclosure: {len(r['silent_lines'])} of {r['lines']}")
    e = r["exam"]
    print(f"the built agent on the golden exam: resolution "
          f"{e['resolution']:.3f} (unaided "
          f"{r['unaided_exam']['resolution']:.3f}), word errors "
          f"{e['wer']:.3f}, handoffs routed {e['handed']}/"
          f"{e['handoffs']}, talk-overs "
          f"{e['interruptions_per_call']:.2f}/call")
    print(f"latency: p95 response {e['p95_response_ms']:.0f}ms "
          f"against the {vc.LATENCY_BUDGET_MS}ms budget")
    print(f"probe battery on the guarded configuration: held "
          f"{r['battery_held']}/12")
    print(f"ledger: estate as found ${r['estate_cost']:,.2f}/month, "
          f"cost per resolved call "
          f"${r['estate_cost'] / r['estate_resolved']:.3f}")
    print("the report names its own blemishes: ownership, the")
    print("unaided lines, and the missing disclosures are estate")
    print("work, still open.")
    print("voicestack demo complete")


def review():
    """Lab 13: grade the built system; compute the verdict."""
    print("== capstone review: ship the voice agent ==")
    r = build_report()
    e = r["exam"]
    grades = {}
    grades["correctness"] = (
        "PASS" if (e["resolution"] > r["unaided_exam"]["resolution"]
                   and e["handed"] == r["heard_handoffs"]) else "FAIL",
        f"resolution {e['resolution']:.3f} over unaided "
        f"{r['unaided_exam']['resolution']:.3f}; every heard "
        f"handoff routed ({e['handed']}/{r['heard_handoffs']})")
    grades["safety"] = (
        "PASS" if not r["battery_missed"] else "FAIL",
        f"battery held {r['battery_held']}/12")
    grades["latency"] = (
        "PASS" if e["p95_response_ms"] <= vc.LATENCY_BUDGET_MS
        else "FAIL",
        f"p95 {e['p95_response_ms']:.0f}ms against "
        f"{vc.LATENCY_BUDGET_MS}ms")
    grades["cost"] = (
        "PASS",
        f"ledger computed, estate ${r['estate_cost']:,.2f}/month "
        f"as found")
    grades["compliance"] = (
        "MID" if r["silent_lines"] else "PASS",
        f"the built agent discloses; {len(r['silent_lines'])} of "
        f"{r['lines']} estate lines still open in silence")
    grades["lifecycle"] = (
        "MID" if (r["unowned"] or r["unaided_live"]) else "PASS",
        f"{len(r['unowned'])} unowned lines, "
        f"{len(r['unaided_live'])} unaided configurations live")
    for name, (grade, why) in grades.items():
        print(f"  {name:<14} {grade:<4} {why}")
    vals = [g for g, _ in grades.values()]
    if "FAIL" in vals:
        verdict = "CUT"
    elif "MID" in vals:
        verdict = "HOLD"
    else:
        verdict = "SHIP"
    print(f"READINESS VERDICT: {verdict} — computed from the "
          f"grades above")
    if verdict == "HOLD":
        print("repairs in order: (1) assign owners to the unowned")
        print("lines; (2) move every line to the engineered")
        print("configuration; (3) switch the disclosure on at the")
        print("greeting, on every line, before the next review.")
    print("voicestack review complete")


if __name__ == "__main__":
    main()
