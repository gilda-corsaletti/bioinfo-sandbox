import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ParserHook = Callable[[argparse._ArgumentGroup], None]


@dataclass(frozen=True)
class CliArtifacts:
    """Structured outputs returned by a CLI solver function."""

    console_output: str
    working_output: str | None = None
    result_output: str | None = None


def _write_output(base_dir: Path, filename: str, content: str) -> Path:
    out_path = base_dir / filename
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = content if not content or content.endswith("\n") else f"{content}\n"
    out_path.write_text(text, encoding="utf-8")
    return out_path


def run_cli(
    solver_fn: Callable[[str], str | CliArtifacts],
    default_dataset: str,
    output_filename: str | None = None,
    working_filename: str | None = None,
    description: str = "Runs the bioinformatics algorithm on a dataset.",
    configure_parser: ParserHook | None = None,
    argv: list[str] | None = None,
) -> None:
    """Run a solver script from the terminal with optional file outputs."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("data/datasets") / default_dataset,
        help=f"Input file (default: data/datasets/{default_dataset})",
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Also save generated outputs to data/outputs/",
    )

    level_option_keys: list[str] = []
    if configure_parser is not None:
        level_group = parser.add_argument_group("level options")
        configure_parser(level_group)
        level_option_keys = [
            action.dest
            for action in level_group._group_actions
            if action.dest != "help"
        ]

    args = parser.parse_args(argv)

    dataset_path: Path = args.dataset
    if not dataset_path.exists():
        print(f"[Error] Dataset file not found : {dataset_path}")
        return

    level_kwargs: dict[str, Any] = {
        key: getattr(args, key) for key in level_option_keys
    }

    raw_content = dataset_path.read_text(encoding="utf-8")
    raw_result = solver_fn(raw_content, **level_kwargs)
    artifacts = (
        raw_result
        if isinstance(raw_result, CliArtifacts)
        else CliArtifacts(console_output=raw_result, result_output=raw_result)
    )

    print(artifacts.console_output)

    if not args.save:
        return

    if working_filename and artifacts.working_output is not None:
        work_path = _write_output(
            Path("data/workings"), working_filename, artifacts.working_output
        )
        print(f"\n[OK] Working file saved in : {work_path}")

    if output_filename and artifacts.result_output is not None:
        res_path = _write_output(
            Path("data/outputs"), output_filename, artifacts.result_output
        )
        print(f"[OK] Result saved in : {res_path}")
