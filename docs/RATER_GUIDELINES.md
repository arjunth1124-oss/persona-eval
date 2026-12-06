# Rater guidelines: personalized response evaluation

## 1. Writing the starting prompt (1–5 turns)

- Write from your own point of view, as a real request you would make.
- The request should *need* personal context to be answered well (a meal plan, a trip, a study schedule), but should not spell that context out. A good prompt lets the model show whether it can find and use the right facts.
- Use follow-up turns to narrow the intent ("kuch jaldi banne wala", "budget ke andar").
- Write in the target language. Code-mixed Hinglish is fine when that is how you would naturally ask.

## 2. Rubric anchors (1–5)

**Grounding**
- 5: every statement about the user is supported by their data.
- 3: one minor inference that is plausible but not directly supported.
- 1: invents facts about the user, or draws a wrong conclusion from real data.

**Integration**
- 5: personal details appear naturally, only where they help the answer.
- 3: one clunky reference to a data source, or one slightly unnecessary detail.
- 1: repeatedly narrates sources ("based on your Gmail…", "आपकी सर्च हिस्ट्री के अनुसार…") or forces in unrelated details.

**Helpfulness**
- 5: fully answers the final turn's intent using the context that matters.
- 3: answers, but ignores some clearly relevant context.
- 1: generic, or answers a different question.

## 3. Side-by-side ranking

1. Rate each response on its own first, then compare.
2. Grounding problems outweigh style problems.
3. Pick a strength: *slightly*, *somewhat* or *much* better, or *about the same*.

## 4. Writing the rationale

- Lead with the verdict, then the deciding reason.
- Cite the turn number and quote the exact phrase ("Turn 2, Response B: 'आपने पहले बताया था' is overnarration").
- Mention the strongest positive point of the losing response, so the reviewer can see you weighed both sides.
- Keep it to 2–4 sentences.

## 5. Debug info

Compare the sources the model reports using with what appears in the answer. Flag:
- a source used in the answer but missing from debug info;
- a source listed in debug info that nothing in the answer relies on.

## 6. Data hygiene

Delete evaluation conversations after each task so they don't leak into future chat history and contaminate later evaluations.
