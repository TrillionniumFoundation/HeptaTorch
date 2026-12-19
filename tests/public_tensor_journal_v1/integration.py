"""Exercise journal integration with an explicit non-native Session fixture."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

def require(value, why):
    if not value:
        raise AssertionError(why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name, package=None):
    raw = path.read_bytes()
    result = types.ModuleType(name); result.__file__ = str(path)
    if package is not None:
        result.__package__ = package
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    require(path.read_bytes() == raw, "complete test input source unchanged")
    return result, pin(raw)

def tensor_module(path, name):
    package = types.ModuleType(name); package.__path__ = []
    values = types.ModuleType(name + ".values")
    sys.modules[name] = package; sys.modules[name + ".values"] = values
    return load(path, name + ".tensors", name)

class FixtureDtype:
    def __init__(self):
        self._closed = False
    def close(self):
        self._closed = True

class FixtureSession:
    """No child process, HIA service, real protocol or numerical implementation."""
    def __init__(self):
        self.pid, self.frames, self.exit_code = os.getpid(), 0, None
        self.finish_error = None
        self.observed = []
    def exchange(self, commands):
        self.frames += 1
        status = 2 if commands == [(65535,)] else 0
        require(not commands or status == 2, "fixture only admits empty frame or explicit refusal")
        raw = struct.pack("<III", self.frames, status, 0)
        self.observed.append(dict(opcodes=[row[0] for row in commands],
            frame=self.frames, status=status, response=pin(raw)))
        return raw
    def finish(self):
        if self.finish_error is not None:
            raise self.finish_error
        self.exit_code = 0
    def close_input(self):
        self.exit_code = 0
    def poll(self):
        return 0

class ShortWriter:
    def __init__(self, stream):
        self.stream = stream
    def __getattr__(self, name):
        return getattr(self.stream, name)
    def write(self, raw):
        return self.stream.write(raw[:-1])

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("runtime", "journal", "original-runtime", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "actual isolated CPython3.12")
    output = args.output.absolute(); output.mkdir(parents=True, exist_ok=False)
    runtime_path = args.runtime.resolve(strict=True)
    journal_path = args.journal.resolve(strict=True)
    original_path = args.original_runtime.resolve(strict=True)
    api, runtime_pin = tensor_module(runtime_path, "current_tensor_journal_fixture")
    old, original_pin = tensor_module(original_path, "original_tensor_journal_fixture")
    journal, journal_pin = load(journal_path, "complete_tensor_journal_fixture")
    source_pins = {str(runtime_path):runtime_pin, str(journal_path):journal_pin,
                   str(original_path):original_pin}
    report = dict(schema="heptatorch.public.tensor-journal.integration-fixture.v1",
        status="FAIL_OR_INCOMPLETE", complete_sources=source_pins, cases=[], failures=[],
        actual_Python=True, actual_file_IO=True, actual_HIA=False,
        actual_native_processes=0, actual_Torch=False,
        Session_is_explicit_non_native_fixture=True, native_qualification=False)

    def fixture_load(self, build, dtype_runtime):
        self._spec = dict(source=dict(bytes=1,sha256="1"*64), native=dict(bytes=1,sha256="2"*64))
        self._proof = dict(scope="NON_NATIVE_JOURNAL_FIXTURE_ONLY",
                           fixed_complete_admission_body="x"*32768)
        self._observed = []
        self._eventlog_reader = journal.read_event_log
        self._eventlog = journal.EventJournal(self._journal / "request-events.jsonl")
        self._session = FixtureSession()
        self._dtypes = types.SimpleNamespace(_native=FixtureDtype())
        def parse(raw):
            frame, status, count = struct.unpack("<III", raw)
            require(frame == self._session.frames and count == 0, "complete fixture response")
            return status, []
        self._wire = types.SimpleNamespace(packet=lambda commands:commands,parse=parse)
    api.Runtime._load = fixture_load

    def check(label, fn):
        report["cases"].append(dict(label=label, status="PASS", result=fn()))

    def expect_error(operation, kind, message):
        try:
            operation()
        except kind as error:
            require(message in str(error), "the original error message is preserved")
            return dict(type=type(error).__name__, message=str(error),
                        notes=getattr(error,"__notes__",[]))
        raise AssertionError("expected failure did not occur")

    def expected_events(session):
        return [dict(ordinal=i, opcodes=x["opcodes"],
            status="NATIVE_REFUSAL" if x["status"] else "SUCCESS",
            native_frame=x["frame"], response=x["response"],
            native_status=x["status"], response_records=0)
            for i,x in enumerate(session.observed)]

    def compare_legacy(runtime, expected, directory):
        original = old.Runtime.__new__(old.Runtime)
        original.__dict__.update(runtime.__dict__)
        original._events = expected
        original._journal = directory
        directory.mkdir()
        old.Runtime._save(original, "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO")
        current = (runtime.journal / "runtime.json").read_bytes()
        legacy = (directory / "runtime.json").read_bytes()
        require(current == legacy, "every byte of original complete terminal runtime report retained")
        return pin(current)

    try:
        def scaling():
            results = []
            original_dump = api._dump
            for iterations in (16,64,256):
                writes = []
                def measured_dump(path, value):
                    result = original_dump(path,value)
                    writes.append(dict(path=Path(path).name, bytes=Path(path).stat().st_size))
                    if Path(path).name == "runtime-state.json":
                        require("complete_request_events" not in value
                                and "complete_original_build_readback" not in value
                                and "tracked_public_handles" not in value,
                                "live checkpoint excludes growing history and handle arrays")
                    return result
                api._dump = measured_dump
                try:
                    runtime = api.Runtime("/unused-source-fixture", dtype_runtime="/unused-dtype-fixture",
                                          journal=output / ("runtime-"+str(iterations)))
                    for unused in range(iterations):
                        runtime._exchange_locked([])
                    require(not (runtime.journal/"runtime.json").exists(),
                            "terminal report is never published as a live complete report")
                    live = json.loads((runtime.journal/"runtime-state.json").read_bytes())
                    require(live["closed"] is False and live["terminal_checkpoint_requested"] is False,
                            "live state keeps its incomplete lifecycle explicit")
                    session = runtime._session
                    expected = expected_events(session)
                    runtime.close()
                    require(runtime.closed and runtime._eventlog.snapshot()["closed"],
                            "Runtime and journal writer close")
                    final = json.loads((runtime.journal/"runtime.json").read_bytes())
                    require(final["complete_request_events"] == expected, "every observed fixture event retained")
                    final_pin = compare_legacy(runtime, expected, output/("legacy-"+str(iterations)))
                    parsed = journal.read_event_log(runtime.journal/"request-events.jsonl",
                        runtime._eventlog.snapshot()["identity"])
                    require(parsed["complete_request_events"] == expected,
                            "full append log independently equals original final event array")
                    counts = {}
                    for row in writes:
                        counts[row["path"]] = counts.get(row["path"],0)+1
                    require(counts.get("admission.json") == 1 and counts.get("runtime.json") == 1
                            and counts.get("request-events-readback.json") == 1,
                            "one complete immutable admission and one complete terminal report")
                    require(not hasattr(runtime,"_events")
                            and runtime._eventlog._pending is None,
                            "wrapper has no duplicate resident full request-history list")
                    state_bytes = sum(x["bytes"] for x in writes if x["path"]=="runtime-state.json")
                    log_bytes = runtime._eventlog.snapshot()["identity"]["bytes"]
                    result = dict(additional_fixture_requests=iterations,
                        actual_fixture_frames=session.frames, actual_checkpoint_writes=counts,
                        actual_checkpoint_bytes=sum(x["bytes"] for x in writes),
                        live_state_bytes=state_bytes, complete_event_log_bytes=log_bytes,
                        live_state_plus_event_log_bytes=state_bytes+log_bytes,
                        complete_original_final_report=final_pin, terminal_report_byte_equal=True)
                    (output/("writes-"+str(iterations)+".json")).write_text(
                        json.dumps(writes,indent=2,sort_keys=True)+"\n",encoding="utf-8")
                    results.append(result)
                finally:
                    api._dump = original_dump
            require(results[2]["live_state_plus_event_log_bytes"] <
                    4.2*results[1]["live_state_plus_event_log_bytes"]
                    and results[1]["live_state_plus_event_log_bytes"] <
                    4.2*results[0]["live_state_plus_event_log_bytes"],
                    "actual recurring I/O grows with serialized events and small live state")
            return dict(workloads=results, actual_native_speedup_claimed=False)
        check("complete original terminal report byte equality and recurring I/O growth", scaling)

        def refusal():
            runtime = api.Runtime("fixture",dtype_runtime="fixture",journal=output/"refusal")
            error = expect_error(lambda:runtime._exchange_locked([(65535,)]),
                                 api.NativeError,"status 2")
            require(runtime._broken is False, "logged native refusal does not poison the session")
            runtime._exchange_locked([])
            expected = expected_events(runtime._session)
            runtime.close()
            current = json.loads((runtime.journal/"runtime.json").read_bytes())
            require(current["complete_request_events"] == expected
                    and current["errors"] == [], "original refusal and recovery fields preserved")
            return dict(error=error, complete_terminal_report=
                compare_legacy(runtime,expected,output/"legacy-refusal"))
        check("NativeError keeps actual status and permits the next request", refusal)

        def partial():
            runtime = api.Runtime("fixture",dtype_runtime="fixture",journal=output/"partial")
            before = runtime._session.frames
            runtime._eventlog._stream = ShortWriter(runtime._eventlog._stream)
            error = expect_error(lambda:runtime._exchange_locked([]),
                                 journal.JournalError,"whole new record written")
            require(runtime._session.frames == before and runtime._broken,
                    "journal append failure prevents the next Session request")
            close_error = expect_error(runtime.close,RuntimeError,"runtime is closed or transport failed")
            state = json.loads((runtime.journal/"runtime-state.json").read_bytes())
            final = json.loads((runtime.journal/"runtime.json").read_bytes())
            require(state["journal"]["failed"] and state["journal"]["closed"]
                    and final["status"] == "FAIL_NATIVE_CLOSURE"
                    and final["complete_request_events"] is None and final["errors"],
                    "partial history stays unknown and failed with original errors retained")
            return dict(error=error,close_error=close_error,Session_request_sent=False,
                        incomplete_history_not_fabricated=True)
        check("partial log write blocks request and preserves unknown failed history", partial)

        def live_checkpoint_failure():
            runtime = api.Runtime("fixture",dtype_runtime="fixture",journal=output/"checkpoint-failure")
            before = runtime._session.frames
            original = api._dump
            failed = [False]
            def injected(path,value):
                if Path(path).name == "runtime-state.json" and not failed[0]:
                    failed[0] = True
                    raise OSError(5,"injected live checkpoint failure")
                return original(path,value)
            api._dump = injected
            try:
                error = expect_error(lambda:runtime._exchange_locked([]),OSError,"injected live checkpoint failure")
            finally:
                api._dump = original
            require(runtime._session.frames == before and runtime._broken,
                    "checkpoint failure prevents actual Session request")
            close_error = expect_error(runtime.close,RuntimeError,"runtime is closed or transport failed")
            final = json.loads((runtime.journal/"runtime.json").read_bytes())
            require(final["complete_request_events"][-1]["status"]=="TRANSPORT_OR_PROTOCOL_FAILURE"
                    and final["complete_request_events"][-1]["error"]["type"]=="OSError"
                    and final["status"]=="FAIL_NATIVE_CLOSURE", "durable failure event and closure refusal retained")
            return dict(error=error,close_error=close_error,Session_request_sent=False)
        check("live checkpoint failure cannot send an unjournaled request", live_checkpoint_failure)

        def failed_close():
            runtime = api.Runtime("fixture",dtype_runtime="fixture",journal=output/"failed-close")
            runtime._session.finish_error = OSError(5,"original fixture close failure")
            error = expect_error(runtime.close,OSError,"original fixture close failure")
            result = json.loads((runtime.journal/"runtime.json").read_bytes())
            require(runtime.closed and runtime._eventlog.snapshot()["closed"]
                    and result["status"]=="FAIL_NATIVE_CLOSURE"
                    and any(x.get("stage")=="close" for x in result["errors"]),
                    "original close failure remains explicit after journal closure")
            return dict(original_error=error,actual_native_executed=False)
        check("original closure exception is not replaced by a success checkpoint", failed_close)

        def failed_initialization():
            prior = api.Runtime._load
            objects = []
            def fail(self,build,dtype_runtime):
                self._eventlog_reader = journal.read_event_log
                self._eventlog = journal.EventJournal(self._journal/"request-events.jsonl")
                objects.append(self)
                raise ValueError("original fixture initialization failure")
            api.Runtime._load = fail
            try:
                error = expect_error(lambda:api.Runtime("fixture",dtype_runtime="fixture",
                    journal=output/"failed-init"),ValueError,"original fixture initialization failure")
            finally:
                api.Runtime._load = prior
            instance = objects[0]
            result = json.loads((instance.journal/"runtime.json").read_bytes())
            require(instance.closed and instance._eventlog.snapshot()["closed"]
                    and result["status"]=="FAIL_INITIALIZATION"
                    and result["complete_request_events"]==[],
                    "no requested frame is fabricated and open journal is closed")
            return dict(original_error=error,requested_frames=0)
        check("initialization failure closes journal and preserves original error", failed_initialization)

        def failed_initialization_cleanup():
            prior_load = api.Runtime._load
            prior_cleanup = api.Runtime._terminate_after_failure
            primary = ValueError("original fixture initialization primary failure")
            session_cleanup = OSError(5, "injected Session initialization cleanup failure")
            dtype_cleanup = OSError(5, "injected dtype initialization cleanup failure")
            objects, calls = [], []
            def fail_load(self, build, dtype_runtime):
                self._eventlog_reader = journal.read_event_log
                self._eventlog = journal.EventJournal(self._journal / "request-events.jsonl")
                self._session = FixtureSession()
                self._dtypes = types.SimpleNamespace(_native=FixtureDtype())
                def fail_dtype():
                    calls.append("dtype")
                    raise dtype_cleanup
                self._dtypes._native.close = fail_dtype
                objects.append(self)
                raise primary
            def fail_cleanup(self):
                calls.append("session")
                raise session_cleanup
            api.Runtime._load = fail_load
            api.Runtime._terminate_after_failure = fail_cleanup
            try:
                try:
                    api.Runtime("fixture", dtype_runtime="fixture",
                                journal=output / "failed-init-cleanup")
                except ValueError as error:
                    require(error is primary, "same original initialization exception object")
                    notes = list(getattr(error, "__notes__", []))
                    require(len(notes) == 2
                            and "injected Session initialization cleanup failure" in notes[0]
                            and "injected dtype initialization cleanup failure" in notes[1],
                            "both cleanup errors annotate the original initialization exception")
                else:
                    raise AssertionError("expected original initialization primary failure")
            finally:
                api.Runtime._load = prior_load
                api.Runtime._terminate_after_failure = prior_cleanup
            instance = objects[0]
            state = json.loads((instance.journal / "runtime-state.json").read_bytes())
            final = json.loads((instance.journal / "runtime.json").read_bytes())
            require(calls == ["session", "dtype"] and instance.closed
                    and instance._eventlog.snapshot()["closed"]
                    and state["status"] == final["status"] == "FAIL_INITIALIZATION"
                    and final["complete_request_events"] == []
                    and final["native_frames"] == 0 and final["native_exit_code"] is None
                    and any(row.get("stage") == "initialization"
                            and row["type"] == "ValueError"
                            and row["message"] == str(primary) for row in final["errors"]),
                    "all failure records survive both cleanup errors without a successful exit")
            require(instance._dtypes._native._closed is False,
                    "failed fixture dtype cleanup is not reported as successful")
            return dict(primary_type=type(primary).__name__, primary_message=str(primary),
                        same_primary_exception_object=True, cleanup_notes=notes,
                        attempted_fixture_cleanup=calls, complete_terminal_report=pin(
                            (instance.journal / "runtime.json").read_bytes()),
                        actual_native_executed=False, actual_Session_requests=0)
        check("initialization and both cleanup failures retain the same primary exception", failed_initialization_cleanup)

        def failed_close_cleanup():
            runtime = api.Runtime("fixture", dtype_runtime="fixture",
                                  journal=output / "failed-close-cleanup")
            primary = OSError(5, "original fixture close primary failure")
            cleanup = OSError(5, "injected Session failure cleanup failure")
            runtime._session.finish_error = primary
            expected = expected_events(runtime._session)
            prior_cleanup = api.Runtime._terminate_after_failure
            calls = []
            def fail_cleanup(self):
                calls.append("session")
                raise cleanup
            api.Runtime._terminate_after_failure = fail_cleanup
            try:
                try:
                    runtime.close()
                except OSError as error:
                    require(error is primary, "same original closure exception object")
                    notes = list(getattr(error, "__notes__", []))
                    require(len(notes) == 1
                            and "injected Session failure cleanup failure" in notes[0],
                            "cleanup error annotates the original closure exception")
                else:
                    raise AssertionError("expected original closure primary failure")
            finally:
                api.Runtime._terminate_after_failure = prior_cleanup
            state = json.loads((runtime.journal / "runtime-state.json").read_bytes())
            final = json.loads((runtime.journal / "runtime.json").read_bytes())
            require(calls == ["session"] and runtime.closed
                    and runtime._eventlog.snapshot()["closed"]
                    and state["status"] == final["status"] == "FAIL_NATIVE_CLOSURE"
                    and final["complete_request_events"] == expected
                    and final["native_exit_code"] is None
                    and any(row.get("stage") == "close"
                            and row["type"] == "OSError"
                            and row["message"] == str(primary) for row in final["errors"]),
                    "complete failure record keeps every prior event and no successful exit")
            return dict(primary_type=type(primary).__name__, primary_message=str(primary),
                        same_primary_exception_object=True, cleanup_notes=notes,
                        attempted_fixture_cleanup=calls, complete_terminal_report=pin(
                            (runtime.journal / "runtime.json").read_bytes()),
                        actual_native_executed=False)
        check("closure and cleanup failures retain the same primary exception", failed_close_cleanup)

        for name,expected in source_pins.items():
            require(pin(Path(name).read_bytes())==expected,"all complete source bytes remain unchanged")
        report["status"]="PASS_ACTUAL_CPYTHON_JOURNAL_INTEGRATION_FIXTURES_ONLY"
    except BaseException:
        report["failures"].append(traceback.format_exc())
        raise
    finally:
        raw=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
        (output/"report.json").write_bytes(raw)
        require((output/"report.json").read_bytes()==raw,"complete actual fixture report reread")
        print(json.dumps(report,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)

if __name__=="__main__":
    main()
