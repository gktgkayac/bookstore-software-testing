import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from mutants import MUTANTS


SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
RESULTS_DIR = SCRIPT_DIR / "results"


def create_run_directory():
    RESULTS_DIR.mkdir(exist_ok=True)

    number = 1
    while (RESULTS_DIR / f"run_{number:02d}").exists():
        number += 1

    directory = RESULTS_DIR / f"run_{number:02d}"
    directory.mkdir()

    return directory


def run_tests(workspace, starter_only, log_path):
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

    if starter_only:
        command.append("tests/test_starter.py")
    else:
        command.append("tests")

    killing_tests = []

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

        killing_tests = re.findall(
            r"^FAILED\s+(.+?)(?:\s+-\s+.*)?$",
            output,
            flags=re.MULTILINE
        )

        if result.returncode == 0:
            classification = "Survived"

        elif result.returncode == 1 and killing_tests:
            classification = "Killed"

        else:
            classification = "Invalid"

    except subprocess.TimeoutExpired as error:
        output = f"Test execution timed out.\n{error}"
        classification = "Timeout"

    log_path.write_text(
        "Command: " + " ".join(command)
        + "\n\n" + output,
        encoding="utf-8"
    )

    return classification, killing_tests


def calculate_score(results, suite):
    killed = sum(
        row[suite] == "Killed" for row in results
    )

    survived = sum(
        row[suite] == "Survived" for row in results
    )

    invalid = sum(
        row[suite] == "Invalid" for row in results
    )

    timeout = sum(
        row[suite] == "Timeout" for row in results
    )

    denominator = killed + survived

    score = (
        f"{killed / denominator * 100:.2f}%"
        if denominator else "N/A"
    )

    return (
        f"Killed: {killed}\n"
        f"Survived: {survived}\n"
        f"Invalid: {invalid}\n"
        f"Timeout: {timeout}\n"
        f"Provisional Mutation Score: {score}\n"
    )


def main():
    status = subprocess.check_output(
        ["git", "status", "--porcelain", "--", "bookstore"],
        cwd=ROOT,
        text=True
    )

    if status.strip():
        raise RuntimeError(
            "Application source contains changes. "
            "Restore the corrected baseline first."
        )

    output_dir = create_run_directory()
    results = []

    print("=" * 60)
    print("BOOKSTORE - CONTROLLED MUTATION EXPERIMENT")
    print("=" * 60)

    with tempfile.TemporaryDirectory() as directory:
        workspace = Path(directory)

        for folder in ("bookstore", "tests"):
            shutil.copytree(
                ROOT / folder,
                workspace / folder,
                ignore=shutil.ignore_patterns(
                    "__pycache__",
                    ".pytest_cache",
                    "*.pyc"
                )
            )

        print("\nChecking corrected baseline...")

        starter_baseline, _ = run_tests(
            workspace,
            True,
            output_dir / "baseline_starter.txt"
        )

        expanded_baseline, _ = run_tests(
            workspace,
            False,
            output_dir / "baseline_expanded.txt"
        )

        if (
            starter_baseline != "Survived"
            or expanded_baseline != "Survived"
        ):
            raise RuntimeError(
                "Both baseline test suites must pass."
            )

        print("Starter baseline: PASSED")
        print("Expanded baseline: PASSED\n")

        for mutant in MUTANTS:
            mutant_id = mutant["id"]

            mutant_dir = output_dir / mutant_id
            mutant_dir.mkdir()

            source = (
                workspace / "bookstore" / mutant["file"]
            )

            original_bytes = source.read_bytes()
            original_code = original_bytes.decode("utf-8")

            original = mutant["original"]
            mutated = mutant["mutated"]

            if original_code.count(original) != 1:
                raise RuntimeError(
                    f"{mutant_id}: Expected exactly one "
                    "matching expression."
                )

            line_number = (
                original_code[
                    :original_code.index(original)
                ].count("\n") + 1
            )

            mutated_code = original_code.replace(
                original, mutated, 1
            )

            print(
                f"{mutant_id} - {mutant['description']}"
            )

            try:
                source.write_bytes(
                    mutated_code.encode("utf-8")
                )

                starter, starter_killers = run_tests(
                    workspace,
                    True,
                    mutant_dir / "starter_results.txt"
                )

                expanded, expanded_killers = run_tests(
                    workspace,
                    False,
                    mutant_dir / "expanded_results.txt"
                )

                results.append({
                    "Mutant ID": mutant_id,
                    "File": mutant["file"],
                    "Line": line_number,
                    "Operator": mutant["operator"],
                    "Description": mutant["description"],
                    "Original Expression": original,
                    "Mutated Expression": mutated,
                    "Starter Result": starter,
                    "Expanded Result": expanded,
                    "Starter Killing Tests": "; ".join(
                        starter_killers
                    ),
                    "Expanded Killing Tests": "; ".join(
                        expanded_killers
                    )
                })

                print(f"  Starter:  {starter}")
                print(f"  Expanded: {expanded}")

            finally:
                source.write_bytes(original_bytes)

            print("  Corrected code restored.\n")

        final_result, _ = run_tests(
            workspace,
            False,
            output_dir / "final_restored_baseline.txt"
        )

        if final_result != "Survived":
            raise RuntimeError(
                "The restored baseline did not pass."
            )

    with (output_dir / "mutation_results.csv").open(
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
        "STARTER TEST SUITE\n"
        + calculate_score(results, "Starter Result")
        + "\nEXPANDED TEST SUITE\n"
        + calculate_score(results, "Expanded Result")
        + "\nEquivalent mutant assessment: Pending review\n"
        + "Final restored baseline: PASSED\n"
        + "Original application files were not modified.\n"
    )

    (output_dir / "mutation_summary.txt").write_text(
        summary,
        encoding="utf-8"
    )

    print("=" * 60)
    print(summary)
    print(f"Results saved to: {output_dir}")
    print("=" * 60)


if __name__ == "__main__":
    main()