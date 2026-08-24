# Recursive Language Models in Extractum

Stuffing `context.md` into a larger window hits a physical limit (context rot).
Extractum treats the project as a **Recursive Language Model** (Zhang, Kraska,
Khattab, arXiv:2512.24601): the prompt is a variable in a REPL, the root model
holds a small window, and sub-calls run over programmatic slices.

The **context map remains the briefing.** The REPL is how you go deeper.

## Algorithm 1 (what the root sees)

1. Load P into the REPL (pages joined as a string). Never copy P into hist.
2. Give the root **metadata**: length, a short prefix, how to slice, the map.
3. The root writes Python. Intermediate values stay as variables.
4. Only **metadata about stdout** (prefix + length) re-enters the window.
5. `FINAL` / `FINAL_VAR` bind the answer in the REPL (unbounded output).

Depth defaults to **1** (sub-calls are LMs, not nested RLMs). Depth 2
overthinks (arXiv:2603.02615).

```text
hits = grep('BRCA1')
row  = get(hits[0]['id'])
chunks = chunks(8000)
answers = llm_query_batched(["Extract names. Here is the chunk: " + c for c in chunks[:8]])
FINAL_VAR('answers')
```

## Three 2026 layers

### 1. Payload flip

MCP fetches and PageIndex pages live as `P` / `MCP` in the REPL. `rlm_ingest`
archives the body off the window and returns a handle. Regex and slices run
in Python (`re.findall`, `MCP[:4000]`).

### 2. VISTA proprioception (Xu, Li, Zhang, arXiv:2606.30005)

Blind truncation destroys causal logic. The agent gets a **dashboard**:
per-block tokens, recency, access counts, remaining budget. It **archives**
bulky stdout as exact files under `.extractum/repl/archive/` and **recovers**
byte-for-byte. Archiving is not summarization. CWL eviction remains the
LLM-free overflow guard when the agent does not archive in time.

### 3. Local-to-cloud child routing

`rlm_query` is depth-1. Default child is **extractive** (quoted sentences,
no invention). Set `EXTRACTUM_RLM_SUBLM=1` to farm slices to a local Qwen
on this machine. Cloud models, if enabled, see **quotes**, never P.

## Decocted experience (arXiv:2604.04373)

Empty greps, truncation, and NameErrors become ~50-token lessons. Memory is
capped (sweet spot); retrieval prefers relevance then diversity. The log is
not re-fed.

## CodeEvolve

`provenance(id, codeevolve=True)` / MCP `rlm_provenance` may attach
git-derived nodes when CodeEvolve is installed (`pip install extractum[graph]`).
Those nodes are **degree 1 derived**. They do not establish why a line exists.

## Latency

| Path | Typical | Notes |
| --- | --- | --- |
| Load `.extractum` | ms | Disk |
| `grep` / `get` / `peek` | ms | Local Python |
| VISTA archive/recover | ms | Exact files |
| CWL eviction | µs | LLM-free |
| `rlm_query` default | ms | Quotes |
| Local child SLM | seconds | Opt-in |
| Re-run `graph` | seconds | Only when the tree changed |
| Stuff `context.md` | TTFT × \|net\| | Avoided |

`extractum repl . --latency` prints this tree's numbers.

MCP tool loop: [MCP.md](MCP.md).
