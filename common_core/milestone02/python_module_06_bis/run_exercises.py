#!/usr/bin/env python3

# Module 06 delivers its test scripts at the module root (ex3/ and ex4/ are
# packages, not standalone scripts), so this launcher runs the root scripts.
# The mypy [override] and [arg-type] errors in ex0-ex2 are expected: the
# subject asks for them on purpose (LSP violation, explained in the artifact).

import os
import subprocess

script_directory = os.path.dirname(os.path.abspath(__file__))

root_scripts = [
    "data_processor.py",
    "data_stream.py",
    "data_pipeline.py",
    "battle.py",
    "capacitor.py",
    "tournament.py",
]


def run_command(msg: str, command: list[str]) -> None:
    print("=" * 40)
    print(msg)
    print("=" * 40, flush=True)
    subprocess.run(command, cwd=script_directory)


run_command("🔍 Running mypy . --strict", ["mypy", ".", "--strict"])
run_command("🔍 Running flake8", ["flake8"])
print()

for script in root_scripts:
    print("=" * 40)
    print(f"Running {script}...\n---", flush=True)
    subprocess.run(["python3", script], cwd=script_directory)
    print("---\n")
