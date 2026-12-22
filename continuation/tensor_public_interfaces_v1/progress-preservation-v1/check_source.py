#!/usr/bin/env python3
"""Controlled SOURCE/file-I/O checks for isolated Public11 progress preservation."""
import argparse
import ast
import base64
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types


def need(ok, message):
    if not ok:
        raise AssertionError("Public11 progress SOURCE: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def fixed(root, pin):
    path = root / pin["path"]
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "canonical regular source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}, "complete fixed source")
    return raw


def exception(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", [])))


def definitions(raw, names, filename):
    tree = ast.parse(raw, filename=filename)
    selected = [copy.deepcopy(node) for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    need(len(selected) == len(names) and {node.name for node in selected} == set(names),
         "entire original AST definitions, including Python3.12 type_params")
    namespace = dict(__name__="explicit_progress_source_fixture", Path=Path, os=os, time=time,
                     copy=copy, traceback=traceback, json=json, hashlib=hashlib, base64=base64)
    exec(compile(ast.Module(body=selected, type_ignores=[]), filename, "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace


def finalizer(raw, name, namespace, filename):
    tree = ast.parse(raw, filename=filename)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(functions) == 1, "one complete actual " + name)
    tries = [node for node in functions[0].body if isinstance(node, ast.Try) and node.finalbody]
    need(len(tries) == 1, "one complete actual outer finally")
    template = ast.parse("def run_finally(primary):\n    try:\n        if primary is not None:\n            raise primary\n    finally:\n        pass\n")
    template.body[0].body[0].finalbody = copy.deepcopy(tries[0].finalbody)
    template.body[0].end_lineno = max(getattr(node, "end_lineno", 1) or 1 for node in ast.walk(tree))
    exec(compile(ast.fix_missing_locations(template), filename, "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace["run_finally"]


def console_files(text):
    rows = [json.loads(line) for line in text.splitlines() if line.startswith("{")]
    result, current = [], None
    for row in rows:
        schema = row.get("schema", "")
        if schema == "heptatorch.tensor-frontends.complete-json-console-manifest.v1":
            need(current is None, "complete console records never interleave")
            current = dict(manifest=row, chunks=[], offset=0)
        elif schema == "heptatorch.tensor-frontends.complete-json-console-part.v1":
            need(current is not None, "manifest precedes each actual part")
            manifest = current["manifest"]
            raw = base64.b64decode(row["complete_base64"], validate=True)
            need(row["role"] == manifest["role"] and row["complete_identity"] == manifest["complete_identity"]
                 and row["part_count"] == manifest["part_count"]
                 and row["ordinal"] == len(current["chunks"]) and row["offset_bytes"] == current["offset"]
                 and row["bytes"] == len(raw) and row["sha256"] == hashlib.sha256(raw).hexdigest(),
                 "actual complete console part identity and order")
            current["chunks"].append(raw)
            current["offset"] += len(raw)
        elif schema == "heptatorch.tensor-frontends.complete-json-console-end.v1":
            need(current is not None, "actual end has a manifest")
            manifest = current["manifest"]
            raw = b"".join(current["chunks"])
            need(row["role"] == manifest["role"] and row["complete_identity"] == manifest["complete_identity"]
                 and row["part_count"] == manifest["part_count"] == len(current["chunks"])
                 and row["complete"] is True and identity(raw) == manifest["complete_identity"],
                 "every complete original byte is reassembled")
            result.append(dict(role=row["role"], raw=raw, identity=identity(raw)))
            current = None
    need(current is None, "complete final console end")
    return result


def environment(args):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root, "canonical repository")
    input_path = args.input.absolute()
    need(input_path.resolve(strict=True) == input_path and input_path.is_file()
         and not input_path.is_symlink(), "complete input manifest")
    input_raw = input_path.read_bytes()
    I = json.loads(input_raw)
    need(I["schema"] == "heptatorch.public11.progress-source-controls-input.v1", "fixed SOURCE input schema")
    fixed(root, I["program"])
    B = {role: fixed(root, pin) for role, pin in I["inputs"].items()}
    common = types.ModuleType("public11_original_physical_common")
    common.__file__ = str(root / I["inputs"]["common"]["path"])
    exec(compile(B["common"], common.__file__, "exec", dont_inherit=True, optimize=0), common.__dict__)
    for role, pin in I["inputs"].items():
        need(common.whole(root / pin["path"], pin)[0] == B[role], "original whole reader " + role)
    names = ("need", "identity", "emit_complete_json", "complete_error", "fresh",
             "ProgressRecorder", "ObservedSuiteAPI", "retain_child_progress", "ProgressAPI")
    N = definitions(B["candidate"], names, str(root / I["inputs"]["candidate"]["path"]))
    return root, I, B, common, N, identity(input_raw)


def worker(args):
    root, I, B, C, N, unused = environment(args)
    out = N["fresh"](args.output)
    progress = N["ProgressRecorder"](C, out / "driver-progress", "controlled-worker",
        dict(explicit_call_fixture=True, actual_native=False, actual_Torch=False))
    api = N["ProgressAPI"](C, out)
    wrapped = N["ObservedSuiteAPI"](api, progress)
    wrapped.save_progress(dict(status="ENTERED_CONTROLLED_WORKER", paired_cases=[],
                              native_only_controls=[], error=None, explicit_call_fixture=True))
    progress.observe("controlled-worker-wait", "ENTERED")
    C.write(out / "ready.json", dict(explicit_call_fixture=True))
    if args.worker == "timeout":
        time.sleep(60)
    return 0


def run(args):
    root, I, B, C, N, input_identity = environment(args)
    out = N["fresh"](args.output)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated CPython3.12")
    for role in ("before", "candidate", "common", "supervisor"):
        compile(B[role], str(root / I["inputs"][role]["path"]), "exec", dont_inherit=True, optimize=0)
    report = dict(schema="heptatorch.public11.progress-source-controls.v1", status="ENTERED",
        input=I, input_identity=input_identity, checks=[], actual_CPython=True,
        explicit_non_tensor_call_recorders=True, actual_file_IO=True,
        actual_original_supervisor_short_processes=0, actual_native=False, actual_Torch=False,
        HIA_compiler_executed=False, numerical_tensor_math_performed=False, failure=None)
    candidate_path = str(root / I["inputs"]["candidate"]["path"])
    actual_emit = N["emit_complete_json"]

    class FaultBase:
        def __init__(self, original, marker, selected):
            self.original, self.marker, self.selected = original, marker, selected
        def __getattr__(self, name):
            return getattr(self.original, name)
        def write_bytes(self, path, raw):
            if self.selected(Path(path)):
                raise self.marker
            return self.original.write_bytes(path, raw)
        def write(self, path, value):
            if self.selected(Path(path)):
                raise self.marker
            return self.original.write(path, value)

    class Spy(N["ProgressAPI"]):
        side = "explicit-controlled-source-fixture"
        def __init__(self, directory):
            directory.mkdir()
            super().__init__(C, directory)
            self.calls, self.token, self.raise_on = [], object(), {}
        def event(self, name, args, result):
            self.calls.append((name, args))
            if name in self.raise_on:
                raise self.raise_on[name]
            return result
        def make(self, shape, flat_values, dtype_name, requires_grad=False):
            return self.event("make", (shape, flat_values, dtype_name, requires_grad), self.token)
        def copy_into(self, destination, source):
            return self.event("copy_into", (destination, source), destination)
        def close(self, tensor):
            return self.event("close", (tensor,), None)
        def checkpoint(self, label):
            return self.event("checkpoint", (label,), dict(label=label, explicit_fixture=True, unknown=[1, "raw"]))
        def assert_empty(self, label):
            return self.event("assert_empty", (label,), dict(label=label, explicit_fixture=True))
        def save_progress(self, value):
            self.calls.append(("save_progress", (value,)))
            return super().save_progress(value)

    def recorder(directory, label="fixture", base=None):
        return N["ProgressRecorder"](C if base is None else base, directory, label,
            dict(explicit_source_fixture=True, actual_native=False, actual_Torch=False))

    def source_scope(directory):
        proof = json.loads(B["component"])
        need(proof["driver"]["before"].encode() == B["before"]
             and proof["driver"]["after"].encode() == B["candidate"]
             and proof["driver"]["inverse"].encode() == B["before"], "complete saved forward/inverse bodies")
        inverse = B["candidate"]
        for edit in reversed(proof["driver"]["edits"]):
            start, replacement, original = edit["offset_bytes"], edit["after"].encode(), edit["before"].encode()
            need(inverse[start:start + len(replacement)] == replacement, "exact complete edit before reverse")
            inverse = inverse[:start] + original + inverse[start + len(replacement):]
        need(inverse == B["before"], "complete actual byte inverse")
        need(proof["fixture"]["after"].encode() == B["fixture"]
             and proof["fixture"]["before"].encode() == B["original_fixture"]
             and proof["fixture"]["inverse"].encode() == B["original_fixture"],
             "complete actual new fixture and original inverse")
        fixture = json.loads(B["fixture"])
        need(fixture["programs"]["driver"] == I["inputs"]["candidate"]
             and fixture["programs"]["suite"] == I["inputs"]["suite"]
             and fixture["programs"]["native_adapter"] == I["inputs"]["native_adapter"],
             "actual executable and unchanged original suite/adapter role joins")
        old, new = ast.parse(B["before"]), ast.parse(B["candidate"])
        selected = lambda tree: {node.name: ast.dump(node, include_attributes=False)
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        a, b = selected(old), selected(new)
        need(all(a[key] == b[key] for key in a if key not in ("child", "collect")),
             "all original helpers and classes have identical complete AST")
        need(set(b) - set(a) == {"ProgressRecorder", "ObservedSuiteAPI", "retain_child_progress"},
             "only three observation definitions")
        return dict(complete_driver_inverse=identity(inverse), original_helpers_unchanged=len(a)-2)

    def delegation(directory):
        spy, p = Spy(directory / "api"), recorder(directory / "receipts")
        api = N["ObservedSuiteAPI"](spy, p)
        shape, flat = [2], [11, 12]
        need(api.make(shape, flat, "call-fixture", True) is spy.token, "actual return object unchanged")
        need(api.copy_into(spy.token, spy.token) is spy.token, "copy exact original return")
        need(api.close(spy.token) is None, "close exact original return")
        cp, empty = api.checkpoint("case/before"), api.assert_empty("control/after")
        need(cp == dict(label="case/before", explicit_fixture=True, unknown=[1, "raw"])
             and empty == dict(label="control/after", explicit_fixture=True), "original complete observations")
        need([name for name, unused in spy.calls] == ["make", "copy_into", "close", "checkpoint", "assert_empty"]
             and spy.calls[0][1][0] is shape and spy.calls[0][1][1] is flat, "each action exactly once and original arguments")
        need(not p.errors and len(p.records) == 10, "two complete observations per original call")
        return dict(call_names=[name for name, unused in spy.calls], records=p.records)

    def original_exception(directory):
        spy, p = Spy(directory / "api"), recorder(directory / "receipts")
        primary = RuntimeError("controlled-original-call-primary")
        spy.raise_on["make"] = primary
        api = N["ObservedSuiteAPI"](spy, p)
        try:
            api.make([], [], "explicit-fixture")
        except BaseException as error:
            need(error is primary, "same original exception object")
        else:
            raise AssertionError("original call must fail")
        need(len(spy.calls) == 1 and not p.errors, "failure still calls original once")
        value = C.decode(C.whole(p.records[-1]["fact"]["path"])[0])
        need(value["event"] == "RAISED"
             and value["details"]["complete_original_exception"]["message"] == str(primary),
             "complete original error is persisted")
        return dict(error=exception(primary), records=p.records)

    def recording_failure(directory):
        failure = OSError("controlled-observation-write-failure")
        p = recorder(directory / "receipts", base=FaultBase(C, failure, lambda path: True))
        called, token = [], object()
        def action():
            called.append("action")
            return token
        need(p.call("operation", action) is token and called == ["action"] and len(p.errors) == 2,
             "pre/post recording failures never suppress original action or result")
        primary = RuntimeError("controlled-original-operation-failure")
        def failing():
            called.append("failing")
            raise primary
        try:
            p.call("failing", failing)
        except BaseException as error:
            need(error is primary, "recording error never replaces original primary")
        else:
            raise AssertionError("original failure must remain a failure")
        need(called == ["action", "failing"] and len(p.errors) == 4, "exact call and error populations")
        return dict(calls=called, complete_errors=[exception(error) for unused, error in p.errors])

    def console_failure(directory):
        p, called = recorder(directory / "receipts"), []
        failure = BrokenPipeError("controlled-console-failure")
        def failed_emit(role, raw):
            raise failure
        N["emit_complete_json"] = failed_emit
        try:
            need(p.call("operation", lambda: called.append("original")) is None, "original success return")
        finally:
            N["emit_complete_json"] = actual_emit
        need(called == ["original"] and len(p.errors) == len(p.records) == 2,
             "all completed original files remain identified after console failure")
        for row in p.records:
            need(C.whole(row["fact"]["path"])[1] == row["fact"], "complete durable receipt remains unchanged")
        return dict(records=p.records, failures=[exception(error) for unused, error in p.errors])

    def incremental_progress(directory):
        spy, p = Spy(directory / "api"), recorder(directory / "receipts")
        api = N["ObservedSuiteAPI"](spy, p)
        value = dict(status="ENTERED", paired_cases=[dict(name="fixture-row", status="PASS",
            observed=dict(raw="not normalized", unknown=[1, 2]))], native_only_controls=[], error=None)
        api.save_progress(value)
        api.save_progress(value)
        value["paired_cases"][0]["observed"]["unknown"].append(3)
        value["status"], value["error"] = "FAIL_CONTROLLED_SOURCE", "complete raw fixture error"
        api.save_progress(value)
        need(spy.progress_count == 3 and [name for name, unused in spy.calls] == ["save_progress"] * 3,
             "original atomic progress writer runs once per original call")
        saved = C.decode(C.whole(spy.output / "suite-progress.json")[0])
        need(saved == value, "complete original progress including unknown fields")
        observations = [C.decode(C.whole(row["fact"]["path"])[0]) for row in p.records]
        rows = [r for r in observations if r["phase"] == "complete-original-suite-row"]
        failures = [r for r in observations if r["phase"] == "complete-original-failing-progress"]
        need(len(rows) == 2 and len(failures) == 1
             and rows[-1]["details"]["complete_original_row"] == value["paired_cases"][0]
             and failures[0]["details"]["complete_original_report"] == value
             and not p.errors, "unchanged rows omitted only from incremental transport; changed/failed originals complete")
        return dict(original_progress_file=C.whole(spy.output / "suite-progress.json")[1],
                    complete_incremental_records=p.records)

    def existing_files(directory):
        process, child = directory / "process", directory / "child"
        process.mkdir()
        child.mkdir()
        expected = {}
        for role, path, raw in (
            ("intent", process / "intent.json", b'{"exact":"intent"}\n'),
            ("original-runner", process / "runner.json", b'{"exact":"runner"}\n'),
            ("original-stdout", process / "runner.stdout", b"whole\xff\x00stdout\n"),
            ("original-stderr", process / "runner.stderr", b""),
            ("original-suite-progress", child / "suite-progress.json", b'{"status":"ENTERED"}\n'),
            ("complete-child-report", child / "child-report.json", b'{"status":"FAIL"}\n'),
            ("complete-suite-report", child / "suite-report.json", b'{"unknown":[1,2,3]}\n')):
            expected[role] = (raw, C.write_bytes(path, raw))
        p, stream = recorder(directory / "receipts"), io.StringIO()
        with contextlib.redirect_stdout(stream):
            retained, errors = N["retain_child_progress"](C, p, process, child, "fixture", "torch")
        files = console_files(stream.getvalue())
        returned = {row["role"].removeprefix("combined11-partial-fixture-"): row["raw"]
                    for row in files if row["role"].startswith("combined11-partial-fixture-")}
        need(not errors and not p.errors and returned == {k:v[0] for k,v in expected.items()},
             "all seven original files including arbitrary stdout bytes are complete")
        need(retained["partial_progress_grants_qualification"] is False
             and all(r["status"] == "WHOLE_ORIGINAL_FILE_RETAINED"
                     and r["complete_original_fact"] == expected[r["role"]][1]
                     for r in retained["complete_files"]), "complete physical identities and no admission")
        C.write_bytes(directory / "complete-captured-console.txt", stream.getvalue().encode())
        return retained

    def missing_and_nonregular(directory):
        process, child = directory / "process", directory / "child"
        process.mkdir()
        child.mkdir()
        C.write_bytes(process / "runner.stderr", b"later original file must survive")
        foreign = directory / "foreign"
        C.write_bytes(foreign, b"symlink must not be admitted")
        (process / "runner.stdout").symlink_to(foreign)
        p = recorder(directory / "receipts")
        retained, errors = N["retain_child_progress"](C, p, process, child, "fixture", "native")
        rows = {r["role"]:r for r in retained["complete_files"]}
        need(len(errors) == 1 and errors[0][0] == "original-stdout"
             and rows["original-stdout"]["status"] == "FAIL_ORIGINAL_FILE_RETENTION"
             and rows["original-stderr"]["status"] == "WHOLE_ORIGINAL_FILE_RETAINED"
             and sum(r["status"] == "MISSING" for r in rows.values()) == 5,
             "missing stays missing; nonregular is rejected; every later file is still attempted")
        need(retained["partial_progress_grants_qualification"] is False, "no partial status becomes success")
        return retained

    def child_finally_case(directory, *, primary, progress_fault=False,
                           cleanup_fault=False, final_file_fault=False):
        child_out = directory / "child"
        child_out.mkdir()
        calls, cleanup_error = [], RuntimeError("controlled-native-close-error")
        class NativeDtype:
            _closed = False
            def close(self):
                calls.append("dtype-close")
                self._closed = True
        class Runtime:
            closed = False
            _dtypes = types.SimpleNamespace(_native=NativeDtype())
            def close(self):
                calls.append("runtime-close")
                if cleanup_fault:
                    raise cleanup_error
                self.closed = True
        class Readback:
            def verify_after_close(self):
                calls.append("readback")
                return dict(explicit_call_fixture=True)
        def finish_inputs():
            calls.append("inputs-finish")
            return dict(explicit_call_fixture=True)
        marker = OSError("controlled-progress-recording-error")
        progress_base = FaultBase(C, marker, lambda path: True) if progress_fault else C
        p = recorder(child_out / "driver-progress", base=progress_base)
        final_error = OSError("controlled-final-child-report-error")
        final_base = FaultBase(C, final_error, lambda path:path.name == "child-report.json") if final_file_fault else C
        value = dict(status="FAIL_ACTUAL_FINITE_CANDIDATE_CHILD" if primary is not None
                     else "PASS_ACTUAL_FINITE_CANDIDATE_CHILD", actual_native=False,
                     explicit_call_fixture=True)
        namespace = dict(N, base=final_base, out=child_out, report=value,
            state=None, runtime=Runtime(), api=Readback(), returned=None, registered=None,
            observer_inputs=None, reference=False, progress=p,
            env=dict(inputs=types.SimpleNamespace(finish=finish_inputs)))
        action = finalizer(B["candidate"], "child", namespace, candidate_path)
        caught = None
        try:
            action(primary)
        except BaseException as error:
            caught = error
        need(calls == ["runtime-close", "dtype-close", "readback", "inputs-finish"],
             "all original cleanup/readback actions run once despite observation or cleanup errors")
        if primary is not None:
            need(caught is primary, "same original child primary survives all finalizers")
        elif progress_fault:
            need(caught is marker and value["status"] == "FAIL_COMPLETE_CHILD_RETENTION",
                 "successful computation with lost diagnostics cannot claim qualification")
        else:
            need(caught is None, "clean controlled finally returns")
        if not final_file_fault:
            saved = C.decode(C.whole(child_out / "child-report.json")[0])
            need(saved == value, "complete final child failure/readback report retained")
        return dict(explicit_call_fixture=True, calls=calls, report=value,
                    caught=None if caught is None else exception(caught),
                    original_primary=None if primary is None else exception(primary))

    def collector_finally(directory):
        results = []
        for ordinal, (has_primary, progress_fault, final_fault, emit_fault) in enumerate(
                ((True, False, True, False), (True, False, False, True),
                 (False, True, False, False), (False, False, False, False))):
            target = directory / str(ordinal)
            target.mkdir()
            calls, original = [], RuntimeError("controlled-original-collector-primary")
            marker = OSError("controlled-collector-progress-error")
            p = recorder(target / "driver-progress",
                         base=FaultBase(C, marker, lambda path:True) if progress_fault else C)
            terminal_error = OSError("controlled-final-collection-write-error")
            base = FaultBase(C, terminal_error, lambda path:path.name == "collection-report.json") if final_fault else C
            value = dict(status="FAIL_ISOLATED_COMBINED11_ACTUAL_QUALIFICATION" if has_primary
                         else "PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2",
                         explicit_call_fixture=True, actual_native=False)
            def finish():
                calls.append("inputs-finish")
                return dict(explicit_call_fixture=True)
            def fail_emit(role, raw):
                raise BrokenPipeError("controlled-final-collection-console-error")
            namespace = dict(N, base=base, out=target, report=value, progress=p,
                env=dict(inputs=types.SimpleNamespace(finish=finish)),
                emit_complete_json=fail_emit if emit_fault else actual_emit)
            action = finalizer(B["candidate"], "collect", namespace, candidate_path)
            caught = None
            try:
                action(original if has_primary else None)
            except BaseException as error:
                caught = error
            need(calls == ["inputs-finish"], "original collector input recheck exactly once")
            if has_primary:
                need(caught is original, "same original collector primary survives final file/console errors")
            elif progress_fault:
                need(isinstance(caught, ValueError) and value["status"] == "FAIL_COMPLETE_COLLECTION_RETENTION",
                     "lost progress after successful comparison is an explicit retention failure")
            else:
                need(caught is None, "clean collector retention")
            if not final_fault:
                need(C.decode(C.whole(target / "collection-report.json")[0]) == value,
                     "complete original comparison status and retention report saved")
            results.append(dict(ordinal=ordinal, calls=calls, report=value,
                caught=None if caught is None else exception(caught)))
        return results

    def supervised_partial_progress(directory):
        supervisor = types.ModuleType("actual_original_short_supervisor")
        supervisor.__file__ = str(root / I["inputs"]["supervisor"]["path"])
        exec(compile(B["supervisor"], supervisor.__file__, "exec", dont_inherit=True, optimize=0),
             supervisor.__dict__)
        observations = []
        for mode in ("return", "timeout"):
            target = directory / mode
            target.mkdir()
            process = target / "process"
            process.mkdir()
            child = target / "child"
            argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(Path(__file__).resolve(strict=True)),
                    "--repository", str(root), "--input", str(args.input.absolute()),
                    "--output", str(child), "--worker", mode]
            C.write(process / "intent.json", dict(argv=argv, cwd=str(root), timeout_seconds=3,
                environment=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")))
            report["actual_original_supervisor_short_processes"] += 1
            receipt = supervisor.execute(argv, process, 3, cwd=root)
            p = recorder(target / "collector-receipts")
            retained, errors = N["retain_child_progress"](C, p, process, child, mode, "torch")
            observations.append(dict(mode=mode, complete_original_receipt=receipt,
                                     complete_existing_evidence=retained))
            need(receipt["started"] is True and receipt["stdout_EOF"] is True
                 and receipt["stderr_EOF"] is True and not receipt["cleanup_errors"]
                 and not receipt["running_descendants_after_cleanup"], "actual full original short supervisor")
            if mode == "return":
                need(receipt["exit_code"] == 0 and not receipt.get("timed_out", False), "actual successful child")
            else:
                need(receipt["timed_out"] is True and receipt["forced_cleanup"] is True
                     and receipt["exit_code"] != 0, "actual original timeout stays failed")
            need((child / "ready.json").is_file(), "worker wrote durable progress before termination")
            saved = C.decode(C.whole(child / "suite-progress.json")[0])
            need(saved["status"] == "ENTERED_CONTROLLED_WORKER" and saved["explicit_call_fixture"] is True,
                 "interrupted original progress remains an entered fixture, never a passed suite")
            rows = {row["role"]:row for row in retained["complete_files"]}
            need(not errors and not p.errors and rows["original-suite-progress"]["status"] == "WHOLE_ORIGINAL_FILE_RETAINED"
                 and rows["complete-child-report"]["status"] == rows["complete-suite-report"]["status"] == "MISSING"
                 and retained["partial_progress_grants_qualification"] is False,
                 "progress and all raw runner records retained even without final reports")
        return observations

    cases = [
        ("complete-fixed-source-and-inverse", source_scope),
        ("all-original-API-calls-once", delegation),
        ("original-call-primary-unchanged", original_exception),
        ("recording-failure-still-calls-original", recording_failure),
        ("console-failure-retains-whole-record-files", console_failure),
        ("incremental-complete-original-progress", incremental_progress),
        ("seven-existing-files-complete-raw-transport", existing_files),
        ("missing-and-nonregular-do-not-hide-later-files", missing_and_nonregular),
        ("child-cleanup-after-progress-failure", lambda path:child_finally_case(path,
            primary=RuntimeError("original-child-primary"), progress_fault=True)),
        ("child-primary-after-cleanup-and-final-write-failure", lambda path:child_finally_case(path,
            primary=RuntimeError("original-child-primary"), cleanup_fault=True, final_file_fault=True)),
        ("child-retention-failure-cannot-claim-success", lambda path:child_finally_case(path,
            primary=None, progress_fault=True)),
        ("collector-finally-preserves-primary-and-verdict", collector_finally),
        ("actual-original-supervisor-and-interrupted-progress", supervised_partial_progress)]
    need([name for name, unused in cases] == I["expected_check_names"], "entire fixed control population")
    for ordinal, (name, action) in enumerate(cases):
        directory = out / ("%02d-%s" % (ordinal, name))
        directory.mkdir()
        row = dict(name=name, status="ENTERED")
        report["checks"].append(row)
        C.write(directory / "entered.json", row)
        console = io.StringIO()
        try:
            with contextlib.redirect_stdout(console), contextlib.redirect_stderr(console):
                row["complete_observed"] = action(directory)
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["complete_failure"] = exception(error)
        finally:
            N["emit_complete_json"] = actual_emit
            row["complete_console"] = C.write_bytes(directory / "complete-console.txt", console.getvalue().encode())
            C.write(directory / "check.json", row)
    report["complete_checks"] = len(report["checks"])
    report["passed_checks"] = sum(row["status"] == "PASS" for row in report["checks"])
    report["status"] = ("PASS_PUBLIC11_PROGRESS_SOURCE_CONTROLS"
                        if report["passed_checks"] == len(cases) else "FAIL_PUBLIC11_PROGRESS_SOURCE_CONTROLS")
    C.write(out / "source-report.json", report)
    need(C.decode(C.whole(out / "source-report.json")[0]) == report, "complete final SOURCE report readback")
    print(json.dumps(dict(status=report["status"], complete_checks=report["complete_checks"],
        passed_checks=report["passed_checks"], actual_native=False, actual_Torch=False), sort_keys=True), flush=True)
    need(report["status"] == "PASS_PUBLIC11_PROGRESS_SOURCE_CONTROLS", "all actual controlled SOURCE cases")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--worker", choices=("return", "timeout"))
    args = parser.parse_args()
    return worker(args) if args.worker else run(args)


if __name__ == "__main__":
    raise SystemExit(main())
