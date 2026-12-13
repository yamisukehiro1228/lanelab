# LaneLab — Autoresearch for Your Stroke 🏊‍♂️🧪

**Other AI coaches give you advice. LaneLab gives you an experiment.**

LaneLab is a specialized AI agent that turns a swimmer's complaint into a
falsifiable, single-variable experiment — the same
*hypothesis → experiment → measure → keep/revert* loop that autoresearch
agents use to optimize code, applied to the human body in the water.

> "I can only breathe to the right and my left shoulder aches."
> → Hypothesis, ABBA poolside protocol, pre-registered success threshold,
> your own data, and a **KEEP / REVERT / INCONCLUSIVE** verdict.
> No video, no wearable, no coach on deck required.

Built for **Agent Stack 48** (lablab.build) · Track 01 — Specialized AI Agents
· also fits Human+Tech Week: Healthspan & Human Well-Being.

## Why this is not another AI swim coach

Generic AI swimming coaches are crowded: chatbots that explain technique,
video pose-analysis apps, workout generators. None of them answer the only
question that matters poolside: **"Does this change actually work for me?"**

LaneLab's answer is experimental design, not more advice:

| | Typical AI swim coach | LaneLab |
|---|---|---|
| Output | Advice / plan / drill list | One falsifiable single-variable experiment |
| Validation | "Feels better?" | Pre-registered threshold + ABBA control data |
| When it fails | Try another tip | **REVERT** — a falsified hypothesis is a result |
| Safety | One-line disclaimer | Red-flag hard stop + pain guardrail veto |
| Record | Chat history | Auditable experiment ledger / evidence card |

## How it works

```
complaint ─▶ safety gate ─▶ fault-pattern match ─▶ experiment design
(red flags?    (12 patterns,      (one variable, ABBA protocol,
 stop+refer)    4 strokes)         pre-registered criterion)
                                              │
poolside data ─▶ verdict engine ─▶ ledger + Markdown evidence card
                 KEEP / REVERT / INCONCLUSIVE (guardrail can veto)
```

1. **Safety gate first.** Numbness, sharp/night pain, weakness, chest pain,
   pain ≥ 7/10 → the pipeline stops and refers you to a doctor. Educational
   only; LaneLab never diagnoses.
2. **Fault-pattern matching.** 12 authored patterns across all four strokes
   (one-sided breathing shoulder load, sinking legs, slipping catch,
   CO₂-retention breathlessness, wide breaststroke recovery, backstroke
   posture/roll, butterfly kick timing, pacing collapse, kick overuse…),
   each with mechanism + poolside self-checks.
3. **Experiment designer.** Exactly one variable changes. 8 × 25 m in
   **ABBA ABBA** order cancels fatigue/order effects. The success threshold
   is written down *before* you swim — no moving the goalposts.
4. **Verdict engine.** Means, improvement vs threshold, paired win-rate.
   Too little data or too weak an effect → INCONCLUSIVE, honestly.
   Faster but hurting more → guardrail veto → REVERT.
5. **Ledger.** Every experiment persists as JSON and exports a Markdown
   **evidence card**: hypothesis, protocol, raw data, verdict.

LaneLab is a **deterministic, safety-first reasoning agent**: an explicit
state machine (safety gate → fault match → protocol generation → verdict →
ledger) makes every decision autonomously and auditably, with no hidden
prompt magic. The optional LLM layer only rephrases; it never decides.

Poolside capture is deliberately low-tech: note two numbers per length on a
kickboard or pace clock card (pain + strokes), then enter the eight values
after the set — 30 seconds, dry hands, no phone in the water.

The core is deterministic and dependency-free (Python 3.10+ stdlib only):
same input, same protocol, same verdict — reproducible by design. An LLM is
an optional phrasing layer, never a single point of failure.

## Quickstart

```bash
git clone https://github.com/yamisukehiro1228/lanelab.git && cd lanelab

python -m lanelab demo          # full loop on a sample swimmer
python -m lanelab serve         # web UI at http://127.0.0.1:8765

python -m lanelab diagnose --stroke freestyle --pain 4 \
  --complaint "I can only breathe to the right and my left shoulder aches"

python -m lanelab judge --fault free-unilateral-breathing-shoulder \
  --control 5,5,6,5 --trial 3,3,2,3 \
  --guardrail-control 18,18,19,18 --guardrail-trial 19,19,18,19 --card
```

## Who built this

The knowledge base is authored from coaching practice by **yami** — a
nationally certified Grade-2 competitive swimmer in all four strokes,
certified lifeguard and certified community sports instructor, with 10 years
of swimming experience. The fault patterns, self-checks and guardrails are
the ones used in real teaching; the agent adds experimental rigor on top.

## Honest limits

- No video / pose estimation: input is the swimmer's own description and
  self-measured data, and the UI says so.
- Not medical advice: mechanisms and self-checks only; persistent pain →
  see a doctor.
- Small-sample practical statistics (means / win-rate / pre-registered
  thresholds), not clinical significance testing.

## Roadmap

- Next-variable recommender: after a REVERT, automatically queue the
  second-ranked fault pattern as the next experiment.
- Multi-week experiment chains with fatigue re-tests.
- Optional LLM phrasing layer + voice poolside data entry.
- Coach dashboard: assign experiments, review evidence cards.

## License

MIT
