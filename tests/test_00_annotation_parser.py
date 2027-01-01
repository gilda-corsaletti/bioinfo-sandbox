from pathlib import Path

import pytest

from bioinfo_sandbox.cli_helper import CliArtifacts, run_cli
from bioinfo_sandbox.level_00_annotation_parser import (
    _parse_and_solve,
    add_level_options,
    get_annotation_parser,
)


def test_get_annotation_parser_sample():
    text = """
# annotation pipeline v0.4 - chr1 locus batch
  # rerun after repeat masking

TX:ENST00000367770.8 1001 1450 exon CDS five_prime_UTR
TX:ENST00000367771.3 2100 2299 exon ncRNA

# low-confidence entry skipped downstream
TX:ENST00000412345.1 3050 3849 exon CDS three_prime_UTR
"""

    result = get_annotation_parser(text.splitlines())

    assert isinstance(result, CliArtifacts)
    assert (
        '["ENST00000367770", "ENST00000367771", "ENST00000412345"]'
        in result.console_output
    )

    assert "`total_span_bp`: `1450`" in result.console_output
    assert "`mean_span_bp`: `483.33`" in result.console_output
    assert "`span_above_threshold_bp`: `1250`" in result.console_output
    assert (
        '{"exon": 3, "cds": 2, "five_prime_utr": 1, "ncrna": 1, "three_prime_utr": 1}'
        in result.console_output
    )
    assert result.result_output == result.console_output

    assert result.working_output == "\n".join(
        [
            "TX:ENST00000367770.8 1001 1450 exon CDS five_prime_UTR",
            "TX:ENST00000367771.3 2100 2299 exon ncRNA",
            "TX:ENST00000412345.1 3050 3849 exon CDS three_prime_UTR",
        ]
    )


def test_get_annotation_parser_from_dataset(load_dataset):
    raw_data = load_dataset("dataset_00_annotation_parser.txt")
    text = raw_data[0]

    result = get_annotation_parser(text)

    assert isinstance(result, CliArtifacts)
    assert result.result_output == result.console_output


@pytest.mark.parametrize(
    "bad_identifier",
    [
        "ENST00000367770.8",
        "TX:ENST00000367770",
        "TX:.8",
        "TX:ENST00000367770.",
    ],
)
def test_invalid_identifier_raises(bad_identifier: str) -> None:
    with pytest.raises(ValueError):
        get_annotation_parser([f"{bad_identifier} 100 200 exon"])


def test_inverted_coordinates_raises() -> None:
    with pytest.raises(ValueError):
        get_annotation_parser(["TX:ENST00000367770.8 500 499 exon"])


def test_comments_and_blank_lines_only() -> None:
    artifacts = get_annotation_parser(["# header", "   ", "\t# indented comment"])

    assert artifacts.working_output == ""
    assert "`transcript_ids`: `[]`" in artifacts.console_output
    assert "`total_span_bp`: `0`" in artifacts.console_output
    assert "`mean_span_bp`: `0.0`" in artifacts.console_output
    assert "`span_above_threshold_bp`: `0`" in artifacts.console_output
    assert "`feature_counts`: `{}`" in artifacts.console_output


def test_cli_wiring(tmp_path: Path, monkeypatch) -> None:
    dataset = tmp_path / "dataset.txt"
    dataset.write_text("line1\nline2\n", encoding="utf-8")

    called: dict[str, object] = {}

    def fake_parser(lines: list[str], min_length: int) -> CliArtifacts:
        called["lines"] = lines
        called["min_length"] = min_length
        return CliArtifacts(console_output="ok")

    monkeypatch.setattr(
        "bioinfo_sandbox.level_00_annotation_parser.get_annotation_parser",
        fake_parser,
    )

    run_cli(
        solver_fn=_parse_and_solve,
        default_dataset="unused.txt",
        configure_parser=add_level_options,
        argv=["--dataset", str(dataset), "--min-length=150"],
    )

    assert called == {"lines": ["line1", "line2"], "min_length": 150}
