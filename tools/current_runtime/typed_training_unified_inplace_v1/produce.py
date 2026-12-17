#!/usr/bin/env python3
"""Reconstruct exact3056 from repository inputs through every original source gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PREFIX = "tools/current_runtime/typed_training_unified_inplace_v1/"
OWN = ("produce.py", "producer-lock.json", "PRODUCE.md")
SOURCE = {"bytes": 9998305, "sha256": "7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397"}
BASE = {"bytes": 9503602, "sha256": "78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e"}
FUNCTION_COUNTS = [2971, 2925, 2946, 2962, 2975, 2986, 2990, 3056]
STAGE_NAMES = ["canonical2971", "mutation2925", "clone2946", "elementary2962",
               "half2975", "scalar2986", "training2990", "joint3056"]
RESOURCE = "tools/ci/common2699_original_groups_v1/resource.py"
RESOURCE_PIN = {"bytes": 7709, "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"}
PROCESS = "tests/current_runtime_process.py"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "file changed during whole read: " + str(path))
    return raw


def snapshot(path):
    path = Path(path)
    before = path.lstat()
    raw = read(path)
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "file changed during physical census: " + str(path))
    return dict(identity(raw), mode=stat.S_IMODE(after.st_mode),
                physical={key: getattr(after, key) for key in FIELDS})


def dump(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def bounded_path(root, relative):
    p = Path(relative)
    need(isinstance(relative, str) and not p.is_absolute() and ".." not in p.parts
         and str(p) == relative, "bounded canonical repository path")
    target = root / p
    need(target.resolve(strict=True) == target and target.is_relative_to(root),
         "repository path must not traverse a symlink: " + relative)
    return target


def load_lock():
    raw = read(HERE / "producer-lock.json")
    lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.unified-inplace3056.producer-lock.v1"
         and len(lock["files"]) == 289, "complete fixed source lock")
    need([x["name"] for x in lock["stages"]] == STAGE_NAMES
         and [x["functions"] for x in lock["stages"]] == FUNCTION_COUNTS
         and lock["stages"][-1]["source"] == SOURCE, "all eight exact source stages")
    need({key: lock["canonical_base"][key] for key in ("bytes", "sha256")} == BASE
         and lock["canonical_base"]["relative_path"] == "canonical2971/base2962/base2914/aggregate.hepta",
         "actual common2914 is reconstructed by the original canonical composer")
    need(len(lock["canonical_input_paths"]) == 213
         and set(lock["canonical_input_paths"]) <= set(lock["files"]), "all original213 canonical inputs")
    need(lock["original_resource"] == RESOURCE and lock["files"][RESOURCE] == RESOURCE_PIN
         and lock["original_process"] == PROCESS and lock["files"][PROCESS]["sha256"] == PROCESS_SHA,
         "whole original source resource and process supervisors")
    limits = dict(startup_disk_bytes=8*(1 << 30), disk_reserve_bytes=2*(1 << 30),
                  startup_memory_bytes=3*(1 << 30), memory_reserve_bytes=2*(1 << 30),
                  group_output_cap_bytes=512*(1 << 20), stop_before_group_bytes=480*(1 << 20),
                  sample_interval_seconds=2, timeout_seconds=600)
    need(lock["source_resource_profile"] == limits, "unchanged explicit source reconstruction resource profile")
    need(all(lock[k] is False for k in ("registry_modified", "default_profile_modified",
                                        "native_executed", "numerical_qualification_granted")),
         "source reconstruction scope only")
    return lock, raw


def source_paths(repository=None):
    root = HERE.parents[2] if repository is None else Path(repository).resolve(strict=True)
    lock, _ = load_lock()
    return tuple(bounded_path(root, p) for p in sorted(set(lock["files"]) | {PREFIX + n for n in OWN}))


def capture(root, lock):
    result = {}
    for relative in sorted(set(lock["files"]) | {PREFIX + n for n in OWN}):
        path = bounded_path(root, relative)
        actual = snapshot(path)
        if relative in lock["files"]:
            pin = lock["files"][relative]
            need(actual["sha256"] == pin["sha256"]
                 and ("bytes" not in pin or actual["bytes"] == pin["bytes"]),
                 "complete fixed producer identity: " + relative)
        result[relative] = actual
    need(len(result) == 292, "all289 fixed sources and three new producer files")
    return result


def make_plan(root, output, lock):
    commands = []
    for row in lock["stages"]:
        script = root / "tools/current_runtime" / row["package"] / "compose.py"
        argv = [sys.executable, "-I", "-S", "-B", str(script)]
        if row["kind"] != "canonical":
            argv += ["--parent", str(output / row["parent"] / "aggregate.hepta"),
                     "--repository", str(root)]
        if row["kind"] == "join":
            argv += ["--base", str(output / lock["canonical_base"]["relative_path"]),
                     "--canonical", str(output / "canonical2971/aggregate.hepta")]
        argv += ["--output", str(output / row["name"])]
        commands.append(dict(row, argv=argv, cwd=str(root), timeout_seconds=600))
    need([c["name"] for c in commands] == STAGE_NAMES, "complete sequential source plan")
    return dict(schema="heptatorch.unified-inplace3056.source-plan.v1",
                repository=str(root), output=str(output), stages=commands,
                existing_aggregate_inputs=[], all_original_composers_executed_unmodified=True,
                native_executed=False, numerical_qualification_granted=False,
                registry_modified=False, default_profile_modified=False,
                resource_profile=lock["source_resource_profile"])


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def validate_process(control, receipt, argv):
    need(receipt["argv"] == argv and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt.get("cleanup_errors")
         and not receipt.get("running_descendants_after_cleanup")
         and not receipt.get("terminated_process_groups")
         and receipt.get("resource_violation") is None, "complete successful source process")
    for channel in ("stdout", "stderr"):
        need(identity(read(control / ("runner." + channel)))
             == {"bytes": receipt[channel + "_bytes"], "sha256": receipt[channel + "_sha256"]},
             "entire original source process stream: " + channel)
    need(receipt["stderr_bytes"] == 0 and json.loads(read(control / "runner.json")) == receipt,
         "complete clean original process receipt")
    resources = json.loads(read(control / "resource-report.json"))
    need(resources["final_resource_violation"] is None
         and resources["actual_process_resource_violation"] is None
         and resources["complete_original_process_inverse"]["complete_original_file_inverse"] is True,
         "all original process and resource predicates")
    return dict(receipt=identity(read(control / "runner.json")),
                resources=identity(read(control / "resource-report.json")),
                stdout=identity(read(control / "runner.stdout")),
                stderr=identity(read(control / "runner.stderr")))


def validate_source(root, output, row, lock):
    stage = output / row["name"]
    source = read(stage / "aggregate.hepta")
    proof = json.loads(read(stage / "source-admission.json"))
    need(identity(source) == row["source"] and proof["source"] == row["source"]
         and proof["functions"] == row["functions"] and proof["status"] == row["status"],
         "complete original source admission: " + row["name"])
    names = re.findall(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", source, re.M)
    need(len(names) == len(set(names)) == row["functions"], "whole source function census")
    if row["kind"] == "canonical":
        profile = json.loads(read(root / lock["canonical_profile"]))
        for field, expected in profile["admission_required_fields"].items():
            need(type(proof.get(field)) is type(expected) and proof[field] == expected,
                 "original canonical2971 source predicate: " + field)
        need(identity(read(output / lock["canonical_base"]["relative_path"])) == BASE,
             "complete actual2914 base produced without a supplied aggregate")
    else:
        need(proof["native_executed"] is False and proof["runtime_qualified"] is False,
             "source admission must not transfer numerical qualification")
        if "complete_source_proof" in proof:
            need(proof["complete_source_proof"]["complete_parent_inverse"] is True
                 and proof["all_inputs_unchanged"] is True, "whole original layered source inverse")
        else:
            need(proof["complete_parent_inverse"] is True
                 and proof["all_complete_inputs_unchanged"] is True, "whole original joined source inverse")
    return dict(source=row["source"], functions=row["functions"], status=proof["status"],
                source_admission=identity(read(stage / "source-admission.json")))


def inventory(output):
    rows = {}
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(), "no source-output inventory escape")
        if path.is_dir():
            continue
        rows[str(path.relative_to(output))] = snapshot(path)
    return rows


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, default=HERE.parents[2])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--plan", action="store_true", help="validate all inputs and print the full eight-stage plan only")
    args = parser.parse_args()
    root = args.repository.resolve(strict=True)
    need(HERE == root / PREFIX.rstrip("/"), "execute the actual producer in its declared repository")
    output = args.output.resolve()
    need(not output.exists() and not output.is_relative_to(root) and not root.is_relative_to(output),
         "fresh disjoint source-output root")
    lock, lock_raw = load_lock()
    plan = make_plan(root, output, lock)
    if args.plan:
        before = capture(root, lock)
        need(capture(root, lock) == before and read(HERE / "producer-lock.json") == lock_raw,
             "all full source-plan inputs unchanged")
        print(json.dumps(dict(plan, status="PASS_COMPLETE_SOURCE_PLAN_ONLY", source_inputs=before,
                              source_stages_executed=False), sort_keys=True))
        return 0
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    result = dict(schema="heptatorch.unified-inplace3056.source-production.v1",
                  status="RUNNING", native_executed=False, numerical_qualification_granted=False,
                  registry_modified=False, default_profile_modified=False, stages=[])
    try:
        dump(output / "plan.json", plan)
        before = capture(root, lock)
        dump(output / "inputs-before.json", before)
        resource = module("unified3056_original_source_resource", root / RESOURCE)
        observation = resource.observation(output, output)
        dump(output / "startup-resource.json", dict(profile=lock["source_resource_profile"], actual=observation))
        need(resource.violation(observation, lock["source_resource_profile"], startup=True) is None,
             "original source reconstruction startup limits")
        for row in plan["stages"]:
            control = output / "processes" / row["name"]
            request_path = output / (row["name"] + ".request.json")
            dump(request_path, row)
            receipt = resource.execute(row["argv"], control, row["timeout_seconds"],
                                       output, output, lock["source_resource_profile"])
            process_pins = validate_process(control, receipt, row["argv"])
            admission = validate_source(root, output, row, lock)
            need(capture(root, lock) == before, "every full repository input unchanged after " + row["name"])
            result["stages"].append(dict(name=row["name"], request=identity(read(request_path)),
                                         process=process_pins, admission=admission))
            print(json.dumps(dict(stage=row["name"], status="PASS_COMPLETE_ORIGINAL_SOURCE_GATE",
                                  source=row["source"], functions=row["functions"]), sort_keys=True), flush=True)
        after = capture(root, lock)
        dump(output / "inputs-after.json", after)
        need(before == after and read(HERE / "producer-lock.json") == lock_raw,
             "all complete original and new source inputs unchanged")
        final = resource.observation(output, output)
        need(resource.violation(final, lock["source_resource_profile"]) is None, "final source resource limits")
        members = inventory(output)
        dump(output / "complete-output-inventory.json", members)
        need(all(snapshot(output / path) == item for path, item in members.items()),
             "all complete source outputs and original process streams unchanged")
        result.update(status="PASS_ALL_ORIGINAL_SOURCE_GATES_REPRODUCED_EXACT3056",
                      source=SOURCE, functions=3056, supplied_aggregate_inputs=[],
                      exact_base2914=BASE, complete_original_stage_count=8,
                      original_canonical_profile=identity(read(root / lock["canonical_profile"])),
                      all_repository_inputs_unchanged=True, repository_input_count=len(before),
                      complete_output_inventory=identity(read(output / "complete-output-inventory.json")),
                      complete_output_files=len(members), final_resource=final,
                      build_arguments=dict(parent=str(output / "training2990/aggregate.hepta"),
                                           base=str(output / lock["canonical_base"]["relative_path"]),
                                           canonical=str(output / "canonical2971/aggregate.hepta")))
    except BaseException:
        result.update(status="FAIL_SOURCE_PRODUCTION_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        result["elapsed_seconds"] = time.monotonic() - started
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "source", "functions",
                                                  "complete_original_stage_count", "native_executed",
                                                  "numerical_qualification_granted")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
