#!/usr/bin/env python3
"""Reconstruct typed training2971 and its complete original source lineage."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE_DIRECTORY = "tools/current_runtime/typed_training2962_v1"
BASE_PROFILE_SHA = "88ff42f2ee0004ea85c5aa32b1c5163ca8850c801406ccdb73a78ece323923b6"
BASE_COMPOSER_SHA = "45f14530e270de0f2ae92b5a0f36ef31356e51589bc454fc84a8a5dfad682499"
GRAFT_SHA = "8c48e7115e1dbfdf98742ecf8bffb6957a9bc20cb1f42a21f9abf27ceff9eb81"
PARTIAL_DIRECTORY = "tools/current_runtime/f64_partial_matmul_ad_v1"
PROCESS = "tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
CHECKER = "tools/current_runtime/typed_leaf_version2873_v1/basis-source-checker.py"
CHECKER_SHA = "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
DSL = "tools/current_runtime/f64_unary_input_matmul_ad_v1/basis-hia-dsl.py"
DIRECT_PINS = {
    PARTIAL_DIRECTORY + "/compose.py": "616f9b09d5dc15b0516cbc66f2f1583e2a836a4f5e070a7c47f7bdae82236bb5",
    DSL: "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77",
    PROCESS: PROCESS_SHA,
    CHECKER: CHECKER_SHA,
}
PINS = {
    "base2962": {"bytes": 9680608, "sha256": "4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"},
    "donor2850": {"bytes": 9482881, "sha256": "a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f"},
    "donor2859": {"bytes": 9511653, "sha256": "641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786"},
    "source": {"bytes": 9709380, "sha256": "e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa"},
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary source input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "source changed during read: " + str(path))
    return raw


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}

    def bind(path, expected=None):
        path = Path(path)
        raw = read(path)
        actual = pin(raw)
        if isinstance(expected, str):
            need(actual["sha256"] == expected, "SHA-256 mismatch: " + str(path))
        elif expected is not None:
            need(actual == expected, "complete source mismatch: " + str(path))
        resolved = path.resolve(strict=True)
        need(resolved.is_relative_to(ROOT), "repository source input required: " + str(path))
        need(str(resolved) not in inputs or inputs[str(resolved)] == actual, "bound input changed: " + str(path))
        inputs[str(resolved)] = actual
        return raw

    bind(Path(__file__))
    bind(HERE / "graft.py", GRAFT_SHA)
    base_root = ROOT / BASE_DIRECTORY
    base_profile = json.loads(bind(base_root / "profile.json", BASE_PROFILE_SHA))
    bind(base_root / "compose.py", BASE_COMPOSER_SHA)
    need(base_profile["functions"] == 2962 and base_profile["composer_sha256"] == BASE_COMPOSER_SHA
         and base_profile["source_sha256"] == PINS["base2962"]["sha256"], "complete fixed2962 profile")
    all_pins = {**base_profile["source_pins"], **DIRECT_PINS}
    for relative, digest in all_pins.items():
        need(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "bounded repository input")
        bind(ROOT / relative, digest)
    snapshots = []
    for relative in sorted(all_pins):
        if not relative.endswith("/source-index.json"):
            continue
        index_path = ROOT / relative
        index = json.loads(bind(index_path, all_pins[relative]))
        need(index["schema"] == "heptatorch.complete-hia-source-parts.v1", "complete inherited snapshot schema")
        payload = []
        for part in index["parts"]:
            need(not Path(part["path"]).is_absolute() and ".." not in Path(part["path"]).parts,
                 "bounded inherited source part")
            raw = bind(index_path.parent / part["path"], {key: part[key] for key in ("bytes", "sha256")})
            need(len(re.findall(rb'^fn ', raw, re.M)) == part["functions"], "complete inherited part census")
            payload.append(raw)
        need(pin(b"".join(payload)) == index["source"]
             and sum(part["functions"] for part in index["parts"]) == index["functions"],
             "complete inherited snapshot rejoined")
        snapshots.append({"path": relative, "source": index["source"], "parts": len(index["parts"]),
                          "functions": index["functions"]})
    need(len(snapshots) == 2 and sorted(row["functions"] for row in snapshots) == [2774, 2876],
         "both complete existing snapshots without duplicate source copies")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    supervisor = module("training2971_fixed_source_supervisor", ROOT / PROCESS)
    processes, parent_inputs = [], {}

    def execute(name, script, arguments):
        log = output / "processes" / name
        log.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        request = {"argv": command, "cwd": str(ROOT), "timeout_seconds": 240,
                   "supervisor": str(ROOT / PROCESS), "supervisor_sha256": PROCESS_SHA}
        dump(log / "request.json", request)
        receipt = supervisor.execute(command, log, 240, cwd=ROOT, mirror_stderr=True)
        need(receipt["argv"] == command and receipt["started"] is True and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
             and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
             and not receipt.get("running_descendants_after_cleanup") and not receipt.get("terminated_process_groups"),
             "complete successful actual source process: " + name)
        for channel in ("stdout", "stderr"):
            need(pin(read(log / ("runner." + channel)))
                 == {"bytes": receipt[channel + "_bytes"], "sha256": receipt[channel + "_sha256"]},
                 "complete source stream: " + name)
        need(receipt["stderr_bytes"] == 0 and json.loads(read(log / "runner.json")) == receipt,
             "complete clean source receipt: " + name)
        processes.append({"name": name, "request": request, "receipt": receipt,
                          "receipt_pin": pin(read(log / "runner.json"))})
        for filename in ("aggregate.hepta", "source-admission.json"):
            path = output / name / filename
            parent_inputs[str(path)] = pin(read(path))
        report = json.loads(read(output / name / "source-admission.json"))
        need(pin(read(output / name / "aggregate.hepta")) == PINS[name] and report["source"] == PINS[name],
             "complete exact emitted original source: " + name)
        return report

    base = execute("base2962", base_root / "compose.py", ["--output", output / "base2962"])
    need(base["functions"] == 2962, "complete2962 function count")
    for field, expected in base_profile["admission_required_fields"].items():
        need(type(base.get(field)) is type(expected) and base[field] == expected,
             "original2962 admission: " + field)
    for filename, identity in base["inputs"].items():
        bind(Path(filename), identity)
    parent_inputs.update(base["parent_inputs"])
    ancestor = output / "base2962/donor2850/aggregate.hepta"
    need(pin(read(ancestor)) == PINS["donor2850"], "actual already-reconstructed complete2850 donor ancestor")
    parent_inputs[str(ancestor)] = PINS["donor2850"]
    partial = execute("donor2859", ROOT / PARTIAL_DIRECTORY / "compose.py",
                      ["--parent", ancestor, "--dsl", ROOT / DSL, "--output", output / "donor2859"])
    need(partial["functions"] == 2859 and partial["whole_parent_inverse"] is True
         and partial["native_call_arity_checked"] is True and partial["native_call_DAG_checked"] is True
         and partial["external_ABI_unchanged"] is True and partial["changed_functions"] == ["partial_command"],
         "complete original2859 partial-backward gate")
    graft = module("training2971_fixed_graft", HERE / "graft.py")
    checker = module("training2971_fixed_source_checker", ROOT / CHECKER)
    source, report, delta = graft.generate(read(output / "base2962/aggregate.hepta"), read(ancestor),
                                          read(output / "donor2859/aggregate.hepta"), checker)
    need(pin(source) == PINS["source"] and report["functions"] == 2971, "exact full2971 source")
    for filename, identity in {**inputs, **parent_inputs}.items():
        need(pin(read(Path(filename))) == identity, "whole source input unchanged: " + filename)
    (output / "aggregate.hepta").write_bytes(source)
    (output / "complete-delta.hepta").write_bytes(delta)
    report.update(
        schema="heptatorch.unified-training2971.source.v1", status="PASS_UNIFIED_TRAINING2971_SOURCE_ONLY",
        source_sha256=PINS["source"]["sha256"],
        all_new_direct_call_arities_verified=report["all_native_call_arities_valid"],
        snapshot_source_rejoined_exactly=True, snapshot_subject="complete2876_parent", snapshot_parts=60,
        inherited_snapshots=snapshots, original_composer_reexecuted=True, all_original_source_gates_passed=True,
        original_composers_reexecuted=base["original_composers_reexecuted"] + ["f64_partial_matmul_ad_v1"],
        inputs=inputs, parent_inputs=parent_inputs, actual_source_processes=processes,
        qualification_scope="source and lineage only; this composer does not execute the numerical runtime")
    dump(output / "source-admission.json", report)
    print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256", "complete_parent_inverse",
                                                 "snapshot_source_rejoined_exactly", "all_original_source_gates_passed")},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
