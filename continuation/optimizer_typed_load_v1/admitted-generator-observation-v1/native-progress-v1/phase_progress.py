#!/usr/bin/env python3
"""Bounded durable timing of actual original calls; no admission or numerical result is substituted."""
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import time

SCHEMA = "heptatorch.optimizer30.native-phase-event.v1"
REPORT_SCHEMA = "heptatorch.optimizer30.native-phase-readback.v1"
MAX_EVENTS = 192
MAX_EVENT_BYTES = 4096
MAX_BYTES = MAX_EVENTS * MAX_EVENT_BYTES
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
CASE_NAMES = tuple(["sgd-module-tied-plain","sgd-momentum-config-retains-state","sgd-nesterov-maximize","same-group-duplicates-warning","zero-grad-held-storage","defined-grad-requires-false","state-read-does-not-sync-config","sgd-writable-state-alias","sgd-load-foreign-cast","adamw-config-retains-state","adamw-amsgrad","adamw-amsgrad-transition","adamw-load-numeric-step","ordered-groups-after-missing-lr","Module-and-optimizer-roundtrip","typed-f64-adamw-step","typed-mixed-same-group","typed-mixed-ordered-groups","typed-f64-amsgrad","typed-f64-scheduler-retains-state","typed-f64-state-alias-write-through","typed-load-f32-moments-to-f64","typed-load-f64-moments-to-f32","typed-f64-parameter-f32-step","typed-f32-parameter-f64-step","typed-default-f64-numeric-step","typed-f64-zero-grad-held","typed-mixed-ordered-failure","typed-f64-duplicate-warning","typed-mixed-module-state-roundtrip"])
PHASES = (
    "load-context", "candidate-import", "initial-Runtime-constructor",
    "original-population", "backend-close", "dtype-close",
    "original-Owner-journals", "candidate-copy-recheck",
    "candidate-module-cleanup", "input-recheck",
)
KINDS = ("ACTUAL_NATIVE_CHILD_PHASES", "CONTROLLED_SOURCE_FILE_IO")


def need(ok, label):
    if not ok:
        raise ValueError("optimizer phase journal: " + label)


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                      + b"\0" + raw).hexdigest())


def whole(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and 0 <= before.st_size <= MAX_BYTES,
         "canonical single-link bounded regular progress file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, key) == getattr(before, key) for key in FIELDS),
             "opened whole progress identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key)
                 == getattr(final, key) for key in FIELDS),
         "whole progress EOF and stable physical fields")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key:getattr(final, key) for key in FIELDS})


def initial_state():
    return dict(started=False, terminal=False, phase_stack=[],
                next_phase=0, case_active=None, completed_cases=0,
                owner_active=None, completed_owners=0)


def advance(previous, event, names):
    state = copy.deepcopy(previous)
    kind, data = event["kind"], event["data"]
    need(type(data) is dict and not state["terminal"], "no event after terminal")
    if kind == "started":
        need(not state["started"] and data == dict(cases=30, owners=4,
             supervisor_timeout_seconds=600, original_assertions_changed=False),
             "one complete original fixed population start")
        state["started"] = True
        return state
    need(state["started"], "start precedes every event")
    if kind == "phase-begin":
        need(set(data) == {"phase", "ordinal"} and data["phase"] in PHASES
             and type(data["ordinal"]) is int
             and data["ordinal"] == state["next_phase"], "ordered known phase")
        state["phase_stack"].append(dict(data))
        state["next_phase"] += 1
    elif kind == "phase-end":
        need(set(data) == {"phase", "ordinal", "outcome", "exception"}
             and state["phase_stack"]
             and {key:data[key] for key in ("phase", "ordinal")}
                 == state["phase_stack"][-1]
             and data["outcome"] in ("returned", "raised"),
             "matching complete phase terminal")
        if data["outcome"] == "returned":
            need(data["exception"] is None, "returned phase has no exception")
        else:
            item = data["exception"]
            need(type(item) is dict and set(item) == {"module", "name"}
                 and all(type(item[key]) is str and 0 < len(item[key]) <= 256
                         for key in item), "raised exception type, complete error remains in child report")
        state["phase_stack"].pop()
    elif kind in ("case-begin", "case-saved", "case-end"):
        need(set(data) == {"ordinal", "name"} and type(data["ordinal"]) is int
             and 0 <= data["ordinal"] < len(names)
             and data["name"] == names[data["ordinal"]], "one original ordinal and name")
        if kind == "case-begin":
            need(state["case_active"] is None
                 and data["ordinal"] == state["completed_cases"], "next original case begins")
            state["case_active"] = dict(data, saved=False)
        else:
            active = state["case_active"]
            need(active is not None
                 and {key:active[key] for key in ("ordinal", "name")} == data,
                 "same original case window")
            if kind == "case-saved":
                need(active["saved"] is False, "one durable case receipt")
                active["saved"] = True
            else:
                need(active["saved"] is True and state["owner_active"] is None,
                     "case ends only after its original save and collect returned")
                state["case_active"] = None
                state["completed_cases"] += 1
    elif kind in ("owner-begin", "owner-end"):
        need(set(data) == {"ordinal", "root"} and type(data["ordinal"]) is int
             and 0 <= data["ordinal"] < 4 and type(data["root"]) is str
             and 0 < len(data["root"]) <= 2048, "bounded original Owner identity")
        if kind == "owner-begin":
            need(state["owner_active"] is None
                 and data["ordinal"] == state["completed_owners"], "next original Owner construction")
            state["owner_active"] = dict(data)
        else:
            need(state["owner_active"] == data, "same original Owner construction returned")
            state["owner_active"] = None
            state["completed_owners"] += 1
    elif kind == "terminal":
        need(set(data) == {"success"} and type(data["success"]) is bool
             and not state["phase_stack"], "one terminal after all timed callbacks returned")
        if data["success"]:
            need(state["completed_cases"] == 30 and state["completed_owners"] == 4
                 and state["case_active"] is None and state["owner_active"] is None,
                 "success only after all original cases and Owners")
        state["terminal"] = True
    else:
        raise ValueError("optimizer phase journal: unknown event kind")
    return state


def read_progress(raw, expected_names, *, require_success=False):
    need(type(raw) is bytes and len(raw) <= MAX_BYTES
         and tuple(expected_names) == CASE_NAMES,
         "complete bounded bytes and unchanged original30 names")
    lines = raw.splitlines(keepends=True)
    partial = b""
    if lines and not lines[-1].endswith(b"\n"):
        partial = lines.pop()
    need(len(lines) <= MAX_EVENTS and len(partial) <= MAX_EVENT_BYTES,
         "bounded committed records and incomplete final write")
    state, events = initial_state(), []
    previous_mono = previous_cpu = None
    origin_mono = origin_cpu = pid = execution_kind = None
    for ordinal, line in enumerate(lines):
        need(0 < len(line) <= MAX_EVENT_BYTES, "bounded whole event")
        event = json.loads(line)
        need(type(event) is dict and set(event) == {
             "schema", "sequence", "pid", "execution_kind", "monotonic_ns",
             "cpu_ns", "elapsed_ns", "cpu_elapsed_ns", "kind", "data"}
             and encode(event) == line and event["schema"] == SCHEMA
             and type(event["sequence"]) is int and event["sequence"] == ordinal
             and type(event["pid"]) is int and event["pid"] > 0
             and event["execution_kind"] in KINDS,
             "whole canonical ordered event")
        for field in ("monotonic_ns", "cpu_ns", "elapsed_ns", "cpu_elapsed_ns"):
            need(type(event[field]) is int and event[field] >= 0, "actual nonnegative integer clocks")
        if ordinal == 0:
            origin_mono = event["monotonic_ns"]
            origin_cpu = event["cpu_ns"]
            pid, execution_kind = event["pid"], event["execution_kind"]
        need(event["pid"] == pid and event["execution_kind"] == execution_kind
             and event["elapsed_ns"] == event["monotonic_ns"] - origin_mono
             and event["cpu_elapsed_ns"] == event["cpu_ns"] - origin_cpu
             and (previous_mono is None or event["monotonic_ns"] >= previous_mono)
             and (previous_cpu is None or event["cpu_ns"] >= previous_cpu),
             "one process and monotonic wall/CPU clocks")
        state = advance(state, event, CASE_NAMES)
        events.append(event)
        previous_mono, previous_cpu = event["monotonic_ns"], event["cpu_ns"]
    need(not partial or not state["terminal"], "no incomplete bytes after terminal")
    terminal_success = bool(events and events[-1]["kind"] == "terminal"
                            and events[-1]["data"]["success"] is True and not partial)
    if require_success:
        need(terminal_success, "required complete successful progress terminal")
    phase_starts, owner_starts, case_starts, intervals = {}, {}, {}, []
    for event in events:
        kind, data = event["kind"], event["data"]
        family = "phase" if kind.startswith("phase-") else (
                 "owner" if kind.startswith("owner-") else (
                 "case" if kind.startswith("case-") else None))
        if family is None or kind == "case-saved":
            continue
        starts = {"phase":phase_starts, "owner":owner_starts, "case":case_starts}[family]
        key = data["ordinal"]
        if kind.endswith("-begin"):
            starts[key] = event
        elif kind.endswith("-end"):
            start = starts.pop(key)
            intervals.append(dict(family=family, ordinal=key,
                label=data.get("phase", data.get("name", data.get("root"))),
                begin_sequence=start["sequence"], end_sequence=event["sequence"],
                wall_ns=event["monotonic_ns"]-start["monotonic_ns"],
                cpu_ns=event["cpu_ns"]-start["cpu_ns"],
                outcome=data.get("outcome", "returned")))
    return dict(schema=REPORT_SCHEMA, status=(
            "COMPLETE_TIMED_ORIGINAL_CALLS" if terminal_success
            else "PARTIAL_OR_FAILED_TIMED_ORIGINAL_CALLS"),
        whole_identity=identity(raw), complete_events=events, complete_event_count=len(events),
        incomplete_final_write=bool(partial), incomplete_final_bytes=partial.hex(),
        complete_final_state=state, terminal_success=terminal_success,
        actual_pid=pid, execution_kind=execution_kind, complete_returned_intervals=intervals,
        open_intervals=dict(phases=list(phase_starts.values()), owners=list(owner_starts.values()),
                            cases=list(case_starts.values())),
        numerical_qualification_granted=False, complete_original_comparison_still_required=True)


class PhaseJournal:
    def __init__(self, path, expected_names, *, execution_kind):
        need(tuple(expected_names) == CASE_NAMES and execution_kind in KINDS,
             "explicit exact population and execution kind")
        self.path = Path(path).absolute()
        parent = self.path.parent
        need(parent.resolve(strict=True) == parent and parent.is_dir()
             and not self.path.exists() and not self.path.is_symlink(),
             "fresh canonical parent and absent progress path")
        self.fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        self.closed, self.failed, self.count, self.size = False, False, 0, 0
        self.pid, self.execution_kind = os.getpid(), execution_kind
        self.origin_mono = self.origin_cpu = None
        self.state = initial_state()
        self.opened = os.fstat(self.fd)
        directory = os.open(parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        try:
            self._append("started", dict(cases=30, owners=4,
                supervisor_timeout_seconds=600, original_assertions_changed=False))
        except BaseException:
            self.abort()
            raise

    def _append(self, kind, data):
        need(not self.closed and not self.failed and os.getpid() == self.pid,
             "live original single-process writer")
        now, cpu = time.perf_counter_ns(), time.process_time_ns()
        if self.origin_mono is None:
            self.origin_mono, self.origin_cpu = now, cpu
        event = dict(schema=SCHEMA, sequence=self.count, pid=self.pid,
            execution_kind=self.execution_kind, monotonic_ns=now, cpu_ns=cpu,
            elapsed_ns=now-self.origin_mono, cpu_elapsed_ns=cpu-self.origin_cpu,
            kind=kind, data=data)
        state = advance(self.state, event, CASE_NAMES)
        raw = encode(event)
        need(self.count < MAX_EVENTS and len(raw) <= MAX_EVENT_BYTES
             and self.size + len(raw) <= MAX_BYTES, "original fixed progress byte/record limits")
        try:
            actual, named = os.fstat(self.fd), self.path.lstat()
            need(stat.S_ISREG(actual.st_mode) and actual.st_nlink == named.st_nlink == 1
                 and all(getattr(actual, key) == getattr(named, key) for key in FIELDS)
                 and (actual.st_dev, actual.st_ino) == (self.opened.st_dev, self.opened.st_ino)
                 and actual.st_size == self.size, "same exclusive regular append target")
            view = memoryview(raw)
            while view:
                written = os.write(self.fd, view)
                need(written > 0, "every event byte written")
                view = view[written:]
            os.fsync(self.fd)
            after = os.fstat(self.fd)
            named_after = self.path.lstat()
            need(after.st_size == self.size + len(raw) and after.st_nlink == 1
                 and all(getattr(after, key) == getattr(named_after, key) for key in FIELDS),
                 "complete fsynced event size and same named physical file")
            self.count += 1
            self.size += len(raw)
            self.state = state
        except BaseException:
            self.failed = True
            raise

    def call(self, phase, action, *, handoff=None):
        ordinal = self.state["next_phase"]
        self._append("phase-begin", dict(phase=phase, ordinal=ordinal))
        try:
            result = action()
            if handoff is not None:
                handoff(result)
        except BaseException as error:
            try:
                self._append("phase-end", dict(phase=phase, ordinal=ordinal,
                    outcome="raised", exception=dict(module=type(error).__module__,
                                                      name=type(error).__qualname__)))
            except BaseException as retention_error:
                error.add_note("durable phase terminal also failed: " + repr(retention_error))
            raise
        self._append("phase-end", dict(phase=phase, ordinal=ordinal,
                                      outcome="returned", exception=None))
        return result

    def cleanup(self, phase, action):
        ordinal = self.state["next_phase"]
        marker_error = None
        try:
            self._append("phase-begin", dict(phase=phase, ordinal=ordinal))
        except BaseException as error:
            marker_error = error
        try:
            result = action()
        except BaseException as error:
            if marker_error is not None:
                error.add_note("durable cleanup begin also failed: " + repr(marker_error))
            else:
                try:
                    self._append("phase-end", dict(phase=phase, ordinal=ordinal,
                        outcome="raised", exception=dict(module=type(error).__module__,
                                                          name=type(error).__qualname__)))
                except BaseException as retention_error:
                    error.add_note("durable cleanup terminal also failed: "
                                   + repr(retention_error))
            raise
        if marker_error is not None:
            raise marker_error
        self._append("phase-end", dict(phase=phase, ordinal=ordinal,
                                      outcome="returned", exception=None))
        return result

    def case_begin(self, ordinal, name):
        self._append("case-begin", dict(ordinal=ordinal, name=name))

    def case_saved(self, ordinal, name):
        self._append("case-saved", dict(ordinal=ordinal, name=name))

    def case_end(self, ordinal, name):
        self._append("case-end", dict(ordinal=ordinal, name=name))

    def owner_begin(self, ordinal, root):
        self._append("owner-begin", dict(ordinal=ordinal, root=str(root)))

    def owner_end(self, ordinal, root):
        self._append("owner-end", dict(ordinal=ordinal, root=str(root)))

    def finish(self, success):
        self._append("terminal", dict(success=success))
        os.fsync(self.fd)
        os.close(self.fd)
        self.closed = True
        raw, fact = whole(self.path)
        value = read_progress(raw, CASE_NAMES, require_success=success)
        need(value["complete_event_count"] == self.count and len(raw) == self.size,
             "complete writer state equals whole file readback")
        return value, fact

    def abort(self):
        if not getattr(self, "closed", True):
            os.close(self.fd)
            self.closed = True


def timed_backend(Original, progress):
    class TimedNativeBackend(Original):
        def _new_owner(self):
            root = self.output / ("owner-" + str(len(self.runtimes)))
            progress.owner_begin(len(self.runtimes), root)
            runtime = self.ht.Runtime(self.build, journal=root, **self.arguments)
            self.runtimes.append((runtime, root))
            try:
                progress.owner_end(len(self.runtimes)-1, root)
            except BaseException as error:
                for label, action in (
                        ("Runtime", runtime.close),
                        ("dtype", runtime._dtypes._native.close)):
                    try:
                        action()
                    except BaseException as cleanup_error:
                        error.add_note("phase-writer failure " + label + " cleanup also failed: "
                                       + repr(cleanup_error))
                raise
            return runtime
    return TimedNativeBackend
