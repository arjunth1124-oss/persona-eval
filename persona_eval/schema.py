"""Data model for personalization evaluation tasks.

A task is one multi-turn conversation (1-5 user turns) written from a
persona's point of view, plus two candidate model responses (A and B) for
the final turn. The persona holds the "ground truth" facts a personalized
assistant is allowed to use, each tagged with the data source it came from
(past chats, mail, search, video history).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

SOURCES = ("chat_history", "mail", "search", "video")


@dataclass(frozen=True)
class PersonaFact:
    key: str          # short id, e.g. "diet"
    value: str        # canonical value, e.g. "vegetarian"
    source: str       # one of SOURCES
    aliases: tuple = ()  # other surface forms (Hindi / English / transliterated)

    def __post_init__(self):
        if self.source not in SOURCES:
            raise ValueError(f"unknown source {self.source!r} for fact {self.key!r}")

    def surface_forms(self) -> List[str]:
        return [self.value, *self.aliases]


@dataclass
class Turn:
    index: int        # 1-based user turn number
    user: str
    intent: str       # what the user actually wants from this turn


@dataclass
class Response:
    text: str
    claimed_facts: List[str] = field(default_factory=list)  # fact keys the response asserts about the user
    debug_sources: List[str] = field(default_factory=list)  # sources the model reports having used


@dataclass
class Task:
    task_id: str
    language: str                  # "hi", "en", "hi-en" (code-mixed)
    persona: Dict[str, PersonaFact]
    turns: List[Turn]
    response_a: Response
    response_b: Response
    relevant_facts: List[str]      # facts a good answer *should* use for the final turn
    human_preference: Optional[str] = None  # "A", "B" or "tie" from a human rater

    @property
    def final_turn(self) -> Turn:
        return self.turns[-1]

    def validate(self) -> None:
        if not 1 <= len(self.turns) <= 5:
            raise ValueError(f"{self.task_id}: conversations must have 1-5 user turns")
        for i, t in enumerate(self.turns, start=1):
            if t.index != i:
                raise ValueError(f"{self.task_id}: turn numbers must be 1..n in order")
        for key in self.relevant_facts:
            if key not in self.persona:
                raise ValueError(f"{self.task_id}: relevant fact {key!r} not in persona")
        if self.human_preference not in (None, "A", "B", "tie"):
            raise ValueError(f"{self.task_id}: bad human_preference {self.human_preference!r}")
