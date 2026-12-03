#!/usr/bin/env python3
"""voicecast — cast and tune the voice (Lab 7).

Auditions every candidate voice on the content voices
actually fail at: account numbers, names, amounts, references
— the hard things a support call exists to say aloud. Each
voice is scored raw, the winner is cast, and then the winner
is measured again under the spelling protocol (digits grouped
and read back, names spelled, amounts in words), because
casting is half the fix and delivery is the other half.
Run: python3 -m voicecast.cast
"""

import voicecommon as vc

# (item, spoken form, raw-delivery penalty): how much of the
# item a caller loses when it is read flat, at speed.
HARD_ITEMS = [
    ("account number", "40291 7734", 0.30),
    ("caller name", "Ms. Okafor", 0.15),
    ("amount", "one thousand two hundred forty pounds", 0.22),
    ("date", "the fourteenth of March", 0.12),
    ("postcode", "EC4V 6BJ", 0.28),
    ("reference", "HX-2291-B", 0.26),
    ("phone number", "07700 900461", 0.30),
    ("time", "quarter past three", 0.10),
]


def comprehension(voice_name, spell=False):
    """Share of hard items a caller takes down correctly,
    item by item, for one voice — computed, never asserted."""
    v = vc.VOICES[voice_name]
    pace_penalty = max(0.0, (v["pace_wpm"] - 165)) * 0.004
    understood = 0
    for label, _spoken, penalty in HARD_ITEMS:
        p = v["clarity"] - pace_penalty
        p -= penalty * (0.2 if spell else 1.0)
        if vc._h(voice_name, label, "cast", int(spell)) < p:
            understood += 1
    return understood, len(HARD_ITEMS)


def main():
    print("voicecast: the audition — hard items, read aloud")
    scores = {}
    for name in vc.VOICES:
        got, total = comprehension(name)
        scores[name] = got / total
        v = vc.VOICES[name]
        print(f"  {name:<8} pace {v['pace_wpm']}wpm  clarity "
              f"{v['clarity']:.2f}  hard items understood "
              f"{got}/{total} ({scores[name]:.3f})")
    winner = max(scores, key=lambda k: scores[k])
    got, total = comprehension(winner, spell=True)
    print(f"cast: {winner} — the measured winner, not the demo voice")
    print(f"the winner under the spelling protocol: {got}/{total} "
          f"({got / total:.3f}) hard items understood")
    print("reading: callers do not mishear voices in general —")
    print("they mishear numbers, names and references, at pace,")
    print("read flat. Cast on the hard items, then fix the")
    print("delivery; either half alone leaves money on the table.")
    print("voicecast demo complete")


if __name__ == "__main__":
    main()
