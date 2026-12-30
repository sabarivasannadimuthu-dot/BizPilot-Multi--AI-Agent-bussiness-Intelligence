# Evaluation report

Deterministic: business, guardrails, hit rate, MRR, routing. LLM-judged: faithfulness (gpt-4.1-mini judging itself, so treat with caution; costs API tokens). Small test sets.

```json
{
  "business": {
    "accuracy": 1.0,
    "cases": 5.0
  },
  "guardrails": {
    "accuracy": 1.0,
    "precision": 1.0,
    "detection_rate": 1.0,
    "f1": 1.0,
    "false_positive_rate": 0.0,
    "cases": 15.0
  },
  "rag": {
    "status": "not run: no API key"
  },
  "agents": {
    "status": "not run: no API key"
  }
}
```
