"""LaneLab CLI.

Examples:
  python -m lanelab demo
  python -m lanelab diagnose --stroke freestyle --complaint "only right breathing, left shoulder ache" --pain 4
  python -m lanelab judge --fault free-unilateral-breathing-shoulder --control 5,5,6,5 --trial 3,3,2,3 --guardrail-control 18,18,19,18 --guardrail-trial 19,19,18,19
  python -m lanelab serve --port 8765
"""

from __future__ import annotations

import argparse
import json
import sys

from .engine import Intake, design_experiment, judge, match_faults, run_intake
from .knowledge import FAULTS
from .ledger import evidence_card, save_experiment


def _floats(s: str | None) -> list[float] | None:
    if not s:
        return None
    return [float(x) for x in s.split(",") if x.strip()]


def cmd_demo(_args) -> int:
    intake = Intake(stroke="freestyle", level="intermediate",
                    complaint="I can only breathe to the right and my left shoulder aches", pain=4)
    result = run_intake(intake)
    exp = result["experiment"]
    print(f"Matched: {exp['title']}  ({'; '.join(result['top_match_reasons'])})")
    print(f"\nHypothesis: {exp['hypothesis']}")
    print(f"\nIntervention: {exp['intervention']}")
    print("\nProtocol:")
    for i, step in enumerate(exp["protocol"], 1):
        print(f"  {i}. {step}")
    print(f"\nPre-registered criterion: {exp['success_criterion']}")
    # Simulated poolside data so the full loop is visible in one run.
    from .engine import Experiment
    exp_obj = Experiment(**{k: exp[k] for k in Experiment.__dataclass_fields__ if k in exp})
    verdict = judge(exp_obj, control=[5, 5, 6, 5], trial=[3, 3, 2, 3],
                    guardrail_control=[18, 18, 19, 18], guardrail_trial=[19, 19, 18, 19])
    exp["results"] = {"control": [5, 5, 6, 5], "trial": [3, 3, 2, 3],
                      "guardrail_control": [18, 18, 19, 18], "guardrail_trial": [19, 19, 18, 19]}
    exp["verdict"] = verdict
    print(f"\nSimulated ABBA data -> Verdict: {verdict['decision']}")
    print(verdict["reason"])
    print("\n" + evidence_card(exp))
    return 0


def cmd_diagnose(args) -> int:
    intake = Intake(stroke=args.stroke, level=args.level, complaint=args.complaint, pain=args.pain)
    result = run_intake(intake)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(result["safety"]["message"])
    if result["experiment"]:
        exp = result["experiment"]
        print(f"\nTop match: {exp['title']}")
        print(f"Mechanism: {exp['mechanism']}")
        print("\nSelf-checks:")
        for c in exp["self_checks"]:
            print(f"  - {c}")
        print(f"\nHypothesis: {exp['hypothesis']}")
        print(f"Intervention: {exp['intervention']}")
        print(f"Criterion: {exp['success_criterion']}")
        if args.save:
            print(f"\nSaved to ledger: {save_experiment(exp)}")
    return 0


def cmd_judge(args) -> int:
    fault = next((f for f in FAULTS if f["id"] == args.fault), None)
    if fault is None:
        print(f"Unknown fault id. Known: {', '.join(f['id'] for f in FAULTS)}", file=sys.stderr)
        return 2
    intake = Intake(stroke=fault["stroke"] if fault["stroke"] != "any" else "freestyle",
                    complaint=args.complaint or fault["title"])
    exp = design_experiment(intake, fault)
    verdict = judge(exp, _floats(args.control), _floats(args.trial),
                    _floats(args.guardrail_control), _floats(args.guardrail_trial))
    from dataclasses import asdict
    exp_dict = asdict(exp)
    exp_dict["results"] = {"control": _floats(args.control), "trial": _floats(args.trial),
                           "guardrail_control": _floats(args.guardrail_control),
                           "guardrail_trial": _floats(args.guardrail_trial)}
    exp_dict["verdict"] = verdict
    print(f"Verdict: {verdict['decision']}\n{verdict['reason']}")
    if verdict["stats"]:
        print(json.dumps(verdict["stats"], indent=2))
    if args.save:
        print(f"Saved to ledger: {save_experiment(exp_dict)}")
    if args.card:
        print("\n" + evidence_card(exp_dict))
    return 0


def cmd_serve(args) -> int:
    from .server import serve
    serve(port=args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="lanelab", description="LaneLab — autoresearch for your stroke")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("demo", help="run the full loop on a sample swimmer").set_defaults(fn=cmd_demo)

    p = sub.add_parser("diagnose", help="safety gate + fault match + experiment design")
    p.add_argument("--stroke", default="freestyle",
                   choices=["freestyle", "breaststroke", "backstroke", "butterfly"])
    p.add_argument("--level", default="intermediate")
    p.add_argument("--complaint", required=True)
    p.add_argument("--pain", type=float, default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--save", action="store_true")
    p.set_defaults(fn=cmd_diagnose)

    p = sub.add_parser("judge", help="verdict on ABBA data for a fault pattern")
    p.add_argument("--fault", required=True)
    p.add_argument("--complaint", default=None)
    p.add_argument("--control", required=True, help="comma-separated A values")
    p.add_argument("--trial", required=True, help="comma-separated B values")
    p.add_argument("--guardrail-control", default=None)
    p.add_argument("--guardrail-trial", default=None)
    p.add_argument("--save", action="store_true")
    p.add_argument("--card", action="store_true", help="print Markdown evidence card")
    p.set_defaults(fn=cmd_judge)

    p = sub.add_parser("serve", help="local web UI")
    p.add_argument("--port", type=int, default=8765)
    p.set_defaults(fn=cmd_serve)

    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
