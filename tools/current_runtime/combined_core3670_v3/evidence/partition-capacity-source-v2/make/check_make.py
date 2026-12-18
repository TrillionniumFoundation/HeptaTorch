#!/usr/bin/env python3
"""Check complete Make inversion and actual source-only dry-run dependency order."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

HERE = Path(__file__).resolve().parent
PACKAGE = "tools/current_runtime/combined_core3670_v3"


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    frozen = {name: (HERE / name).read_bytes() for name in
              ("original-Makefile", "append.mk", "Makefile", "make-inverse.json")}
    inverse = json.loads(frozen["make-inverse.json"])
    require(pin(frozen["original-Makefile"]) == inverse["original"], "entire original Makefile")
    require(pin(frozen["append.mk"]) == inverse["append"], "entire append")
    require(pin(frozen["Makefile"]) == inverse["successor"], "entire successor")
    require(frozen["Makefile"] == frozen["original-Makefile"] + frozen["append.mk"],
            "whole original Makefile inverse, including every previous recipe byte")
    require(inverse["append_text"].encode() == frozen["append.mk"], "complete inverse text")
    observed = HERE / "dry-run-observed-v1"
    observed.mkdir(exist_ok=False)
    cwd = observed / "checkout with spaces"
    cwd.mkdir()
    runs = []

    def run(label, makefile, targets, overrides=()):
        command = ["make", "--no-print-directory", "-n", "-f", str(HERE / makefile),
                   *overrides, *targets]
        process = subprocess.run(command, cwd=cwd, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        (observed / (label + ".stdout")).write_bytes(process.stdout)
        (observed / (label + ".stderr")).write_bytes(process.stderr)
        require(process.returncode == 0 and not process.stderr, "complete successful dry run: " + label)
        commands = [shlex.split(line) for line in process.stdout.decode().replace("\\\n", "").splitlines()
                    if line.strip() and not line.startswith("make:")]
        runs.append({"label": label, "command": command, "cwd": str(cwd), "exit_code": process.returncode,
                     "stdout": pin(process.stdout), "stderr": pin(process.stderr), "complete_commands": commands})
        return commands

    basis = run("original-parent", "original-Makefile", ["weighted-rmsprop-saved3595-source"])
    require(basis and all(c[:4] == ["python3", "-I", "-S", "-B"] for c in basis),
            "original complete source-only command chain")
    final = run("successor-partition", "Makefile", ["combined-core3670-partition"])
    expected_compose = ["python3", "-I", "-S", "-B", PACKAGE + "/compose.py", "--parent",
                        "build/weighted-rmsprop-saved3595-source/aggregate.hepta", "--output",
                        "build/combined-core3670-source"]
    expected_partition = ["python3", "-I", "-S", "-B", PACKAGE + "/partition.py", "--runtime",
                          "build/combined-core3670-source/aggregate.hepta", "--rng",
                          str(cwd / PACKAGE / "frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"),
                          "--owners", str(cwd / PACKAGE / "frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"),
                          "--name", "combined-core-public3670", "--prefix", "combinedcore3670", "--output",
                          "build/combined-core3670-partition"]
    require(final == basis + [expected_compose, expected_partition],
            "all original commands in order, followed by exactly the composer and partitioner")
    together = run("successor-shared-parent", "Makefile",
                   ["combined-core3670-source", "combined-core3670-partition"])
    require(together == final, "shared parent and new source command each appear only once")
    changes = ("WEIGHTED_RMSPROP_SAVED3595_SOURCE_OUTPUT=build/parent with spaces",
               "COMBINED_CORE3670_SOURCE_OUTPUT=build/source with spaces",
               "COMBINED_CORE3670_PARTITION_OUTPUT=build/partition with spaces")
    spaces_basis = run("original-spaces-parent", "original-Makefile",
                       ["weighted-rmsprop-saved3595-source"], changes)
    spaces = run("successor-spaces-partition", "Makefile", ["combined-core3670-partition"], changes)
    space_compose = expected_compose.copy()
    space_compose[6] = "build/parent with spaces/aggregate.hepta"
    space_compose[8] = "build/source with spaces"
    space_partition = expected_partition.copy()
    space_partition[6] = "build/source with spaces/aggregate.hepta"
    space_partition[-1] = "build/partition with spaces"
    require(spaces == spaces_basis + [space_compose, space_partition], "all new path arguments preserve spaces")
    require(all((HERE / name).read_bytes() == raw for name, raw in frozen.items()),
            "all complete Make inputs unchanged")
    report = {"schema": "heptatorch.core3670.partition-make.actual-dry-run.v1",
              "status": "PASS_COMPLETE_MAKE_INVERSE_AND_SOURCE_ONLY_DRY_RUN",
              "inputs": {name: pin(raw) for name, raw in frozen.items()}, "runs": runs,
              "original_source_commands": len(basis), "new_source_commands": 2,
              "all_original_commands_preserved": True, "shared_dependencies_once": True,
              "paths_with_spaces_preserved": True, "all_inputs_unchanged": True,
              "source_producers_executed_by_this_check": False, "compiler_executed": False,
              "linker_executed": False, "runtime_executed": False, "torch_executed": False,
              "numerical_qualification_granted": False}
    (HERE / "make-check.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "original_source_commands", "new_source_commands")}))


if __name__ == "__main__":
    main()
