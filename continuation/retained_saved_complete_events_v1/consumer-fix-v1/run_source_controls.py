#!/usr/bin/env python3
"""Real file-IO SOURCE regression of the complete fixed Saved-consumer statements.

Only explicitly controlled journal records are supplied. No Owner, HIA image,
Torch, subprocess or tensor arithmetic is constructed.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

INPUT_PIN = {
  "path": "continuation/retained_saved_complete_events_v1/consumer-fix-v1/source-control-input.json",
  "blob_sha": "e6efaad38c581bad6c0b74fbcebbec7e408c681e",
  "bytes": 3781,
  "sha256": "a145a0713a4f418868abda49f51991e38614447e0bb8496c0cebb27a6c0ce032"
}
STATUS = "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"


def need(ok, message):
    if not ok:
        raise ValueError("Saved consumer SOURCE controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def bootstrap_read(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical whole fixed source")
    raw = path.read_bytes()
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "all three complete fixed source identities")
    return path, raw


def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def consumer_function(raw, path):
    tree = ast.parse(raw, filename=str(path))
    compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
    mains = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main"]
    need(len(mains) == 1, "one complete actual worker main")
    wanted = ast.dump(ast.parse("backend.runtimes", mode="eval").body, include_attributes=False)
    loops = [node for node in ast.walk(mains[0]) if isinstance(node, ast.For)
             and ast.dump(node.iter, include_attributes=False) == wanted]
    need(len(loops) == 1 and isinstance(loops[0].target, ast.Tuple)
         and [node.id for node in loops[0].target.elts] == ["runtime", "root"],
         "the exact entire original post-close runtime loop")
    loop = loops[0]
    function = ast.FunctionDef(name="consume", args=ast.arguments(
        posonlyargs=[], args=[ast.arg(arg=name) for name in ("C", "J", "inputs", "backend", "report")],
        vararg=None, kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[]),
        body=[copy.deepcopy(loop), ast.Return(value=ast.Name(id="report", ctx=ast.Load()))],
        decorator_list=[], returns=None, type_comment=None, type_params=[])
    compiled = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    namespace = {}
    exec(compile(compiled, str(path) + ":complete-runtime-loop", "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace["consume"], dict(
        full_statement=ast.get_source_segment(raw.decode("utf-8"), loop),
        complete_AST=ast.dump(loop, include_attributes=False),
        begin_line=loop.lineno, end_line=loop.end_lineno)


def producer_class(raw, path):
    tree = ast.parse(raw, filename=str(path))
    compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Runtime"]
    need(len(classes) == 1, "one actual production Runtime")
    methods = []
    for name in ("_event_history", "_save"):
        found = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == name]
        need(len(found) == 1, "whole production method " + name)
        methods.append(found[0])
    helpers = []
    for name in ("_need", "_identity", "_dump"):
        found = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        need(len(found) == 1, "whole production file IO helper " + name)
        helpers.append(found[0])
    cls = ast.ClassDef(name="Runtime", bases=[], keywords=[], body=copy.deepcopy(methods),
                      decorator_list=[], type_params=[])
    executable = ast.fix_missing_locations(ast.Module(
        body=copy.deepcopy(helpers) + [cls], type_ignores=[]))
    namespace = dict(hashlib=hashlib, json=json, os=os, Path=Path)
    exec(compile(executable, str(path) + ":complete-production-save", "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace, {node.name: dict(
        complete_source=ast.get_source_segment(raw.decode("utf-8"), node),
        complete_AST=ast.dump(node, include_attributes=False))
        for node in helpers + methods}


def files(C, directory):
    result = {}
    for path in sorted(directory.iterdir()):
        if path.is_file():
            raw, fact = C.whole(path)
            result[path.name] = dict(fact=fact, complete_UTF8=raw.decode("utf-8"))
    return result


def produce(C, J, producer, directory, count=3, repeats=1, unfinished=False):
    directory.mkdir()
    runtime = producer["Runtime"].__new__(producer["Runtime"])
    runtime._journal = directory
    runtime._eventlog = J.EventJournal(directory / "request-events.jsonl")
    runtime._eventlog_reader = J.read_event_log
    runtime._admission_identity = None
    runtime._proof = {"controlled_SOURCE": True, "actual_native": False}
    runtime._observed = {}
    runtime._closed = False
    runtime._broken = False
    runtime._errors = []
    runtime._session = types.SimpleNamespace(pid=None, frames=count, exit_code=0)
    runtime._pending = []
    runtime._handles = {}
    runtime._spec = dict(source={"controlled_SOURCE": "source"},
                         native={"controlled_SOURCE": "image"})
    runtime._side = "controlled-source"
    for ordinal in range(count):
        event = runtime._eventlog.start([57 if ordinal == 1 else 13])
        if unfinished and ordinal == count - 1:
            break
        event.update(status="NATIVE_REFUSAL" if ordinal == 1 else "SUCCESS",
            native_frame=ordinal + 1, native_status=6 if ordinal == 1 else 0,
            response_records=0 if ordinal == 1 else 1,
            controlled_SOURCE=True)
        runtime._eventlog.finish(event)
    runtime._save("OPEN")
    runtime._closed = True
    try:
        runtime._save(STATUS)
    except BaseException:
        runtime._eventlog.close()
        raise
    histories = []
    for unused in range(repeats):
        events, proof = runtime._event_history(require_terminal=True)
        histories.append(dict(events=copy.deepcopy(events), proof=copy.deepcopy(proof)))
        runtime._save(STATUS)
    C.need(all(row == histories[0] for row in histories),
           "all repeated production full event histories are identical")
    saved = C.decode(C.whole(directory / "request-events-readback.json")[0])
    C.need(saved == histories[0]["proof"] and
           saved["complete_request_events"] == histories[0]["events"],
           "the unmodified producer saves every complete event and proof field")
    return runtime, histories


def modify_json(C, producer, directory, name, change):
    path = directory / name
    value = C.decode(C.whole(path)[0])
    change(value)
    producer["_dump"](path, value)


def overwrite(path, raw):
    with path.open("wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete controlled replacement")


def run(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,
         "actual isolated CPython3.12 -I -S -B")
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and args.input.absolute() == root / INPUT_PIN["path"],
         "exact repository and fixed complete control input path")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical complete output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.retained-saved.actual-source-controls.v1", status="FAIL",
        actual_CPython=True, actual_file_IO=True, actual_native=False, actual_Torch=False,
        actual_subprocesses=0, original_Owner_or_tensor_math_executed=False, cases=[],
        complete_inputs={}, forbidden_attempts=[])
    C = source_inputs = None
    def audit(event, arguments):
        if (event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.fork",
                      "ctypes.dlopen", "ctypes.dlsym") or event.startswith("socket.")
            or event == "import" and arguments and
               (arguments[0] == "torch" or arguments[0].startswith("torch."))):
            report["forbidden_attempts"].append(dict(event=event, arguments=repr(arguments)))
            raise RuntimeError("SOURCE controls forbid native, Torch, network and subprocess execution")
    sys.addaudithook(audit)
    try:
        input_path, input_raw = bootstrap_read(root, INPUT_PIN)
        I = json.loads(input_raw)
        need(I["schema"] == "heptatorch.retained-saved.actual-source-controls-input.v1",
             "fixed source control schema")
        cpath, craw = bootstrap_read(root, I["sources"]["common"])
        C = module(craw, cpath, "complete_saved_control_common")
        source_inputs = C.Inputs()
        source_inputs.read(input_path, INPUT_PIN)
        sources = {}
        for role, pin in I["sources"].items():
            path, raw = bootstrap_read(root, pin)
            C.need(source_inputs.read(path, pin) == raw, "actual original complete input reader")
            sources[role] = (path, raw)
        component = C.decode(sources["component"][1])
        before, after = sources["original"][1], sources["candidate"][1]
        change, = component["literal_edits"]
        C.need(component["complete_before_UTF8"].encode() == before
               and component["complete_after_UTF8"].encode() == after
               and component["complete_restored_UTF8"].encode() == before
               and before.count(change["before"].encode()) == after.count(change["after"].encode()) == 1
               and before.replace(change["before"].encode(), change["after"].encode()) == after
               and after.replace(change["after"].encode(), change["before"].encode()) == before,
               "the one exact entire consumer edit and complete file inverse")
        old, old_ast = consumer_function(before, sources["original"][0])
        current, current_ast = consumer_function(after, sources["candidate"][0])
        producer, producer_ast = producer_class(sources["runtime"][1], sources["runtime"][0])
        J = source_inputs.module(sources["journal"][0], I["sources"]["journal"], "complete_fixed_journal")
        report["complete_extracted_production_statements"] = dict(
            original_consumer=old_ast, candidate_consumer=current_ast,
            unchanged_producer=producer_ast)
        mutation_cases = [
            ("missing-saved-complete-events", "request-events-readback.json",
             lambda value: value.pop("complete_request_events")),
            ("changed-saved-complete-events", "request-events-readback.json",
             lambda value: value["complete_request_events"][0].update(controlled_SOURCE="different")),
            ("changed-saved-counters", "request-events-readback.json",
             lambda value: value.update(finished=value["finished"] + 1)),
            ("extra-saved-field", "request-events-readback.json",
             lambda value: value.update(unexpected_complete_field=True)),
            ("changed-native-complete-events", "runtime.json",
             lambda value: value["complete_request_events"][0].update(controlled_SOURCE="different")),
            ("changed-native-frame-count", "runtime.json",
             lambda value: value.update(native_frames=value["native_frames"] + 1)),
            ("missing-native-complete-events", "runtime.json",
             lambda value: value.pop("complete_request_events")),
            ("invalid-native-status", "runtime.json", lambda value: value.update(status="OPEN")),
            ("native-not-closed", "runtime.json", lambda value: value.update(closed=False)),
            ("broken-transport", "runtime.json", lambda value: value.update(broken_transport=True)),
            ("nonzero-native-exit", "runtime.json", lambda value: value.update(native_exit_code=9)),
            ("native-errors", "runtime.json", lambda value: value.update(errors=[{"controlled": "error"}])),
            ("different-source", "runtime.json", lambda value: value.update(source={"controlled": "other"})),
            ("different-native", "runtime.json", lambda value: value.update(native={"controlled": "other"})),
            ("owner-source-changed", "runtime.json",
             lambda value: value.update(original_Owner_source_unchanged=False)),
        ]
        mutations = {name: (filename, operation) for name, filename, operation in mutation_cases}
        positive = {"successor-full-proof-accepts", "successor-empty-proof-accepts",
                    "successor-repeated-full-history-accepts"}
        terminal_message = "all actual native request/response events have complete original terminals"
        eof_message = "complete unchanged Owner EOF/exit/transport semantics"
        reasons = {"original-full-proof-rejects": ("ValueError", terminal_message)}
        for name, filename, operation in mutation_cases:
            reasons[name] = ("ValueError", eof_message if name in {
                "invalid-native-status", "native-not-closed", "broken-transport",
                "nonzero-native-exit", "native-errors", "different-source", "different-native",
                "owner-source-changed"} else terminal_message)
        reasons.update({
            "missing-native-complete-events": ("KeyError", "complete_request_events"),
            "truncated-journal": ("JournalError", "complete bounded record and newline"),
            "rehashed-corrupt-journal": ("JournalError", "complete ordered prefix identity"),
            "rehashed-open-journal": ("JournalError", "every started request has a terminal record"),
            "complete-input-replaced": ("ValueError", "previous input remains identical"),
            "producer-unfinished-terminal-refused": ("JournalError", "every started request has a terminal record"),
        })
        C.need(set(positive) | set(reasons) == set(I["expected_cases"]),
               "every real execution has one exact acceptance or original rejection boundary")
        for ordinal, name in enumerate(I["expected_cases"]):
            case_dir = output / ("%02d-" % ordinal + name)
            case_dir.mkdir()
            directory = case_dir / "runtime"
            row = dict(name=name, status="FAIL", expected_refusal=name not in positive,
                       actual_native=False, controlled_SOURCE_records=True)
            report["cases"].append(row)
            accepted = False
            runtime = None
            inputs = C.Inputs()
            result = dict(source={"controlled_SOURCE": "source"},
                          native={"controlled_SOURCE": "image"}, complete_Owner_journals=[])
            try:
                runtime, histories = produce(C, J, producer, directory,
                    count=0 if name == "successor-empty-proof-accepts" else 3,
                    repeats=4 if name == "successor-repeated-full-history-accepts" else 1,
                    unfinished=name == "producer-unfinished-terminal-refused")
                row["complete_producer_histories"] = histories
                before_files = files(C, directory)
                C.write(case_dir / "complete-produced-files-before.json", before_files)
                row["complete_produced_files_before"] = before_files
                if name in mutations:
                    filename, operation = mutations[name]
                    modify_json(C, producer, directory, filename, operation)
                if name == "complete-input-replaced":
                    inputs.read(directory / "runtime.json")
                    modify_json(C, producer, directory, "runtime.json", lambda value: None)
                if name in ("truncated-journal", "rehashed-corrupt-journal", "rehashed-open-journal"):
                    path = directory / "request-events.jsonl"
                    raw = C.whole(path)[0]
                    if name == "truncated-journal":
                        overwrite(path, raw[:-1])
                    elif name == "rehashed-corrupt-journal":
                        lines = raw.splitlines(keepends=True)
                        first = J.decode(lines[0])
                        first["sequence"] += 1
                        overwrite(path, J.encode(first) + b"".join(lines[1:]))
                    else:
                        snapshot = J.read_event_log(path)
                        extra = J.encode(dict(schema=J.SCHEMA, sequence=snapshot["records"],
                            previous_sha256=hashlib.sha256(raw).hexdigest(), phase="start",
                            event=dict(ordinal=snapshot["started"], opcodes=[57], status="STARTED")))
                        overwrite(path, raw + extra)
                    if name != "truncated-journal":
                        modify_json(C, producer, directory, "request-events-readback.json",
                            lambda value: value.update(identity=J.identity(path.read_bytes())))
                execute = old if name == "original-full-proof-rejects" else current
                execute(C, J, inputs, types.SimpleNamespace(runtimes=[(runtime, directory)]), result)
                C.need(len(result["complete_Owner_journals"]) == 1, "the actual complete loop appended one proof")
                proof = result["complete_Owner_journals"][0]["complete_event_readback"]
                C.need(proof == C.decode(C.whole(directory / "request-events-readback.json")[0])
                       and "complete_request_events" in proof,
                       "actual consumer retains the entire saved proof with all events")
                row["complete_input_readback"] = inputs.recheck()
                accepted = True
            except BaseException as error:
                row["complete_error"] = dict(type=type(error).__name__, message=str(error),
                    traceback=traceback.format_exc())
            finally:
                if runtime is not None:
                    runtime._eventlog.close()
                row["complete_consumer_report"] = result
                row["complete_case_files_after"] = files(C, directory) if directory.exists() else {}
                row["actual_acceptance"] = accepted
                row["complete_read_inputs"] = inputs.rows
            C.need(accepted == (name in positive), "actual acceptance/refusal for " + name)
            if name in reasons:
                kind, message = reasons[name]
                C.need(row["complete_error"]["type"] == kind
                       and message in row["complete_error"]["message"],
                       "the exact original refusal boundary for " + name)
            C.need(not row["expected_refusal"] or result["complete_Owner_journals"] == [],
                   "a refused complete proof is never appended or admitted")
            row["status"] = "PASS"
            C.write(case_dir / "control.json", row)
        C.need(len(report["cases"]) == 24
               and [row["name"] for row in report["cases"]] == I["expected_cases"]
               and all(row["status"] == "PASS" for row in report["cases"])
               and not report["forbidden_attempts"], "all fixed actual SOURCE controls")
        report.update(status="PASS_COMPLETE_SAVED_CONSUMER_SOURCE_CONTROLS", case_count=24,
                      complete_inputs_after=source_inputs.recheck())
    except BaseException as error:
        report["complete_error"] = dict(type=type(error).__name__, message=str(error),
                                        traceback=traceback.format_exc())
    finally:
        if source_inputs is not None:
            report["complete_inputs"] = source_inputs.rows
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        path = output / "complete-source-controls.json"
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(path.read_bytes() == raw, "entire control report readback")
    print(report["status"], flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    report = run(parser.parse_args())
    return 0 if report["status"] == "PASS_COMPLETE_SAVED_CONSUMER_SOURCE_CONTROLS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
