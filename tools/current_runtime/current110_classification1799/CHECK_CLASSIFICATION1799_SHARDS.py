#!/usr/bin/env python3
"""Exercise complete inventory transport, never claim a new numerical execution."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time
import zipfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def synthetic():
    base = "/fixture-only/heptatorch-current110-123-1/classification1799"
    numerical_root = base + "/actual-numerical"
    def row(path, index):
        return {"path": path, "bytes": 1, "sha256": hashlib.sha256(b"x").hexdigest(),
                "version": [1, index + 1, stat.S_IFREG | 0o600, 1, 1, 1700000000000000000, 1700000000000000001]}
    files = {}
    for i in range(35697):
        key = "REPORT.json" if i == 0 else "long-original-record-" + "a" * 170 + "/case-%05d/stdout" % i
        files[key] = row(numerical_root + "/" + key, i)
    inputs = list(files.values())
    inputs += [row(base + "/source/" + "b" * 180 + "/%05d" % i, 40000 + i) for i in range(36814 - len(inputs))]
    worker = {"schema": "fixture-only", "status": "PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON",
              "head": "a" * 40, "run_id": "123", "attempt": "1", "cases": 1799, "calls": 5397,
              "error_calls": 0, "input_files": inputs, "native_result": {"path": numerical_root + "/REPORT.json"},
              "complete_output_readback": {"path": base + "/COMPLETE_NUMERICAL_OUTPUTS.json"}}
    inventory = {"schema": "heptatorch.classification1799.ci-classification1799.complete-output-readback.v1",
                 "root": numerical_root, "files": files, "bytes": len(files), "allocated_bytes": 4096 * len(files),
                 "all1799_cases_and5397_calls": True, "all_original_gradient_and_negative_populations": True,
                 "entire_original24MiB_allocation_control_retained": True,
                 "complete_outputs_fully_read": True, "full_pytorch_rewrite_complete": False}
    copied = {"classification1799/actual-numerical/" + key:
              {"bytes": value["bytes"], "sha256": value["sha256"], "original_version": value["version"] + [1001, 1001]}
              for key, value in files.items()}
    return worker, inventory, copied, {"source": "synthetic complete 36814/35697-record metadata fixture",
                                      "historical_native_execution_inherited": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--historical-archive", type=Path)
    args = parser.parse_args(argv)
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(90)
    os.nice(19)
    started = time.monotonic()
    controls = args.controls.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and output.parent.resolve(strict=True) == output.parent, "fresh physical regression directory")
    output.mkdir(mode=0o700)
    M = module(controls / "BOUNDED_CLASSIFICATION_INVENTORIES.py", "_complete_inventory_regression")
    P = module(controls / "RUN_CI_CLASSIFICATION1799_PIPELINE.py", "_complete_inventory_pipeline_regression")
    N = module(controls / "READ_CLASSIFICATION1799_REPORTS.py", "_complete_inventory_artifact_regression")
    source_pins = {name: pin((controls / name).read_bytes()) for name in
                   ("BOUNDED_CLASSIFICATION_INVENTORIES.py", "RUN_CI_CLASSIFICATION1799_PIPELINE.py",
                    "READ_CLASSIFICATION1799_REPORTS.py", "CHECK_CLASSIFICATION1799_SHARDS.py")}
    checks = []
    def yes(name, function):
        result = function()
        checks.append({"name": name, "passed": True})
        return result
    def no(name, function):
        try:
            function()
        except (ValueError, KeyError, FileNotFoundError, TypeError, OSError) as exc:
            checks.append({"name": name, "rejected": True, "type": type(exc).__name__, "message": str(exc)})
            return
        raise ValueError("invalid collection accepted: " + name)
    if args.historical_archive is None:
        worker, inventory, copied, origin = synthetic()
        worker_raw, inventory_raw = encode(worker), encode(inventory)
    else:
        archive = args.historical_archive.resolve(strict=True)
        original_bytes = archive.read_bytes()
        need(pin(original_bytes) == {"bytes": 79945722, "sha256": "d46967aafd187d70e5dce54da837367f9c5f7970bdc0f82099e545bfb6d81ac4"},
             "entire original failed run archive identity")
        with zipfile.ZipFile(archive) as handle:
            worker_raw = handle.read("native-root/classification1799/REPORT.json")
            inventory_raw = handle.read("native-root/classification1799/COMPLETE_NUMERICAL_OUTPUTS.json")
            capture = M.parse(handle.read("READBACK.json"))
            copied = capture["complete_files"]
        worker, inventory = M.parse(worker_raw), M.parse(inventory_raw)
        need((len(worker_raw), len(inventory_raw), len(worker["input_files"]), len(inventory["files"]))
             == (17761467, 20896317, 36814, 35697), "complete historical failing report and index")
        origin = {"source": "whole original run52918443892 report/index bytes", "archive": pin(original_bytes),
                  "historical_native_execution_inherited": False}
        del original_bytes
    original_inputs, original_files = worker["input_files"], inventory["files"]
    need(len(worker_raw) > 16777216 and len(inventory_raw) > 16777216, "both original oversized metadata regressions")
    original_root = output / "original-layout"
    original_root.mkdir()
    (original_root / "REPORT.json").write_bytes(worker_raw)
    (original_root / "COMPLETE_NUMERICAL_OUTPUTS.json").write_bytes(inventory_raw)
    no("original unchanged16MiB guard rejects complete worker report", lambda: P.whole(original_root / "REPORT.json"))
    no("original unchanged16MiB guard rejects complete numerical index", lambda: P.whole(original_root / "COMPLETE_NUMERICAL_OUTPUTS.json"))
    root = output / "transport-root"
    stage = root / "classification1799"
    stage.mkdir(parents=True)
    worker = copy.deepcopy(worker)
    inventory = dict(inventory)
    worker["input_files"] = yes("write all36814 original input identities without omission",
        lambda: M.write_collection(stage, "complete-input-files", original_inputs))
    inventory["files"] = yes("write all35697 complete numerical file identities without omission",
        lambda: M.write_collection(stage, "complete-numerical-files", original_files))
    inventory["schema"] = "heptatorch.classification1799.ci-classification1799.complete-output-readback.v2"
    worker["inventory_format"] = "complete-bounded-shards-v1"
    restored_inputs, restored_files = [], {}
    yes("read every input shard and compare every original seven-field physical identity",
        lambda: M.read_collection(stage, worker["input_files"], "complete-input-files", visit=lambda key, row: restored_inputs.append(row)))
    yes("read every numerical shard including all whole original content pins",
        lambda: M.read_collection(stage, inventory["files"], "complete-numerical-files", visit=lambda key, row: restored_files.__setitem__(key, row)))
    need(restored_inputs == original_inputs and restored_files == original_files,
         "complete original collections restored exactly, not samples or aggregate counts")
    inventory_new = encode(inventory)
    worker["complete_output_readback"].update(pin(inventory_new))
    worker_new = encode(worker)
    (stage / "COMPLETE_NUMERICAL_OUTPUTS.json").write_bytes(inventory_new)
    (stage / "REPORT.json").write_bytes(worker_new)
    copied = copy.deepcopy(copied)
    for name, raw in (("REPORT.json", worker_new), ("COMPLETE_NUMERICAL_OUTPUTS.json", inventory_new)):
        copied["classification1799/" + name] = pin(raw)
    need(len(worker_new) <= N.REPORT_LIMIT and len(inventory_new) <= N.REPORT_LIMIT == 8388608,
         "compact reports retain original8MiB artifact boundary")
    P.WATCH.clear()
    yes("unchanged pipeline per-file guard accepts complete compact worker", lambda: P.whole(stage / "REPORT.json"))
    yes("unchanged pipeline per-file guard accepts complete compact numerical index", lambda: P.whole(stage / "COMPLETE_NUMERICAL_OUTPUTS.json"))
    stage_summary = yes("live pipeline reads all bounded shards under unchanged16MiB ordinary-file guard",
        lambda: M.verify_stage(stage, worker, inventory, P.whole))
    for path, row in list(P.WATCH.items()):
        P.whole(Path(path), (row["bytes"], row["sha256"]))
    artifact_summary = yes("artifact reader binds every numerical identity to complete copied evidence metadata",
        lambda: N.complete_inventory_reports(root, copied))
    need(stage_summary == artifact_summary, "same complete logical records at both consumer boundaries")
    directory = stage / "complete-input-files"
    index_path = directory / "INDEX.json"
    index_raw = index_path.read_bytes()
    index = M.parse(index_raw)
    reference = worker["input_files"]
    need(len(index["shards"]) > 2, "regression spans multiple bounded shards")
    def read_ref(ref=reference):
        return M.read_collection(stage, ref, "complete-input-files")
    def index_change(label, alter):
        mutated = copy.deepcopy(index)
        alter(mutated)
        raw = M.encode(mutated)
        index_path.write_bytes(raw)
        ref = dict(reference, manifest=pin(raw))
        no(label, lambda: read_ref(ref))
        index_path.write_bytes(index_raw)
    for name, value in (("schema", "wrong"), ("kind", "complete-numerical-files"), ("shape", "mapping"),
                        ("records", -1), ("records", True), ("records_bytes", M.COLLECTION_LIMIT + 1),
                        ("records_sha256", "0" * 64), ("shard_limit", M.SHARD_LIMIT + 1)):
        index_change("malformed manifest " + name + " " + str(value), lambda j, name=name, value=value: j.update({name: value}))
    index_change("missing final shard with rebound manifest", lambda j: j["shards"].pop())
    index_change("reordered complete shard sequence", lambda j: j["shards"].reverse())
    index_change("wrong first record offset", lambda j: j["shards"][1].update(first_record=0))
    index_change("wrong shard record population", lambda j: j["shards"][0].update(records=1))
    index_change("oversized shard declaration", lambda j: j["shards"][0].update(bytes=M.SHARD_LIMIT+1))
    index_change("nested shard path traversal", lambda j: j["shards"][0].update(name="../00000.jsonl"))
    index_change("extra undeclared manifest field", lambda j: j.update(extra=True))
    first_path = directory / index["shards"][0]["name"]
    first_raw = first_path.read_bytes()
    first_path.unlink()
    no("missing actual complete shard", read_ref)
    first_path.write_bytes(first_raw)
    extra = directory / "unlisted.jsonl"
    extra.write_bytes(b"{}\n")
    no("extra physical shard cannot be ignored", read_ref)
    extra.unlink()
    first_path.write_bytes(first_raw[:-1] + b" ")
    no("changed final byte under original shard identity", read_ref)
    first_path.write_bytes(first_raw)
    renamed = output / "linked-shard"
    first_path.rename(renamed)
    first_path.symlink_to(renamed)
    no("symlink shard refused", read_ref)
    first_path.unlink()
    renamed.rename(first_path)
    os.link(first_path, renamed)
    no("multiple physical links refused", read_ref)
    renamed.unlink()
    no("duplicate manifest JSON fields", lambda: M.parse(b'{"records":1,"records":1}'))
    no("nonfinite manifest field", lambda: M.parse(b'{"records":NaN}'))
    no("reference directory traversal", lambda: M.read_collection(stage, dict(reference, directory="../complete-input-files"), "complete-input-files"))
    def shard_change(label, number, transform):
        path = directory / index["shards"][number]["name"]
        before = path.read_bytes()
        after = transform(before)
        path.write_bytes(after)
        modified = copy.deepcopy(index)
        modified["shards"][number].update(pin(after))
        raw = M.encode(modified)
        index_path.write_bytes(raw)
        no(label, lambda: read_ref(dict(reference, manifest=pin(raw))))
        path.write_bytes(before)
        index_path.write_bytes(index_raw)
    shard_change("truncated EOF even with rebound shard digest", 0, lambda raw: raw[:-1])
    shard_change("duplicate record across shard boundary", 1,
                 lambda raw: first_raw.splitlines(keepends=True)[0] + b"".join(raw.splitlines(keepends=True)[1:]))
    shard_change("extra complete record with rebound shard digest", 0, lambda raw: raw + raw.splitlines(keepends=True)[0])
    def malformed_record(raw):
        lines = raw.splitlines(keepends=True)
        row = M.parse(lines[0]); row["version"][4] += 1
        return M.encode(row) + b"".join(lines[1:])
    shard_change("file length disagrees with complete physical version", 0, malformed_record)
    # This API tests the complete metadata-to-artifact relation. The collector's
    # original complete physical copy and reread functions are separately retained.
    bad_copied = copy.deepcopy(copied)
    first_key = "classification1799/actual-numerical/" + next(iter(original_files))
    bad_copied[first_key]["sha256"] = "0" * 64
    no("numerical transported bytes disagree with complete original index", lambda: N.complete_inventory_reports(root, bad_copied))
    bad_worker = copy.deepcopy(worker); bad_worker["native_result"]["path"] = "/wrong/REPORT.json"
    no("wrong original numerical root", lambda: M.verify_stage(stage, bad_worker, inventory))
    bad_inventory = dict(inventory, allocated_bytes=209715201)
    no("unchanged200MiB numerical allocation boundary", lambda: M.verify_stage(stage, worker, bad_inventory))
    yes("all complete original records remain readable after rejection fixtures", read_ref)
    for name, wanted in source_pins.items():
        need(pin((controls / name).read_bytes()) == wanted, "whole regression source unchanged")
    report = {"schema": "heptatorch.classification1799.complete-inventory-regression.v1",
              "status": "PASS_COMPLETE_INVENTORY_LAYOUT_AND_REFUSALS_ONLY", "origin": origin,
              "checks": checks, "checks_count": len(checks), "refusals": sum(row.get("rejected", False) for row in checks),
              "original_worker": pin(worker_raw), "original_numerical_index": pin(inventory_raw),
              "compact_worker": pin(worker_new), "compact_numerical_index": pin(inventory_new),
              "input_records": len(original_inputs), "numerical_records": len(original_files),
              "complete_record_equality": True, "pipeline_readback": stage_summary, "artifact_readback": artifact_summary,
              "original16MiB_and8MiB_limits_unchanged": True, "original200MiB_numerical_limits_unchanged": True,
              "source_pins": source_pins, "elapsed_seconds": time.monotonic()-started,
              "local_controls": {"cpu_seconds": 60, "wall_alarm_seconds": 90, "address_space_bytes": 2147483648, "nice_increment": 19},
              "native_executed": False, "Torch_executed": False, "SOURCE_admission": None,
              "new_formal_pipeline_qualification": None, "full_pytorch_rewrite_complete": False}
    raw = encode(report)
    (output / "REPORT.json").write_bytes(raw)
    print(json.dumps({"status": report["status"], "checks": len(checks), "refusals": report["refusals"],
                      "elapsed_seconds": report["elapsed_seconds"], "report": pin(raw)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
