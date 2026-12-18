# Al-Muhaqqiq | المحقق
A detective game where you question suspects to find the truth.

Status: learning project, text version in Python.
Next: AI suspects using an LLM.

Run: `python game.py`

## Retrieval comparison (5 test questions)
| Search | Correct facts | Wrong extras |
|---|---|---|
| Keywords | 4/5 | 2 |
| Embeddings | 3/5 | 1 |
| Hybrid (used) | 5/5 | 3 |

Small test; with more facts the gap would likely change.

Model test: gemini-3.6-flash took 245s per answer, flash-lite 6.3s. Using flash-lite.