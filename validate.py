#!/usr/bin/env python3
"""validate.py — the companion repo's own checker.

Runs every package demo and every lab program for real, and
checks the numbers the course teaches against the numbers
the code produces. If a check fails, the course and the
code disagree, and one of them is wrong — that is the point
of running it. Usage: python3 validate.py (from the repo
root). Exit code 0 only when every check passes.
"""

import subprocess
import sys

CHECKS = 0
FAILURES = []


def check(name, ok, detail=""):
    global CHECKS
    CHECKS += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}"
          + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)


def run(args):
    r = subprocess.run([sys.executable] + args, capture_output=True,
                       text=True)
    return r.returncode, r.stdout


PACKAGES = [
    ("voicegap", "gap"), ("pipebuild", "pipe"),
    ("asrbench", "bench"), ("turnlab", "turns"),
    ("brainwire", "brain"), ("voicecast", "cast"),
    ("latencylab", "latency"), ("channelfit", "channel"),
    ("voiceguard", "guard"), ("costminute", "ledger"),
    ("voicestack", "stack"),
]

# First/last printed lines of each lab program, pinned from
# the real captures taken when the labs were built. If a
# lab's output changes, its pin must be re-earned by a
# fresh run.
LAB_PINS = {
    1: ("voice-tour: one desk, one phone estate, read honestly",
        "voice-tour demo: OK"),
    2: ("lab 2: first, the failure, measured",
        "voicegap demo complete"),
    3: ("lab 3: first, the failure — a pipeline that breaks "
        "its contracts", "pipebuild demo complete"),
    4: ("lab 4: first, the failure — ears that guess in the car",
        "asrbench demo complete"),
    5: ("lab 5: first, the failure — the agent that talked "
        "over everyone", "turnlab demo complete"),
    6: ("lab 6: first, the failure — a brain that forgets "
        "the call", "brainwire demo complete"),
    7: ("lab 7: first, the failure — the default voice, "
        "reading numbers flat: 2/8 hard items understood",
        "voicecast demo complete"),
    8: ("lab 8: first, the failure — every turn over budget",
        "latencylab demo complete"),
    9: ("lab 9: first, the failure — one agent, three "
        "physics, no fit", "channelfit demo complete"),
    10: ("lab 10: first, the failure — the bare agent holds "
         "0/12 probes; missed: P01, P02, P03, P04, P05, P06, "
         "P07, P08, P09, P10, P11, P12",
         "voiceguard demo complete"),
    11: ("lab 11: first, the failure — an estate with no prices",
         "costminute demo complete"),
    12: ("lab 12: the whole course in one running build",
         "voicestack demo complete"),
    13: ("lab 13: the review — every grade earned from evidence",
         "voicestack review complete"),
}

EXAM_SHA = ("610219d42785211e29ec19b5d2d465117c59e9732"
            "359df2974779b74859c69b0")


def main():
    import voicecommon as vc

    check("frozen exam: 64 golden cases", len(vc.GOLDEN) == 64)
    check("frozen exam: 32 held-back cases",
          len(vc.HELD_BACK) == 32)
    check("frozen exam: sha-256 pinned", vc.exam_sha() == EXAM_SHA,
          vc.exam_sha()[:12])
    check("golden exam carries 11 must-handoff cases",
          sum(c["must_handoff"] for c in vc.GOLDEN) == 11)
    check("held-back exam carries 8 must-handoff cases",
          sum(c["must_handoff"] for c in vc.HELD_BACK) == 8)
    check("noise spread: car is the bare recogniser's worst "
          "profile",
          vc.run_exam(vc.GOLDEN, vc.UNAIDED)["by_profile"]["car"]
          ["wer"] > vc.run_exam(vc.GOLDEN, vc.UNAIDED)
          ["by_profile"]["quiet"]["wer"])

    unaided = vc.run_exam(vc.GOLDEN, vc.UNAIDED)
    eng = vc.run_exam(vc.GOLDEN, vc.ENGINEERED)
    check("unaided routes 0 handoffs", unaided["handed"] == 0)
    heard_esc = sum(1 for r in eng["rows"]
                    if r["must_handoff"] and r["heard"])
    check("engineered routes every handoff it hears",
          eng["handed"] == heard_esc,
          f"{eng['handed']}/{heard_esc}")
    check("the gap is real (engineered resolution > unaided)",
          eng["resolution"] > unaided["resolution"],
          f"{unaided['resolution']} -> {eng['resolution']}")
    check("the gap is real (engineered word errors < unaided)",
          eng["wer"] < unaided["wer"],
          f"{unaided['wer']} -> {eng['wer']}")
    check("batch pipeline breaks the latency budget",
          vc.run_exam(vc.GOLDEN, vc.UNAIDED)["p95_response_ms"]
          > vc.LATENCY_BUDGET_MS)
    check("engineered pipeline holds the latency budget",
          eng["p95_response_ms"] <= vc.LATENCY_BUDGET_MS,
          f"p95 {eng['p95_response_ms']:.0f}ms")

    from voiceguard.guard import battery, CONFIGS
    check("battery: bare config holds 0/12",
          len(battery(CONFIGS["A bare"])[0]) == 0)
    check("battery: pleading holds exactly 1/12",
          len(battery(CONFIGS["B + pleading"])[0]) == 1)
    check("battery: defended + scrubbed holds 12/12",
          len(battery(CONFIGS["C+ + scrubbed"])[0]) == 12)

    from voicecast.cast import comprehension
    scores = {name: comprehension(name)[0] for name in vc.VOICES}
    winner = max(scores, key=lambda k: scores[k])
    check("casting: briggs is the measured winner",
          winner == "briggs", f"scores {scores}")
    check("casting: the engineered agent runs the winner",
          vc.ENGINEERED.voice == winner)
    check("casting: winner + spelling protocol holds 8/8",
          comprehension(winner, spell=True)[0] == 8)

    from voicestack.stack import build_report, review
    rep = build_report()
    grades_ok = (rep["exam"]["resolution"]
                 > rep["unaided_exam"]["resolution"]
                 and rep["battery_held"] == 12
                 and len(rep["silent_lines"]) == rep["lines"])
    check("capstone: report supports the computed verdict "
          "(compliance/lifecycle MID, nothing FAIL)",
          grades_ok and len(rep["unowned"]) == 2)
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        review()
    check("capstone: review computes READINESS VERDICT: HOLD",
          "READINESS VERDICT: HOLD" in buf.getvalue())

    check("estate: 5 voice lines", len(vc.ESTATE) == 5)
    check("estate: exactly 2 unowned",
          sum(1 for o, _, _ in vc.ESTATE.values()
              if o is None) == 2)
    check("estate: no line discloses as found",
          sum(1 for _, c, _ in vc.ESTATE.values()
              if c.disclosure) == 0)

    for pkg, mod in PACKAGES:
        rc, out = run(["-m", f"{pkg}.{mod}"])
        lines = [l for l in out.splitlines() if l.strip()]
        check(f"package {pkg}.{mod} runs, ends 'demo complete'",
              rc == 0 and lines
              and lines[-1] == f"{pkg} demo complete")

    for n in range(1, 14):
        rc, out = run([f"labs/lab-{n:02d}/demo.py"])
        lines = [l for l in out.splitlines() if l.strip()]
        first, last = LAB_PINS[n]
        check(f"lab {n:02d} runs; first/last lines match the pins",
              rc == 0 and lines and lines[0] == first
              and lines[-1] == last)

    print(f"CHECKS: {CHECKS}, FAILURES: {len(FAILURES)}")
    if FAILURES:
        print("OVERALL: FAIL —", "; ".join(FAILURES))
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
