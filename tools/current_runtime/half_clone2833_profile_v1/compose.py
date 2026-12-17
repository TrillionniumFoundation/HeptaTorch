#!/usr/bin/env python3
"""Rebuild the complete Half clone runtime from repository source alone."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_DIRECTORY = "tools/current_runtime/combined2806_profile_v1"
PARENT_PROFILE_SHA = "b4df02e71cd9045ac7b710bb28fd1dc6786c9ff56f518f5432c42f7f984b4cf4"
SOURCE = {"bytes": 9396091, "sha256": "ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820"}
DIRECT_PINS = {
    "tools/current_runtime/lowrank_half_clone2832_v1/compose.py": "1200374fd180e499e8095089d1d7e67d222a6b88d99dffdfa1b86122ca67c2d5",
    "tools/current_runtime/lowrank_half_clone2832_v1/basis-hia-dsl.py": "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77",
    "tools/current_runtime/lowrank_half_clone2833_v1/compose.py": "f87fb69ed139a4771e47cd5924d2694ab09d42157c39dc1d0c7d2bb46a934810",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}

    def bind(path, expected=None):
        path = Path(path)
        need(path.is_file() and not path.is_symlink(), "regular repository input: " + str(path))
        raw = path.read_bytes()
        actual = pin(raw)
        if isinstance(expected, str):
            need(actual["sha256"] == expected, "SHA-256 mismatch: " + str(path))
        elif expected is not None:
            need(actual == expected, "complete source mismatch: " + str(path))
        resolved = path.resolve(strict=True)
        need(resolved.is_relative_to(ROOT), "repository input required: " + str(path))
        need(str(resolved) not in inputs or inputs[str(resolved)] == actual,
             "input changed during composition: " + str(path))
        inputs[str(resolved)] = actual
        return raw

    parent_root = ROOT / PARENT_DIRECTORY
    profile = json.loads(bind(parent_root / "profile.json", PARENT_PROFILE_SHA))
    bind(parent_root / "compose.py", profile["composer_sha256"])
    for relative, digest in {**profile["source_pins"], **DIRECT_PINS}.items():
        bind(ROOT / relative, digest)
    bind(Path(__file__))
    # Refuse a changed source part before creating output, just as the original
    # snapshot composer does. Every inherited function remains an actual input.
    snapshot = ROOT / profile["snapshot_directory"]
    index = json.loads(bind(snapshot / "source-index.json"))
    for row in index["parts"]:
        bind(snapshot / row["path"], {key: row[key] for key in ("bytes", "sha256")})

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    processes = []

    def execute(name, script, arguments):
        log = output / "processes" / name
        log.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=240)
        (log / "stdout").write_bytes(result.stdout)
        (log / "stderr").write_bytes(result.stderr)
        receipt = {"argv": command, "exit_code": result.returncode,
                   "stdout_EOF": True, "stderr_EOF": True,
                   "stdout": pin(result.stdout), "stderr": pin(result.stderr)}
        save(log / "receipt.json", receipt)
        processes.append(receipt)
        if result.returncode or result.stderr:
            sys.stderr.buffer.write(result.stderr)
        need(result.returncode == 0 and not result.stderr, "original source composer failed: " + name)
        return json.loads((output / name / "source-admission.json").read_bytes())

    parent = execute("parent2806", parent_root / "compose.py", ["--output", output / "parent2806"])
    need(parent["source_sha256"] == profile["source_sha256"] and parent["functions"] == 2806,
         "complete exact2806 parent")
    for field, expected in profile["admission_required_fields"].items():
        need(parent[field] == expected and type(parent[field]) is type(expected),
             "original parent admission: " + field)
    previous = execute("half2832", ROOT / "tools/current_runtime/lowrank_half_clone2832_v1/compose.py",
                       ["--parent", output / "parent2806/aggregate.hepta", "--output", output / "half2832"])
    need(previous["functions"] == 2832 and previous["complete_parent_inverse"] is True
         and previous["full_call_graph_acyclic"] is True and previous["all_call_arities_valid"] is True,
         "original whole low-rank clone and ownership source checks")
    final = execute("half2833", ROOT / "tools/current_runtime/lowrank_half_clone2833_v1/compose.py",
                    ["--parent", output / "half2832/aggregate.hepta", "--output", output / "half2833"])
    source = (output / "half2833/aggregate.hepta").read_bytes()
    need(final["functions"] == 2833 and final["source"] == SOURCE and pin(source) == SOURCE
         and final["complete_parent_inverse"] is True and final["whole_parent_inverse"] is True
         and final["all_native_call_arities_and_DAG_checked"] is True
         and final["readonly_admission_bodies_unchanged"] is True,
         "original exact2833 whole source and leaf-Version checks")
    for name, identity in parent["inputs"].items():
        bind(Path(name), identity)
    parent_inputs = dict(parent["parent_inputs"])
    for stage in ("parent2806", "half2832", "half2833"):
        for filename in ("aggregate.hepta", "source-admission.json"):
            path = output / stage / filename
            parent_inputs[str(path)] = pin(path.read_bytes())
    for name, identity in {**inputs, **parent_inputs}.items():
        need(pin(Path(name).read_bytes()) == identity, "complete source input changed: " + name)
    (output / "aggregate.hepta").write_bytes(source)
    report = {
        "schema": "heptatorch.unified-half-clone2833.source.v1",
        "status": "PASS_UNIFIED_HALF_CLONE2833_SOURCE_ONLY", "functions": 2833,
        "source_sha256": SOURCE["sha256"], "source": SOURCE,
        "complete_parent_inverse": True, "whole_native_callgraph_acyclic": True,
        "all_new_direct_call_arities_verified": True, "all_original_source_gates_passed": True,
        "snapshot_source_rejoined_exactly": True, "snapshot_subject": "complete2774_parent",
        "snapshot_parts": 60, "original_composer_reexecuted": True,
        "original_composers_reexecuted": ["clone_view2774_v1", "combined_matmul2806_v1",
                                          "lowrank_half_clone2832_v1", "lowrank_half_clone2833_v1"],
        "inputs": inputs, "parent_inputs": parent_inputs, "processes": processes,
        "native_executed": False, "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    save(output / "source-admission.json", report)
    print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
