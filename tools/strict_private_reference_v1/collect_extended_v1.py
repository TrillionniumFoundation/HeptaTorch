#!/usr/bin/env python3
"""Supervise four complete original extended-float private reference collectors.

Keep this outer launcher's complete source separately from the unchanged
collector source inventories. Each original process directory has five files
consumed by pin_reference.py. Partial attempts are never overwritten or resumed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPERVISOR = ROOT / "tests/current_runtime_process.py"
SUPERVISOR_SHA256 = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FAMILIES = ("unary", "comparison", "classification", "copysign")
TIMEOUT_SECONDS = 1800


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "isolated original source supervisor")
    prefix = args.prefix.resolve(strict=True)
    python = prefix / "bin/python3.12"
    copied = args.copied_manifest.resolve(strict=True)
    need(python.is_file() and not python.is_symlink(), "actual independent private interpreter")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    supervisor_raw = SUPERVISOR.read_bytes()
    need(identity(supervisor_raw)["sha256"] == SUPERVISOR_SHA256,
         "unchanged complete original process supervisor")
    source = Path(__file__).read_bytes()
    producer = output / "collection-producer"
    producer.mkdir()
    (producer / "collect_extended_v1.py").write_bytes(source)
    (producer / "current_runtime_process.py").write_bytes(supervisor_raw)
    supervisor = types.ModuleType("extended_reference_original_supervisor")
    supervisor.__file__ = str(SUPERVISOR)
    exec(compile(supervisor_raw, str(SUPERVISOR), "exec"), supervisor.__dict__)
    collector = ROOT / "tests/rankn_clone_float_extended_v1/reference.py"
    commands = {family: [str(python), "-I", "-B", str(collector), "--family", family,
                         "--prefix", str(prefix), "--copied-manifest", str(copied),
                         "--output", str(output / family)] for family in FAMILIES}
    save(output / "collection-inputs.json", dict(
        schema="heptatorch.extended-reference.collection-inputs.v1", commands=commands,
        timeout_seconds=TIMEOUT_SECONDS, producer=identity(source),
        original_supervisor=identity(supervisor_raw), inherited_native_qualification=False))
    completed = []
    try:
        for family in FAMILIES:
            directory = output / "processes" / family
            directory.mkdir()
            save(directory / "inputs.json", dict(command=commands[family], family=family))
            process = supervisor.execute(commands[family], directory, TIMEOUT_SECONDS, cwd=ROOT)
            save(directory / "process.json", process)
            need(process["argv"] == commands[family] and process["exit_code"] == 0
                 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                 and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
                 and process["cleanup_errors"] == []
                 and process["running_descendants_after_cleanup"] == [],
                 "complete actual reference collector: " + family)
            need({p.name for p in directory.iterdir()} == {
                "inputs.json", "process.json", "runner.json", "runner.stdout", "runner.stderr"},
                "all five original process files and no additions")
            need((directory / "runner.json").read_bytes() == (directory / "process.json").read_bytes(),
                 "same complete original supervisor receipt")
            completed.append(family)
            print(json.dumps(dict(family=family, exit_code=0, completed=len(completed))), flush=True)
        need(Path(__file__).read_bytes() == source and SUPERVISOR.read_bytes() == supervisor_raw,
             "outer launcher and complete original supervisor unchanged")
        save(output / "collection-report.json", dict(
            schema="heptatorch.extended-reference.collection.v1",
            status="PASS_FOUR_COMPLETE_REFERENCE_COLLECTOR_PROCESSES", families=completed,
            inputs=identity((output / "collection-inputs.json").read_bytes()),
            outer_producer=identity(source), complete_reference_pinning_required=True,
            native_executed=False, full_pytorch_rewrite_complete=False))
    except BaseException:
        save(output / "collection-failure.json", dict(
            status="FAIL_REFERENCE_COLLECTION", completed=completed, traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
