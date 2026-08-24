# context map — brca-panel
root: examples/brca-panel
domain: research/biology (research/biology) stance=ok
modalities: {'text': 3, 'sequence': 1}
purpose: enrich this project; every explanation is from these files

## this project
- This folder is a two-gene hereditary cancer panel: short public RefSeq CDS prefixes for BRCA1 and TP53.  `README.md#L1-23`
- BRCA1 is a caretaker gene that repairs DNA.  `README.md#L1-23`
- Germline BRCA1 mutations increase the risk of hereditary breast and ovarian cancer.  `README.md#L1-23`
- TP53 encodes p53, a tumor suppressor and guardian of the genome.  `README.md#L1-23`

## entities
- `BRCA1` gene (symbol)  `data/panel.fa#L1-3`
- `NM_007294.4` transcript (accession)  `data/panel.fa#L1-3`
- `data/panel.fa#L1-3` sequence record length=80  `data/panel.fa#L1-3`
- `TP53` gene (symbol)  `data/panel.fa#L4-6`
- `NM_000546.6` transcript (accession)  `data/panel.fa#L4-6`
- `data/panel.fa#L4-6` sequence record length=80  `data/panel.fa#L4-6`
- `c.68_69del` variant row on BRCA1 (table, not a call)  `data/variants.csv#L1-3`
- `c.524G>A` variant row on TP53 (table, not a call)  `data/variants.csv#L1-3`

## semantics
- BRCA1 NM_007294.4 — NM_007294.4 BRCA1 Homo sapiens breast cancer 1, CDS fragment (not the full transcript) (observed FASTA defline)  `data/panel.fa#L1-3`
- TP53 NM_000546.6 — NM_000546.6 TP53 Homo sapiens tumor protein p53, CDS fragment (not the full transcript) (observed FASTA defline)  `data/panel.fa#L4-6`
- BRCA1 — caretaker gene that repairs DNA  `README.md#L1-23`
- TP53 — p53, a tumor suppressor and guardian of the genome  `README.md#L1-23`
- NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA: NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA length=7088 Homo sapiens stance=external degree=3  `web:ncbi:NM_007294.4,data/panel.fa#L1-3`
- BRCA1 — caretaker gene (responsible for repairing DNA), a type of tumor suppressor gene stance=external degree=3  `web:wikipedia:BRCA1,data/panel.fa#L1-3`
- A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1: A strong candidate for the 17q-linked BRCA1 gene. The predicted protein is 1863 amino acids. stance=external degree=3  `web:europepmc:7545954,data/panel.fa#L1-3`
- NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA: NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA length=2512 Homo sapiens stance=external degree=3  `web:ncbi:NM_000546.6,data/panel.fa#L4-6`

## roles
- `BRCA1` role=caretaker — caretaker gene that repairs DNA  `README.md#L1-23`
- `TP53` role=tumor suppressor — p53, a tumor suppressor and guardian of the genome  `README.md#L1-23`
- `BRCA1` role=caretaker — caretaker gene (responsible for repairing DNA), a type of tumor suppressor gene stance=external degree=3  `web:wikipedia:BRCA1`
- panel contrast: BRCA1 · TP53 stance=derived degree=1  `data/panel.fa#L1-3,data/panel.fa#L4-6`

## grain
- observed `data/panel.fa#L1-3` length=80 ≠ NCBI `NM_007294.4` length=7088 — same name, not proven same molecule stance=derived degree=1  `data/panel.fa#L1-3,web:ncbi:NM_007294.4`
- observed `data/panel.fa#L4-6` length=80 ≠ NCBI `NM_000546.6` length=2512 — same name, not proven same molecule stance=derived degree=1  `data/panel.fa#L4-6,web:ncbi:NM_000546.6`
- web hit shares a project name; it does not prove this file is that locus stance=derived degree=3

## schema
- table `data/variants.csv` columns: `gene`, `accession`, `hgvs_c`, `consequence`, `note`  `data/variants.csv#L1-3`

## elements
- sequence `data/panel.fa#L1-3` BRCA1 NM_007294.4 — length=80 DNA gc=0.375  `data/panel.fa#L1-3`
- sequence `data/panel.fa#L4-6` TP53 NM_000546.6 — length=80 DNA gc=0.525  `data/panel.fa#L4-6`
- table `data/variants.csv` gene=BRCA1, accession=NM_007294.4, hgvs_c=c.68_69del, consequence=frameshift, note=teaching row — not a clinical call  `data/variants.csv#L1-3`
- table `data/variants.csv` gene=TP53, accession=NM_000546.6, hgvs_c=c.524G>A, consequence=missense, note=teaching row — not a clinical call  `data/variants.csv#L1-3`
- NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA (2026) https://www.ncbi.nlm.nih.gov/nuccore/NM_007294.4 stance=external degree=3  `web:ncbi:NM_007294.4`
- BRCA1 https://en.wikipedia.org/wiki/BRCA1 stance=external degree=3  `web:wikipedia:BRCA1`
- A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1 (1994) https://doi.org/10.1126/science.7545954 stance=external degree=3  `web:europepmc:7545954`
- NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA (2025) https://www.ncbi.nlm.nih.gov/nuccore/NM_000546.6 stance=external degree=3  `web:ncbi:NM_000546.6`

## composition
- panel ⊃ 2 sequence record(s): BRCA1, TP53 stance=derived degree=1  `data/panel.fa#L1-3,data/panel.fa#L4-6`
- table `data/variants.csv` ⊃ 2 row(s) stance=derived degree=1
- project ⊃ 4 file(s) (text=3, sequence=1) stance=derived degree=1

## associations
- BRCA1 is the header name on `data/panel.fa` for accession NM_007294.4  `data/panel.fa#L1-3`
- TP53 is the header name on `data/panel.fa` for accession NM_000546.6  `data/panel.fa#L4-6`
- BRCA1 / NM_007294.4 in `data/variants.csv` refers to the BRCA1 FASTA record stance=derived degree=1  `data/variants.csv#L1-3,data/panel.fa#L1-3`
- TP53 / NM_000546.6 in `data/variants.csv` refers to the TP53 FASTA record stance=derived degree=1  `data/variants.csv#L1-3,data/panel.fa#L4-6`
- NM_007294.4 on `data/panel.fa#L1-3` is discussed by NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA: NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA length=7… stance=external degree=3  `web:ncbi:NM_007294.4,data/panel.fa#L1-3`
- BRCA1 on `data/panel.fa#L1-3` is discussed by BRCA1: Breast cancer type 1 susceptibility protein is a protein that in humans is encoded by the BRCA1 gene. BRCA1 is a caretaker gene (responsible for repairing DNA)… stance=external degree=3  `web:wikipedia:BRCA1,data/panel.fa#L1-3`
- BRCA1 on `data/panel.fa#L1-3` is discussed by A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1: A strong candidate for the 17q-linked BRCA1 gene. The predicted protein is 1863 amino acids. stance=external degree=3  `web:europepmc:7545954,data/panel.fa#L1-3`
- NM_000546.6 on `data/panel.fa#L4-6` is discussed by NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA: NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA length=2512 Homo sapiens stance=external degree=3  `web:ncbi:NM_000546.6,data/panel.fa#L4-6`

## mechanism
- BRCA1 — homologous-recombination repair of double-strand DNA breaks  `notes.md#L1-11`
- p53 prevents genome mutation — arresting the cell cycle after DNA damage  `README.md#L1-23`

## causal
- BRCA1 is lost → unrepaired DNA persists and this increases the risk of breast and ovarian cancer  `notes.md#L1-11`
- TP53 is inactivated → cells with damaged DNA continue to divide  `notes.md#L1-11`
- Germline BRCA1 mutations → hereditary breast and ovarian cancer  `README.md#L1-23`
- p53 prevents genome mutation by arresting the cell cycle after DNA damage  `README.md#L1-23`
- BRCA1 is damaged by a BRCA1 mutation → damaged DNA is not repaired properly, and this increases the risk for breast cancer stance=external degree=3  `web:wikipedia:BRCA1,data/panel.fa#L1-3`
- p53 prevents genome mutation stance=external degree=3  `web:wikipedia:P53,data/panel.fa#L4-6`

## limits
- Example rows in [`data/variants.csv`](data/variants.csv) are a teaching schema.  `README.md#L1-23`
- FASTA header and bases were measured; function and identity were not stance=derived degree=1  `data/panel.fa#L1-3,data/panel.fa#L4-6`

## questions
- answered: `BRCA1`, `NM_007294.4`, `data/panel.fa#L1-3`, `TP53`, `NM_000546.6`, `data/panel.fa#L4-6` stance=derived degree=1
- answered: table/column meanings cited in schema or headers stance=derived degree=1  `data/variants.csv#L1-3`
- insufficient: pathogenicity or identity of these exact bases  `data/panel.fa#L1-3`

## sequences
- `data/panel.fa#L1-3` BRCA1 NM_007294.4 length=80 alphabet=DNA gc=0.375
- `data/panel.fa#L4-6` TP53 NM_000546.6 length=80 alphabet=DNA gc=0.525

## peripheral (external, grounded)
- `NM_007294.4` on `data/panel.fa#L1-3`: NM_007294.4 Homo sapiens BRCA1 DNA repair associated (BRCA1), transcript variant 1, mRNA length=7088 Homo sapiens https://www.ncbi.nlm.nih.gov/nuccore/NM_007294.4 stance=external degree=3  `web:ncbi:NM_007294.4`
- `BRCA1` on `data/panel.fa#L1-3`: Breast cancer type 1 susceptibility protein is a protein that in humans is encoded by the BRCA1 gene. BRCA1 is a caretaker gene (responsible for repairing DNA), a type of tumor suppressor gene. If BR… https://en.wikipedia.org/wiki/BRCA1 stance=external degree=3  `web:wikipedia:BRCA1`
- `BRCA1` on `data/panel.fa#L1-3`: A strong candidate for the 17q-linked BRCA1 gene. The predicted protein is 1863 amino acids. https://doi.org/10.1126/science.7545954 stance=external degree=3  `web:europepmc:7545954`
- `NM_000546.6` on `data/panel.fa#L4-6`: NM_000546.6 Homo sapiens tumor protein p53 (TP53), transcript variant 1, mRNA length=2512 Homo sapiens https://www.ncbi.nlm.nih.gov/nuccore/NM_000546.6 stance=external degree=3  `web:ncbi:NM_000546.6`
- `TP53` on `data/panel.fa#L4-6`: p53, also known as tumor protein p53, TP53, cellular tumor antigen p53, or transformation-related protein 53 (TRP53) is a regulatory transcription factor protein that is often mutated in human cancer… https://en.wikipedia.org/wiki/P53 stance=external degree=3  `web:wikipedia:P53`
- `TP53` on `data/panel.fa#L4-6`: The IARC TP53 database compiles TP53 mutations in human cancers. https://doi.org/10.1038/sj.onc.1205614 stance=external degree=3  `web:europepmc:12085209`
- web hits are peripheral context; they do not prove sequence identity or that a project file exists

## lit spine (search context only)
- `lit:openalex:W1963945445` A strong candidate for the breast and ovarian cancer susceptibility gene BRCA1 (1994)
- `lit:openalex:W2152061234` The IARC TP53 database: new online mutation analysis and recommendations to use… (2002)

## visual (physics + objects)
- insufficient: no images or clips observed

## coverage (every file, including the unreadable ones)
- files: 4 indexed / 4 seen
- readable: 4  opaque: 0
  - text: 3 file(s), 3 read, 0 opaque
  - sequence: 1 file(s), 1 read, 0 opaque

## provenance
- degree = steps from the asset; 0 observed → 3 external
- degrees: derived=80
- second pass: resolved=0 unresolved=0

Do not start from RAG or PageIndex.
Falsifier: not in index / insufficient.
Complete net: `.extractum/context.md`.