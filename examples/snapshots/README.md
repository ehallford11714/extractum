# Snapshots

Committed copies of what `python examples/run_all.py` writes. Live output
stays in each example's `.extractum/` (gitignored).

Regenerate after editing a fixture:

```powershell
$env:EXTRACTUM_SKIP_HF = "1"
$env:EXTRACTUM_DISABLE_WEB = "1"
python examples/run_all.py
```

Start each snapshot at `## this project`. Do not paste `context.md`; query with
`extractum repl` or MCP `rlm_window`.
