# PersonaEval

A side-by-side (SxS) evaluation toolkit for **personalized LLM responses**, with a focus on **Hindi, Hinglish (code-mixed) and English** conversations.

When an assistant personalizes answers using a user's past chats, mail, search and video history, three things go wrong most often:

| Dimension | What a rater checks | Typical failure |
|---|---|---|
| **Grounding** | Every claim about the user is backed by real user data | Hallucinated facts ("your wife likes lake views") or flawed inferences |
| **Integration** | Personal data is woven in naturally and only when relevant | *Overnarrating* ("Based on your search history I can see…") and *forced connections* (bringing up a hobby in a meal plan) |
| **Helpfulness** | The answer uses the context that matters for the user's intent | Generic answers that ignore relevant context |

PersonaEval encodes these checks as a first-pass triage tool. It scores each response 1–5 on all three dimensions, picks a SxS winner with a strength (slightly / somewhat / much better), drafts a rationale that **references specific turn numbers**, verifies the model's **debug info** (which data sources it says it used) against what actually appears in the answer, and measures **agreement with human raters** (percent agreement and Cohen's kappa).

It is designed to speed up and standardize human evaluation, not to replace the rater's judgment: the rater checks every flag and the rationale before submitting.

## Quick start

```bash
pip install pytest            # only needed for tests
python data/build_samples.py  # regenerate the sample dataset
python -m persona_eval data/sample_tasks.jsonl -o reports/sample_report.md
python -m pytest -q
```

Sample output: [`reports/sample_report.md`](reports/sample_report.md)

```
| Task   | Lang | A (G/I/H) | B (G/I/H) | Tool | Human |
| hi-001 | hi   | 5/5/5     | 5/1/5     | A    | A     |
| hi-002 | hi   | 5/5/5     | 2/5/1     | A    | A     |
...
- hi-001: Response A is somewhat better. Turn 2 intent: "quick dinners that fit study time".
  Issues: Response B (turn 2) overnarrates its data sources ("आपकी सर्च हिस्ट्री"; "आपने बताया था")
  | Response B (turn 2) forces in irrelevant personal details: city, hobby
```

## How it works

```
persona_eval/
  schema.py     Task, Turn, Response, PersonaFact (+ validation: 1-5 turns, ordered turn numbers)
  io.py         JSONL loader with line-numbered errors
  checks.py     grounding, overnarration (EN / Devanagari Hindi / Hinglish patterns),
                forced connections, relevant-context coverage, debug-info verification
  scoring.py    1-5 rubric scores, weighted overall, SxS verdict + rationale with turn numbers
  agreement.py  percent agreement and Cohen's kappa
  cli.py        Markdown report generator
```

**Weights.** Grounding 0.45, Helpfulness 0.30, Integration 0.25: a false claim about the user is a worse failure than clunky phrasing. Responses within 0.25 of each other are a tie.

## Data format

One JSON object per line. Personas are entirely fictional.

```json
{
  "task_id": "hi-001",
  "language": "hi",
  "persona": {"diet": {"value": "vegetarian", "source": "chat_history", "aliases": ["शाकाहारी"]}},
  "turns": [{"index": 1, "user": "मुझे इस हफ्ते के लिए डिनर प्लान चाहिए।", "intent": "weekly dinner plan"}],
  "response_a": {"text": "...", "claimed_facts": ["diet"], "debug_sources": ["chat_history"]},
  "response_b": {"text": "...", "claimed_facts": [], "debug_sources": []},
  "relevant_facts": ["diet"],
  "human_preference": "A"
}
```

## Rater guidelines

See [`docs/RATER_GUIDELINES.md`](docs/RATER_GUIDELINES.md) for the rubric anchors, how to write multi-turn personal prompts, and how to write defensible SxS rationales.

## Limitations

- The sample set is 8 hand-written tasks, so the 100% tool/human agreement on it shows the checks work as designed, not how they generalize.
- Fact matching is string-based (with Hindi/English aliases); paraphrased claims need the `claimed_facts` field.
- Overnarration patterns are a curated list and will miss new phrasings, which is why a human reviews every flag.

## License

MIT
