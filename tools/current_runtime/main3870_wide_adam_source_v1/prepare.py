#!/usr/bin/env python3
"""Prepare exact current c55d -> wide Adam3870 source and check all63 units; start no native processes."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPOSER = {"bytes":18635,"sha256":"c7fa5a35e74295d478164747e16a4cbe8ee46b0c5ce896200a08b22324d44fd8"}
PARENT_PARTS = [
  {
    "ordinal": 0,
    "offset": 0,
    "path": "tools/current_runtime/main3777_adam_order_source_v1/source/aggregate.part-0.hepta",
    "bytes": 3000000,
    "sha256": "704cfa5511a133c6c17fa31d26d3a0ba163b9762bb29a0735a77f1f8b8a774f4"
  },
  {
    "ordinal": 1,
    "offset": 3000000,
    "path": "tools/current_runtime/main3777_adam_order_source_v1/source/aggregate.part-1.hepta",
    "bytes": 3000000,
    "sha256": "58d0a8b3c3726a320b34a928cb206b4e89ddce2b754d32b293da47f24d30fb54"
  },
  {
    "ordinal": 2,
    "offset": 6000000,
    "path": "tools/current_runtime/main3777_adam_order_source_v1/source/aggregate.part-2.hepta",
    "bytes": 3000000,
    "sha256": "0607835db860f10514f0480c3161d94dfac246284a3e9520e0e8a1c4e5744b22"
  },
  {
    "ordinal": 3,
    "offset": 9000000,
    "path": "tools/current_runtime/main3777_adam_order_source_v1/source/aggregate.part-3.hepta",
    "bytes": 3000000,
    "sha256": "544e19131c1863c47e675b2d23c35ff1427abe314c357d2bc57e846674948a0c"
  },
  {
    "ordinal": 4,
    "offset": 12000000,
    "path": "tools/current_runtime/main3777_adam_order_source_v1/source/aggregate.part-4.hepta",
    "bytes": 195074,
    "sha256": "4eb36cbca48f930cd5723d8865977dfa1f6ece2d6a4785b8c9a8b0f27143ef1d"
  }
]
PHYSICAL = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete fixed source input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k) for k in PHYSICAL),
         "complete stable fixed source input")
    return raw

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke CPython -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--producer-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.producer_root.resolve(strict=True)
    output = args.output.resolve()
    need(root.is_dir() and output != root and root not in output.parents and output not in root.parents
         and output != HERE and HERE not in output.parents, "fresh output separate from every immutable producer input")
    raw_composer = read(HERE / "compose.py")
    need(pin(raw_composer) == COMPOSER, "whole reviewed source composer before import")
    C = module(HERE / "compose.py", "fixed_wide3870_composer")
    package = C.package()
    output.mkdir(parents=True, exist_ok=False)
    try:
        captured, pieces, offset = [], [], 0
        for ordinal, expected in enumerate(PARENT_PARTS):
            need(expected["ordinal"] == ordinal and expected["offset"] == offset, "complete ordered parent part range")
            relative = Path(expected["path"])
            need(not relative.is_absolute() and ".." not in relative.parts
                 and relative.as_posix() == expected["path"], "canonical frozen parent input path")
            path = root / relative
            for ancestor in [path, *path.parents]:
                if ancestor == root:
                    break
                need(not ancestor.is_symlink(), "no parent source path symlink")
            raw = read(path)
            need(pin(raw) == {k: expected[k] for k in ("bytes","sha256")}, "whole frozen c55d parent part")
            captured.append({"ordinal":ordinal,"path":str(path),"identity":pin(raw)})
            pieces.append(raw)
            offset += len(raw)
        parent = b"".join(pieces)
        need(pin(parent) == C.PARENT, "whole c55d parent before source composition")
        parent_path = output / "parent" / "aggregate.hepta"
        C.write(parent_path, parent)
        source_dir = output / "source"
        source_dir.mkdir()
        source_report, source_parts = C.compose(parent_path, source_dir, package)
        need(source_report["status"] == "PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY"
             and source_report["source"] == C.SOURCE, "actual complete3870 source composition")
        part = module(HERE / "partition.py", "fixed_wide3870_partition")
        partition_dir = output / "partition"
        partition_argv = [str(HERE / "partition.py"),
                          "--runtime", str(source_dir / "aggregate.hepta"),
                          "--rng", str(HERE / "units/rng03.hepta"),
                          "--owners", str(HERE / "units/owners.hepta"),
                          "--name", "main-wide-adam3870-complete-v1",
                          "--prefix", "main_wide_adam3870_v1",
                          "--output", str(partition_dir)]
        original_argv = sys.argv
        try:
            sys.argv = partition_argv
            part.main()
        finally:
            sys.argv = original_argv
        partition_raw = read(partition_dir / "partition.json")
        partition_report = C.document(partition_raw)
        need(partition_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and partition_report["functions"] == 3870
             and partition_report["units_planned"] == 63
             and partition_report["complete_source_call_sites"] == 43366
             and partition_report["predicted_external_source_call_sites"] == 39504
             and partition_report["original_global_prediction_accepted"] is False,
             "actual original partition and refused old global prediction")
        independent_dir = output / "independent-check-only"
        build_argv = ["--manifest", str(partition_dir / "manifest.json"),
                      "--source-root", str(partition_dir),
                      "--check-only", "--output", str(independent_dir)]
        status = part.build.main(build_argv)
        need(status == 0, "original builder check-only returns success")
        build_raw = read(independent_dir / "build.json")
        build_report = C.document(build_raw)
        need(build_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and build_report["functions"] == 3870 and build_report["units_planned"] == 63
             and build_report["source_sha256"] == C.SOURCE["sha256"]
             and build_report["processes"] == [] and build_report["units"] == []
             and build_report["all_inputs_unchanged"] is True
             and build_report["result_executable_executed"] is False
             and build_report["torch_executed"] is False
             and build_report["runtime_qualified"] is False
             and build_report["limits"] == C.document(package["composition.json"])["original_native_limits"],
             "original complete source-only builder and all unchanged hard limits; zero native processes")
        for expected, record in zip(PARENT_PARTS, captured):
            need(pin(read(Path(record["path"]))) == record["identity"], "whole external parent input unchanged")
        for name, raw in package.items():
            need(read(HERE / name) == raw, "whole source package unchanged")
        for row in part.PLAN["unit_roster"]:
            emitted = read(partition_dir / row["path"])
            need(pin(emitted) == row["source"], "each complete actual emitted unit")
            original = read(HERE / row["path"])
            need(emitted == original, "every emitted unit equals frozen source-only plan body")
            independent = read(independent_dir / (row["name"] + ".hepta"))
            need(independent == emitted, "every independent original-builder unit readback")
        need(read(independent_dir / "runtime.hepta") == read(source_dir / "aggregate.hepta"),
             "entire independently checked aggregate unchanged")
        report = {
            "schema":"heptatorch.main3870-wide-adam.complete-CPython-source-preparation.v1",
            "status":"PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY",
            "parent":C.PARENT,"source":C.SOURCE,"functions":3870,"units_planned":63,
            "Owner_source":C.OWNER,"RNG_source":C.RNG,
            "whole_parent_inputs":captured,
            "complete_package_inputs":{name:pin(raw) for name,raw in sorted(package.items())},
            "source_report":source_parts["whole"],"source_report_parts":source_parts,
            "partition_report":pin(partition_raw),"complete_original_partition_report":partition_report,
            "independent_build_report":pin(build_raw),"complete_original_build_report":build_report,
            "partition_invocation":{"module":pin(package["partition.py"]),"argv":partition_argv,
                                    "same_process":True,"sys_argv_restored":sys.argv is original_argv},
            "original_build_check_only":{"module":pin(package["build_portable.py"]),"argv":build_argv,
                                        "same_process":True,"native_children":0},
            "complete_all63_source_bytes_read_back":True,
            "original_Adam16_or_other_case_objects_changed":False,
            "compiler_executed":False,"linker_executed":False,"HIA_VM_executed":False,
            "native_executed":False,"Torch_executed":False,
            "source_external_call_prediction":39504,"original_global_prediction_accepted":False,
            "actual_object_sizes_or_stack_checked":False,"native_image":None,"qualification":"HOLD"
        }
        raw = C.encode(report)
        C.write(output / "report.json", raw)
        parts = C.write_report_parts(output, "report.json", raw)
        print(json.dumps({"schema":report["schema"],"status":report["status"],"source":C.SOURCE,
                          "functions":3870,"units":63,"report":pin(raw),"parts":len(parts["parts"]),
                          "compiler_executed":False,"native_executed":False,"qualification":"HOLD"},
                         sort_keys=True), flush=True)
        return 0
    except Exception as error:
        failure = {"schema":"heptatorch.main3870-wide-adam.source-preparation-failure.v1",
                   "status":"FAIL_SOURCE_PREPARATION","error_type":type(error).__name__,
                   "error":str(error),"complete_traceback":traceback.format_exc(),
                   "compiler_executed":False,"linker_executed":False,"native_executed":False,
                   "Torch_executed":False,"qualification":"HOLD"}
        C.write(output / "failure.json", C.encode(failure))
        print(json.dumps({"status":failure["status"],"error":str(error)},sort_keys=True),
              file=sys.stderr,flush=True)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
