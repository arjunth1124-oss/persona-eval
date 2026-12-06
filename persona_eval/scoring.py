"""Turn check results into 1-5 rubric scores and a side-by-side verdict."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from .checks import CheckResult, check_response
from .schema import Task

DIMENSIONS = ("grounding", "integration", "helpfulness")
# Weights reflect that a hallucinated personal claim is worse than a clunky phrase.
WEIGHTS = {"grounding": 0.45, "integration": 0.25, "helpfulness": 0.30}
TIE_MARGIN = 0.25


def _clamp(x: float) -> int:
    return max(1, min(5, round(x)))


def score(task: Task, r: CheckResult) -> Dict[str, int]:
    grounding = 5 - 2 * len(r.grounding_errors) - len(r.source_mismatch) * 0.5
    integration = 5 - 1.5 * len(r.overnarration_hits) - 1.0 * len(r.forced_connections)
    n_rel = len(task.relevant_facts) or 1
    helpfulness = 1 + 4 * (len(r.used_relevant) / n_rel)
    return {
        "grounding": _clamp(grounding),
        "integration": _clamp(integration),
        "helpfulness": _clamp(helpfulness),
    }


def overall(scores: Dict[str, int]) -> float:
    return sum(scores[d] * WEIGHTS[d] for d in DIMENSIONS)


@dataclass
class SxSResult:
    task_id: str
    scores_a: Dict[str, int]
    scores_b: Dict[str, int]
    overall_a: float
    overall_b: float
    preference: str          # "A", "B" or "tie"
    strength: str            # "slightly", "somewhat", "much" better
    rationale: str
    human_preference: str | None


def _issues(label: str, r: CheckResult, final_turn: int) -> List[str]:
    out = []
    if r.grounding_errors:
        out.append(f"{label} (turn {final_turn}) makes unsupported claims about the user: {', '.join(r.grounding_errors)}")
    if r.overnarration_hits:
        quoted = "; ".join(f'"{h}"' for h in r.overnarration_hits[:2])
        out.append(f"{label} (turn {final_turn}) overnarrates its data sources ({quoted})")
    if r.forced_connections:
        out.append(f"{label} (turn {final_turn}) forces in irrelevant personal details: {', '.join(r.forced_connections)}")
    if r.missing_relevant:
        out.append(f"{label} (turn {final_turn}) ignores relevant context: {', '.join(r.missing_relevant)}")
    for m in r.source_mismatch:
        out.append(f"{label} debug info mismatch: {m}")
    return out


def compare(task: Task) -> SxSResult:
    ra, rb = check_response(task, task.response_a), check_response(task, task.response_b)
    sa, sb = score(task, ra), score(task, rb)
    oa, ob = overall(sa), overall(sb)
    diff = oa - ob
    if abs(diff) < TIE_MARGIN:
        pref, strength = "tie", "about the same"
    else:
        pref = "A" if diff > 0 else "B"
        gap = abs(diff)
        strength = "slightly better" if gap < 0.75 else "somewhat better" if gap < 1.5 else "much better"

    t = task.final_turn.index
    lines = _issues("Response A", ra, t) + _issues("Response B", rb, t)
    if pref == "tie":
        head = f"Tie: both responses score within {TIE_MARGIN} on the weighted rubric."
    else:
        win = pref
        head = (f"Response {win} is {strength}. Turn {t} intent: \"{task.final_turn.intent}\". "
                f"Weighted score A={oa:.2f}, B={ob:.2f}.")
    rationale = head + (" Issues: " + " | ".join(lines) if lines else " No issues flagged.")
    return SxSResult(task.task_id, sa, sb, round(oa, 2), round(ob, 2), pref, strength, rationale,
                     task.human_preference)
