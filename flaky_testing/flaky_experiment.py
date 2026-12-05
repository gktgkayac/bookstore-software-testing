import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from flaky_examples import BEFORE_FIX, AFTER_FIX


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
RESULTS_DIR = SCRIPT_DIR / "results"

REPETITIONS = 10


def create_run_directory():
    RESULTS_DIR.mkdir(exist_ok=True)

    number = 1

    while (RESULTS_DIR / f"run_{number:02d}").exists():
        number += 1

    directory = RESULTS_DIR / f"run_{number:02d}"
    directory.mkdir()

    return directory


def run_experiment(workspace, output_dir, phase, source):
    phase_dir = output_dir / phase
    phase_dir.mkdir()

    test_file = workspace / "test_flaky_demo.py"
    test_file.write_text(source, encoding="utf-8")

    results = []

    print(f"\n{phase.upper().replace('_', ' ')}")
    print("-" * 60)

    for number in range(1, REPETITIONS + 1):

        if number % 2 == 1:
            order = [
                "test_place_order",
                "test_initial_stock"
            ]
        else:
            order = [
                "test_initial_stock",
                "test_place_order"
            ]

        command = [
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-v",
            "--tb=short",
            "--color=no",
            "-p",
            "no:cacheprovider"
        ]

        command.extend(
            f"test_flaky_demo.py::{name}"
            for name in order
        )

        try:
            result = subprocess.run(
                command,
                cwd=workspace,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60
            )

            output = result.stdout + result.stderr

            if result.returncode == 0:
                outcome = "PASSED"
            elif result.returncode == 1:
                outcome = "FAILED"
            else:
                outcome = "ERROR"

        except subprocess.TimeoutExpired as error:
            output = str(error)
            outcome = "TIMEOUT"

        log_file = phase_dir / f"run_{number:02d}.txt"

        log_file.write_text(
            "Command: " + " ".join(command)
            + "\n\n" + output,
            encoding="utf-8"
        )

        results.append({
            "Phase": phase,
            "Run": number,
            "Test Order": " -> ".join(order),
            "Outcome": outcome
        })

        print(
            f"Run {number:02d}: {outcome} | "
            + " -> ".join(order)
        )

    return results


def summarize(results, phase):
    rows = [
        row for row in results
        if row["Phase"] == phase
    ]

    passed = sum(
        row["Outcome"] == "PASSED" for row in rows
    )

    failed = sum(
        row["Outcome"] == "FAILED" for row in rows
    )

    errors = sum(
        row["Outcome"] == "ERROR" for row in rows
    )

    timeouts = sum(
        row["Outcome"] == "TIMEOUT" for row in rows
    )

    return (
        f"{phase.upper().replace('_', ' ')}\n"
        f"Total Runs: {len(rows)}\n"
        f"Passed Runs: {passed}\n"
        f"Failed Runs: {failed}\n"
        f"Errors: {errors}\n"
        f"Timeouts: {timeouts}\n"
        f"Pass Rate: {passed / len(rows) * 100:.2f}%\n"
    )


def main():
    output_dir = create_run_directory()

    print("=" * 60)
    print("BOOKSTORE - ORDER-DEPENDENT TEST EXPERIMENT")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as directory:
        workspace = Path(directory)

        shutil.copytree(
            ROOT / "bookstore",
            workspace / "bookstore",
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc"
            )
        )

        before_results = run_experiment(
            workspace,
            output_dir,
            "before_fix",
            BEFORE_FIX
        )

        after_results = run_experiment(
            workspace,
            output_dir,
            "after_fix",
            AFTER_FIX
        )

    results = before_results + after_results

    with (output_dir / "flaky_results.csv").open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys())
        )

        writer.writeheader()
        writer.writerows(results)

    summary = (
        summarize(results, "before_fix")
        + "\n"
        + summarize(results, "after_fix")
        + "\nCause: Shared mutable test state.\n"
        + "Repair: Function-scoped pytest fixture.\n"
        + "Test orders were alternated deliberately.\n"
        + "Original application files were not modified.\n"
        + "Unstable tests were isolated from the final suite.\n"
    )

    (output_dir / "flaky_summary.txt").write_text(
        summary,
        encoding="utf-8"
    )

    print("\n" + "=" * 60)
    print(summary)
    print(f"Results saved to: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()