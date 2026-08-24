# Tutorial — the project scaffold

Run Extractum **once on a specific project**. The deliverable is a briefing
an agent can build from: every explanation those files already contain,
enriched by a second pass over the same tree. It is not a retriever to query
again, and it does not invent context from outside the repo.

```powershell
extractum graph . --viz
```

Then load, in this order:

1. **`.extractum/context_map.md`** — the briefing (`## this project`, then architecture, blast radius, symbols, entries, tests)
2. **`.extractum/context.md`** — cite an id when the map points at it
3. **`.extractum/model.json`** — the full structural model (every import, symbol, call)

PageIndex and RAG still run. They feed the scaffold. They are not what you start from.
Deeper than the map: MCP `rlm_get` / `extractum repl` — do not paste `context.md`.

## What one run recovers

| Layer | What the agent gets |
| --- | --- |
| Briefing | what this project says it is, cited to its own pages |
| Inventory | every file, including opaque ones |
| Content | pages, ranked by salience — not first-eight slices |
| Structure | `file → imports → file`, `file → defines → symbol` |
| Behavior | `symbol → calls → symbol`, `test → tests → subject` |
| Contracts | console scripts, env keys, declared vs imported deps |
| Architecture | packages, hubs, leaves, cycles |
| Predict | if this hub changes, these files move |
| Temporal | files in recent commits (counts, not reasons) |
| Visual | per-asset scaffold at `.extractum/visual/<asset>/context_map.md` |

## Prediction

Prediction is the reverse of the import graph. If `pkg/b.py` is imported by
`pkg/a.py` and `tests/test_b.py`, changing `b.py` is predicted to move those
two files. That is a graph fact. It is not a claim about *why* they will move,
and it is not points-to or CHA. Unresolved calls stay `insufficient`.

```text
## predict (if this file changes, these files move)
- `pkg/b.py` → `pkg/a.py`, `tests/test_b.py`
```

## Honesty

| Fact | Degree | Caveat |
| --- | --- | --- |
| `import pkg.b` | observed | the statement is in the file |
| resolved to `pkg/b.py` | derived | resolution is a rule, not a runtime guarantee |
| `def useful` | observed | the name exists; the purpose is not established |
| `useful()` call | derived | no getattr, no computed names |
| test imports subject | derived | subject coverage, not line coverage |
| commit message | insufficient | a subject is not a reason |
| file in 4 of last 80 commits | observed | a count is not a motive |

## Traversals

```text
file:pkg/a.py  → imports  → file:pkg/b.py
file:pkg/b.py  → defines  → symbol:pkg/b.py:useful
symbol:pkg/a.py:run → calls → symbol:pkg/b.py:useful
entry:demo     → enters_at → symbol:pkg/a.py:run
tests/test_b.py → tests → file:pkg/b.py
```

Ids stay addresses. `symbol:pkg/b.py:useful` is a path and a name — open the file.

## Verify locally

```powershell
pytest tests/test_model.py -q
```

`## predict` is the same fact MCP `rlm_predict` / REPL `predict(path)` return.
