# 🧬 Bioinfo Sandbox — Python Bioinformatics Algorithms

**Bioinfo Sandbox** is a suite of bioinformatics algorithms written in Python, organized into progressive milestones and run from the command line.

## Motivation & Background

Coming from a Full Stack Web Developer background, I built this project to support and document my transition into bioinformatics and scientific software engineering.

### Why not publish my Rosalind solutions directly?

I use the academic platform Rosalind for daily practice on the algorithmic foundations of molecular biology. To respect the platform's rules—which ask learners not to share exercise solutions publicly so that students keep a fair learning experience—this repository contains no Rosalind problem statements, datasets, or solution code.

- You can check my raw progress on my public profile: [View my Rosalind profile](https://rosalind.info/users/gilda-corsaletti/).
- This repository turns those concepts into original practice modules across 11 planned milestones (1 focused on Python fundamentals and 10 on bioinformatics). After roughly every 30 solved problems or each major topic threshold, I design and implement a new module applying the biological and algorithmic concepts I learned.

## Architecture & Engineering Standards

The goal is to apply modern software engineering practices to scientific workflows:

- **Architecture**:
  - `src/bioinfo_sandbox/`: core algorithms and domain models with no web dependencies, installable as a standalone Python package.
  - Shared CLI helper (`run_cli` and `CliArtifacts`): common handling for `--dataset` and `--save`, plus dynamic milestone-specific options registered through `configure_parser` (such as `--min-length=300` on milestone `00`).
- **Standardized Execution Pipeline**:
  - `Cleaning`: parse raw input records, apply threshold filtering, and optionally write intermediate files to `data/workings/`.
  - `Analyzing`: run the core algorithm on the filtered records.
  - `Reporting`: print a console summary and optionally save reproducible outputs to `data/outputs/`.
- **Quality & Automation (CI)**:
  - Automated linting and formatting checks with **Ruff** (`ruff check` / `ruff format --check`).
  - Static type checking with **mypy**.
  - Automated unit tests and coverage checks with **pytest** and **GitHub Actions** on every Pull Request.
  - Semantic Versioning (SemVer) and tagged milestone releases.

## Roadmap & Milestones

The roadmap grows step by step: each milestone is published as a release once its target skills are validated.

| Version | Milestone | Focus | Details | Status |
| --- | --- | --- | --- | --- |
| `v0.1.0` | - | Initial project skeleton | — | ✅ Done |
| `v1.0.0` | 00 — `Annotation parser` | Python fundamentals (strings, file I/O, data structures) & CLI helper | [Milestone 00 notes](docs/milestones/milestone_00_annotation_parser.md) | ✅ Done |

## Installation & Quick Start

### Local Setup (Python Package, CLI & Quality Checks)

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# Run milestone 00 with length filtering and output saving
python -m bioinfo_sandbox.level_00_annotation_parser --save --min-length=300

# Run lint, format, typecheck, licenses and unit tests
make check
```

## Repository Structure

```text
bioinfo-sandbox/
├── .github/
│   └── workflows/
├── data/
│   ├── datasets/
│   ├── outputs/
│   └── workings/
├── docs/
│   └── milestones/
├── src/
│   └── bioinfo_sandbox/
├── tests/
├── LICENSE
├── Makefile
├── pyproject.toml
└── README.md
```

## Licenses

- **Source code (`src/`, `tests/`, scripts, and configuration):** licensed under the [Apache License 2.0](LICENSE) (`Apache-2.0`).
- **Synthetic test datasets (`data/datasets/`):** dedicated to the public domain under [CC0 1.0 Universal](data/datasets/LICENSE) (`CC0-1.0`), except for files derived from or citing a public upstream database accession (such as NCBI RefSeq `NM_000207.3` or UniProt `P69905`), in which case that data remains governed by its source terms.
