#!/usr/bin/env python3
"""Compile only the current MSE binary-composition unit49 under the unchanged fixed compiler.

This diagnostic precedes the complete cold/native gate. It grants no image,
Owner, numerical, Torch, or full-PyTorch qualification.
"""
import argparse
import hashlib
import os
import subprocess
import sys
import traceback
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON_PATH = "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py"
COMMON_SHA256 = "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"
SUPERVISOR_PATH = "tests/current_runtime_process.py"
SUPERVISOR_SHA256 = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
UNIT_PATH = "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_49.hepta"
UNIT = dict(bytes=409851, sha256="789f2a8b08380efb2411458acd1e69e2409470bf46a55a0ba197babcca796d35")
UNIT_BLOB = "4b21e35efd833291a9e968778b6d22254892e056"
COMPILER = dict(bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
OBJECT_LIMIT = 1048576
common_raw = (ROOT / COMMON_PATH).read_bytes()
if len(common_raw) != 5155 or hashlib.sha256(common_raw).hexdigest() != COMMON_SHA256:
    raise ValueError("unchanged complete native custody helper")
C = types.ModuleType("unit49_fixed_common")
C.__file__ = str(ROOT / COMMON_PATH)
exec(compile(common_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def complete_error(error):
    return dict(type_module=type(error).__module__, type_name=type(error).__qualname__,
                message=str(error), repr=repr(error), notes=list(getattr(error, "__notes__", [])),
                complete_traceback="".join(traceback.format_exception(
                    type(error), error, error.__traceback__)))


def canonical(path):
    path = Path(path).absolute()
    C.need(path.resolve(strict=True) == path, "canonical existing path")
    return path


def source_inputs(repository, compiler):
    C.need(__debug__ and sys.implementation.name == "cpython"
           and sys.version_info[:2] == (3, 12) and sys.flags.isolated
           and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated unoptimized CPython3.12 -I -S -B")
    repository, compiler = canonical(repository), canonical(compiler)
    inputs = C.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(ROOT / COMMON_PATH, COMMON_SHA256)
    inputs.bind(ROOT / SUPERVISOR_PATH, SUPERVISOR_SHA256)
    unit_path = C.relative(repository, UNIT_PATH)
    C.need(unit_path.stat().st_size == UNIT["bytes"] and compiler.stat().st_size == COMPILER["bytes"],
           "exact bounded complete source and compiler sizes")
    unit = inputs.bind(unit_path, UNIT)
    C.need(hashlib.sha1(b"blob " + str(len(unit)).encode("ascii") + b"\0" + unit).hexdigest()
           == UNIT_BLOB, "the exact whole repaired unit49")
    inputs.bind(compiler, COMPILER)
    C.need(os.access(compiler, os.X_OK), "fixed compiler is executable")
    return repository, compiler, unit, inputs


def fresh_output(path, repository, compiler):
    out = Path(path).absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh canonical diagnostic directory")
    unit_path = C.relative(repository, UNIT_PATH)
    C.need(not repository.is_relative_to(out) and not unit_path.is_relative_to(out)
           and not out.is_relative_to(unit_path) and not out.is_relative_to(compiler)
           and not compiler.is_relative_to(out),
           "fresh build output cannot replace or contain any source or compiler input")
    out.mkdir(parents=True, exist_ok=False)
    return out


def worker(a):
    repository, compiler, unit, inputs = source_inputs(a.repository, a.compiler)
    out = fresh_output(a.output, repository, compiler)
    row = dict(schema="heptatorch.mse4005.scalar-unit49.compiler-worker.v1", status="FAIL",
               actual_compiler_executed=False, native_image_qualified=False,
               actual_Torch_qualified=False, full_PyTorch_qualified=False,
               source=UNIT, source_blob=UNIT_BLOB, compiler=COMPILER,
               argv=[str(compiler)], cwd=str(out), environment={"PATH": ""},
               deadline_seconds=120, started=False, stdout_EOF=False, stderr_EOF=False,
               exit_code=None, timed_out=False, complete_primary=None,
               complete_inputs_before=inputs.recheck())
    stdout = stderr = b""
    primary = None
    try:
        row["request"] = C.write_bytes(out / "request.hepta", unit)
        process = subprocess.run([str(compiler)], input=unit, capture_output=True,
                                 cwd=out, env={"PATH": ""}, timeout=120, check=False)
        stdout, stderr = process.stdout, process.stderr
        row.update(started=True, actual_compiler_executed=True, exit_code=process.returncode,
                   stdout_EOF=True, stderr_EOF=True)
        C.need(process.returncode == 0 and stderr == b"" and len(stdout) <= OBJECT_LIMIT
               and stdout[:6] == b"\x7fELF\x02\x01",
               "fixed compiler must return exit zero, empty stderr, and a bounded ELF object")
        row["complete_inputs_after"] = inputs.recheck()
        C.need(row["complete_inputs_after"] == row["complete_inputs_before"],
               "all complete source and compiler inputs remain unchanged")
        row["status"] = "PASS_SINGLE_UNIT_COMPILE_ONLY"
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        primary = error
        row.update(started=True, actual_compiler_executed=True, timed_out=True,
                   complete_primary=complete_error(error))
        raise
    except BaseException as error:
        primary = error
        row["complete_primary"] = complete_error(error)
        raise
    finally:
        original_primary = primary
        row["persistence_failures"] = []
        for role, body in (("stdout", stdout), ("stderr", stderr)):
            try:
                row[role] = C.write_bytes(out / ("compiler." + role), body)
            except BaseException as error:
                row["persistence_failures"].append(complete_error(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("compiler " + role + " persistence also failed: " + repr(error))
        row["complete_inputs"] = inputs.rows
        row["primary_present"] = primary is not None
        if primary is not None:
            row["status"] = "FAIL"
            row["complete_primary"] = complete_error(primary)
        try:
            C.write(out / "terminal.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete compiler terminal persistence also failed: " + repr(error))
        if original_primary is None and primary is not None:
            raise primary
    print(row["status"], flush=True)


def emit_complete_text(label, raw):
    pin = C.identity(raw)
    if raw.startswith(b"\x7fELF"):
        print(C.encode(dict(role=label, identity=pin, encoding="ELF retained in complete artifact")).decode(), flush=True)
        return
    try:
        value = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        print(C.encode(dict(role=label, identity=pin, encoding="binary retained in complete artifact")).decode(), flush=True)
        return
    if len(raw) > OBJECT_LIMIT:
        print(C.encode(dict(role=label, identity=pin, encoding="whole artifact; console size bound exceeded")).decode(), flush=True)
        return
    print("UNIT49_COMPLETE_TEXT_BEGIN " + label + " " + str(pin["bytes"]) + " " + pin["sha256"], flush=True)
    import json
    for offset in range(0, len(value), 4096):
        print(json.dumps(dict(offset=offset, text=value[offset:offset+4096]), ensure_ascii=True), flush=True)
    print("UNIT49_COMPLETE_TEXT_END " + label, flush=True)


def supervise(a):
    repository, compiler, unit, inputs = source_inputs(a.repository, a.compiler)
    out = fresh_output(a.output, repository, compiler)
    process_root, child = out / "process", out / "worker"
    process_root.mkdir()
    S = inputs.module(ROOT / SUPERVISOR_PATH, SUPERVISOR_SHA256, "unit49_original_supervisor")
    argv = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--phase", "worker", "--repository", str(repository),
            "--compiler", str(compiler), "--output", str(child)]
    report = dict(schema="heptatorch.mse4005.scalar-unit49.compiler-diagnostic.v1", status="FAIL",
                  argv=argv, source=UNIT, source_blob=UNIT_BLOB, compiler=COMPILER,
                  complete_worker=None, complete_supervisor=None, complete_files={},
                  secondary=[], complete_primary=None, native_image_qualified=False,
                  actual_Torch_qualified=False, full_PyTorch_qualified=False,
                  complete_cold_builds_replaced=False, complete_inputs_before=inputs.recheck())
    primary = None
    try:
        receipt = S.execute(argv, process_root, 150, cwd=ROOT, mirror_stderr=True)
        report["complete_supervisor"] = receipt
    except BaseException as error:
        primary = error
        report["complete_primary"] = complete_error(error)
    # Preserve terminal and both compiler streams before judging process success.
    try:
        for directory, names in ((process_root, ("runner.json", "runner.stdout", "runner.stderr")),
                                 (child, ("request.hepta", "compiler.stdout", "compiler.stderr", "terminal.json"))):
            for name in names:
                path = directory / name
                try:
                    body, fact = C.regular(path)
                    inputs.bind(path, fact["identity"])
                    report["complete_files"][path.relative_to(out).as_posix()] = fact
                    if name == "terminal.json":
                        report["complete_worker"] = C.decode(body)
                    elif name == "runner.json":
                        report["persisted_supervisor"] = C.decode(body)
                    elif name.startswith("compiler."):
                        emit_complete_text(name, body)
                except BaseException as error:
                    report.setdefault("complete_file_failures", []).append(
                        dict(path=str(path), error=complete_error(error)))
                    if primary is None:
                        primary = error
                        report["complete_primary"] = complete_error(error)
                    else:
                        report["secondary"].append(complete_error(error))
                        primary.add_note("unit49 retained file read also failed: " + str(path) + ": " + repr(error))
        terminal = report["complete_worker"]
        receipt = report["complete_supervisor"]
        C.need(terminal["status"] == "PASS_SINGLE_UNIT_COMPILE_ONLY"
               and terminal["actual_compiler_executed"] is True
               and terminal["source"] == UNIT and terminal["source_blob"] == UNIT_BLOB
               and terminal["compiler"] == COMPILER and terminal["primary_present"] is False
               and terminal["complete_primary"] is None and terminal["timed_out"] is False
               and terminal["started"] is True and terminal["exit_code"] == 0
               and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True,
               "complete original single-unit compiler terminal: " + str(terminal.get("complete_primary")))
        C.need(type(receipt) is dict and receipt == report["persisted_supervisor"]
               and receipt["started"] is True and receipt["exit_code"] == 0
               and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and receipt["forced_cleanup"] is False and receipt["cleanup_errors"] == []
               and receipt["running_descendants_after_cleanup"] == []
               and not receipt.get("timed_out") and not receipt.get("execution_error"),
               "complete unchanged supervisor, full EOF, exit and process-tree cleanup")
        for stream in ("stdout", "stderr"):
            C.need(report["complete_files"]["process/runner." + stream]["identity"]
                   == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
                   "complete supervisor stream identity agrees with original receipt: " + stream)
        C.need(terminal["persistence_failures"] == [], "no suppressed compiler output persistence failure")
        C.need(terminal["native_image_qualified"] is False
               and terminal["actual_Torch_qualified"] is False
               and terminal["full_PyTorch_qualified"] is False,
               "a single-unit diagnostic cannot grant an image or numerical qualification")
        C.need(report["complete_files"]["worker/compiler.stdout"] == terminal["stdout"]
               and report["complete_files"]["worker/compiler.stderr"] == terminal["stderr"]
               and report["complete_files"]["worker/request.hepta"] == terminal["request"]
               and terminal["request"]["identity"] == UNIT,
               "complete physical compiler request and both terminal stream facts")
        C.need(terminal["complete_inputs_after"] == terminal["complete_inputs_before"]
               == terminal["complete_inputs"], "no omitted or additional worker input facts")
        for fact in terminal["complete_inputs_after"].values():
            C.need(type(fact) is dict and "identity" in fact and "physical" in fact,
                   "whole original worker input facts")
        for path, fact in terminal["complete_inputs_before"].items():
            C.need(C.regular(path, fact["identity"])[1] == fact
                   and terminal["complete_inputs_after"][path] == fact,
                   "complete worker source and compiler inputs remain unchanged")
        report["complete_inputs_after"] = inputs.recheck()
        C.need(all(report["complete_inputs_after"][path] == fact
                   for path, fact in report["complete_inputs_before"].items()),
               "all original parent inputs remain unchanged")
        C.need(primary is None, "an original supervision failure cannot become success")
        report["status"] = "PASS_SINGLE_UNIT_COMPILE_AND_COMPLETE_SUPERVISION_ONLY"
    except BaseException as error:
        if primary is None:
            primary = error
            report["complete_primary"] = complete_error(error)
        else:
            report["secondary"].append(complete_error(error))
            primary.add_note("complete unit49 terminal readback also failed: " + repr(error))
    try:
        report["primary_present"] = primary is not None
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
    except BaseException as error:
        if primary is not None:
            primary.add_note("complete unit49 diagnostic report persistence also failed: " + repr(error))
        else:
            raise
    if primary is not None:
        raise primary
    print(report["status"], flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("supervise", "worker"), default="supervise")
    for name in ("repository", "compiler", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    (worker if a.phase == "worker" else supervise)(a)


if __name__ == "__main__":
    main()
