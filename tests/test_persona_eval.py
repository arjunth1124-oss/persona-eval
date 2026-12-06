import json
from pathlib import Path

import pytest

from persona_eval import check_response, cohens_kappa, compare, find_overnarration, percent_agreement
from persona_eval.cli import build_report
from persona_eval.io import load_tasks, task_from_dict

DATA = Path(__file__).resolve().parents[1] / "data" / "sample_tasks.jsonl"


@pytest.fixture(scope="module")
def tasks():
    return {t.task_id: t for t in load_tasks(DATA)}


def test_loads_all_samples(tasks):
    assert len(tasks) == 8


@pytest.mark.parametrize("text", [
    "Based on your search history I can see you like GATE",
    "आपकी सर्च हिस्ट्री के अनुसार आप GATE दे रहे हैं",
    "Aapki YouTube history ke hisaab se aapko ghazal pasand hai",
    "according to your Gmail, your trip is next week",
])
def test_overnarration_detected(text):
    assert find_overnarration(text)


def test_natural_text_not_flagged():
    assert find_overnarration("Here is a 4-week GATE timetable with Sunday revision.") == []


def test_hallucinated_fact_is_grounding_error(tasks):
    t = tasks["hi-002"]
    r = check_response(t, t.response_b)
    assert r.grounding_errors == ["spouse_pref"]


def test_forced_connection_flagged(tasks):
    t = tasks["hi-001"]
    r = check_response(t, t.response_b)
    assert set(r.forced_connections) == {"city", "hobby"}
    assert r.overnarration_hits


def test_debug_info_mismatch(tasks):
    t = tasks["en-008"]
    r = check_response(t, t.response_a)
    assert any("search" in m for m in r.source_mismatch)


def test_sxs_prefers_grounded_natural_answer(tasks):
    res = compare(tasks["hi-001"])
    assert res.preference == "A"
    assert "turn 2" in res.rationale


def test_tie_when_equivalent(tasks):
    assert compare(tasks["hi-007"]).preference == "tie"


def test_agreement_with_humans_is_high(tasks):
    results = [compare(t) for t in tasks.values()]
    tool = [r.preference for r in results]
    human = [r.human_preference for r in results]
    assert percent_agreement(tool, human) >= 0.75


def test_kappa_perfect_and_chance():
    assert cohens_kappa(list("ABAB"), list("ABAB")) == pytest.approx(1.0)
    assert cohens_kappa(list("AABB"), list("ABAB")) == pytest.approx(0.0)


def test_rejects_bad_turn_order():
    d = json.loads(DATA.read_text(encoding="utf-8").splitlines()[0])
    d["turns"][0]["index"] = 2
    with pytest.raises(ValueError):
        task_from_dict(d)


def test_report_renders():
    md = build_report(str(DATA))
    assert "Cohen's kappa" in md and "hi-001" in md
