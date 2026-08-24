# Examples

Five small trees. One run each. The map is a **briefing for that project** —
explanations cited from its own files, plus the gaps it does not fill.
Walkthrough: [`docs/examples.md`](../docs/examples.md).

| Folder | Kind | What the map is for |
| --- | --- | --- |
| [`auth-service`](auth-service/) | Python package | imports, symbols, entries, `## predict` |
| [`sales-dataset`](sales-dataset/) | CSV + parquet + notebook | readable tables vs opaque columnar files |
| [`lab-bench`](lab-bench/) | generated stills (+ clip) | per-image visual scaffold |
| [`mixed-atlas`](mixed-atlas/) | code + csv + image + zip | coverage: readable and opaque together |
| [`brca-panel`](brca-panel/) | FASTA + variant table | overview, semantics, associations, causal |

```powershell
pip install -e ".[dev,video]"
$env:EXTRACTUM_SKIP_HF = "1"
$env:EXTRACTUM_DISABLE_WEB = "1"
python examples/run_all.py
```

Then open `examples/snapshots/<name>/context_map.md`. Live artifacts stay in
each tree's `.extractum/` (gitignored). `snapshots/` is the committed copy.
`brca-panel` uses recorded web responses in `examples/fixtures/brca-panel/`
(outside the project tree) so the peripheral section is reproducible offline.

Do not start from `search` / `rag`. Load the map first.
