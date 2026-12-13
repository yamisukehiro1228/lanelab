import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lanelab.engine import Intake, design_experiment, judge, match_faults, run_intake, safety_gate
from lanelab.knowledge import FAULTS
from lanelab.ledger import evidence_card


def fault(fid):
    return next(f for f in FAULTS if f["id"] == fid)


def test_safety_gate_stops_red_flags():
    gate = safety_gate(Intake(complaint="shoulder pain with numbness in my hand"))
    assert gate["status"] == "stop"
    gate = safety_gate(Intake(complaint="left shoulder aches", pain=8))
    assert gate["status"] == "stop"
    gate = safety_gate(Intake(complaint="左肩疼，还有麻木"))
    assert gate["status"] == "stop"


def test_safety_gate_clears_normal_complaint():
    assert safety_gate(Intake(complaint="legs sink when I swim freestyle", pain=2))["status"] == "clear"


def test_match_unilateral_breathing():
    top = match_faults(Intake(stroke="freestyle",
                              complaint="I can only breathe to the right, left shoulder aches", pain=4))[0]
    assert top["id"] == "free-unilateral-breathing-shoulder"


def test_match_breaststroke_chinese():
    top = match_faults(Intake(stroke="breaststroke", complaint="蛙泳收腿膝盖太宽，越蹬越慢"))[0]
    assert top["id"] == "breast-wide-recovery-kick"


def test_experiment_is_single_variable_and_preregistered():
    exp = design_experiment(Intake(complaint="x"), fault("free-sinking-legs"))
    assert "exactly one variable" in exp.hypothesis
    assert "ABBA" in " ".join(exp.protocol)
    assert exp.success_criterion  # written before any data exists


def test_judge_keep():
    exp = design_experiment(Intake(complaint="x"), fault("free-unilateral-breathing-shoulder"))
    v = judge(exp, [5, 5, 6, 5], [3, 3, 2, 3], [18, 18, 19, 18], [19, 19, 18, 19])
    assert v["decision"] == "KEEP"


def test_judge_revert_no_improvement():
    exp = design_experiment(Intake(complaint="x"), fault("free-sinking-legs"))
    v = judge(exp, [20, 20, 21, 20], [21, 20, 21, 21], [2, 2, 2, 2], [2, 2, 2, 2])
    assert v["decision"] == "REVERT"


def test_judge_guardrail_veto():
    # Faster (fewer strokes) but pain guardrail explodes -> REVERT.
    exp = design_experiment(Intake(complaint="x"), fault("free-slipping-catch"))
    v = judge(exp, [22, 22, 23, 22], [18, 18, 19, 18], [2, 2, 3, 2], [6, 6, 7, 6])
    # guardrail for slipping-catch is time; use pain-guardrail fault instead:
    exp2 = design_experiment(Intake(complaint="x"), fault("free-sinking-legs"))
    v2 = judge(exp2, [22, 22, 23, 22], [18, 18, 19, 18], [2, 2, 3, 2], [6, 6, 7, 6])
    assert v2["decision"] == "REVERT"
    assert "Guardrail veto" in v2["reason"]


def test_judge_inconclusive_small_sample_and_weak_effect():
    exp = design_experiment(Intake(complaint="x"), fault("free-sinking-legs"))
    assert judge(exp, [20, 21], [18, 18])["decision"] == "INCONCLUSIVE"
    v = judge(exp, [20, 20, 20, 20], [19.5, 19.5, 19.5, 19.5], [2, 2, 2, 2], [2, 2, 2, 2])
    assert v["decision"] == "INCONCLUSIVE"  # below pre-registered threshold


def test_full_pipeline_and_evidence_card():
    result = run_intake(Intake(stroke="freestyle", complaint="out of breath, gasping after 50m"))
    assert result["experiment"] is not None
    card = evidence_card(result["experiment"])
    assert "Evidence Card" in card and "Hypothesis" in card


def test_pipeline_stops_on_red_flag():
    result = run_intake(Intake(complaint="chest pain when I swim"))
    assert result["experiment"] is None
    assert result["safety"]["status"] == "stop"
