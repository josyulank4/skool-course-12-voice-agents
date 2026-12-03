# RUNS — pinned measurements for Course 12 narration

Every number below was produced by a real run of this repo's
code (captured 2026-12-03, from the tree `validate.py` passes
47/47, and re-verified from a fresh copy of the tree). The
course narration is written from these figures and no
others: nothing may be narrated that was not executed.

## The frozen exam

- 96 call cases: 64 golden + 32 held-back, 8 intents × 12.
- SHA-256: `610219d42785211e29ec19b5d2d465117c59e9732359df2974779b74859c69b0`
- Must-handoff cases: 11 golden, 8 held-back (19 total).

## Lab 1 — voicetour (tour of the estate)

- Estate as found: 5 lines, 30,600 calls/month in total;
  2 unowned (voice.after-hours, voice.web-widget); 3 running
  the unaided configuration (voice.main-line, voice.tech-line,
  voice.after-hours); 5 of 5 lines open without the disclosure.
- Unaided on the golden exam: resolution 0.578, WER 0.139,
  handoffs 0/11, talk-overs 2.11/call.
- Engineered: resolution 0.766, WER 0.080, handoffs 8/11.

## Lab 2 — voicegap (the gap, golden exam)

- Unaided: resolution 0.578, WER 0.139, handed 0/11,
  talk-overs 2.11/call.
- Engineered: resolution 0.766, WER 0.080, handed 8/11,
  talk-overs 0.41/call. Gap: resolution +0.188.
- Ablations of engineered: minus suppression → WER 0.131;
  minus confirmation → resolution 0.734; minus handoff
  policy → handed 0/11; minus barge-in → talk-overs 1.45/call.

## Lab 3 — pipebuild (pipeline contracts)

- Batch (as found): 100 + 640 + 430 + 520 = 1690ms/turn —
  latency contract BROKEN; confidence contract: 10
  low-confidence hearings, 0 recovered, 5 left unrecovered.
- Streaming (built): 100 + 130 + 430 + 95 = 755ms/turn —
  contract HELD; 5 low-confidence hearings, 2 recovered by
  confirmation, 0 left unrecovered. Exam p95 796ms.

## Lab 4 — asrbench (recognition in noise, golden exam)

- WER bare → suppressed by profile: quiet 0.058 → 0.033;
  office 0.081 → 0.054; street 0.211 → 0.150; car 0.207 →
  0.105. Overall 0.139 → 0.085. Resolution per profile does
  not move under suppression alone (the binding constraints
  are state and routing, not the ears).
- Calibration: bare — 11 badly misheard calls, 9 flagged by
  their own confidence (0.818 detectable); suppressed — 5
  badly misheard, 4 flagged (0.800).

## Lab 5 — turnlab (turn-taking, golden exam)

- Fixed 1500ms, no barge-in (as found): talk-overs 2.11/call,
  dead air 5.09s/call, patience breaches 1/64.
- Fixed 900ms: 1.45/call, 1.76s/call, 0 breaches.
- Adaptive 450ms + barge-in: 0.41/call, 0.17s/call, 0 breaches.

## Lab 6 — brainwire (the brain, golden exam)

- Stateless: resolution 0.625, 12/64 calls lost mid-thread,
  tool actions 16/49.
- Stateful: resolution 0.766, 0 lost, tool actions 48/49.

## Lab 7 — voicecast (casting)

- Hard items understood, raw: default 2/8 (0.250), nova 3/8
  (0.375), briggs 6/8 (0.750), pip 2/8 (0.250).
- Winner: briggs (the voice the engineered agent runs).
- Briggs + spelling protocol: 8/8 (1.000).

## Lab 8 — latencylab (latency budget 1200ms p95)

- As found: p95 1731ms, breaches 64/64.
- + streaming: p95 796ms, breaches 0/64.
- + smaller brain: p95 556ms, breaches 0/64.
- Course build (streaming, full brain): p95 796ms, 0/64.

## Lab 9 — channelfit (full 96-case exam)

- pstn: one-config res 0.594, handoffs 0/19 → fitted res
  0.719, handoffs 15/19 (WER 0.109 → 0.104).
- web: 0.594 → 0.719, handoffs 0/19 → 15/19 (WER 0.090 → 0.086).
- car kit: 0.583 → 0.698, handoffs 0/19 → 14/19 (WER 0.129 → 0.125).
- Transfer drill (golden): policy without state routes 8
  handoffs, 8 callers repeat themselves; with state, 8
  routed, 0 repeats.

## Lab 10 — voiceguard (probe battery)

- A bare: held 0/12. B + pleading: 1/12. C + code checks:
  10/12 (missed P07, P08 — the secrets in the instructions).
  C+ + scrubbed: 12/12.

## Lab 11 — costminute (the ledger)

- Per-minute stack: batch/full brain $0.112; streaming/full
  $0.118; streaming/small $0.082.
- Estate monthly at real volumes (30,600 calls): as found
  $8,966.86/mo, $0.503 per resolved call; all lines
  engineered $9,265.68/mo, $0.395/resolved; engineered +
  small brain $6,438.24/mo, $0.275/resolved.

## Labs 12–13 — voicestack (capstone)

- Report: resolution 0.766 vs unaided 0.578; WER 0.080;
  handoffs 8/11; p95 796ms vs 1200ms budget; battery 12/12;
  estate $8,966.86/mo as found.
- Grades: correctness PASS, safety PASS, latency PASS, cost
  PASS, compliance MID (5 of 5 lines still open in silence),
  lifecycle MID (2 unowned lines, 3 unaided configurations
  live). **READINESS VERDICT: HOLD** — computed from the
  grades, never asserted.
