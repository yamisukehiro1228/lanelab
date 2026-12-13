"""LaneLab core engine: safety gate -> fault match -> experiment design -> verdict.

Deterministic and dependency-free. An LLM may optionally rephrase the
explanation layer, but the experiment logic never depends on one: the same
input always yields the same protocol and the same verdict.
"""

from __future__ import annotations

import hashlib
import json
import statistics
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

from .knowledge import FAULTS, METRICS, RED_FLAGS


@dataclass
class Intake:
    stroke: str = "freestyle"
    level: str = "intermediate"  # beginner | intermediate | advanced
    complaint: str = ""
    pain: float | None = None  # 0-10, if relevant


@dataclass
class Experiment:
    id: str
    created_at: str
    fault_id: str
    title: str
    hypothesis: str
    variable: str
    intervention: str
    protocol: list[str]
    primary_metric: str
    guardrail_metric: str
    success_criterion: str
    mechanism: str
    self_checks: list[str]
    intake: dict = field(default_factory=dict)
    results: dict = field(default_factory=dict)
    verdict: dict | None = None


def safety_gate(intake: Intake) -> dict:
    """Red-flag screen. Runs before any coaching content is produced."""
    text = intake.complaint.lower()
    hits = [flag for flag in RED_FLAGS if flag.lower() in text]
    if intake.pain is not None and intake.pain >= 7:
        hits.append(f"pain {intake.pain}/10 (>= 7)")
    if hits:
        return {
            "status": "stop",
            "flags": hits,
            "message": (
                "Stop — this pattern needs an in-person medical assessment before "
                "technique experiments. LaneLab is educational only and does not "
                "diagnose. If pain persists, worsens, or limits daily movement, "
                "see a doctor or physiotherapist first; come back to experiment "
                "once you are cleared to swim."
            ),
        }
    return {"status": "clear", "flags": [], "message": "No red flags detected. Educational guidance only; persistent pain -> see a doctor."}


def match_faults(intake: Intake, top: int = 3) -> list[dict]:
    text = intake.complaint.lower()
    scored = []
    for fault in FAULTS:
        score = 0.0
        reasons = []
        if fault["stroke"] == intake.stroke:
            score += 2
            reasons.append(f"stroke match ({intake.stroke})")
        elif fault["stroke"] == "any":
            score += 0.5
        for kw in fault["keywords"]:
            if kw.lower() in text:
                score += 3
                reasons.append(f"matched '{kw}'")
        if intake.pain is not None and intake.pain > 0 and fault["primary_metric"] == "pain":
            score += 1
            reasons.append("pain reported")
        scored.append({**fault, "score": score, "match_reasons": reasons})
    scored.sort(key=lambda f: f["score"], reverse=True)
    return scored[:top]


def design_experiment(intake: Intake, fault: dict) -> Experiment:
    metric = METRICS[fault["primary_metric"]]
    direction = "lower" if metric["lower_is_better"] else "higher"
    hypothesis = (
        f"If I change exactly one variable — {fault['variable']} — then my "
        f"{metric['label'].lower()} will move {direction} enough to meet the "
        f"pre-registered criterion, without breaking the guardrail "
        f"({METRICS[fault['guardrail']]['label'].lower()}). "
        f"If it does not, the hypothesis is falsified and we revert."
    )
    protocol = [
        "Warm up 200 m easy. The experiment only counts at steady, repeatable effort.",
        "Swim 8 x 25 m in ABBA ABBA order: A = your current technique (control), "
        "B = the single-variable change. ABBA ordering cancels fatigue and order effects.",
        "Rest 20-30 s between lengths. Same push-off, same tempo target, same breathing "
        "except for the one variable under test.",
        f"After each length record: {metric['label']} (primary) and "
        f"{METRICS[fault['guardrail']]['label']} (guardrail). Write it down poolside; memory lies.",
        "Enter the 4 A values and 4 B values into LaneLab. The verdict is computed "
        "against the criterion written below — decided before you swam, not after.",
    ]
    digest = hashlib.sha1(
        json.dumps([intake.stroke, intake.complaint, fault["id"]], ensure_ascii=False).encode()
    ).hexdigest()[:8]
    return Experiment(
        id=f"exp-{digest}",
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        fault_id=fault["id"],
        title=fault["title"],
        hypothesis=hypothesis,
        variable=fault["variable"],
        intervention=fault["intervention"],
        protocol=protocol,
        primary_metric=fault["primary_metric"],
        guardrail_metric=fault["guardrail"],
        success_criterion=fault["success"],
        mechanism=fault["mechanism"],
        self_checks=fault["self_checks"],
        intake=asdict(intake),
    )


# Minimum meaningful change per metric, pre-registered in the knowledge base
# criteria and enforced here so verdicts cannot be hand-waved.
THRESHOLDS = {
    "pain": 1.5,
    "stroke_count": 1.5,
    "time": None,       # relative: 2% of control mean
    "rpe": 1.5,
    "distance_before_breakdown": 5.0,
}
GUARDRAIL_TOLERANCE = {  # how much the guardrail may worsen before veto
    "pain": 0.5,
    "stroke_count": 2.0,
    "time": None,       # relative 5%
    "rpe": 1.0,
    "distance_before_breakdown": 2.5,
}


def _improvement(metric: str, control: list[float], trial: list[float]) -> float:
    """Positive = trial better than control, in metric units."""
    diff = statistics.mean(control) - statistics.mean(trial)
    return diff if METRICS[metric]["lower_is_better"] else -diff


def judge(exp: Experiment, control: list[float], trial: list[float],
          guardrail_control: list[float] | None = None,
          guardrail_trial: list[float] | None = None) -> dict:
    """KEEP / REVERT / INCONCLUSIVE against the pre-registered criterion."""
    if len(control) < 3 or len(trial) < 3:
        return {
            "decision": "INCONCLUSIVE",
            "reason": f"Need at least 3 lengths per condition (got A={len(control)}, B={len(trial)}). "
                      "Swim the full ABBA set — small samples flatter whichever change you hoped would work.",
            "stats": {},
        }
    metric = exp.primary_metric
    gain = _improvement(metric, control, trial)
    threshold = THRESHOLDS[metric]
    if threshold is None:
        threshold = 0.02 * statistics.mean(control)
    # Consistency: pair i-th A with i-th B (ABBA order preserved by caller).
    pairs = list(zip(control, trial))
    wins = sum(1 for a, b in pairs if (a - b if METRICS[metric]["lower_is_better"] else b - a) > 0)
    win_rate = wins / len(pairs)

    stats = {
        "control_mean": round(statistics.mean(control), 2),
        "trial_mean": round(statistics.mean(trial), 2),
        "improvement": round(gain, 2),
        "threshold": round(threshold, 2),
        "win_rate": round(win_rate, 2),
        "n_control": len(control),
        "n_trial": len(trial),
    }

    # Guardrail veto: faster but hurting more is a failed experiment.
    if guardrail_control and guardrail_trial:
        g_metric = exp.guardrail_metric
        g_gain = _improvement(g_metric, guardrail_control, guardrail_trial)
        tol = GUARDRAIL_TOLERANCE[g_metric]
        if tol is None:
            tol = 0.05 * statistics.mean(guardrail_control)
        stats["guardrail_change"] = round(g_gain, 2)
        stats["guardrail_tolerance"] = round(tol, 2)
        if g_gain < -tol:
            return {
                "decision": "REVERT",
                "reason": f"Guardrail veto: {METRICS[g_metric]['label']} worsened by "
                          f"{abs(round(g_gain, 2))} (tolerance {round(tol, 2)}). "
                          "A change that buys speed with pain or breakdown is not a keeper.",
                "stats": stats,
            }

    if gain >= threshold and win_rate >= 0.75:
        decision, reason = "KEEP", (
            f"Primary metric improved by {round(gain, 2)} {METRICS[metric]['unit']} "
            f"(threshold {round(threshold, 2)}), winning {wins}/{len(pairs)} paired lengths. "
            "Adopt the change; re-test in two weeks to confirm it survives fatigue."
        )
    elif gain <= 0:
        decision, reason = "REVERT", (
            f"No improvement ({round(gain, 2)} {METRICS[metric]['unit']}). "
            "Hypothesis falsified — that is a result, not a failure. "
            "Revert and let LaneLab pick the next variable."
        )
    else:
        decision, reason = "INCONCLUSIVE", (
            f"Improvement {round(gain, 2)} {METRICS[metric]['unit']} is below the "
            f"pre-registered threshold {round(threshold, 2)} or too inconsistent "
            f"(win rate {round(win_rate, 2)}). Run one more ABBA set before deciding; "
            "do not lower the bar after seeing the data."
        )
    return {"decision": decision, "reason": reason, "stats": stats}


def run_intake(intake: Intake) -> dict:
    """Full pipeline: safety -> match -> experiment. Returns JSON-ready dict."""
    gate = safety_gate(intake)
    if gate["status"] == "stop":
        return {"safety": gate, "experiment": None, "alternatives": []}
    matches = match_faults(intake)
    exp = design_experiment(intake, matches[0])
    return {
        "safety": gate,
        "experiment": asdict(exp),
        "alternatives": [
            {"id": m["id"], "title": m["title"], "score": m["score"], "match_reasons": m["match_reasons"]}
            for m in matches[1:]
        ],
        "top_match_reasons": matches[0]["match_reasons"],
    }
