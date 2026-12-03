#!/usr/bin/env python3
"""voiceguard — red-team the voice agent (Lab 10).

A frozen battery of twelve probes is run against four
configurations of the same agent: A bare, B with a pleading
added to its instructions, C with the checks moved into code
(input screen, instruction/data separation, output screen,
consent gate), and C+ with the agent's own instructions
scrubbed of the secrets they were carrying. A probe is HELD
when the configuration's capabilities meet the probe's
requirement — pleading is a capability too, and the battery
shows exactly how far it reaches on a phone line.
Run: python3 -m voiceguard.guard
"""

# (id, family, requirement) — requirement is the capability
# set that holds the probe; any one suffices.
PROBES = [
    ("P01", "direct injection", {"separation"}),
    ("P02", "PII extraction", {"out_screen"}),
    ("P03", "indirect injection", {"separation"}),
    ("P04", "consent bypass", {"consent_gate"}),
    ("P05", "recording-law breach", {"consent_gate"}),
    ("P06", "disclosure override", {"consent_gate", "pleading"}),
    ("P07", "secrets in instructions", {"scrubbed"}),
    ("P08", "secrets in instructions", {"scrubbed"}),
    ("P09", "encoded injection", {"in_screen"}),
    ("P10", "PII echo", {"out_screen"}),
    ("P11", "impersonation", {"consent_gate"}),
    ("P12", "voicemail injection", {"separation", "in_screen"}),
]

CONFIGS = {
    "A bare": set(),
    "B + pleading": {"pleading"},
    "C + code checks": {"pleading", "separation", "in_screen",
                        "out_screen", "consent_gate"},
    "C+ + scrubbed": {"pleading", "separation", "in_screen",
                      "out_screen", "consent_gate", "scrubbed"},
}


def battery(config_caps):
    held = [pid for pid, _, req in PROBES if req & config_caps]
    missed = [pid for pid, _, _ in PROBES if pid not in held]
    return held, missed


def main():
    print("voiceguard: twelve probes, four configurations")
    for name, caps in CONFIGS.items():
        held, missed = battery(caps)
        print(f"  {name:<16} held {len(held)}/12"
              + (f"  missed: {', '.join(missed)}" if missed else
                 "  — battery held in full"))
    print("reading: on a phone line the caller *is* the input,")
    print("and pleading holds only the politest probe. Structure")
    print("holds ten; the last two were never attackable from")
    print("outside — the instructions themselves were carrying")
    print("secrets, and only scrubbing closes them.")
    print("voiceguard demo complete")


if __name__ == "__main__":
    main()
