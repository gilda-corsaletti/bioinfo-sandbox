# Level 00 - annotation parser

import argparse
import json

from bioinfo_sandbox.cli_helper import CliArtifacts, run_cli


def _extract_transcript_id(raw_identifier: str) -> str:
    """Extract transcript ID between 'TX:' prefix and '.version' suffix."""
    if not raw_identifier.startswith("TX:"):
        raise ValueError(f"Missing 'TX:' prefix in identifier: {raw_identifier!r}")

    dot_index = raw_identifier.find(".", 3)
    if dot_index <= 3 or dot_index == len(raw_identifier) - 1:
        raise ValueError(
            f"Missing or invalid '.version' suffix in identifier: {raw_identifier!r}"
        )

    return raw_identifier[3:dot_index]


def get_annotation_parser(lines: list[str], min_length: int = 300) -> CliArtifacts:
    """Filter annotation log lines and compute genomic span metrics."""

    # - Cleaning
    ## Step 1: Line filtering
    output: list[str] = []
    for line in lines:
        clean_line = line.strip()
        if clean_line and not clean_line.startswith("#"):
            output.append(clean_line)

    # - Analyzing
    transcript_ids: list[str] = []
    spans_list: list[int] = []
    span_above_threshold_bp = 0
    feature_counts: dict[str, int] = {}

    for record in output:
        transcript, start, end, *labels = record.split()

        ## Step 2: Identifier slicing
        transcript_ids.append(_extract_transcript_id(transcript))

        ## Step 3: Span metrics
        start_pos = int(start)
        end_pos = int(end)
        if end_pos < start_pos:
            raise ValueError(f"Invalid interval ({start_pos}, {end_pos}): end < start")
        span = end_pos - start_pos + 1
        spans_list.append(span)

        ## Step 4: Threshold aggregation
        if span > min_length:
            span_above_threshold_bp += span

        ## Step 5: Tag counting
        for label in labels:
            lower_label = label.lower()
            if lower_label not in feature_counts:
                feature_counts[lower_label] = 1
            else:
                feature_counts[lower_label] += 1

    # - Reporting
    total_span_bp = 0
    total_span_bp = sum(spans_list)
    mean_span_bp = round(total_span_bp / len(spans_list), 2) if spans_list else 0.0
    span_list_json = json.dumps(spans_list, ensure_ascii=False)

    result = (
        "Returned summary values:\n\n"
        f"- `transcript_ids`: `{json.dumps(transcript_ids, ensure_ascii=False)}`\n"
        f"- `total_span_bp`: `{total_span_bp}` (record spans: `{span_list_json})\n"
        f"- `mean_span_bp`: `{mean_span_bp}`\n"
        f"- `span_above_threshold_bp`: `{span_above_threshold_bp}`\n"
        f"- `feature_counts`: `{json.dumps(feature_counts, ensure_ascii=False)}`"
    )

    return CliArtifacts(
        console_output=result,
        working_output="\n".join(output),
        result_output=result,
    )


def _parse_and_solve(raw_data: str, min_length: int = 300) -> CliArtifacts:
    """Adapts the plain text in the file to the function’s parameters."""
    lines = raw_data.splitlines()
    return get_annotation_parser(lines, min_length)


def add_level_options(parser: argparse._ArgumentGroup) -> None:
    parser.add_argument(
        "--min-length",
        type=int,
        default=300,
        help="Minimum feature length to keep (default: 300)",
    )


if __name__ == "__main__":
    run_cli(
        solver_fn=_parse_and_solve,
        default_dataset="dataset_00_annotation_parser.txt",
        output_filename="output_00_annotation_parser.txt",
        working_filename="working_00_annotation_parser.txt",
        configure_parser=add_level_options,
    )
