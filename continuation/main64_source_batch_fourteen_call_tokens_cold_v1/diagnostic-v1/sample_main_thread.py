#!/usr/bin/env python3
"""Fixed SOURCE-batch diagnostic candidate; never a SOURCE qualification.

The original files and complete inner argv are preserved. runpy startup and
one own-process sampling thread are added. Uncaught exceptions retain their
real wrapper/runpy traceback frames. Diagnostic text never enters stdout or
stderr. No signal handler or process cleanup handler is installed. The caller
must retain the original 600-second supervisor without an additional allowance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import runpy
import stat
import sys
import threading
import time
from pathlib import Path

PREFIX = "continuation/main64_source_batch_fourteen_call_tokens_cold_v1/diagnostic-v1"
BATCH = {"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/batch_source.py","blob_sha":"fcbbd0dafd3e8e13e2fa277fbd37e023c287ca00","bytes":61928,"sha256":"731d6cbd95bb24bfc8b21c483feec5cdb9d80a25747692ac4184b2e824283348"}
BATCH_INPUT = {"path":"continuation/main64_source_batch_fourteen_call_tokens_v1/source-cascade-v1/input.json","blob_sha":"b411da06d7c9c5d48a8e56fa7091c4e969a63c69","bytes":343059,"sha256":"b9f2bd4e2daf630ba8cc6f113bfca0e000c052334b3871e0db778dad666bb745"}
SCHEMA = "heptatorch.fixed-source-batch.own-main-thread-diagnostic.v1"
INPUT_SCHEMA = SCHEMA + ".input"
INTERVAL_NS = 30_000_000_000
MAX_SAMPLES = 20
MAX_BYTES = 65_536
HEADER_BYTES = 2_048
FOOTER_BYTES = 2_048
SAMPLE_BYTES = 3_072
MAX_DEPTH = 64
FILENAME_BYTES = 240
FUNCTION_BYTES = 80
LATE_NS = 1_000_000_000
JOIN_SECONDS = 0.1
BASENAME = "main-thread-samples.jsonl"
POLICY = {
    "interval_seconds": 30, "maximum_samples": 20,
    "scheduled_seconds": list(range(0, 600, 30)),
    "maximum_file_bytes": 65_536, "maximum_header_bytes": 2_048,
    "maximum_footer_bytes": 2_048, "maximum_sample_bytes": 3_072,
    "maximum_frame_depth": 64, "maximum_filename_utf8_bytes": 240,
    "maximum_function_utf8_bytes": 80, "late_threshold_seconds": 1,
    "join_seconds": 0.1, "supervisor_seconds_unchanged": 600,
    "scope_phases": ["source-batch", "source-batch-read"],
    "main_thread_fields": ["filename", "function", "line"],
    "all_original_physical_reads_required": True,
    "source_qualification_claimed": False,
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete immutable bytes")
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")


def strict_json(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate diagnostic input key")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError("nonfinite diagnostic input value")

    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=invalid)


def physical(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def existing_directory(path):
    need(isinstance(path, Path), "directory Path")
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical absolute directory")
    cursor = Path(path.anchor)
    for part in path.parts[1:]:
        cursor = cursor / part
        row = cursor.lstat()
        need(stat.S_ISDIR(row.st_mode) and not stat.S_ISLNK(row.st_mode),
             "directory has no symlink component")
    return path


def read_file(path, maximum):
    need(type(maximum) is int and maximum >= 0, "integer complete file bound")
    existing_directory(path.parent)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "single-link regular source")
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        need(physical(opened) == physical(before) and opened.st_size <= maximum,
             "fixed complete file before read")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(maximum + 1)
        after = os.fstat(fd)
        need(physical(after) == physical(opened)
             and physical(path.lstat()) == physical(after)
             and len(raw) == before.st_size and len(raw) <= maximum,
             "complete stable file read")
        return raw
    finally:
        os.close(fd)


def read_fixed(path, pin):
    need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "exact fixed pin")
    raw = read_file(path, pin["bytes"])
    need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "complete fixed three identities")
    return raw


def original_arguments(values):
    need(type(values) is list and len(values) == 13
         and all(type(value) is str and "\0" not in value for value in values),
         "original complete thirteen argv words")
    need(values[1::2] == ["--repository", "--input", "--input-sha256",
                         "--scope", "--output", "--mode"],
         "exact original option order")
    repository = existing_directory(Path(values[2]))
    scope = existing_directory(Path(values[8]))
    need(values[0] == str(repository / BATCH["path"])
         and values[4] == str(repository / BATCH_INPUT["path"])
         and values[6] == BATCH_INPUT["sha256"]
         and values[10] == str(scope / "source-cascade")
         and values[12] in ("run", "read"),
         "fixed original Batch input, output and mode")
    need(Path.cwd() == repository, "original Q child working directory")
    phase = "source-batch" if values[12] == "run" else "source-batch-read"
    directory = existing_directory(scope / "processes" / phase)
    need(stat.S_IMODE(directory.stat().st_mode) == 0o700,
         "original private supervisor process directory")
    return repository, scope, phase, directory


def bind(args):
    need(sys.platform == "linux" and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0,
         "fixed CPython3.12 -I -S -B with assertions enabled")
    need(threading.current_thread() is threading.main_thread(),
         "only the executing own main thread")
    need(args.original and args.original[0] == "--", "explicit original argv delimiter")
    values = args.original[1:]
    repository, scope, phase, directory = original_arguments(values)
    input_path = Path(args.diagnostic_input)
    need(input_path == repository / PREFIX / "input.json", "fixed diagnostic input path")
    raw = read_file(input_path, 32_768)
    need(type(args.diagnostic_input_sha256) is str
         and hashlib.sha256(raw).hexdigest() == args.diagnostic_input_sha256,
         "whole diagnostic input sha256")
    document = strict_json(raw)
    need(set(document) == {"schema", "program", "original_batch", "original_input",
                          "policy", "sources", "qualification"},
         "exact diagnostic input keys")
    need(document["schema"] == INPUT_SCHEMA
         and document["original_batch"] == BATCH
         and document["original_input"] == BATCH_INPUT
         and document["policy"] == POLICY
         and document["qualification"] == {
             "diagnostic_only": True, "SOURCE": False, "native": False, "numerical": False},
         "fixed diagnostic-only authority and unchanged original cap")
    self_pin = document["program"]
    need(self_pin["path"] == PREFIX + "/sample_main_thread.py"
         and Path(__file__).resolve(strict=True) == repository / self_pin["path"],
         "fixed complete executing wrapper path")
    read_fixed(repository / self_pin["path"], self_pin)
    read_fixed(repository / BATCH["path"], BATCH)
    read_fixed(repository / BATCH_INPUT["path"], BATCH_INPUT)
    return values, phase, directory, identity(raw)


class OwnedFile:
    """Exclusive same-root regular file; no record-write retries."""
    def __init__(self, path):
        existing_directory(path.parent)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC | os.O_NOFOLLOW
        self.fd = os.open(path, flags, 0o600)
        self.path = path
        self.size = 0
        self.closed = False
        try:
            self.first = os.fstat(self.fd)
            need(stat.S_ISREG(self.first.st_mode) and self.first.st_nlink == 1
                 and stat.S_IMODE(self.first.st_mode) == 0o600
                 and self.first.st_size == 0
                 and physical(path.lstat()) == physical(self.first),
                 "new private diagnostic file")
        except BaseException:
            os.close(self.fd)
            self.closed = True
            raise

    def write(self, raw):
        need(not self.closed and type(raw) is bytes
             and self.size + len(raw) <= MAX_BYTES, "hard diagnostic byte bound")
        before = os.fstat(self.fd)
        need((before.st_dev, before.st_ino, before.st_nlink,
              stat.S_IMODE(before.st_mode), before.st_size)
             == (self.first.st_dev, self.first.st_ino, 1, 0o600, self.size)
             and physical(self.path.lstat()) == physical(before),
             "same private diagnostic carrier before write")
        count = os.write(self.fd, raw)
        self.size += count
        after = os.fstat(self.fd)
        need(count == len(raw) and after.st_size == self.size
             and physical(self.path.lstat()) == physical(after),
             "whole diagnostic record write")
        return count

    def close(self):
        if not self.closed:
            self.closed = True
            os.close(self.fd)


class RecordWriter:
    """Bounded JSONL accounting includes actual LF bytes."""
    def __init__(self, sink):
        self.sink = sink
        self.bytes = 0
        self.samples = 0
        self.header_written = False
        self.footer_written = False
        self.broken = False
        self.limit_reached = False

    def _emit(self, value, maximum):
        if self.broken:
            return False
        raw = encode(value)
        if len(raw) > maximum or self.bytes + len(raw) > MAX_BYTES:
            self.limit_reached = True
            return False
        try:
            count = self.sink.write(raw)
        except Exception:
            self.broken = True
            return False
        if type(count) is not int or count != len(raw):
            self.broken = True
            return False
        self.bytes += count
        return True

    def header(self, value):
        need(not self.header_written and not self.footer_written, "single first header")
        ok = self._emit(value, HEADER_BYTES)
        self.header_written = ok
        return ok

    def sample(self, value):
        need(self.header_written and not self.footer_written, "sample after header")
        if self.samples >= MAX_SAMPLES:
            self.limit_reached = True
            return False
        ok = self._emit(value, SAMPLE_BYTES)
        if ok:
            self.samples += 1
        return ok

    def footer(self, value):
        need(self.header_written and not self.footer_written, "single last footer")
        ok = self._emit(value, FOOTER_BYTES)
        self.footer_written = ok
        return ok


def bounded_text(value, maximum):
    need(type(value) is str, "frame text")
    raw = value.encode("utf-8", errors="backslashreplace")
    if len(raw) <= maximum:
        return raw.decode("utf-8"), False
    return raw[:maximum].decode("utf-8", errors="ignore"), True


def frame_rows(main_ident, frame_provider):
    """Select only own main ident; never read locals/globals or source lines."""
    mapping = frame_provider()
    try:
        frame = mapping.get(main_ident)
    finally:
        del mapping
    rows = []
    text_truncated = False
    depth_limited = False
    available = frame is not None
    next_frame = None
    try:
        while frame is not None and len(rows) < MAX_DEPTH:
            code = frame.f_code
            filename, first = bounded_text(code.co_filename, FILENAME_BYTES)
            function, second = bounded_text(code.co_name, FUNCTION_BYTES)
            line = frame.f_lineno
            need(type(line) is int and line >= 0, "integer Python source line")
            rows.append({"filename": filename, "function": function, "line": line})
            text_truncated = text_truncated or first or second
            next_frame = frame.f_back
            frame = next_frame
            next_frame = None
            del code
        depth_limited = frame is not None
    finally:
        frame = None
        next_frame = None
    return rows, available, text_truncated, depth_limited


def sample_value(slot, elapsed_ns, main_ident, frame_provider):
    rows, available, text_truncated, depth_limited = frame_rows(main_ident, frame_provider)
    value = {
        "kind": "sample",
        "slot": slot,
        "scheduled_microseconds": slot * (INTERVAL_NS // 1000),
        "observed_microseconds": elapsed_ns // 1000,
        "lateness_microseconds": max(0, elapsed_ns - slot * INTERVAL_NS) // 1000,
        "main_thread_available": available,
        "frames": rows, "frame_order": "current_to_callers",
        "text_truncated": text_truncated, "depth_limit_reached": depth_limited,
        "record_limit_reached": False,
        "complete_stack": available and not text_truncated and not depth_limited,
    }
    while len(encode(value)) > SAMPLE_BYTES and value["frames"]:
        value["frames"].pop()
        value["record_limit_reached"] = True
        value["complete_stack"] = False
    need(len(encode(value)) <= SAMPLE_BYTES, "bounded sample metadata")
    return value


def schedule_choice(elapsed_ns, next_slot):
    need(type(elapsed_ns) is int and elapsed_ns >= 0
         and type(next_slot) is int and 0 <= next_slot <= MAX_SAMPLES,
         "bounded monotonic schedule")
    if next_slot >= MAX_SAMPLES:
        return None, [], 0
    if elapsed_ns < next_slot * INTERVAL_NS:
        return None, [], next_slot * INTERVAL_NS - elapsed_ns
    latest = elapsed_ns // INTERVAL_NS
    if latest >= MAX_SAMPLES:
        return None, list(range(next_slot, MAX_SAMPLES)), 0
    return latest, list(range(next_slot, latest)), 0


class MainThreadSampler:
    def __init__(self, sink, phase, original_argv, input_identity):
        self.sink = sink
        self.writer = RecordWriter(sink)
        self.phase = phase
        self.argv_sha256 = hashlib.sha256(encode(original_argv)).hexdigest()
        self.input_identity = input_identity
        self.main_ident = threading.main_thread().ident
        need(self.main_ident == threading.get_ident(), "own executing main ident")
        self.stop_event = threading.Event()
        self.thread = None
        self.began_ns = None
        self.slots = []
        self.missed = []
        self.late = []
        self.stack_incomplete = False
        self.snapshot_failed = False
        self.horizon_reached = False

    def start(self):
        self.began_ns = time.monotonic_ns()
        ok = self.writer.header({
            "kind": "header", "schema": SCHEMA, "phase": self.phase,
            "pid": os.getpid(), "own_main_thread_ident": self.main_ident,
            "input_identity": self.input_identity,
            "original_batch_sha256": BATCH["sha256"],
            "original_input_sha256": BATCH_INPUT["sha256"],
            "original_argv_sha256": self.argv_sha256,
            "interval_seconds": 30, "maximum_samples": MAX_SAMPLES,
            "first_scheduled_second": 0, "last_scheduled_second": 570,
            "maximum_file_bytes": MAX_BYTES, "maximum_sample_bytes": SAMPLE_BYTES,
            "diagnostic_only": True, "SOURCE_qualification": False,
        })
        need(ok, "complete bounded diagnostic header before original launch")
        self.thread = threading.Thread(target=self._observe, name="fixed-own-main-sampler",
                                       daemon=True)
        self.thread.start()

    def _observe(self):
        next_slot = 0
        try:
            while not self.stop_event.is_set() and next_slot < MAX_SAMPLES:
                elapsed_ns = max(0, time.monotonic_ns() - self.began_ns)
                slot, missed, wait_ns = schedule_choice(elapsed_ns, next_slot)
                self.missed.extend(missed)
                if slot is None:
                    if wait_ns:
                        if self.stop_event.wait(wait_ns / 1_000_000_000):
                            break
                        continue
                    self.horizon_reached = bool(missed) or next_slot >= MAX_SAMPLES
                    break
                value = sample_value(slot, elapsed_ns, self.main_ident, sys._current_frames)
                if not self.writer.sample(value):
                    break
                self.slots.append(slot)
                if elapsed_ns - slot * INTERVAL_NS >= LATE_NS:
                    self.late.append(slot)
                self.stack_incomplete = self.stack_incomplete or not value["complete_stack"]
                next_slot = slot + 1
            if next_slot >= MAX_SAMPLES:
                self.horizon_reached = True
        except BaseException:
            # No exception text, values or locals are recorded. A sampling
            # exception must not invoke threading.excepthook on original stderr.
            self.snapshot_failed = True

    def stop(self, outcome):
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=JOIN_SECONDS)
            if self.thread.is_alive():
                # No concurrent close/footer race and no additional wait.
                # The daemon/descriptor die with this same process. A missing
                # footer always means INCOMPLETE, even if all records are valid.
                return
        elapsed_ns = max(0, time.monotonic_ns() - self.began_ns) if self.began_ns is not None else 0
        due = min(MAX_SAMPLES, elapsed_ns // INTERVAL_NS + 1)
        unobserved = sorted(set(range(due)) - set(self.slots))
        reasons = []
        if unobserved:
            reasons.append("scheduled_slots_unobserved")
        if self.late:
            reasons.append("late_sample_observations")
        if self.stack_incomplete:
            reasons.append("stack_or_text_truncated")
        if self.snapshot_failed:
            reasons.append("snapshot_failed")
        if self.writer.broken:
            reasons.append("partial_or_failed_file_write")
        if self.writer.limit_reached:
            reasons.append("byte_or_record_limit_reached")
        if self.horizon_reached or len(self.slots) >= MAX_SAMPLES:
            reasons.append("sampling_horizon_reached")
        if self.writer.header_written:
            self.writer.footer({
                "kind": "footer", "schema": SCHEMA,
                "status": "INCOMPLETE_SAMPLES" if reasons else "COMPLETE_OBSERVED_WINDOW_ONLY",
                "reason_flags": reasons, "original_outcome_category": outcome,
                "observed_microseconds": elapsed_ns // 1000,
                "slots": self.slots, "missed_slots": unobserved, "late_slots": self.late,
                "sample_count": len(self.slots),
                "file_bytes_before_footer": self.writer.bytes,
                "diagnostic_only": True, "SOURCE_qualification": False,
                "native_qualification": False, "numerical_qualification": False,
                "sampling_delay_cause_known": False,
            })
        self.sink.close()


def run_original(original_argv, sampler):
    """Private tiny-fixture seam; production calls only after exact bind."""
    old_argv = sys.argv
    outcome = "not_entered"
    try:
        sampler.start()
        sys.argv = list(original_argv)
        outcome = "entered"
        try:
            runpy.run_path(original_argv[0], run_name="__main__")
            outcome = "returned"
        except SystemExit:
            outcome = "SystemExit"
            raise
        except BaseException:
            outcome = "exception"
            raise
    finally:
        sys.argv = old_argv
        try:
            sampler.stop(outcome)
        except Exception:
            # Diagnostic cleanup failure cannot replace the original return,
            # SystemExit or exception. Missing/partial footer is INCOMPLETE.
            # KeyboardInterrupt/SystemExit arising here are not intercepted.
            pass


def parse_cli(values):
    need(type(values) is list and len(values) == 18
         and values[0] == "--diagnostic-input"
         and values[2] == "--diagnostic-input-sha256"
         and values[4] == "--", "exact wrapper options and original delimiter")
    return argparse.Namespace(diagnostic_input=values[1],
                              diagnostic_input_sha256=values[3],
                              original=values[4:])


def main():
    args = parse_cli(sys.argv[1:])
    original_argv, phase, directory, input_identity = bind(args)
    sink = OwnedFile(directory / BASENAME)
    sampler = MainThreadSampler(sink, phase, original_argv, input_identity)
    try:
        run_original(original_argv, sampler)
    finally:
        # Never close underneath a live sampler. Do not alter the original
        # result to report diagnostic close errors through original streams.
        if sampler.thread is None or not sampler.thread.is_alive():
            try:
                sink.close()
            except OSError:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
