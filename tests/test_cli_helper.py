import argparse
import sys
from pathlib import Path

import pytest

from bioinfo_sandbox.cli_helper import CliArtifacts, run_cli


def _dummy_solver(raw_data: str) -> str:
    """dummy resolution function for testing the CLI."""
    return raw_data.upper()


def test_run_cli_prints_result(tmp_path, monkeypatch, capsys):
    # 1. Create a temporary dataset file
    fake_dataset = tmp_path / "sample.txt"
    fake_dataset.write_text("acgt", encoding="utf-8")

    # 2. Simulate the command : python script.py --dataset <temporary_path>
    monkeypatch.setattr(sys, "argv", ["prog", "--dataset", str(fake_dataset)])

    # 3. Run the CLI
    run_cli(solver_fn=_dummy_solver, default_dataset="unused.txt")

    # 4. Check what has been displayed on the terminal
    captured = capsys.readouterr()
    # print(captured.out.strip())
    assert captured.out.strip() == "ACGT"


def test_run_cli_with_save_flag(tmp_path, monkeypatch, capsys):
    # To temporarily move to tmp_path so that data/outputs/ is isolated
    monkeypatch.chdir(tmp_path)

    fake_dataset = tmp_path / "sample.txt"
    fake_dataset.write_text("atcg", encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        ["prog", "--dataset", str(fake_dataset), "--save"],
    )

    run_cli(
        solver_fn=_dummy_solver,
        default_dataset="unused.txt",
        output_filename="result.txt",
    )

    # Check that the output file has been created in the temporary folder
    saved_file = tmp_path / "data" / "outputs" / "result.txt"
    assert saved_file.exists()
    assert saved_file.read_text(encoding="utf-8").strip() == "ATCG"


def test_dataset_file_not_found(monkeypatch, capsys):
    # 1. Simulate the command : python script.py --dataset <temporary_path>
    monkeypatch.setattr(sys, "argv", ["prog", "--dataset", "file_not_exist.txt"])

    # 2. Run the CLI
    run_cli(solver_fn=_dummy_solver, default_dataset="unused.txt")

    # 3. Check what has been displayed on the terminal
    captured = capsys.readouterr()
    assert "[Error] Dataset file not found" in captured.out.strip()


# test dynamic option
def _add_fake_option(parser: argparse._ArgumentGroup) -> None:
    parser.add_argument(
        "--fake-option",
        type=int,
        default=500,
        help="Fake option (default: 500)",
    )


def test_run_cli_passes_dynamic_option_and_saves_files(
    tmp_path, monkeypatch, capsys
) -> None:
    monkeypatch.chdir(tmp_path)
    dataset = tmp_path / "sample.txt"
    dataset.write_text("geneA 100\ngeneB 450\n", encoding="utf-8")

    received: dict[str, object] = {}

    def fake_solver(raw_data: str, fake_option: str = 500) -> CliArtifacts:
        received["raw_data"] = raw_data
        received["fake_option"] = fake_option
        return CliArtifacts(
            console_output=f"fake-option={fake_option}",
            working_output="trace=ok",
            result_output="geneB",
        )

    run_cli(
        solver_fn=fake_solver,
        default_dataset="unused.txt",
        output_filename="out.txt",
        working_filename="work.txt",
        configure_parser=_add_fake_option,
        argv=["--dataset", str(dataset), "--save", "--fake-option=450"],
    )

    assert received == {
        "raw_data": "geneA 100\ngeneB 450\n",
        "fake_option": 450,
    }
    assert "fake-option=450" in capsys.readouterr().out
    assert (tmp_path / "data/workings/work.txt").read_text(
        encoding="utf-8"
    ) == "trace=ok\n"
    assert (tmp_path / "data/outputs/out.txt").read_text(encoding="utf-8") == "geneB\n"


def test_run_cli_rejects_invalid_fake_option(tmp_path: Path) -> None:
    dataset = tmp_path / "sample.txt"
    dataset.write_text("geneA 100\n", encoding="utf-8")

    with pytest.raises(SystemExit) as exc_info:
        run_cli(
            solver_fn=lambda _raw_data, fake_option=450: str(fake_option),
            default_dataset="unused.txt",
            configure_parser=_add_fake_option,
            argv=["--dataset", str(dataset), "--fake-option=atcg"],
        )

    assert exc_info.value.code == 2
