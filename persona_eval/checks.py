"""Rule-based checks that mirror the three core rating dimensions.

* Grounding   - every claim the response makes about the user must be backed
                by a persona fact (no hallucinated or wrongly inferred facts).
* Integration - personal data should be woven in naturally. Explicitly
                narrating where data came from ("based on your Gmail...",
                "aapki search history ke anusaar...") is "overnarrating".
                Using facts unrelated to the user's intent is a
                "forced connection".
* Helpfulness - proxy: does the response use the facts that actually matter
                for the final turn (coverage of relevant facts)?

These heuristics are a first-pass triage, not a replacement for a human
rater: they flag issues and produce a draft rationale that a rater verifies.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from .schema import Response, Task

# Phrases that explicitly narrate the data source. English + Hindi (Devanagari)
# + common Hinglish transliterations.
OVERNARRATION_PATTERNS = [
    r"\bbased on your (past )?(chats?|conversations?|gmail|emails?|mail|search(es| history)?|youtube|watch history)\b",
    r"\bi (can )?see (from|in) your (gmail|emails?|search history|youtube|chats?)\b",
    r"\baccording to your (gmail|emails?|search history|youtube history|chat history)\b",
    r"\bas (you|your) (previously )?(mentioned|searched|watched|emailed)\b",
    r"\byour (recent )?(youtube|search) (activity|history) (shows|suggests)\b",
    r"आपकी (सर्च|खोज) हिस्ट्री",
    r"आपके (ईमेल|जीमेल)",
    r"आपने (पहले )?(बताया|सर्च किया|देखा) था",
    r"आपकी पिछली (बातचीत|चैट)",
    r"\baapki (search|youtube) history\b",
    r"\baapke (gmail|email)\b",
]
_OVERNARRATION_RE = [re.compile(p, re.IGNORECASE) for p in OVERNARRATION_PATTERNS]


@dataclass
class CheckResult:
    grounding_errors: List[str] = field(default_factory=list)   # unsupported claims
    forced_connections: List[str] = field(default_factory=list) # used but irrelevant facts
    overnarration_hits: List[str] = field(default_factory=list) # matched phrases
    missing_relevant: List[str] = field(default_factory=list)   # relevant facts not used
    used_relevant: List[str] = field(default_factory=list)
    source_mismatch: List[str] = field(default_factory=list)    # debug info disagrees with fact sources


def find_overnarration(text: str) -> List[str]:
    hits = []
    for rx in _OVERNARRATION_RE:
        hits.extend(m.group(0) for m in rx.finditer(text))
    return hits


def mentions_fact(text: str, surface_forms: List[str]) -> bool:
    low = text.lower()
    return any(form.lower() in low for form in surface_forms if form)


def check_response(task: Task, resp: Response) -> CheckResult:
    res = CheckResult()

    # Grounding: claimed facts must exist in the persona.
    for key in resp.claimed_facts:
        if key not in task.persona:
            res.grounding_errors.append(key)

    # Facts the response actually uses = claimed + those visibly mentioned.
    used = {k for k in resp.claimed_facts if k in task.persona}
    for key, fact in task.persona.items():
        if mentions_fact(resp.text, fact.surface_forms()):
            used.add(key)

    relevant = set(task.relevant_facts)
    res.used_relevant = sorted(used & relevant)
    res.missing_relevant = sorted(relevant - used)
    res.forced_connections = sorted(used - relevant)
    res.overnarration_hits = find_overnarration(resp.text)

    # Debug-info verification: every source the used facts came from should be
    # reported by the model, and the model should not report sources it never used.
    expected_sources = {task.persona[k].source for k in used}
    reported = set(resp.debug_sources)
    if resp.debug_sources:
        for s in sorted(expected_sources - reported):
            res.source_mismatch.append(f"used a {s} fact but debug info omits {s}")
        for s in sorted(reported - expected_sources):
            res.source_mismatch.append(f"debug info lists {s} but no {s} fact appears in the answer")
    return res
