"""Load evaluation tasks from JSONL."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator, List

from .schema import PersonaFact, Response, Task, Turn


def task_from_dict(d: dict) -> Task:
    persona = {
        k: PersonaFact(key=k, value=v["value"], source=v["source"], aliases=tuple(v.get("aliases", [])))
        for k, v in d["persona"].items()
    }
    turns = [Turn(index=t["index"], user=t["user"], intent=t["intent"]) for t in d["turns"]]
    task = Task(
        task_id=d["task_id"],
        language=d["language"],
        persona=persona,
        turns=turns,
        response_a=Response(**d["response_a"]),
        response_b=Response(**d["response_b"]),
        relevant_facts=d["relevant_facts"],
        human_preference=d.get("human_preference"),
    )
    task.validate()
    return task


def iter_tasks(path: str | Path) -> Iterator[Task]:
    with open(path, encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield task_from_dict(json.loads(line))
            except (KeyError, ValueError, TypeError) as exc:
                raise ValueError(f"{path}:{line_no}: {exc}") from exc


def load_tasks(path: str | Path) -> List[Task]:
    return list(iter_tasks(path))
