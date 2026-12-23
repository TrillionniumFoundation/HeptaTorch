#!/usr/bin/env python3
"""Actual CPython source/file controls for bounded phase evidence; no Tensor engine."""
import ast
import copy
import errno
import hashlib
import json
import os
from pathlib import Path
import traceback
import types

SCHEMA = "heptatorch.optimizer30.native-phase.actual-source-controls.v1"
PASS = "PASS_ACTUAL_DURABLE_PHASE_SOURCE_CONTROLS_ONLY"
PARENT_INPUT = {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-qualification-v1/complete-inputs.json",
    "blob_sha": "ccfa777e6e1fcaae68b68b892169de6a0085fe2d",
    "bytes": 43902,
    "sha256": "d23c8098d3e81e39c31c7661c660a75f7b03095a5931db8d0707179352795f80"
}


def need(ok, label):
    if not ok:
        raise ValueError("optimizer progress SOURCE: " + label)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def complete_error(error):
    return dict(type=type(error).__qualname__, module=type(error).__module__,
                message=str(error), notes=list(getattr(error, "__notes__", ())),
                traceback="".join(traceback.format_exception(error)))


def top_definition(raw, name):
    text = raw.decode("utf-8")
    nodes = [node for node in ast.parse(text).body
             if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    found = [node for node in nodes if node.name == name]
    need(len(found) == 1, "one full original top-level definition")
    node = found[0]
    start = min([node.lineno] + [item.lineno for item in node.decorator_list]) - 1
    later = [other.lineno - 1 for other in nodes if other.lineno > node.lineno]
    end = min(later) if later else len(text.splitlines(keepends=True))
    return "".join(text.splitlines(keepends=True)[start:end]).encode("utf-8")


def replay(before, after, edits):
    value = before
    for row in edits:
        old, new = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        offset = row["offset_bytes"]
        need(type(offset) is int and 0 <= offset <= len(value)
             and value[offset:offset+len(old)] == old, "whole literal forward boundary")
        value = value[:offset] + new + value[offset+len(old):]
    need(value == after, "entire declared current program")
    for row in reversed(edits):
        old, new = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        offset = row["offset_bytes"]
        need(value[offset:offset+len(new)] == new, "whole literal inverse boundary")
        value = value[:offset] + old + value[offset+len(new):]
    need(value == before, "entire original program restored")


def run(context, output):
    root, I, C, inputs = context["root"], context["I"], context["C"], context["env"]["inputs"]
    output = Path(output).absolute()
    need(output.resolve(strict=True) == output and output.is_dir()
         and list(output.iterdir()) == [], "fresh canonical SOURCE output")
    report = dict(schema=SCHEMA, status="ENTERED", source_only=True, actual_CPython=True,
        actual_native=False, actual_Torch=False, actual_HIA=False,
        actual_Runtime_constructed=False, actual_Tensor_operations=False,
        synthetic_recording_events_only=True, original_numeric_assertions_modified=False,
        original_admission_modified=False, original_timeout_seconds=600,
        original30_and_four_Owners_required=True, old_failure_reclassified=False,
        tests=[], complete_retention_errors=[], primary_present=False)
    primary, writers = None, []
    def read(pin):
        raw = inputs.read(root/pin["path"], pin)
        need(identity(raw) == {key:pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "complete source pin")
        return raw
    try:
        original = json.loads(read(PARENT_INPUT))
        registry = {row["path"]:row for row in I["files"]}
        need(I["progress_original_numeric_input"] == PARENT_INPUT
             and all(registry.get(pin["path"]) == pin for pin in original["files"]),
             "all76 complete original numeric input files retained")
        for key, value in original.items():
            if key not in {"schema", "program", "files", "source_files", "roles"}:
                need(I[key] == value, "original numeric field unchanged: " + key)
        need(all(I["roles"].get(role) == pin for role,pin in original["roles"].items()),
             "every original suite/Runtime/admission/comparator role unchanged")
        proof = json.loads(read(I["progress_derivation"]))
        need(proof["schema"] == "heptatorch.optimizer30.native-phase.complete-derivation.v1"
             and proof["original_numeric_input"] == PARENT_INPUT
             and proof["original_Runtime_and_admission_unchanged"] is True
             and proof["original_600_second_child_deadline_unchanged"] is True,
             "explicit diagnostic-only successor proof")
        routes = []
        for row in proof["program_routes"]:
            before, after = read(row["before"]["pin"]), read(row["after"]["pin"])
            need(before == row["before"]["source"].encode("utf-8")
                 and after == row["after"]["source"].encode("utf-8"), "complete proof endpoints")
            replay(before, after, row["edits"])
            for item in row["protected_complete_definitions"]:
                a, b = top_definition(before, item["name"]), top_definition(after, item["name"])
                need(a == b and identity(a) == {key:item[key] for key in ("blob_sha","bytes","sha256")},
                     "whole original definition preserved")
            routes.append(dict(role=row["role"], before=identity(before), after=identity(after),
                whole_forward_inverse=True, edits=len(row["edits"]),
                protected_complete_definitions=len(row["protected_complete_definitions"])))
        report["complete_program_routes"] = routes
        owner_route = proof["original_backend_owner_method"]
        backend_raw = read(I["roles"]["backends"])
        journal_raw = read(I["roles"]["progress_journal"])
        need(owner_route["before"].encode("utf-8") in backend_raw
             and owner_route["after"].encode("utf-8") in journal_raw,
             "exact whole original and timed Owner constructor source")
        replay(owner_route["before"].encode("utf-8"),
               owner_route["after"].encode("utf-8"), owner_route["edits"])
        report["complete_original_owner_method_inverse"] = True
        compiled = []
        for role in ("progress_journal", "progress_observer", "progress_controls", "progress_emitter"):
            pin = I["roles"][role]
            compile(read(pin), str(root/pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
        compile(read(I["program"]), str(root/I["program"]["path"]), "exec",
                dont_inherit=True, optimize=0)
        compiled.append(I["program"])
        driver_tree = ast.parse(read(I["program"]))
        native = next(node for node in driver_tree.body
                      if isinstance(node, ast.FunctionDef) and node.name == "native_child")
        progress_calls = [node for node in ast.walk(native) if isinstance(node, ast.Call)
                          and isinstance(node.func, ast.Attribute)
                          and isinstance(node.func.value, ast.Name)
                          and node.func.value.id == "progress"]
        handoffs = [(node.args[0].value, kw.value.id)
                    for node in progress_calls if node.func.attr == "call"
                    for kw in node.keywords if kw.arg == "handoff"]
        cleanup = [node.args[0].value for node in progress_calls
                   if node.func.attr == "cleanup"]
        need(sorted(handoffs) == sorted([
             ("load-context", "accept_context"), ("candidate-import", "accept_candidate"),
             ("initial-Runtime-constructor", "accept_backend")])
             and sorted(cleanup) == sorted([
             "backend-close", "dtype-close", "original-Owner-journals",
             "candidate-copy-recheck", "candidate-module-cleanup", "input-recheck"]),
             "actual complete driver retains resources and calls unconditional cleanup helper")
        report["complete_marker_failure_driver_boundaries"] = dict(
            resource_handoffs=[list(item) for item in sorted(handoffs)],
            unconditional_cleanup_phases=sorted(cleanup))
        manifest = json.loads(read(I["progress_workflow_python"]))
        need(manifest["schema"] == "heptatorch.optimizer30.native-phase.complete-workflow-Python.v1"
             and len(manifest["bodies"]) == manifest["program_count"],
             "complete declared workflow Python population")
        embedded = []
        for row in manifest["bodies"]:
            raw = row["source"].encode("utf-8")
            need(identity(raw) == row["identity"] and row["ordinal"] == len(embedded),
                 "whole ordered workflow program")
            compile(raw, manifest["workflow_path"]+"#"+str(row["ordinal"]), "exec",
                    dont_inherit=True, optimize=0)
            embedded.append(dict(ordinal=row["ordinal"], identity=row["identity"]))
        report["complete_compiled_current_programs"] = compiled
        report["complete_compiled_workflow_programs"] = embedded
        M = types.ModuleType("optimizer_progress_actual_file_controls")
        M.__file__ = str(root/I["roles"]["progress_journal"]["path"])
        exec(compile(journal_raw, M.__file__, "exec", dont_inherit=True, optimize=0), M.__dict__)
        need(tuple(I["expected_case_names"]) == M.CASE_NAMES and M.MAX_EVENTS == 192
             and M.MAX_EVENT_BYTES == 4096 and M.MAX_BYTES == 786432,
             "unchanged fixed numerical roster and bounded diagnostic storage")
        report["fixed_progress_limits"] = dict(events=M.MAX_EVENTS,
            event_bytes=M.MAX_EVENT_BYTES, total_bytes=M.MAX_BYTES)
        emitter_raw = read(I["roles"]["progress_emitter"])
        E = types.ModuleType("optimizer_progress_original_bounded_emitter")
        E.__file__ = str(root/I["roles"]["progress_emitter"]["path"])
        exec(compile(emitter_raw, E.__file__, "exec", dont_inherit=True, optimize=0), E.__dict__)
        E.controls(output)
        emitter_bytes, emitter_fact = C.whole(output/"emitter-source-controls/report.json")
        emitter_result = C.decode(emitter_bytes)
        need(emitter_result["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
             and emitter_result["passed_controls"] == 2
             and emitter_result["actual_CPython"] is True
             and emitter_result["actual_file_IO"] is True
             and emitter_result["actual_native"] is False
             and emitter_result["actual_Torch"] is False,
             "original bounded emitter executes its two actual file controls")
        report["complete_bounded_emitter_controls"] = dict(fact=emitter_fact, value=emitter_result)
        report["actual_emitter_file_controls"] = 2
        def writer(name):
            directory = output/name
            directory.mkdir()
            value = M.PhaseJournal(directory/"progress.jsonl", M.CASE_NAMES,
                                   execution_kind="CONTROLLED_SOURCE_FILE_IO")
            writers.append(value)
            return value
        def positive(name, action):
            result = action()
            report["tests"].append(dict(name=name, kind="positive", status="PASS", complete_result=result))
        def reject(name, action):
            try:
                action()
            except ValueError as error:
                report["tests"].append(dict(name=name, kind="rejection", status="PASS",
                                            complete_expected_error=complete_error(error)))
            else:
                raise ValueError("expected actual source/file rejection: " + name)
        def complete():
            j = writer("complete-original-roster")
            token = object()
            need(j.call("load-context", lambda: token) is token, "same original callback result")
            j.owner_begin(0, output/"source-owner-0")
            j.owner_end(0, output/"source-owner-0")
            def population():
                owner = 1
                for ordinal, name in enumerate(M.CASE_NAMES):
                    j.case_begin(ordinal, name)
                    if ordinal in (8,21,22):
                        j.owner_begin(owner, output/("source-owner-"+str(owner)))
                        j.owner_end(owner, output/("source-owner-"+str(owner)))
                        owner += 1
                    j.case_saved(ordinal, name)
                    j.case_end(ordinal, name)
            j.call("original-population", population)
            result, fact = j.finish(True)
            raw, after = M.whole(j.path)
            need(after == fact and result == M.read_progress(raw, M.CASE_NAMES, require_success=True)
                 and result["complete_final_state"]["completed_cases"] == 30
                 and result["complete_final_state"]["completed_owners"] == 4
                 and result["execution_kind"] == "CONTROLLED_SOURCE_FILE_IO"
                 and result["numerical_qualification_granted"] is False,
                 "actual source event file and whole physical readback")
            original_custody = context["adapter"].Inputs()
            original_custody.read(root/PARENT_INPUT["path"], PARENT_INPUT)
            frozen, live = original_custody.recheck(), original_custody.rows
            original_raw, original_fact = C.whole(j.path)
            need(original_raw == raw and original_fact["path"] == fact["path"]
                 and original_fact["physical"] == fact["physical"]
                 and original_fact["identity"] == C.identity(raw)
                 and frozen == live and frozen is not live,
                 "separate complete progress readback keeps original input snapshot unchanged")
            original_custody.read(j.path, original_fact["identity"])
            need(frozen != live and str(j.path) not in frozen and str(j.path) in live,
                 "actual original Inputs reproduces rejected late-registration mismatch")
            return dict(fact=fact, events=result["complete_event_count"],
                        returned_intervals=len(result["complete_returned_intervals"]),
                        actual_original_custody_snapshot_preserved_by_separate_readback=True,
                        actual_late_registration_mismatch_reproduced=True)
        positive("complete-original30-four-owner-source-events", complete)
        def raised():
            j = writer("same-raised-callback")
            original_error = LookupError("controlled source exception, no native operation")
            def action():
                raise original_error
            try:
                j.call("candidate-import", action)
            except LookupError as actual:
                need(actual is original_error, "same original exception object propagated")
            else:
                raise ValueError("original callback exception missing")
            result, fact = j.finish(False)
            need(result["terminal_success"] is False
                 and result["complete_events"][-2]["data"]["outcome"] == "raised",
                 "actual failure terminal retained")
            return dict(fact=fact, same_exception_object=True)
        positive("actual-callback-exception-preserved", raised)
        def stopped():
            j = writer("stopped-writer")
            j._append("phase-begin", dict(phase="initial-Runtime-constructor", ordinal=0))
            j.owner_begin(0, output/"source-owner-pending")
            j.abort()
            raw, fact = M.whole(j.path)
            value = M.read_progress(raw, M.CASE_NAMES)
            need(not value["terminal_success"] and len(value["open_intervals"]["owners"]) == 1
                 and len(value["open_intervals"]["phases"]) == 1,
                 "actual durable incomplete source prefix retained")
            return dict(fact=fact, complete_event_count=value["complete_event_count"],
                        unfinished_owner_retained=True)
        positive("stopped-source-writer-durable-prefix", stopped)
        def tail():
            j = writer("interrupted-last-write")
            j.abort()
            with j.path.open("ab") as stream:
                stream.write(b'{"')
                stream.flush()
                os.fsync(stream.fileno())
            raw, fact = M.whole(j.path)
            value = M.read_progress(raw, M.CASE_NAMES)
            need(value["incomplete_final_write"] is True
                 and value["incomplete_final_bytes"] == b'{"'.hex()
                 and value["terminal_success"] is False, "whole incomplete write bytes retained")
            return dict(fact=fact, incomplete_bytes=2, numerical_success=False)
        positive("incomplete-final-write-retained", tail)
        def readonly_descriptor(j):
            replacement = os.open(j.path, os.O_RDONLY | os.O_NOFOLLOW)
            os.close(j.fd)
            j.fd = replacement
        def require_write_failure(error):
            frames, current = [], error.__traceback__
            while current is not None:
                frames.append(current)
                current = current.tb_next
            lines = journal_raw.decode("utf-8").splitlines()
            need(isinstance(error, OSError) and error.errno == errno.EBADF
                 and any(frame.tb_frame.f_code.co_name == "_append"
                         and lines[frame.tb_lineno-1].strip()
                             == "written = os.write(self.fd, view)"
                         for frame in frames),
                 "actual same-file read-only descriptor fails at original os.write")
        def resource_handoff():
            j = writer("resource-retained-before-end-write-failure")
            token, retained, invoked, secondary = object(), [], [], []
            def acquire():
                readonly_descriptor(j)
                return token
            primary = None
            try:
                j.call("initial-Runtime-constructor", acquire, handoff=retained.append)
            except OSError as error:
                require_write_failure(error)
                primary = error
            need(primary is not None and retained == [token] and j.failed,
                 "acquired source resource is handed off before actual terminal write failure")
            phases = ("backend-close", "dtype-close", "original-Owner-journals",
                      "candidate-copy-recheck", "candidate-module-cleanup", "input-recheck")
            for phase in phases:
                try:
                    j.cleanup(phase, lambda phase=phase: invoked.append(phase))
                except ValueError as error:
                    secondary.append(complete_error(error))
                    primary.add_note(phase + " marker also failed: " + repr(error))
                else:
                    raise ValueError("failed writer must not become a successful cleanup phase")
            need(tuple(invoked) == phases and len(secondary) == 6
                 and len(getattr(primary, "__notes__", ())) == 6,
                 "all six original cleanup callbacks run once after diagnostic failure")
            j.abort()
            raw, fact = M.whole(j.path)
            value = M.read_progress(raw, M.CASE_NAMES)
            need(value["terminal_success"] is False
                 and value["complete_event_count"] == 2
                 and len(value["open_intervals"]["phases"]) == 1,
                 "failed actual end write retains only its durable incomplete source prefix")
            return dict(fact=fact, actual_write_failure=complete_error(primary),
                resource_retained_before_end_marker=True,
                complete_cleanup_callbacks=invoked, complete_secondary_errors=secondary,
                native_resource_constructed=False)
        positive("resource-handoff-and-cleanup-after-real-end-write-failure", resource_handoff)
        def marker_and_action_failure():
            j = writer("cleanup-begin-write-failure")
            readonly_descriptor(j)
            original_error = LookupError("controlled original cleanup failure")
            invoked = []
            def action():
                invoked.append("backend-close")
                raise original_error
            try:
                j.cleanup("backend-close", action)
            except LookupError as actual:
                need(actual is original_error and invoked == ["backend-close"]
                     and j.failed and len(getattr(actual, "__notes__", ())) == 1
                     and "durable cleanup begin also failed: " in actual.__notes__[0]
                     and repr(OSError(errno.EBADF, os.strerror(errno.EBADF))) in actual.__notes__[0],
                     "original cleanup exception remains primary despite actual begin-write failure")
            else:
                raise ValueError("original cleanup exception missing")
            j.abort()
            raw, fact = M.whole(j.path)
            value = M.read_progress(raw, M.CASE_NAMES)
            need(value["complete_event_count"] == 1 and value["terminal_success"] is False,
                 "failed begin marker never creates a completed phase")
            k = writer("callback-primary-before-end-write-failure")
            callback_error = ArithmeticError("controlled original callback failure")
            def original_callback():
                readonly_descriptor(k)
                raise callback_error
            try:
                k.call("candidate-import", original_callback)
            except ArithmeticError as actual:
                need(actual is callback_error and k.failed
                     and len(getattr(actual, "__notes__", ())) == 1
                     and "durable phase terminal also failed: " in actual.__notes__[0]
                     and repr(OSError(errno.EBADF, os.strerror(errno.EBADF))) in actual.__notes__[0],
                     "original ordinary callback exception remains primary after end-marker failure")
            else:
                raise ValueError("original callback exception missing")
            k.abort()
            callback_raw, callback_fact = M.whole(k.path)
            callback_value = M.read_progress(callback_raw, M.CASE_NAMES)
            need(callback_value["complete_event_count"] == 2
                 and callback_value["terminal_success"] is False,
                 "original failed callback leaves its complete source prefix")
            return dict(fact=fact, callback_fact=callback_fact,
                same_original_cleanup_exception=True, same_original_callback_exception=True,
                complete_cleanup_error=complete_error(original_error),
                complete_callback_error=complete_error(callback_error),
                complete_cleanup_callbacks=invoked, native_resource_constructed=False)
        positive("original-errors-preserved-after-real-marker-write-failure", marker_and_action_failure)
        def unknown():
            j = writer("unknown-phase")
            called = []
            try:
                j.call("unknown", lambda: called.append(True))
            finally:
                need(called == [], "invalid phase rejected before callback")
        reject("unknown-phase-before-callback", unknown)
        reject("wrong-case-ordinal", lambda: writer("wrong-case").case_begin(1, M.CASE_NAMES[1]))
        def duplicate():
            j = writer("duplicate-save")
            j.case_begin(0, M.CASE_NAMES[0])
            j.case_saved(0, M.CASE_NAMES[0])
            j.case_saved(0, M.CASE_NAMES[0])
        reject("duplicate-durable-case-marker", duplicate)
        reject("wrong-Owner-ordinal", lambda: writer("wrong-owner").owner_begin(1, output/"owner"))
        reject("partial-population-cannot-finish-success", lambda: writer("early-success").finish(True))
        def reused():
            j = writer("reuse")
            M.PhaseJournal(j.path, M.CASE_NAMES, execution_kind="CONTROLLED_SOURCE_FILE_IO")
        reject("existing-progress-path", reused)
        def linked():
            j = writer("symbolic")
            target = j.path.parent/"linked.jsonl"
            target.symlink_to(j.path)
            try:
                M.PhaseJournal(target, M.CASE_NAMES, execution_kind="CONTROLLED_SOURCE_FILE_IO")
            finally:
                target.unlink()
        reject("symbolic-progress-path", linked)
        def hardlink():
            j = writer("hardlink")
            second = j.path.parent/"second-name"
            os.link(j.path, second)
            try:
                j.owner_begin(0, output/"owner")
            finally:
                second.unlink()
        reject("changed-hardlink-count", hardlink)
        def append_changed():
            j = writer("changed-length")
            with j.path.open("ab") as stream:
                stream.write(b"\n")
                stream.flush()
                os.fsync(stream.fileno())
            j.owner_begin(0, output/"owner")
        reject("external-file-append", append_changed)
        def noncanonical():
            j = writer("noncanonical")
            j.abort()
            raw, unused = M.whole(j.path)
            changed = (json.dumps(json.loads(raw), sort_keys=True, indent=2)+"\n").encode("utf-8")
            path = j.path.parent/"changed.jsonl"
            path.write_bytes(changed)
            M.read_progress(M.whole(path)[0], M.CASE_NAMES)
        reject("noncanonical-event-bytes", noncanonical)
        def no_terminal():
            j = writer("terminal-required")
            j.abort()
            M.read_progress(M.whole(j.path)[0], M.CASE_NAMES, require_success=True)
        reject("missing-success-terminal", no_terminal)
        def cap():
            j = writer("event-limit")
            try:
                for unused in range(96):
                    j.call("input-recheck", lambda: None)
            finally:
                j.abort()
                raw, unused = M.whole(j.path)
                value = M.read_progress(raw, M.CASE_NAMES)
                need(value["complete_event_count"] <= M.MAX_EVENTS
                     and len(raw) <= M.MAX_BYTES and value["terminal_success"] is False,
                     "limit rejection retains a bounded failed prefix")
        reject("fixed-record-limit", cap)
        need(len(report["tests"]) == 18
             and sum(row["kind"] == "positive" for row in report["tests"]) == 6
             and sum(row["kind"] == "rejection" for row in report["tests"]) == 12
             and all(row["status"] == "PASS" for row in report["tests"]),
             "all actual file/phase controls completed")
        report.update(status=PASS, actual_positive_controls=6, actual_rejection_controls=12,
                      actual_total_controls=18, actual_marker_failure_controls=2,
                      acquired_resource_handoff_before_marker_failure=True,
                      all_original_cleanup_callbacks_run_after_marker_failure=True,
                      original_callback_exception_preserved_after_marker_failure=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_NATIVE_PHASE_SOURCE_CONTROLS"
    finally:
        for writer in writers:
            try:
                writer.abort()
            except BaseException as error:
                report["complete_retention_errors"].append(complete_error(error))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("source writer cleanup also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
            report["status"] = "FAIL_NATIVE_PHASE_SOURCE_CONTROLS"
        C.write(output/"report.json", report)
    if primary is not None:
        raise primary
    return report
