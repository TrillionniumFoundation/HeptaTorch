#!/usr/bin/env python3
"""Run the complete original Int64 native94, pure94 and fixed92 on exact a38."""
import gzip
import hashlib
import importlib.util
import json
import os
import stat
import sys
import traceback
from pathlib import Path

ROOT = Path("/data/heptatorch-native-gap-r6-int64-a38-original94-r151-v1")
REPO = ROOT / "repository"
GATE = ROOT / "gate"
PACKAGE = REPO / "tests/int64_matmul3397_r151_v1"
SOURCE_PATH = Path("/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/source-inputs/out/aggregate.hepta")
CAPSULE = dict(bytes=553167, sha256="0c2790c3473a5974e48f10e6772f5d130fec5317d88446d25bd9bcbf19efa09d")
CONFIG = dict(bytes=3084, sha256="5064524ad212f687589e6484ffe41096c49c45aa7388a45ac7df78dc025063d6")
INPUTS = {}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, wanted=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve() == path and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete original94 input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete original94 file " + str(path))
    need(wanted is None or pin(raw) == wanted, "whole original94 identity " + str(path))
    return raw

def bind(path, wanted=None):
    raw = read(path, wanted)
    actual = pin(raw)
    need(str(path) not in INPUTS or INPUTS[str(path)] == actual, "stable bound input " + str(path))
    INPUTS[str(path)] = actual
    return raw

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def terminal_ok(receipt, label):
    need(receipt.get("started") is True and receipt.get("exit_code") == 0
         and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
         and receipt.get("stderr_bytes") == 0 and receipt.get("forced_cleanup") is False
         and not any(receipt.get(k) for k in ("timed_out", "execution_error", "cleanup_errors",
                "terminated_process_groups", "running_descendants_after_cleanup")),
         "complete original process constraints " + label)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated controller flags")
    capsule_raw = bind(ROOT / "source-capsule.json", CAPSULE)
    capsule = json.loads(capsule_raw)
    need(len(capsule["files"]) == 55, "all original41, successor7 and shared7 files")
    for relative, row in capsule["files"].items():
        need(not Path(relative).is_absolute() and ".." not in Path(relative).parts, "bounded frozen code member")
        need(bind(REPO / relative, row["pin"]) == row["text"].encode(), "entire exact frozen code member")
    config_raw = bind(ROOT / "config.json", CONFIG)
    need(config_raw == capsule["config"]["text"].encode(), "entire frozen runtime configuration")
    config = json.loads(config_raw)
    bind(Path(__file__).resolve())
    bind(SOURCE_PATH, config["source"])
    P = module(REPO / "tests/int64_matmul3033_v1/basis-native/basis/process.py", "whole_original9586_int64_process")
    need(pin(bind(REPO / "tests/int64_matmul3033_v1/basis-native/basis/process.py"))
         == dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
         "entire unchanged original process supervisor")
    GATE.mkdir()
    (GATE / "controls").mkdir()
    result = dict(schema="heptatorch.original-int64-94.actual-a38-launch.r151.v1",
                  status="FAIL_ORIGINAL94_A38_ATTEMPT_RETAINED", source=config["source"],
                  native=config["image"], source_capsule=CAPSULE, config=CONFIG, inputs=INPUTS,
                  processes=[], error=None, actual_reference_rerun=False, Torch_executed=False,
                  old_unknown_jobs_replayed=False, previous_numerical_qualification_transferred=False,
                  default_runtime_promoted=False, full_pytorch_rewrite_complete=False)
    def execute(label, argv, timeout):
        directory = GATE / "controls" / label
        directory.mkdir()
        save(directory / "request.json", dict(argv=argv, cwd=str(GATE), timeout_seconds=timeout,
                                             complete_controller=pin(read(Path(__file__).resolve()))))
        receipt = P.execute(argv, directory, timeout, cwd=GATE, mirror_stderr=True)
        save(directory / "receipt.json", receipt)
        result["processes"].append(dict(label=label, process=receipt))
        terminal_ok(receipt, label)
    try:
        execute("complete-source-and-all10-contracts",
                [sys.executable, "-I", "-S", "-B", str(PACKAGE / "source-check.py"),
                 "--current-source", str(SOURCE_PATH), "--output", str(GATE / "source-check")], 900)
        source_raw = read(GATE / "source-check/report.json")
        source = json.loads(source_raw)
        need(source["status"] == "PASS_COMPLETE3397_SUITE_SOURCE_FORMAT_ONLY"
             and source["current3397_source"] == config["source"]
             and len(source["complete_original_view_contracts"]) == 10
             and source["native_executed"] is False and source["Torch_executed"] is False,
             "all complete original source and ten source-contract predicates")
        execute("original94-native-pure-fixed92",
                [sys.executable, "-I", "-S", "-B", str(PACKAGE / "run.py"),
                 "--config", str(ROOT / "config.json"), "--config-sha256", CONFIG["sha256"],
                 "--output", str(GATE / "runtime")], 25200)
        runtime_raw = read(GATE / "runtime/report.json")
        runtime = json.loads(runtime_raw)
        need(runtime["status"] == "PASS_NEW3397_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT"
             and runtime["native_cases"] == 94 and runtime["normal_forwards"] == 80 and runtime["values"] == 351
             and runtime["matmul_refusals"] == 11 and runtime["UInt64_factory_only_controls"] == 1
             and runtime["resource_controls"] == 2 and runtime["reference_cases"] == 92
             and runtime["native_Torch_fields"] == 3668 and runtime["all_inputs_unchanged"] is True
             and runtime["original_raw_replay_complete"] is True and runtime["actual_reference_rerun"] is False,
             "entire unchanged94 native/pure/fixed92 strict population")
        need(list(runtime["processes"]) == sorted(runtime["processes"]), "complete saved stage mapping")
        need(set(runtime["processes"]) == {"prepare-source", "observer-source", "UInt64-factory-control",
                                          "native94", "pure94", "strict-source", "strict92"},
             "all seven original stages")
        for label, receipt in runtime["processes"].items():
            terminal_ok(receipt, "original-" + label)
        for path, wanted in INPUTS.items():
            need(pin(read(Path(path))) == wanted, "all full launch code/source inputs unchanged")
        result.update(status="PASS_ORIGINAL94_A38_NATIVE_PURE_AND_FIXED92_STRICT",
                      source_check=pin(source_raw), complete_runtime=pin(runtime_raw),
                      cases=94, numeric_forwards=80, values=351, matmul_refusals=11,
                      UInt64_factory_only_controls=1, resource_controls=2, reference_cases=92,
                      native_Torch_fields=3668, frames=runtime["frames"], Owner_endpoints=runtime["Owner_endpoints"],
                      all_complete_inputs_unchanged=True, original_raw_replay_complete=True)
    except BaseException:
        result["error"] = traceback.format_exc()
    finally:
        tree = {}
        for path in sorted(GATE.rglob("*")):
            if path.is_file():
                raw = read(path)
                tree[path.relative_to(GATE).as_posix()] = dict(**pin(raw), mode=stat.S_IMODE(path.stat().st_mode))
        save(ROOT / "complete-output-tree.json", tree)
        transport = ROOT / "transport"
        transport.mkdir()
        records = []
        selected = [
            ("native94/report.json", GATE / "runtime/native94/report.json"),
            ("pure94/report.json", GATE / "runtime/pure94/report.json"),
            ("strict92/report.json", GATE / "runtime/strict92/report.json")]
        excluded = {path for name, path in selected}
        for name, path in selected:
            if path.is_file():
                raw = read(path)
                encoded = gzip.compress(raw, compresslevel=9, mtime=0)
                target = transport / (name.split("/")[0] + ".json.gz")
                target.write_bytes(encoded)
                need(gzip.decompress(encoded) == raw, "entire gzip report round trip")
                records.append(dict(name=name, path=str(path), raw=pin(raw),
                                    transport=dict(path=str(target), gzip=pin(read(target)))))
        bundle = []
        for path in sorted(GATE.rglob("*")):
            if path.is_file() and path not in excluded and (path.suffix in (".json", ".py", ".md", ".stdout", ".stderr")):
                raw = read(path)
                bundle.append(dict(name="gate/" + path.relative_to(GATE).as_posix(), path=str(path),
                                   pin=pin(raw), text=raw.decode()))
        path = ROOT / "complete-output-tree.json"
        raw = read(path)
        bundle.append(dict(name="launcher/complete-output-tree.json", path=str(path), pin=pin(raw), text=raw.decode()))
        raw = (json.dumps(bundle, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        encoded = gzip.compress(raw, compresslevel=9, mtime=0)
        target = transport / "complete-source-case-reports-and-streams.json.gz"
        target.write_bytes(encoded)
        need(gzip.decompress(encoded) == raw, "entire complete source/case report/stream bundle round trip")
        records.append(dict(name="complete-source-case-reports-and-streams.json", files=len(bundle), raw=pin(raw),
                            transport=dict(path=str(target), gzip=pin(read(target)))))
        result["transports"] = records
        result["complete_output_tree"] = dict(path=str(path), identity=pin(read(path)), files=len(tree))
        result["individual_binary_raw_tree"] = str(GATE)
        result["independent_complete_transport_readback_pending"] = True
        save(ROOT / "report.json", result)
        print(json.dumps({k: result.get(k) for k in ("status", "cases", "numeric_forwards", "values",
                         "matmul_refusals", "UInt64_factory_only_controls", "resource_controls", "reference_cases",
                         "native_Torch_fields", "frames", "Owner_endpoints", "error")}), flush=True)
    return int(result["status"] != "PASS_ORIGINAL94_A38_NATIVE_PURE_AND_FIXED92_STRICT")

if __name__ == "__main__":
    raise SystemExit(main())
