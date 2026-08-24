# Tutorial — scanning a whole directory

Extractum indexes **every file under the root**, including the ones it cannot read. A map that lists only the files it understood looks complete while hiding the rest, so opaque formats are typed, measured, and counted rather than dropped.

## 1. Run it

```powershell
extractum map .
```

```json
{
  "files_indexed": 42,
  "files_seen": 42,
  "truncated": false,
  "readable": 34,
  "opaque": 8,
  "modalities": {
    "code":     {"files": 28, "read": 28, "opaque": 0},
    "text":     {"files": 3,  "read": 3,  "opaque": 0},
    "image":    {"files": 2,  "read": 1,  "opaque": 1},
    "notebook": {"files": 1,  "read": 1,  "opaque": 0},
    "office":   {"files": 1,  "read": 1,  "opaque": 0},
    "archive":  {"files": 1,  "read": 0,  "opaque": 1},
    "data":     {"files": 1,  "read": 0,  "opaque": 1},
    "model":    {"files": 1,  "read": 0,  "opaque": 1}
  },
  "total_bytes": 1712455
}
```

`readable` versus `opaque` is the number that matters: it tells you how much of the tree actually reached the graph as text.

## 2. Modalities

| Modality | Examples | Read as |
| --- | --- | --- |
| `code` | `.py .ts .go .rs .java .sql` | text, split at declarations |
| `text` | `.md .txt .json .yaml .toml`, dotfiles, `Makefile` | text, split at headings |
| `pdf` | `.pdf` | per page (needs `extractum[pdf]`) |
| `notebook` | `.ipynb` | markdown + code cells |
| `office` | `.docx .pptx .xlsx .odt` | text runs, no dependency needed |
| `image` | `.png .jpg .webp .svg` | caption + visual physics |
| `video` | `.mp4 .mov .mkv` | visual physics |
| `audio` | `.mp3 .wav .flac` | typed and measured only |
| `archive` | `.zip .tar .gz .7z .whl` | member listing |
| `sequence` | `.fa .fasta .fna .faa` | one page per FASTA record (header, length, alphabet, GC, prefix) |
| `data` | `.parquet .npy .h5 .sqlite` | typed and measured only |
| `model` | `.safetensors .onnx .pt .gguf` | typed and measured only |
| `font`, `binary` | `.woff2`, `.exe .so .wasm` | typed and measured only |

## 3. Content beats the extension

An extension is a claim by whoever named the file; the bytes are not. Files are typed by magic number first, so an extensionless blob still lands in the right modality — and a lie is reported rather than followed:

```text
mislabeled.txt
png image · 108B · extension says .txt, bytes say png
[insufficient: png carries no text to read]
```

## 4. Unreadable is not missing

A file with no prose still has an observable type, size, and structure. That is what the page records, and it says plainly that the contents were not read:

```text
release.zip
zip archive · 208B · 2 member(s): bin/tool, LICENSE
[insufficient: zip carries no text to read]
```

```text
weights.safetensors
safetensors model · 4.0KB
[insufficient: safetensors carries no text to read]
```

What it will **not** do is index the filename as though the name were content. `sunset_beach_2019.bin` tells you what someone called the file, not what is in it, so the reading stays `insufficient`.

Because these pages are `insufficient`, the [second pass](provenance.md) can still resolve them from project prose. An opaque model file that a README describes becomes `attributed`:

```markdown
The [trained sentiment classifier](model.safetensors) ships here.
```

Everything else keeps a reason naming the format:

```text
- insufficient `misc/clip.mp3` — mp3 carries no text to read and nothing in the project describes it
- insufficient `misc/empty.log` — the file is empty
```

## 5. Notebooks and office documents become searchable

Both are containers with real text inside, so they are read rather than counted:

```text
misc/notes.ipynb  →  "# Ablation\nDropout hurt recall.\n\n```\nmodel.fit(X, y)\n```"
misc/spec.docx    →  "Retention is ninety days"
```

Office formats are zipped XML, so no extra dependency is needed. A container that yields nothing stays `insufficient` rather than producing an empty page.

## 5b. FASTA becomes records, not a blob

A `.fa` / `.fasta` file is `sequence`, not opaque `data`. Each record is a page
with the defline, the measured length, the alphabet, GC for DNA/RNA, and an
80-base prefix. A whole genome is not dumped. The header is a **label**:
Extractum will not invent gene function from the bases, and it will not treat
`>NM_007294.4 BRCA1` as a BLAST hit.

```text
data/panel.fa#L1-3
BRCA1 NM_007294.4
>NM_007294.4 BRCA1 Homo sapiens …
length=80 alphabet=DNA gc=0.40
ATGGATTTATCTGCTCTTCGCGTTGAAGAAGTACAAAATGTCATTAATGCTATGCAGAAA
[insufficient: a FASTA header is a label; it is not a BLAST hit or a clinical call]
```

A `.txt` that starts with `>` and sequence characters is typed as FASTA by
bytes, with `extension_mismatch`.

## 6. Truncation is always reported

The scan caps at 20,000 files by default. A partial scan that does not say it is partial reads exactly like a complete one, so the flag travels with the results:

```text
- files: 4 indexed / 10 seen  [TRUNCATED — raise --max-files]
```

```powershell
extractum map . --max-files 100000
```

Directories that are always skipped — `.git`, `node_modules`, `.venv`, `__pycache__`, `dist`, `build`, `out`, `.extractum` — are counted in `skipped_dirs`.

A file that raises while being read is recorded in `unreadable` and the scan continues; one bad file must not blank the rest of the tree.

## 7. Verify locally

```powershell
pytest tests/test_filetypes.py -q
```

The briefing lists coverage; the REPL/MCP `rlm_window` peek reports how large
P is. Opaque files stay typed-and-measured, never stuffed as invented text.
