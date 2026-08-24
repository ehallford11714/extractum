"""Read FASTA as measured records. A header is a label, not a BLAST hit."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

_GENE = re.compile(r"\b([A-Z]{2,8}\d{1,3}[A-Z]?)\b")
_ACC = re.compile(
    r"\b((?:NM_|NP_|NC_|NG_|NR_|XM_|XP_|YP_|AP_|CP_|NZ_)[A-Z0-9_]+(?:\.\d+)?)\b",
    re.I,
)
_NOT_GENE = {
    "HTTP", "HTTPS", "JSON", "YAML", "HTML", "XML", "CSV", "TSV", "PDF", "DOI",
    "URL", "URI", "USA", "NIH", "FDA", "NCBI", "HGVS", "DNA", "RNA", "CDS",
    "UTR", "ORF", "PCR", "NGS", "VCF", "GFF", "BED", "API", "CLI", "AMD",
    "CPU", "GPU", "SQL", "AWS", "FAQ", "README", "FASTA", "FASTQ", "REFSEQ",
}
_DNA = set("ACGTN")
_RNA = set("ACGUN")
_AA = set("ACDEFGHIKLMNPQRSTVWY*")
_SEQ_CHARS = set("ACGTURYMKSWBDHVNacgturymkswbdhvn*-")

MAX_RECORDS = 24
PREFIX = 80


@dataclass
class FastaRecord:
    header: str
    sequence: str
    start: int
    end: int
    accession: str = ""
    gene: str = ""
    alphabet: str = "other"
    gc: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "header": self.header,
            "length": len(self.sequence),
            "start": self.start,
            "end": self.end,
            "accession": self.accession,
            "gene": self.gene,
            "alphabet": self.alphabet,
            "gc": self.gc,
            "prefix": self.sequence[:PREFIX],
        }


def looks_fasta(data: bytes) -> bool:
    """True when the bytes are a FASTA record, not merely a file named like one."""
    head = data.lstrip(b"\xef\xbb\xbf")
    if not head.startswith(b">"):
        return False
    lines = head.splitlines()
    if len(lines) < 2:
        return False
    seq = b"".join(ln.strip() for ln in lines[1:8] if not ln.startswith(b">"))
    seq = seq.replace(b" ", b"").replace(b"\t", b"")
    if len(seq) < 8:
        return False
    ok = sum(chr(c) in _SEQ_CHARS or (65 <= c <= 90) or (97 <= c <= 122) for c in seq)
    return ok / len(seq) > 0.85


def parse_header_tokens(header: str) -> tuple[str, str]:
    """Accession and gene-like token from a defline. Both are labels, not identity."""
    line = header[1:] if header.startswith(">") else header
    acc = ""
    m = _ACC.search(line)
    if m:
        acc = m.group(1)
    gene = ""
    for hit in _GENE.finditer(line):
        token = hit.group(1)
        if token.upper() in _NOT_GENE:
            continue
        if acc and token.upper() == acc.split(".")[0].upper():
            continue
        gene = token
        break
    if not acc:
        first = line.split()[0] if line.split() else ""
        if first and (first[:3].upper() in {"NM_", "NP_", "NC_", "NG_", "NR_", "XM_", "XP_"} or "." in first):
            acc = first
    return acc, gene


def _alphabet(seq: str) -> str:
    chars = set(seq.upper())
    if not chars:
        return "empty"
    if chars <= _DNA and "U" not in chars:
        return "DNA"
    if chars <= _RNA and "T" not in chars:
        return "RNA"
    if chars <= _AA and not chars <= _DNA:
        return "protein"
    if chars <= (_DNA | _RNA | _AA):
        return "mixed"
    return "other"


def _gc(seq: str, alphabet: str) -> float | None:
    if alphabet not in {"DNA", "RNA"}:
        return None
    bases = [c for c in seq.upper() if c in "ACGTU"]
    if not bases:
        return None
    return round(sum(c in "GC" for c in bases) / len(bases), 4)


def parse_fasta(text: str, *, max_records: int = MAX_RECORDS) -> list[FastaRecord]:
    records: list[FastaRecord] = []
    header = ""
    start = 0
    chunks: list[str] = []
    last = 0

    def flush(end: int) -> None:
        if not header:
            return
        raw = "".join(chunks)
        seq = re.sub(r"[^A-Za-z*]", "", raw)
        acc, gene = parse_header_tokens(header)
        alphabet = _alphabet(seq)
        records.append(
            FastaRecord(
                header=header.strip(),
                sequence=seq,
                start=start,
                end=end,
                accession=acc,
                gene=gene,
                alphabet=alphabet,
                gc=_gc(seq, alphabet),
            )
        )

    for i, line in enumerate((text or "").splitlines(), 1):
        last = i
        if line.startswith(">"):
            if header:
                flush(i - 1)
                if len(records) >= max_records:
                    return records
            header = line.strip()
            start = i
            chunks = []
            continue
        if header:
            chunks.append(line.strip())
    if header and len(records) < max_records:
        flush(last or 1)
    return records


def describe_record(rec: FastaRecord) -> str:
    """What was measured on this record. Function stays insufficient."""
    name = " ".join(p for p in (rec.gene, rec.accession) if p) or rec.header[:60]
    bits = [f"length={len(rec.sequence)} alphabet={rec.alphabet}"]
    if rec.gc is not None:
        bits.append(f"gc={rec.gc}")
    prefix = rec.sequence[:PREFIX]
    extra = f" prefix={PREFIX} of {len(rec.sequence)}" if len(rec.sequence) > PREFIX else ""
    lines = [
        name,
        rec.header,
        " ".join(bits) + extra,
        prefix,
        "[insufficient: a FASTA header is a label; it is not a BLAST hit or a clinical call]",
    ]
    return "\n".join(lines)
