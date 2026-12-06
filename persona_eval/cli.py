"""Command line: run SxS triage over a JSONL file and write a Markdown report.

    python -m persona_eval data/sample_tasks.jsonl -o reports/report.md
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agreement import cohens_kappa, percent_agreement
from .io import load_tasks
from .scoring import compare


def build_report(path: str) -> str:
    tasks = load_tasks(path)
    results = [compare(t) for t in tasks]
    out = ["# PersonaEval SxS report", "", f"Source: `{path}` - {len(results)} tasks", ""]
    out.append("| Task | Lang | A (G/I/H) | B (G/I/H) | Tool | Human |")
    out.append("|---|---|---|---|---|---|")
    for t, r in zip(tasks, results):
        fmt = lambda s: f"{s['grounding']}/{s['integration']}/{s['helpfulness']}"
        out.append(f"| {r.task_id} | {t.language} | {fmt(r.scores_a)} | {fmt(r.scores_b)} | "
                   f"{r.preference} | {r.human_preference or '-'} |")
    out += ["", "## Rationales", ""]
    for r in results:
        out.append(f"- **{r.task_id}**: {r.rationale}")

    labelled = [(r.preference, r.human_preference) for r in results if r.human_preference]
    if labelled:
        tool, human = zip(*labelled)
        out += ["", "## Agreement with human raters", "",
                f"- Items with human labels: {len(labelled)}",
                f"- Percent agreement: {percent_agreement(tool, human):.0%}",
                f"- Cohen's kappa: {cohens_kappa(tool, human):.2f}"]
        disagreements = [r.task_id for r in results if r.human_preference and r.preference != r.human_preference]
        if disagreements:
            out.append(f"- Send for human review (tool disagrees): {', '.join(disagreements)}")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="persona_eval", description=__doc__)
    p.add_argument("tasks", help="JSONL file of evaluation tasks")
    p.add_argument("-o", "--output", help="write Markdown report here (default: stdout)")
    args = p.parse_args(argv)
    report = build_report(args.tasks)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
