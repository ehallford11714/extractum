# BRCA / TP53 hereditary cancer panel

This folder is a two-gene hereditary cancer panel: short public RefSeq CDS
prefixes for BRCA1 and TP53. BRCA1 is a caretaker gene that repairs DNA.
Germline BRCA1 mutations increase the risk of hereditary breast and ovarian
cancer. TP53 encodes p53, a tumor suppressor and guardian of the genome.
p53 prevents genome mutation by arresting the cell cycle after DNA damage.

The sequences live in [`data/panel.fa`](data/panel.fa):

- `NM_007294.4` BRCA1 — 80 nt CDS fragment from the public RefSeq mRNA
- `NM_000546.6` TP53 — 80 nt CDS fragment from the public RefSeq mRNA

These fragments are not a full transcript, not a diagnostic assay, and not a
clinical call. Example rows in [`data/variants.csv`](data/variants.csv) are a
teaching schema. They do not interpret these bases.

```text
extractum graph examples/brca-panel
extractum repl examples/brca-panel --exec "grep('BRCA1')"
```

Recorded web responses used to snapshot this example live outside the tree
(`examples/fixtures/brca-panel/`) so they are not indexed as project files.
