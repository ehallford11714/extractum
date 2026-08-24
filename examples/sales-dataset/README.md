# Regional orders dataset

Quarterly units shipped by region. The canonical table is `data/orders.csv`.
The [columnar orders snapshot](data/orders.parquet) is the same rows in parquet
— Extractum will type it and measure it, not invent its cells.

![warehouse packing station](assets/warehouse-floor.png)

```text
extractum graph examples/sales-dataset --no-research
```

Load `.extractum/context_map.md` first. Grep the CSV pages via REPL/MCP; do not paste `context.md`.

CSV is text: headers and rows become pages. Parquet is `data` — opaque, then
resolved from this README as `attributed` if the second pass can see the link.

## Files

| Path | What it is |
| --- | --- |
| `data/orders.csv` | shipped orders (read) |
| `data/returns.csv` | returned units (read) |
| `data/orders.parquet` | columnar snapshot (typed, not parsed) |
| `notebooks/explore.ipynb` | group-by sketch |
| `schema.md` | column dictionary |
| `assets/warehouse-floor.png` | packing station photograph |
