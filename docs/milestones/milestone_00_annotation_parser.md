# Milestone 00 — `annotation_parser`

## Context

During a transcript annotation run, an upstream script generates a plain-text log containing a mixture of comments (#), blank lines and records structured in columns separated by spaces: a compact annotation identifier, two genomic coordinates (1-indexed, inclusive boundaries) and functional labels separated by spaces.

The datasets will be based on human Ensembl identifiers and Sequence Ontology terms.

## Problem Statement & Rules

Implement `annotation_parser` script (typed for `mypy --strict`) to parse a raw annotation log, write a cleaned-up file, compute genomic-scale metrics and return a structured summary intended to be displayed and optionally saved:

1. **Line filtering:** ignore any line that is empty after stripping outer whitespace or whose first non-whitespace character is `#`. Write retained records (trimmed of outer whitespace) to the output file.
2. **Identifier slicing:** each identifier follows `TX:<transcript_id>.<version>` (for example `TX:ENST00000367770.8`). Extract `<transcript_id>` without the `TX:` prefix or `.version` suffix using string slicing and separator lookup only (raise an explicit `ValueError` if the prefix or version separator is missing).
3. **Span metrics:** For each record, calculate the span covered by the inclusive genomic interval `[start, end]`, then return the total span across all records and the mean span (rounded to 2 decimal places; `0.0` if no records pass the filter).
4. **Threshold aggregation:** Sum the spans of records whose span is strictly greater than the `min_length` parameter.
5. **Tag counting:** count the occurrences of each lowercase-normalized functional tag across all the selected records.

## Sample Dataset

Input file (`data/datasets/dataset_00_annotation_parser_sample.txt`):

```text
# annotation pipeline v0.4 - chr1 locus batch
  # rerun after repeat masking

TX:ENST00000367770.8 1001 1450 exon CDS five_prime_UTR
TX:ENST00000367771.3 2100 2299 exon ncRNA

# low-confidence entry skipped downstream
TX:ENST00000412345.1 3050 3849 exon CDS three_prime_UTR
```

## Expected Output (`min_length = 300`)

1/ Cleaned log written to `data/workings/working_00_annotation_parser_sample.txt`:

```text
TX:ENST00000367770.8 1001 1450 exon CDS five_prime_UTR
TX:ENST00000367771.3 2100 2299 exon ncRNA
TX:ENST00000412345.1 3050 3849 exon CDS three_prime_UTR
```

2/ Return a structured summary written to `data/outputs/output_00_annotation_parser_sample.txt`:

```text
Returned summary values:

- `transcript_ids`: `["ENST00000367770", "ENST00000367771", "ENST00000412345"]`
- `total_span_bp`: `1450` (record spans: `450`, `200`, `800`)
- `mean_span_bp`: `483.33`
- `span_above_threshold_bp`: `1250`
- `feature_counts`: `{"exon": 3, "cds": 2, "five_prime_utr": 1, "ncrna": 1, "three_prime_utr": 1}`
```

## Other Dataset

Input file (`data/datasets/dataset_00_annotation_parser.txt`):

```text
   # chr17 locus - edge-case validation batch
	
  TX:ENST00000370123.12 500 500 SNP exon Exon  
# boundary check: span == 300 must be excluded from threshold sum
TX:ENST00000370456.4 1200 1499 intron splice_donor INTRON
TX:ENST00000370789.10 2000 2300 exon CDS five_prime_utr cds
   
TX:ENST00000370999.2 4000 4649 exon three_prime_UTR polyA_site
# end of batch
```

## Expected Output (`min_length = 300`)

1/ Cleaned log written to `data/workings/working_00_annotation_parser.txt`:

```text
TX:ENST00000370123.12 500 500 SNP exon Exon
TX:ENST00000370456.4 1200 1499 intron splice_donor INTRON
TX:ENST00000370789.10 2000 2300 exon CDS five_prime_utr cds
TX:ENST00000370999.2 4000 4649 exon three_prime_UTR polyA_site
```

2/ Return a structured summary written to `data/outputs/output_00_annotation_parser.txt`:

```text
Returned summary values:

- `transcript_ids`: `["ENST00000370123", "ENST00000370456", "ENST00000370789", "ENST00000370999"]`
- `total_span_bp`: `1252` (record spans: `[1, 300, 301, 650])
- `mean_span_bp`: `313.0`
- `span_above_threshold_bp`: `951`
- `feature_counts`: `{"snp": 1, "exon": 4, "intron": 2, "splice_donor": 1, "cds": 2, "five_prime_utr": 1, "three_prime_utr": 1 "polya_site": 1}`
```


## Input & Output Locations

- Versioned datasets: `data/datasets/`
- Generated outputs (ignored by Git): 
  - cleaned log files : `data/workings/` 
  - result summary files : `data/outputs/`

## Commands

Run the module (once implemented as a runnable CLI module):

```bash
python -m bioinfo_sandbox.level_00_annotation_parser --save

# with min-length parameter
python -m bioinfo_sandbox.level_00_annotation_parser --save --min-length=150
```

Run tests and full local QA checks:

```bash
make check
```

## Covered Fundamentals (Rosalind *Python Village* Mapping)

| Python concept | Rosalind reference | Adaptation in `annotation_parser` |
| --- | --- | --- |
| Variables and arithmetic | `INI2` | Compute inclusive genomic interval length `[start, end]`, cumulative span, and rounded mean span. |
| Strings and slicing | `INI3` | Extract the Ensembl-style transcript identifier between the fixed `TX:` prefix and the `.version` suffix using slicing and separator lookup (no regex). |
| Conditions and loops | `INI4` | Sum interval spans strictly greater than a configurable `min_length` threshold. |
| File reading and writing | `INI5` | Filter out blank lines and comment lines starting with `#` (after trimming leading whitespace), then write retained records to a clean log file. |
| Dictionaries and counting | `INI6` | Count case-normalized (`lowercase`) functional feature tags across all retained records. |
