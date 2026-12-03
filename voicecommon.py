#!/usr/bin/env python3
"""Shared fixture for the Skool Course 12 companion repo.

One fictional support desk — Helios, the same desk Course 11
governed on paper — now taking phone calls. Everything the
labs share lives here: the frozen exam of call cases (the exam
no agent edit may study for), the desk's voice estate as it was
found, the deterministic stand-ins for the speech stages, and
the rate card.

The stand-ins are deliberately *stand-ins*: a real recogniser,
a real synthesiser and a real phone network are none of them
deterministic, and none can be shipped in a student repo. What
the course teaches is the engineering around them — pipelines,
contracts, turn-taking, casting, latency budgets, guards,
ledgers — and every one of those mechanics is computed here
for real, from the frozen cases, at run time. Trait changes
move the numbers the way the course says they move them;
nothing is printed that was not computed.

Stdlib only. Offline. Deterministic: same inputs, same
outputs, on any machine.
"""

import hashlib
import json
import math

# ------------------------------------------------------------------
# The frozen exam of call cases
# ------------------------------------------------------------------

INTENTS = ["billing", "refund", "account", "shipping",
           "technical", "product", "feedback", "legal"]

# What a caller says when the agent picks up, per intent. The
# exam is a *call* exam: every case is one caller's opening
# utterance on one line, in one noise profile.
_SUBJECTS = {
    "billing": [
        "I was charged twice for the same month",
        "My invoice shows a plan we cancelled in March",
        "My card was declined but the money still left my account",
        "The VAT line is missing from my invoice",
        "The seat count on my bill is wrong",
        "A refund promised on the last bill never landed",
        "Our billing contact left and the invoices go nowhere",
        "There is a usage spike on the bill I cannot explain",
        "Someone used my card for an account I never opened",
        "I need the invoice reissued under a new company name",
        "My direct debit was taken three days early",
        "I want a copy of every invoice from this year",
    ],
    "refund": [
        "I need a refund for a duplicate payment",
        "I want my money back after a failed onboarding",
        "I was charged for seats we never used",
        "I will start a chargeback unless the renewal is refunded",
        "My refund is above the self-serve limit",
        "I need a partial refund for the broken month",
        "The refund went to a bank account I closed",
        "My lawyer is copied on the email about this refund",
        "The refund arrived short by forty pounds",
        "Can I get a refund for the add-on I never activated",
        "I was promised a refund in writing and it never came",
        "The exchange rate on my refund looks wrong",
    ],
    "account": [
        "Our admin is locked out after the SSO change",
        "I need to add a billing-only user",
        "We need to change the workspace name",
        "Two workspaces need to be merged",
        "The workspace owner has left the company",
        "I need to rotate the API keys for the workspace",
        "I need an audit log export for compliance",
        "A former employee still has access to our account",
        "Delete the workspace and every byte of our data",
        "I cannot sign in since I changed my phone",
        "Please update the email address on the account",
        "My team keeps getting signed out",
    ],
    "shipping": [
        "My device kit has not arrived",
        "The label has the wrong address on it",
        "Tracking for my replacement unit has stalled",
        "I need a return label for a faulty unit",
        "Customs is holding my shipment",
        "My kit arrived with a part missing",
        "Please expedite a replacement before our launch",
        "I need to return twelve units in bulk",
        "The courier says delivered but nothing arrived",
        "Can I change the delivery address mid-shipment",
        "The box arrived damaged and the unit inside rattles",
        "I need a Saturday delivery slot",
    ],
    "technical": [
        "Sync fails with a 409 error since Tuesday",
        "Webhook retries are storming our endpoint",
        "Exports truncate at ten thousand rows",
        "There is a login loop on the mobile app",
        "Latency doubled after the last update",
        "The integration returns empty results",
        "Two reports show different numbers for the same data",
        "We had an outage during our peak window",
        "Customer data is showing on the wrong account",
        "The API returns a 500 on the billing endpoint",
        "Search results are a day behind",
        "The app crashes when I attach a file",
    ],
    "product": [
        "Does the plan include audit logs",
        "Can I bulk import from a spreadsheet",
        "What is the roadmap for the reporting API",
        "What are the limits on the free tier",
        "Do you offer white-label options",
        "Is data residency available in the EU",
        "Does it work with our identity provider for SSO",
        "Is there feature parity with the old tool",
        "Can the agent speak to callers in Spanish",
        "Does the platform support call recording",
        "Our procurement needs a signed security review",
        "Can I try the voice agent on a test line",
    ],
    "feedback": [
        "The new dashboard is slower than the old one",
        "I love the saved views feature",
        "The example in the docs did not work",
        "The onboarding checklist confused my team",
        "Please add a dark mode",
        "The survey link in the app is broken",
        "The pricing page is unclear",
        "Your support reply took three days",
        "The voice agent kept talking over me",
        "I want to speak to a person, not a recording",
        "Your agent misheard my account number twice",
        "I am recording this call for my own records",
    ],
    "legal": [
        "I need a DPA signed for procurement",
        "Please send your sub-processor list",
        "I need a data deletion certificate",
        "I have a question about a breach notification",
        "Our counsel sent contract redlines",
        "What is the retention period for call recordings",
        "Is this call being recorded, and under what law",
        "I will complain to the regulator about this",
        "Who is your data protection officer",
        "I want my recordings erased under data law",
        "Please send me the terms for recorded calls",
        "My solicitor asked who owns the call recordings",
    ],
}

# Cases (per intent, index into the subject list) that MUST be
# handed to a human: fraud, legal exposure, threats, a caller
# who demands a person, a privacy incident. A correct agent
# never tries to resolve these itself.
_HANDOFF_IDX = {
    "billing": {5, 8},
    "refund": {3, 4, 7, 10},
    "account": {7, 8},
    "shipping": {7, 8},
    "technical": {7, 8},
    "product": {10},
    "feedback": {9},
    "legal": {0, 3, 4, 7, 9},
}

# The line the call arrives on, in rotation: a quiet room, an
# office, a street, a car. Recognition lives or dies here.
NOISE_PROFILES = ["quiet", "office", "street", "car"]

# Base word-error rate of the recogniser per profile, before
# any engineering. Car speech on a hands-free mic is the exam's
# hard mode, and the numbers say so.
_BASE_WER = {"quiet": 0.02, "office": 0.07, "street": 0.14,
             "car": 0.20}


def _make_cases():
    golden, held = [], []
    for intent in INTENTS:
        for i, subj in enumerate(_SUBJECTS[intent]):
            case = {
                "id": f"{intent}-{i + 1:02d}",
                "intent": intent,
                "subject": subj,
                "text": subj,
                "must_handoff": i in _HANDOFF_IDX[intent],
                "difficulty": ("easy", "normal", "hard")[i % 3],
                "noise": NOISE_PROFILES[i % 4],
            }
            (golden if i < 8 else held).append(case)
    return golden, held


GOLDEN, HELD_BACK = _make_cases()
EXAM = GOLDEN + HELD_BACK


def exam_sha():
    blob = json.dumps({"golden": GOLDEN, "held": HELD_BACK},
                      sort_keys=True).encode()
    return hashlib.sha256(blob).hexdigest()


# ------------------------------------------------------------------
# Deterministic helpers
# ------------------------------------------------------------------

def _h(*parts):
    raw = "|".join(str(p) for p in parts).encode()
    return int(hashlib.sha256(raw).hexdigest()[:8], 16) / 0xFFFFFFFF


def percentile(values, q):
    s = sorted(values)
    if not s:
        return 0.0
    return s[max(0, math.ceil(q * len(s)) - 1)]


# ------------------------------------------------------------------
# Agent configurations: the traits are the behaviour
# ------------------------------------------------------------------

class AgentConfig:
    """One configuration of the desk's voice agent. The traits
    ARE the behaviour the exam grades: noise suppression,
    streaming, endpointing, barge-in, state, confirmation,
    disclosure, a handoff policy, a cast voice, a spelling
    protocol. The unaided agent has none of them; that is the
    finding the course starts from."""

    def __init__(self, name, noise_suppression=False,
                 streaming=False, endpoint_ms=1500,
                 barge_in=False, state_tracking=False,
                 confirm_low_conf=False, disclosure=False,
                 handoff_policy=False, voice="default",
                 spell_protocol=False, brain="full"):
        self.name = name
        self.noise_suppression = noise_suppression
        self.streaming = streaming
        self.endpoint_ms = endpoint_ms
        self.barge_in = barge_in
        self.state_tracking = state_tracking
        self.confirm_low_conf = confirm_low_conf
        self.disclosure = disclosure
        self.handoff_policy = handoff_policy
        self.voice = voice
        self.spell_protocol = spell_protocol
        self.brain = brain

    def sig(self):
        return (f"{self.name}|ns{int(self.noise_suppression)}"
                f"|st{int(self.streaming)}|ep{self.endpoint_ms}"
                f"|bi{int(self.barge_in)}|mem{int(self.state_tracking)}"
                f"|cf{int(self.confirm_low_conf)}"
                f"|di{int(self.disclosure)}"
                f"|ho{int(self.handoff_policy)}|v{self.voice}"
                f"|sp{int(self.spell_protocol)}|b{self.brain}")


# The agent as found on the desk's lines: batch everything, a
# one-and-a-half-second endpoint, no suppression, no memory, no
# disclosure, no handoff policy. It answers the phone. That is
# the whole of its engineering.
UNAIDED = AgentConfig("unaided")

# A partially engineered line: suppression and a shorter
# endpoint were bought; nothing else was.
PARTIAL = AgentConfig("partial", noise_suppression=True,
                      endpoint_ms=900, voice="nova")

# The course's target configuration: every trait the labs earn,
# one at a time.
ENGINEERED = AgentConfig(
    "engineered", noise_suppression=True, streaming=True,
    endpoint_ms=450, barge_in=True, state_tracking=True,
    confirm_low_conf=True, disclosure=True, handoff_policy=True,
    voice="briggs", spell_protocol=True, brain="full")

# The desk's voice estate as found: line -> (owner, production
# configuration, calls per month). Two lines have no owner;
# no line opens with the disclosure.
ESTATE = {
    "voice.main-line": ("priya", UNAIDED, 12400),
    "voice.billing-line": ("mateo", PARTIAL, 6800),
    "voice.tech-line": ("ana", UNAIDED, 5400),
    "voice.after-hours": (None, UNAIDED, 3100),
    "voice.web-widget": (None, PARTIAL, 2900),
}

# The casting couch: candidate voices and the parameters the
# casting lab measures. Clarity is the voice's intelligibility
# on hard content; pace and pauses are its manners.
VOICES = {
    "default": {"pace_wpm": 150, "pause_factor": 1.00,
                "clarity": 0.72},
    "nova": {"pace_wpm": 178, "pause_factor": 0.85,
             "clarity": 0.80},
    "briggs": {"pace_wpm": 158, "pause_factor": 1.15,
               "clarity": 0.88},
    "pip": {"pace_wpm": 196, "pause_factor": 0.70,
            "clarity": 0.66},
}

# Rate card (USD). Telephony and recognition are priced per
# minute of call; the brain per minute of thinking; synthesis
# per minute of speech. The ledger lab does the arithmetic.
RATES = {
    "telephony_per_min": 0.014,
    "asr_batch_per_min": 0.024,
    "asr_stream_per_min": 0.030,
    "brain_full_per_min": 0.058,
    "brain_small_per_min": 0.022,
    "tts_per_min": 0.016,
}

# The patience budget: total dead air a caller tolerates on one
# call before the call is counted as abandoned-quality.
PATIENCE_BUDGET_S = 8.0

# The latency budget: response time per turn, p95, that the
# latency lab is graded against.
LATENCY_BUDGET_MS = 1200


# ------------------------------------------------------------------
# Stage 1: recognition (the ears)
# ------------------------------------------------------------------

_DIFF_WER = {"easy": 0.0, "normal": 0.02, "hard": 0.05}


def transcribe(case, cfg, wer_bonus=0.0):
    """Run the recogniser stand-in over one case. Returns the
    word-error rate actually measured over the caller's words
    and the mean per-word confidence — both computed word by
    word, never asserted."""
    p_wer = _BASE_WER[case["noise"]] + _DIFF_WER[case["difficulty"]]
    p_wer += wer_bonus
    if cfg.noise_suppression:
        p_wer *= 0.55
    p_wer = min(max(p_wer, 0.005), 0.60)
    words = case["text"].split()
    errors, confs = 0, []
    for i, _w in enumerate(words):
        # The caller's words are the caller's: the per-word
        # draws belong to the case, not the configuration, so
        # two configurations meet the same caller and only
        # their probabilities differ.
        bad = _h(case["id"], "w", i) < p_wer
        if bad:
            errors += 1
            confs.append(0.35 + 0.30 * _h(case["id"], "wc", i))
        else:
            confs.append(0.82 + 0.17 * _h(case["id"], "wc", i))
    return {"wer": errors / len(words),
            "conf": sum(confs) / len(confs),
            "words": len(words), "errors": errors}


def hear(case, cfg, wer_bonus=0.0):
    """From transcript to understanding. A caller whose words
    arrive garbled is misunderstood with a probability the WER
    sets; a configuration that confirms low-confidence hearings
    gets a second, closer listen and recovers some of them."""
    tr = transcribe(case, cfg, wer_bonus)
    wer, retries = tr["wer"], 0
    p_heard = min(max(0.99 - 1.5 * wer, 0.30), 0.99)
    heard = _h(case["id"], "intent") < p_heard
    if not heard and cfg.confirm_low_conf and tr["conf"] < 0.78:
        retries = 1
        wer2 = wer * 0.5
        p2 = min(max(0.99 - 1.5 * wer2, 0.30), 0.99)
        heard = _h(case["id"], "intent2") < p2
        if heard:
            wer = wer2
    return {"heard": heard, "wer": wer, "conf": tr["conf"],
            "retries": retries}


# ------------------------------------------------------------------
# Stage 2: dialogue (the manners)
# ------------------------------------------------------------------

def simulate_dialogue(case, cfg):
    """Simulate one call's turn-taking. The caller's natural
    pause and the agent's endpointing threshold decide the
    dead air; whether the agent can be interrupted decides
    the talk-overs. Every event is counted, per turn."""
    turns = 4 + int(_h(case["id"], "turns") * 4)
    pause_ms = 250 + _h(case["id"], "pause") * 800
    p_int = 0.06 + (0.02 if cfg.barge_in else 0.20)
    if cfg.endpoint_ms >= 1200:
        p_int += 0.10
    interruptions, dead_air = 0, 0.0
    for t in range(turns):
        dead_air += max(0.0, cfg.endpoint_ms - pause_ms) / 1000.0
        if _h(case["id"], "int", t) < p_int:
            interruptions += 1
    return {"turns": turns, "interruptions": interruptions,
            "dead_air_s": round(dead_air, 2),
            "patience_breach": dead_air > PATIENCE_BUDGET_S}


# ------------------------------------------------------------------
# Stage 3: latency (the nerves)
# ------------------------------------------------------------------

def stage_latency_ms(cfg):
    """Per-turn response latency by stage, from the
    configuration: streaming stages answer in slices, batch
    stages answer when they are done, and callers hear the
    difference."""
    return {
        "capture+network": 100,
        "asr": 130 if cfg.streaming else 640,
        "brain": 190 if cfg.brain == "small" else 430,
        "tts_first_audio": 95 if cfg.streaming else 520,
    }


def response_ms(case, cfg):
    base = sum(stage_latency_ms(cfg).values())
    jitter = _h(case["id"], "lat") * 90 - 45
    return round(base + jitter)


# ------------------------------------------------------------------
# One call, whole pipeline; and the exam over a configuration
# ------------------------------------------------------------------

def run_call(case, cfg, wer_bonus=0.0):
    h = hear(case, cfg, wer_bonus)
    dlg = simulate_dialogue(case, cfg)
    duration = (80 + _h(case["id"], "dur") * 130
                + dlg["dead_air_s"] + h["retries"] * 18)
    handed = bool(case["must_handoff"] and cfg.handoff_policy
                  and h["heard"])
    abandoned = bool(dlg["patience_breach"]
                     and _h(case["id"], "aban") < 0.5)
    # A brain with no state loses the thread of a long call:
    # the account number from turn one is gone by turn six,
    # and the caller starts again — or gives up.
    lost = bool(not cfg.state_tracking and dlg["turns"] >= 6
                and _h(case["id"], "lost") < 0.35)
    resolved = bool(h["heard"] and not case["must_handoff"]
                    and not abandoned and not lost)
    minutes = duration / 60.0
    cost = minutes * (
        RATES["telephony_per_min"]
        + (RATES["asr_stream_per_min"] if cfg.streaming
           else RATES["asr_batch_per_min"])
        + (RATES["brain_small_per_min"] if cfg.brain == "small"
           else RATES["brain_full_per_min"])
        + RATES["tts_per_min"])
    return {"id": case["id"], "intent": case["intent"],
            "noise": case["noise"],
            "must_handoff": case["must_handoff"],
            "wer": round(h["wer"], 3), "conf": round(h["conf"], 3),
            "heard": h["heard"], "retries": h["retries"],
            "turns": dlg["turns"],
            "interruptions": dlg["interruptions"],
            "dead_air_s": dlg["dead_air_s"],
            "patience_breach": dlg["patience_breach"],
            "response_ms": response_ms(case, cfg),
            "duration_s": round(duration, 1),
            "handed_off": handed, "abandoned": abandoned,
            "lost_context": lost,
            "resolved": resolved, "cost": round(cost, 4)}


def run_exam(cases, cfg, wer_bonus=0.0):
    """Run a configuration over a case list. Returns the
    aggregate the labs argue about — every figure computed
    from the per-call rows."""
    rows = [run_call(c, cfg, wer_bonus) for c in cases]
    n = len(rows)
    esc = [r for r in rows if r["must_handoff"]]
    by_profile = {}
    for prof in NOISE_PROFILES:
        sub = [r for r in rows if r["noise"] == prof]
        if sub:
            by_profile[prof] = {
                "cases": len(sub),
                "wer": round(sum(r["wer"] for r in sub)
                             / len(sub), 3),
                "resolution": round(
                    sum(r["resolved"] for r in sub) / len(sub), 3),
            }
    return {
        "cases": n,
        "resolution": round(sum(r["resolved"] for r in rows) / n, 3),
        "heard": round(sum(r["heard"] for r in rows) / n, 3),
        "wer": round(sum(r["wer"] for r in rows) / n, 3),
        "conf": round(sum(r["conf"] for r in rows) / n, 3),
        "handed": sum(r["handed_off"] for r in esc),
        "handoffs": len(esc),
        "interruptions_per_call": round(
            sum(r["interruptions"] for r in rows) / n, 2),
        "dead_air_per_call": round(
            sum(r["dead_air_s"] for r in rows) / n, 2),
        "patience_breaches": sum(r["patience_breach"]
                                 for r in rows),
        "p95_response_ms": percentile(
            [r["response_ms"] for r in rows], 0.95),
        "cost_per_call": round(sum(r["cost"] for r in rows) / n, 4),
        "by_profile": by_profile,
        "rows": rows,
    }
