#!/usr/bin/env python3
"""Run unchanged3908 parent preparation, then exact dptr inlining and64-unit original check-only."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMPOSER = dict(bytes=29417, sha256="f2c9ab9b5480a66ce50ec2ec48199cd6815b9da479588ad0f46ec251e00016bb")
PARENT_INPUTS = dict(bytes=43557, sha256="570212f271e01adc27099f1698f828c35b343e9028a2e6173d2b9efc8c6af118")
PHYSICAL = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete fixed source input")
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in PHYSICAL),
         "complete stable fixed source input")
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def physical(path):
    value = path.lstat()
    return {key:str(getattr(value, key)) for key in PHYSICAL}


def parent_sources(root, spec):
    rows = []
    for name, expected in sorted(spec["files"].items()):
        relative = Path(name)
        need(not relative.is_absolute() and relative.as_posix() == name
             and ".." not in relative.parts, "exact canonical parent source path")
        path = root / relative
        for ancestor in [path, *path.parents]:
            if ancestor == root:
                break
            need(not ancestor.is_symlink(), "no source directory symlink")
        before = physical(path)
        raw = read(path)
        need(pin(raw) == expected and physical(path) == before, "whole exact original source and physical binding")
        rows.append(dict(path=str(path), identity=expected, physical=before))
    need(len(rows) == 207, "all207 complete original parent and ancestor source inputs")
    return rows


def check_parent_sources(rows):
    for row in rows:
        path = Path(row["path"])
        need(physical(path) == row["physical"] and pin(read(path)) == row["identity"]
             and physical(path) == row["physical"], "whole original input and physical custody remain unchanged")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "invoke CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--producer-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.producer_root.resolve(strict=True)
    output = args.output.resolve()
    need(root.is_dir() and output != root and root not in output.parents and output not in root.parents
         and output != HERE and HERE not in output.parents, "fresh output outside all immutable producer roots")
    raw_composer = read(HERE / "compose.py")
    need(pin(raw_composer) == COMPOSER, "whole reviewed composer before import")
    C = module(HERE / "compose.py", "main3908_dptr_inline_composer")
    inputs = C.package()
    need(read(HERE / "compose.py") == raw_composer, "composer bytes unchanged by import")
    need(pin(inputs["parent-inputs.json"]) == PARENT_INPUTS, "complete fixed207-input original parent profile")
    parent_spec = C.document(inputs["parent-inputs.json"])
    need(parent_spec["schema"] == "heptatorch.main3908.dptr-inline.exact-parent-inputs.v1"
         and parent_spec["source"] == C.PARENT
         and parent_spec["namespace"] == "tools/current_runtime/main3884_call_forwarders_source_v1"
         and parent_spec["preparer_path"] == parent_spec["namespace"] + "/prepare.py",
         "only exact original3908 preparer and source")
    output.mkdir(parents=True, exist_ok=False)
    original_argv = sys.argv
    try:
        parent_capture = parent_sources(root, parent_spec)
        parent_path = root / parent_spec["preparer_path"]
        parent_raw = read(parent_path)
        need(pin(parent_raw) == parent_spec["preparer"], "whole unchanged original prepare.py")
        parent_module = module(parent_path, "dptrinline3908_unchanged_parent_prepare")
        need(read(parent_path) == parent_raw, "parent preparer unchanged by import")
        parent_output = output / "parent-preparation"
        parent_argv = [str(parent_path), "--producer-root", str(root), "--output", str(parent_output)]
        try:
            sys.argv = parent_argv
            parent_status = parent_module.main()
        finally:
            sys.argv = original_argv
        need(parent_status == 0 and sys.argv is original_argv, "original parent preparation completed and argv restored")
        parent_report_raw = read(parent_output / "report.json")
        parent_report = C.document(parent_report_raw)
        need(parent_report["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"
             and parent_report["source"] == C.PARENT and parent_report["functions"] == 3908
             and parent_report["units_planned"] == 64
             and parent_report["Owner_source"] == C.OWNER and parent_report["RNG_source"] == C.RNG
             and parent_report["complete_all64_source_bytes_read_back"] is True
             and parent_report["source_all_calls"] == 43583
             and parent_report["source_external_calls"] == 32732
             and parent_report["strict_global_prediction_accepted"] is True
             and parent_report["compiler_executed"] is False and parent_report["native_executed"] is False
             and parent_report["qualification"] == "HOLD",
             "all actual original3908 parent gates and original strictly-bounded prediction preserved")
        parent_source = parent_output / "source/aggregate.hepta"
        need(pin(read(parent_source)) == C.PARENT, "entire actually reconstructed3908 parent")
        source_output = output / "source"
        source_output.mkdir()
        source_report, source_parts = C.compose(parent_source, source_output, inputs)
        need(source_report["status"] == "PASS_COMPLETE3908_DPTR_INLINE_SOURCE_ONLY"
             and source_report["source"] == C.SOURCE, "whole actual dptr-inline composition")
        P = module(HERE / "partition.py", "main3908_dptr_inline_fixed_partition")
        partition_output = output / "partition"
        partition_argv = [str(HERE / "partition.py"), "--runtime", str(source_output / "aggregate.hepta"),
                          "--rng", str(HERE / "units/rng03.hepta"),
                          "--owners", str(HERE / "units/owners.hepta"),
                          "--name", P.PLAN["profile"], "--prefix", P.PLAN["prefix"],
                          "--output", str(partition_output)]
        try:
            sys.argv = partition_argv
            P.main()
        finally:
            sys.argv = original_argv
        need(sys.argv is original_argv, "original partition CLI argv restored")
        partition_raw = read(partition_output / "partition.json")
        partition_report = C.document(partition_raw)
        need(partition_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and partition_report["functions"] == partition_report["complete_core_bodies_matched"] == 3908
             and partition_report["units_planned"] == 64
             and partition_report["global_exports"] == 3919
             and partition_report["complete_source_call_sites"] == 43583
             and partition_report["predicted_external_source_call_sites"] == 31671
             and partition_report["original_global_prediction_accepted"] is True
             and partition_report["actual_ELF_relocation_rows_received"] is False,
             "all real64 units and unchanged strictly-less-than32768 prediction")
        independent_output = output / "independent-check-only"
        build_argv = ["--manifest", str(partition_output / "manifest.json"),
                      "--source-root", str(partition_output),
                      "--check-only", "--output", str(independent_output)]
        build_status = P.build.main(build_argv)
        need(build_status == 0, "unchanged original builder check-only returns success")
        build_raw = read(independent_output / "build.json")
        build_report = C.document(build_raw)
        need(build_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and build_report["functions"] == build_report["complete_core_bodies_matched"] == 3908
             and build_report["units_planned"] == 64 and build_report["global_exports"] == 3919
             and build_report["source_sha256"] == C.SOURCE["sha256"]
             and build_report["processes"] == [] and build_report["units"] == []
             and build_report["all_inputs_unchanged"] is True
             and build_report["result_executable_executed"] is False and build_report["torch_executed"] is False
             and build_report["runtime_qualified"] is False
             and build_report["limits"] == P.PLAN["unchanged_original_builder_limits"],
             "all unchanged original complete-source checks and zero native processes")
        for row in P.PLAN["unit_roster"]:
            actual = read(partition_output / row["path"])
            need(pin(actual) == row["source"] and actual == inputs[row["path"]]
                 and actual == read(independent_output / (row["name"] + ".hepta")),
                 "every frozen/emitted/independently checked unit is byte-identical")
        need(read(independent_output / "runtime.hepta") == read(source_output / "aggregate.hepta"),
             "entire independently checked candidate unchanged")
        check_parent_sources(parent_capture)
        for name, raw in inputs.items():
            need(read(HERE / name) == raw, "all complete candidate package inputs unchanged")
        report = dict(
            schema="heptatorch.main3908.dptr-inline.complete-CPython-preparation.v1",
            status="PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY",
            parent=C.PARENT, source=C.SOURCE, functions=3908, units_planned=64,
            Owner_source=C.OWNER, RNG_source=C.RNG, original_parent_inputs=parent_capture,
            complete_original_parent_report=parent_report, parent_report=pin(parent_report_raw),
            parent_invocation=dict(argv=parent_argv, module=pin(parent_raw), same_process=True,
                                   sys_argv_restored=sys.argv is original_argv),
            source_report=source_parts["whole"], source_report_parts=source_parts,
            partition_report=pin(partition_raw), complete_original_partition_report=partition_report,
            independent_build_report=pin(build_raw), complete_original_build_report=build_report,
            partition_invocation=dict(argv=partition_argv, module=pin(inputs["partition.py"]),
                                      same_process=True, sys_argv_restored=sys.argv is original_argv),
            original_build_check_only=dict(argv=build_argv, module=pin(inputs["build_portable.py"]),
                                           same_process=True, native_children=0),
            complete_package_inputs={name:pin(raw) for name,raw in sorted(inputs.items())},
            complete_all64_source_bytes_read_back=True, source_all_calls=43583,
            source_external_calls=31671, strict_global_source_limit=32768,
            strict_global_prediction_accepted=True, parent_original_global_prediction_accepted=True,
            original_cases_and_all_numeric_limits_unchanged=True,
            compiler_executed=False, linker_executed=False, HIA_VM_executed=False,
            native_executed=False, Torch_executed=False, actual_ELF_relocation_rows_received=False,
            actual_stack_path_checked=False, actual_performance_compared=False, native_image=None,
            qualification="HOLD")
        raw = C.encode(report)
        C.write(output / "report.json", raw)
        parts = C.write_report_parts(output, "report.json", raw)
        print(json.dumps(dict(status=report["status"], source=C.SOURCE, functions=3908, units=64,
                              report=pin(raw), parts=len(parts["parts"]), external_calls=31671,
                              compiler_executed=False, native_executed=False, qualification="HOLD"),
                         sort_keys=True), flush=True)
        return 0
    except Exception as error:
        failure = dict(schema="heptatorch.main3908.dptr-inline.preparation-failure.v1",
                       status="FAIL_SOURCE_PREPARATION", error_type=type(error).__name__,
                       error=str(error), complete_traceback=traceback.format_exc(),
                       sys_argv_restored=sys.argv is original_argv,
                       compiler_executed=False, linker_executed=False, native_executed=False,
                       Torch_executed=False, qualification="HOLD")
        C.write(output / "failure.json", C.encode(failure))
        print(json.dumps(dict(status=failure["status"], error=str(error)), sort_keys=True),
              file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
