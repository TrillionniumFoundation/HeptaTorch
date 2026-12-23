"""Bounded actual CPython SOURCE entry for the finite scalar-index extension.

Executes the original46 plus29 explicit source controls. The additional actual
API hook is compiled and its fixed plan loaded, but no Tensor, Runtime, Torch or
HIA process is constructed here. Every physical fact join uses original e097.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

SELF_PATH = "continuation/public_tensor_arg_reduce_scalar_index_v1/source-qualification-v1/run_source.py"
FIXTURE_PATH = "continuation/public_tensor_arg_reduce_scalar_index_v1/source-qualification-v1/complete-inputs.json"
COMMON = json.loads("{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"}")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise AssertionError("scalar-index complete SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bootstrap_read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and 0 <= before.st_size <= (1 << 20),
         "bounded canonical bootstrap source")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read((1 << 20) + 1)
        need(stream.read(1) == b"", "whole bootstrap source reaches EOF")
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before, key) == getattr(opened, key) == getattr(after, key)
                 == getattr(final, key) for key in FIELDS),
         "complete stable bootstrap source")
    return raw, {key: getattr(final, key) for key in FIELDS}


def module(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def replay(before, after, edits):
    current = before
    for row in edits:
        at, old, new = row["offset_bytes"], row["before"].encode(), row["after"].encode()
        need(type(at) is int and 0 <= at <= len(current)
             and current[at:at + len(old)] == old, "whole ordered literal forward boundary")
        current = current[:at] + new + current[at + len(old):]
    need(current == after, "complete source forward equals candidate")
    for row in reversed(edits):
        at, old, new = row["offset_bytes"], row["before"].encode(), row["after"].encode()
        need(current[at:at + len(new)] == new, "whole ordered literal inverse boundary")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete original source inverse")


def validate_receipt(base, process, expected_argv):
    raw, fact = base.whole(process / "runner.json")
    receipt = base.decode(raw)
    need(receipt["argv"] == expected_argv and receipt["timeout_seconds"] == 600
         and receipt["started"] is True and type(receipt["exit_code"]) is int
         and receipt["exit_code"] == 0 and not receipt.get("execution_error")
         and not receipt.get("timed_out") and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False
         and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == [],
         "original focused process completed with both EOFs and owned descendants cleaned")
    streams = {}
    for channel in ("stdout", "stderr"):
        contents, stream_fact = base.whole(process / ("runner." + channel))
        need(len(contents) == receipt[channel + "_bytes"]
             and hashlib.sha256(contents).hexdigest() == receipt[channel + "_sha256"],
             "whole actual child stream matches its original process receipt")
        streams[channel] = stream_fact
    return receipt, fact, streams


def run(args, report):
    root = Path(args.repository).absolute()
    out = Path(args.output).absolute()
    need(root.resolve(strict=True) == root and out.resolve(strict=True) == out,
         "canonical complete repository and fresh source output")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated unoptimized CPython3.12 -I -S -B")
    common_raw, common_physical = bootstrap_read(root / COMMON["path"])
    need(identity(common_raw) == wanted(COMMON), "fixed original physical helper")
    base = module(root / COMMON["path"], common_raw, "scalar_index_original_physical_common")
    inputs = base.Inputs()
    need(inputs.read(root / COMMON["path"], COMMON) == common_raw
         and inputs.rows[str(root / COMMON["path"])]["physical"] == common_physical,
         "original same-helper fact captures the complete bootstrap source physical identity")
    report["original_common_fact"] = inputs.rows[str(root / COMMON["path"])]
    fixture_raw = inputs.read(base.relative(root, FIXTURE_PATH))
    need(hashlib.sha256(fixture_raw).hexdigest() == args.fixture_sha256,
         "caller-bound complete SOURCE declaration")
    fixture = base.decode(fixture_raw)
    fixture_pin = dict(path=FIXTURE_PATH, **identity(fixture_raw))
    report["fixture"] = fixture_pin
    need(fixture["schema"] == "heptatorch.public.arg-reduce.scalar-index.source-inputs.v1"
         and fixture["status"] == "PENDING_ACTUAL_CPYTHON_SOURCE_CONTROLS"
         and fixture["source_only"] is True and fixture["actual_native"] is False
         and fixture["actual_Torch"] is False
         and fixture["expected_source_groups"] == 75
         and fixture["original_source_groups"] == 46
         and fixture["additional_source_groups"] == 29
         and fixture["api_hook_execution_enabled"] is False,
         "finite SOURCE declaration does not grant numerical execution")
    files = fixture["files"]
    need(len(files) == len({pin["path"] for pin in files})
         and fixture["programs"]["source_runner"]["path"] == SELF_PATH
         and fixture["original_physical_common"] == COMMON,
         "one exact complete physical roster and original common")
    raw_by_path = {}
    try:
        for pin in files:
            need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= (1 << 20),
                 "bounded declared source file")
            path = base.relative(root, pin["path"])
            raw = inputs.read(path, pin)
            need(identity(raw) == wanted(pin), "complete three-identity source custody")
            raw_by_path[pin["path"]] = raw
            report["inputs"].append(pin)
            if pin["path"].endswith(".py"):
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
                report["compiled_python"].append(pin)
        need(report["compiled_python"] == [pin for pin in files if pin["path"].endswith(".py")]
             and len(report["compiled_python"]) == fixture["expected_complete_Python_compilations"],
             "every complete declared Python program compiles")
        for role, pin in fixture["programs"].items():
            need(pin in files, "every declared program is a complete bound source")
        need(fixture["component"] in files and fixture["derivation"] in files
             and fixture["runtime_base"] in files and fixture["original_physical_common"] in files
             and fixture["original_process_supervisor"] in files,
             "all complete source roles are physically bound")
        proof = base.decode(raw_by_path[fixture["derivation"]["path"]])
        checker = proof["source_checker"]
        need(proof["schema"] == "heptatorch.public.arg-reduce.scalar-index.source-derivation.v1"
             and checker["before"] == fixture["parents"]["source_checker"]
             and checker["after"] == fixture["programs"]["source_checker"]
             and len(checker["edits"]) == 12 and checker["whole_forward_inverse"] is True,
             "complete original46 checker derivation")
        replay(raw_by_path[checker["before"]["path"]],
               raw_by_path[checker["after"]["path"]], checker["edits"])
        report["source_checker_literal_replay"] = dict(
            before=checker["before"], after=checker["after"], edits=len(checker["edits"]),
            whole_forward_equal=True, whole_inverse_equal=True)
        emitter = proof["bounded_emitter"]
        need(emitter["after"] == fixture["programs"]["bounded_emitter"]
             and emitter["parent_workflow_complete_copy"] in files
             and len(emitter["edits"]) == 7
             and emitter["actual_UTF8_console_bytes_limit"] == 524288,
             "complete inherited bounded emitter source route")
        parent_yaml = raw_by_path[emitter["parent_workflow_complete_copy"]["path"]]
        start = b"          python3.12 -I -S -B - <<'PY'\n"
        need(parent_yaml.count(start) == 1, "unique whole original emitter program boundary")
        selected = parent_yaml.split(start, 1)[1].split(b"\n          PY", 1)[0]
        selected = b"\n".join(line[10:] if line.startswith(b"          ") else line
                              for line in selected.split(b"\n"))
        need(selected == emitter["before_program"].encode()
             and identity(selected) == emitter["before_program_identity"],
             "complete program is the exact selected original YAML body")
        replay(selected, raw_by_path[emitter["after"]["path"]], emitter["edits"])
        report["bounded_emitter_literal_replay"] = dict(
            parent_workflow=emitter["parent_workflow_complete_copy"],
            complete_parent_YAML_retained=True, complete_selected_program_identity=identity(selected),
            after=emitter["after"], edits=7, whole_program_forward_equal=True,
            whole_program_inverse_equal=True, actual_UTF8_console_bytes_limit=524288,
            emitter_file_controls_required_in_poststop_step=True)
        hook_pin = fixture["programs"]["actual_api_hook"]
        hook = inputs.module(root / hook_pin["path"], hook_pin, "scalar_index_api_source_only")
        unused_root, hook_inputs, unused_suite, hook_plan, actual_hook = hook.load_inputs(base)
        need(actual_hook == hook_pin and hook.FIXED == fixture["api_hook_fixed_inputs"]
             and hook_plan["paired_case_count"] == 29
             and proof["additional_api"]["hook"] == hook_pin,
             "complete actual API hook source and pending plan bind without executing Tensor calls")
        report["additional_api_source_loading"] = dict(
            complete_hook=hook_pin, plan=fixture["api_hook_fixed_inputs"]["plan"],
            declared_paired_cases=29, declared_native_controls=3,
            declared_empty_Owner_per_native_execution=4,
            complete_source_readback=hook_inputs.recheck(),
            run_scalar_index_suite_called=False, actual_Tensor_constructed=False,
            actual_native=False, actual_Torch=False)
        supervisor_pin = fixture["original_process_supervisor"]
        supervisor = inputs.module(root / supervisor_pin["path"], supervisor_pin,
                                   "scalar_index_original_process_supervisor")
        process = out / "process"
        process.mkdir(exist_ok=False)
        argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                str(root / fixture["programs"]["source_checker"]["path"]),
                "--base", str(root / fixture["runtime_base"]["path"]),
                "--candidate", str(root / fixture["programs"]["runtime_candidate"]["path"]),
                "--component", str(root / fixture["component"]["path"]),
                "--output", str(out / "controls")]
        report["source_control_argv"] = argv
        try:
            returned_receipt = supervisor.execute(argv, process, 600, cwd=root, mirror_stderr=False)
        finally:
            for name in ("runner.json", "runner.stdout", "runner.stderr"):
                path = process / name
                if path.is_file():
                    unused_raw, fact = base.whole(path)
                    report["retained_process_files"][name] = fact
            report_path = out / "controls" / "source-report.json"
            if report_path.is_file():
                original_raw, original_fact = base.whole(report_path)
                original_source = base.decode(original_raw)
                report["complete_original_source_report"] = dict(
                    fact=original_fact, schema=original_source.get("schema"),
                    status=original_source.get("status"),
                    declared_group_count=len(original_source.get("checks", [])),
                    complete_original_file_retained_separately=True)
        receipt, receipt_fact, streams = validate_receipt(base, process, argv)
        need(receipt == returned_receipt, "complete original process writer and reader agree")
        report["process"] = dict(fact=receipt_fact, value=receipt, streams=streams)
        source_entry = report["complete_original_source_report"]
        source = original_source
        need(source["schema"] == "heptatorch.public.arg-reduce.scalar-index.source-controls.v1"
             and source["status"] == "PASS_SOURCE_CONTROLS"
             and len(source["checks"]) == len({row["name"] for row in source["checks"]}) == 75
             and all(row["status"] == "PASS" for row in source["checks"])
             and source["original_source_groups_retained"] == 46
             and source["new_scalar_index_source_groups"] == 29
             and source["CPython_source_compiled"] is True
             and source["actual_selected_source_methods_executed"] is True
             and source["original_runtime_helpers_preserved_verbatim"] is True
             and source["call_recorder_is_explicit_fixture"] is True
             and source["numerical_tensor_math_performed"] is False
             and source["native_executed"] is False
             and source["HIA_compiler_executed"] is False
             and source["Torch_executed"] is False and "failure" not in source,
             "all75 actual finite source groups passed without numerical execution")
        need(base.whole(process / "runner.stderr")[0] == b"",
             "actual SOURCE stderr is empty")
        need(base.whole(report_path, source_entry["fact"]["identity"])[1] == source_entry["fact"],
             "same original helper verifies the complete unchanged source report fact")
        report["source_groups_passed"] = 75
        report["status"] = "PASS75_ACTUAL_CPYTHON_SCALAR_INDEX_SOURCE_ONLY"
    finally:
        report["complete_original_input_readback"] = inputs.recheck()
        need(inputs.read(root / COMMON["path"], COMMON) == common_raw,
             "entire original physical helper remains fixed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    out = args.output.absolute()
    need(out.parent.resolve(strict=True) == out.parent and not out.exists()
         and not out.is_symlink(), "new canonical source output")
    out.mkdir(exist_ok=False)
    report = dict(schema="heptatorch.public.arg-reduce.scalar-index.actual-source-preflight.v1",
        status="FAIL", actual_CPython=True, actual_native=False, actual_Torch=False,
        actual_HIA_compiler=False, source_only=True, actual_api_hook_executed=False,
        candidate_installation_admitted=False, canonical_native_registry_modified=False,
        full_schema_qualification=False, full_PyTorch_qualification=False,
        inputs=[], compiled_python=[], retained_process_files={})
    try:
        run(args, report)
    except BaseException:
        report["status"] = "FAIL"
        report["complete_error"] = traceback.format_exc()
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = out / "report.json"
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete source report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "whole source report retention")
    print(json.dumps(dict(status=report["status"], report=identity(raw),
          source_groups_passed=report.get("source_groups_passed", 0),
          complete_Python_compilations=len(report["compiled_python"]),
          actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS75_ACTUAL_CPYTHON_SCALAR_INDEX_SOURCE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
