# Ingestion atlas

A mixed tree: a small ingest script, a metrics CSV, a packing-station photo,
and a release zip. Extractum's coverage section is the point — readable files
and opaque ones are both counted.

![the warehouse packing station used as the ingest fixture](assets/warehouse-floor.png)

```text
extractum graph examples/mixed-atlas --no-research
```

Load `.extractum/context_map.md` first (coverage includes opaque files). Query with REPL/MCP; do not paste the net.

The [shipped CLI archive](artifacts/release.zip) is typed and listed, not
unpacked as if it were prose. The [numeric metrics snapshot](data/metrics.npy)
is `data`, not a table of invented cells.
