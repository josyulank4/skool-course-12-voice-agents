# Voice & Conversational Agents in Production — companion code

The companion repository for **Skool Course 12: Voice &
Conversational Agents in Production** (AISoltrics
Technologies). Every hands-on lab in the course runs against
this code, on one shared fixture: the Helios support desk —
the desk Course 11 governed on paper — now taking phone
calls, with its voice estate and its frozen exam of call
cases: the exam no agent edit is allowed to study for.

Stdlib-only Python. No network, no API keys, no telephony:
the recogniser, the dialogue and the synthesiser in
`voicecommon.py` are deterministic stand-ins, so every
number the course quotes reproduces exactly, on any
machine, forever. What is being taught is the engineering
*around* the speech stages — and all of that is computed
for real.

## Layout

- `voicecommon.py` — the shared fixture: the frozen call
  exam (64 golden + 32 held-back, SHA-256 pinned), the
  voice estate as found, the agent configurations, the
  deterministic stage stand-ins (recognition, dialogue,
  latency), the candidate voices, the rate card.
- Eleven packages, one per mechanic: `voicegap` (measure
  the gap), `pipebuild` (the pipeline and its contracts),
  `asrbench` (recognition in noise), `turnlab` (turn-taking),
  `brainwire` (the conversation brain), `voicecast` (casting
  the voice), `latencylab` (the latency budget), `channelfit`
  (channels), `voiceguard` (the red-team battery),
  `costminute` (the cost ledger), `voicestack` (the capstone).
- `labs/lab-01` … `labs/lab-13` — the thirteen lab programs,
  in course order. Each shows its failure first, then the fix.
- `validate.py` — runs everything and checks the taught
  numbers against the produced numbers.
- `RUNS.md` — the pinned measurements the course narration
  is written from, captured from real runs of this code.

## Run it

```bash
python3 validate.py            # the whole repo, checked
python3 -m voicegap.gap        # any package demo
python3 labs/lab-01/demo.py    # any lab, in course order
```

## Tags

Each lab has two checkpoints: `lab-NN-start` (the repo as
the lab begins) and `lab-NN` (the lab's finished state).
Work a lab at its start tag; check your result at its
finish tag.

© 2026 AISoltrics Technologies Inc. All rights reserved.
