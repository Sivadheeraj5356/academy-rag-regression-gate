# Learning RAG regression gate

A small, offline Python prototype for Agentic Academy Labs' AI / ML internship. It turns learning-assistant fixtures into repeatable regression checks, matching the role's focus on grounded responses and quality, latency and cost measurements.

No company data, live models, paid APIs or external services are used. All cases are synthetic. This is an application proof project, not an integration or a claim about Agentic Academy's production systems.

## Run

Python 3.10 or later, standard library only:

```sh
python rag_gate.py
python rag_gate.py --test
```

The demo prints JSON with pass/fail, reasons and per-topic pass rates. Tests cover supported answers, missing citations, unknown sources, incorrect facts, budget breaches, empty runs, duplicate case IDs and invalid numeric inputs.

## What it checks

- Required facts appear in a fixture answer.
- Citations name a retrieved source, and each citation supports a required fact.
- Latency and cost stay within per-case budgets.
- Each topic is reported separately, so a strong topic cannot hide another topic's failures.

These are deterministic fixture checks, not semantic entailment, model-judge calibration or a substitute for human review. Real evaluation needs representative held-out questions, human labels and paraphrase-aware scoring. String checks can reject valid paraphrases or accept a fact inside misleading prose. There is no measured production quality claim.
