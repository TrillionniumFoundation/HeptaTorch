#!/usr/bin/env python3
"""Finite tiny-fixture tests only. Never execute the fixed SOURCE Batch."""
from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import io
import json
import os
import signal
import stat
import sys
import tempfile
import threading
import time
import types
import unittest
import weakref
from pathlib import Path

PROGRAM = {"path":"continuation/main64_source_batch_main_thread_diagnostic_v1/sample_main_thread.py","blob_sha":"1360fe740a1722d0537dcbb29f1678f8a4c009c6","bytes":21913,"sha256":"f5e9965224ac016e5c76a7a72f869ffad14fa05808d15e5b541202e6a81135e2"}
METHODS = (
    "test_fixed_policy_and_original_authorities",
    "test_complete_reads_require_three_identities_and_no_links",
    "test_exact_original_argv_and_counted_sidecar_location",
    "test_frame_selection_and_no_locals_or_other_threads",
    "test_utf8_depth_and_record_truncation_are_explicit",
    "test_schedule_skips_delayed_slots_without_replay",
    "test_exact_65536_byte_budget_and_twenty_sample_limit",
    "test_partial_and_failed_writes_cannot_publish_complete_footer",
    "test_exclusive_regular_mode_and_real_file_cap",
    "test_real_own_thread_stops_with_only_bounded_rows",
    "test_runpy_preserves_inner_argv_streams_pid_and_restores_context",
    "test_original_exit_and_exceptions_propagate_with_real_frames",
    "test_diagnostic_cleanup_failure_does_not_replace_original_result",
    "test_no_external_inspection_signal_or_source_gate_replacement",
    "test_footer_marks_missed_late_horizon_and_no_qualification",
)
D = None
WRAPPER_RAW = None


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read_pin(repository, pin):
    path = repository / pin["path"]
    need(path.resolve(strict=True) == path and not path.is_symlink(), "exact finite source path")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "finite regular source")
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "finite source stable")
    need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "complete finite source three identities before import")
    return raw


class MemorySink:
    def __init__(self, *, partial_at=None, fail_at=None):
        self.raw = bytearray()
        self.calls = 0
        self.closed = False
        self.partial_at = partial_at
        self.fail_at = fail_at
        self.sample_ready = threading.Event()

    def write(self, raw):
        if self.closed:
            raise OSError("closed finite sink")
        self.calls += 1
        if self.calls == self.fail_at:
            raise OSError("finite write failure")
        if self.calls == self.partial_at:
            self.raw.extend(raw[:3])
            return 3
        self.raw.extend(raw)
        if b'"kind":"sample"' in raw:
            self.sample_ready.set()
        return len(raw)

    def close(self):
        self.closed = True


class StubSampler:
    def __init__(self, *, fail_stop=False):
        self.started = False
        self.outcomes = []
        self.fail_stop = fail_stop

    def start(self):
        self.started = True

    def stop(self, outcome):
        self.outcomes.append(outcome)
        if self.fail_stop:
            raise OSError("finite diagnostic cleanup failure")


class Frame:
    def __init__(self, filename="current.py", name="current", line=7, parent=None):
        self.f_code = types.SimpleNamespace(co_filename=filename, co_name=name)
        self.f_lineno = line
        self.f_back = parent

    @property
    def f_locals(self):
        raise AssertionError("locals must never be read")

    @property
    def f_globals(self):
        raise AssertionError("globals must never be read")


class Poison:
    def __getattr__(self, name):
        raise AssertionError("a non-main frame was inspected")


def padded(kind, size, slot=None):
    value = {"kind": kind, "padding": ""}
    if slot is not None:
        value["slot"] = slot
    count = size - len(D.encode(value))
    need(count >= 0, "finite padding size")
    value["padding"] = "x" * count
    need(len(D.encode(value)) == size, "exact finite encoded byte size")
    return value


def fixture(directory, text):
    path = directory / "tiny_program.py"
    path.write_text(text, encoding="utf-8")
    return path


class FiniteMainThreadDiagnostics(unittest.TestCase):
    def test_fixed_policy_and_original_authorities(self):
        self.assertEqual(D.BATCH["blob_sha"], "061a2f8152c3c0cd783f9bc60d328b77e7903248")
        self.assertEqual(D.BATCH_INPUT["blob_sha"], "193fb0cbb183e095043abe046ca3c8a65b976d86")
        self.assertEqual(D.HEADER_BYTES + D.MAX_SAMPLES * D.SAMPLE_BYTES + D.FOOTER_BYTES,
                         D.MAX_BYTES)
        self.assertEqual(D.MAX_BYTES, 65_536)
        self.assertEqual(D.INTERVAL_NS, 30_000_000_000)
        self.assertEqual(D.POLICY["scheduled_seconds"], list(range(0, 600, 30)))
        self.assertEqual(D.POLICY["supervisor_seconds_unchanged"], 600)
        self.assertEqual(D.POLICY["main_thread_fields"], ["filename", "function", "line"])
        self.assertFalse(D.POLICY["source_qualification_claimed"])
        self.assertEqual(D.strict_json(b'{"n":9007199254740993123}')["n"], 9007199254740993123)
        with self.assertRaises(ValueError):
            D.strict_json(b'{"n":1,"n":2}')
        with self.assertRaises(ValueError):
            D.strict_json(b'{"n":NaN}')

    def test_complete_reads_require_three_identities_and_no_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            path = root / "raw.bin"
            raw = b"tiny\0\xff\n"
            path.write_bytes(raw)
            pin = {"path": "raw.bin", **identity(raw)}
            self.assertEqual(D.read_fixed(path, pin), raw)
            for key, value in (("sha256", "0" * 64), ("blob_sha", "0" * 40),
                               ("bytes", len(raw) - 1)):
                wrong = dict(pin)
                wrong[key] = value
                with self.assertRaises(ValueError):
                    D.read_fixed(path, wrong)
            link = root / "symlink"
            link.symlink_to(path.name)
            with self.assertRaises(ValueError):
                D.read_fixed(link, pin)
            hard = root / "hardlink"
            os.link(path, hard)
            with self.assertRaises(ValueError):
                D.read_fixed(path, pin)

    def test_exact_original_argv_and_counted_sidecar_location(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            repo, scope = root / "repository", root / "scope"
            repo.mkdir()
            scope.mkdir()
            for phase in ("source-batch", "source-batch-read"):
                (scope / "processes" / phase).mkdir(mode=0o700, parents=True)
            old_cwd = Path.cwd()
            os.chdir(repo)
            try:
                original = [str(repo / D.BATCH["path"]),
                            "--repository", str(repo),
                            "--input", str(repo / D.BATCH_INPUT["path"]),
                            "--input-sha256", D.BATCH_INPUT["sha256"],
                            "--scope", str(scope),
                            "--output", str(scope / "source-cascade"),
                            "--mode", "run"]
                got = D.original_arguments(original)
                self.assertEqual(got, (repo, scope, "source-batch", scope / "processes/source-batch"))
                read = original[:-1] + ["read"]
                self.assertEqual(D.original_arguments(read)[2], "source-batch-read")
                parsed = D.parse_cli(["--diagnostic-input", "/fixed/input",
                                     "--diagnostic-input-sha256", "f" * 64, "--", *original])
                self.assertEqual(parsed.original, ["--", *original])
                for index, value in ((0, "/wrong.py"), (4, "/wrong.json"),
                                     (6, "0" * 64), (10, str(scope / "elsewhere")),
                                     (12, "other")):
                    wrong = list(original)
                    wrong[index] = value
                    with self.assertRaises(ValueError):
                        D.original_arguments(wrong)
                with self.assertRaises(ValueError):
                    D.original_arguments(original + ["extra"])
                with self.assertRaises(ValueError):
                    D.parse_cli(["--diagnostic-input", "/fixed/input",
                                 "--diagnostic-input-sha256", "f" * 64, "wrong", *original])
            finally:
                os.chdir(old_cwd)

    def test_frame_selection_and_no_locals_or_other_threads(self):
        current = Frame("one.py", "one", 17, Frame("two.py", "two", 23))
        ref = weakref.ref(current)
        rows, available, truncated, limited = D.frame_rows(51, lambda: {51: current, 52: Poison()})
        self.assertTrue(available)
        self.assertFalse(truncated or limited)
        self.assertEqual(rows, [{"filename": "one.py", "function": "one", "line": 17},
                                {"filename": "two.py", "function": "two", "line": 23}])
        del current
        self.assertIsNone(ref())
        local_secret = "finite-local-value-must-not-be-recorded"
        raw = D.encode(D.sample_value(0, 0, threading.get_ident(), sys._current_frames))
        self.assertNotIn(local_secret.encode(), raw)
        for row in json.loads(raw)["frames"]:
            self.assertEqual(set(row), {"filename", "function", "line"})
        self.assertFalse(D.frame_rows(51, lambda: {52: Poison()})[1])

    def test_utf8_depth_and_record_truncation_are_explicit(self):
        filename = "\u03bb" * 1000
        function = "\u4e2d" * 1000
        text, cut = D.bounded_text(filename, 239)
        self.assertTrue(cut)
        self.assertLessEqual(len(text.encode("utf-8")), 239)
        self.assertEqual(text.encode().decode(), text)
        top = None
        for _ in range(70):
            top = Frame(filename, function, 99, top)
        value = D.sample_value(0, 1, 1, lambda: {1: top})
        self.assertTrue(value["text_truncated"])
        self.assertTrue(value["depth_limit_reached"])
        self.assertTrue(value["record_limit_reached"])
        self.assertFalse(value["complete_stack"])
        self.assertLessEqual(len(D.encode(value)), D.SAMPLE_BYTES)
        self.assertGreater(len(value["frames"]), 0)
        for row in value["frames"]:
            self.assertLessEqual(len(row["filename"].encode()), D.FILENAME_BYTES)
            self.assertLessEqual(len(row["function"].encode()), D.FUNCTION_BYTES)
        safe, _ = D.bounded_text("\ud800", 10)
        self.assertEqual(safe.encode().decode(), safe)


    def test_schedule_skips_delayed_slots_without_replay(self):
        step = D.INTERVAL_NS
        self.assertEqual(D.schedule_choice(0, 0), (0, [], 0))
        self.assertEqual(D.schedule_choice(step - 1, 1), (None, [], 1))
        self.assertEqual(D.schedule_choice(step + 7, 1), (1, [], 0))
        self.assertEqual(D.schedule_choice(3 * step + 7, 1), (3, [1, 2], 0))
        self.assertEqual(D.schedule_choice(20 * step, 18), (None, [18, 19], 0))
        self.assertEqual(D.schedule_choice(21 * step, 20), (None, [], 0))
        with self.assertRaises(ValueError):
            D.schedule_choice(-1, 0)
        with self.assertRaises(ValueError):
            D.schedule_choice(0, 21)

    def test_exact_65536_byte_budget_and_twenty_sample_limit(self):
        sink = MemorySink()
        writer = D.RecordWriter(sink)
        self.assertTrue(writer.header(padded("header", D.HEADER_BYTES)))
        for slot in range(20):
            self.assertTrue(writer.sample(padded("sample", D.SAMPLE_BYTES, slot)))
        self.assertFalse(writer.sample({"kind": "sample", "slot": 20}))
        self.assertTrue(writer.limit_reached)
        self.assertTrue(writer.footer(padded("footer", D.FOOTER_BYTES)))
        self.assertEqual(writer.bytes, 65_536)
        self.assertEqual(len(sink.raw), 65_536)
        self.assertEqual(sink.calls, 22)
        lines = bytes(sink.raw).splitlines(keepends=True)
        self.assertEqual([len(line) for line in lines], [2048] + [3072] * 20 + [2048])
        self.assertTrue(all(line.endswith(b"\n") for line in lines))
        with self.assertRaises(ValueError):
            writer.sample({"kind": "sample"})
        with self.assertRaises(ValueError):
            writer.header({"kind": "header"})

    def test_partial_and_failed_writes_cannot_publish_complete_footer(self):
        for sink in (MemorySink(partial_at=2), MemorySink(fail_at=2)):
            writer = D.RecordWriter(sink)
            self.assertTrue(writer.header({"kind": "header"}))
            self.assertFalse(writer.sample({"kind": "sample", "slot": 0}))
            self.assertTrue(writer.broken)
            self.assertFalse(writer.footer({"kind": "footer", "status": "COMPLETE"}))
            self.assertNotIn(b'"kind":"footer"', bytes(sink.raw))
            self.assertLess(len(sink.raw), D.MAX_BYTES)
            self.assertEqual(sink.calls, 2)
        writer = D.RecordWriter(MemorySink())
        self.assertFalse(writer.header(padded("header", D.HEADER_BYTES + 1)))
        self.assertTrue(writer.limit_reached)
        self.assertFalse(writer.header_written)

    def test_exclusive_regular_mode_and_real_file_cap(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            path = root / "sample.jsonl"
            sink = D.OwnedFile(path)
            try:
                self.assertEqual(sink.write(b"x" * D.MAX_BYTES), D.MAX_BYTES)
                with self.assertRaises(ValueError):
                    sink.write(b"x")
                self.assertEqual(path.stat().st_size, D.MAX_BYTES)
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                self.assertEqual(path.stat().st_nlink, 1)
            finally:
                sink.close()
            with self.assertRaises(FileExistsError):
                D.OwnedFile(path)
            link = root / "alias"
            link.symlink_to(path.name)
            with self.assertRaises(FileExistsError):
                D.OwnedFile(link)
            self.assertEqual(path.read_bytes(), b"x" * D.MAX_BYTES)

    def test_real_own_thread_stops_with_only_bounded_rows(self):
        sink = MemorySink()
        sampler = D.MainThreadSampler(sink, "source-batch", ["/tiny", "--finite"],
                                      identity(b"finite input"))
        old_streams = (sys.stdout, sys.stderr)
        old_timer = signal.getitimer(signal.ITIMER_REAL)
        sampler.start()
        observed = sink.sample_ready.wait(2.0)
        sampler.stop("finite_fixture_returned")
        self.assertTrue(observed, "finite first sample observed within two seconds")
        self.assertFalse(sampler.thread.is_alive())
        self.assertEqual((sys.stdout, sys.stderr), old_streams)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL), old_timer)
        self.assertTrue(sink.closed)
        rows = [json.loads(line) for line in bytes(sink.raw).splitlines()]
        self.assertEqual(rows[0]["kind"], "header")
        self.assertEqual(rows[-1]["kind"], "footer")
        self.assertEqual(rows[0]["own_main_thread_ident"], threading.get_ident())
        self.assertEqual(rows[0]["pid"], os.getpid())
        samples = [row for row in rows if row["kind"] == "sample"]
        self.assertEqual([row["slot"] for row in samples], [0])
        for row in samples:
            self.assertLessEqual(len(D.encode(row)), D.SAMPLE_BYTES)
            for frame in row["frames"]:
                self.assertEqual(set(frame), {"filename", "function", "line"})
        self.assertLessEqual(len(sink.raw), D.MAX_BYTES)
        self.assertFalse(rows[-1]["SOURCE_qualification"])
        self.assertFalse(rows[-1]["native_qualification"])
        self.assertFalse(rows[-1]["sampling_delay_cause_known"])


    def test_runpy_preserves_inner_argv_streams_pid_and_restores_context(self):
        with tempfile.TemporaryDirectory() as temp:
            path = fixture(Path(temp), (
                "import json, os, sys\n"
                "def f(x: int) -> str:\n    return str(x)\n"
                "print(json.dumps({'argv':sys.argv,'file':__file__,'name':__name__,"
                "'pid':os.getpid(),'cwd':os.getcwd(),'future_not_inherited':"
                "f.__annotations__['x'] is int,'optimize':sys.flags.optimize,"
                "'main_file':sys.modules['__main__'].__file__}))\n"
                "sys.stderr.write('finite raw stderr\\n')\n"))
            original = [str(path), "--verbatim", "space value", "\u03bb"]
            before_argv, before_main = sys.argv, sys.modules["__main__"]
            before_cwd, before_path = Path.cwd(), list(sys.path)
            before_timer = signal.getitimer(signal.ITIMER_REAL)
            sampler = StubSampler()
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                D.run_original(original, sampler)
            value = json.loads(stdout.getvalue())
            self.assertEqual(value["argv"], original)
            self.assertEqual(value["file"], str(path))
            self.assertEqual(value["main_file"], str(path))
            self.assertEqual(value["name"], "__main__")
            self.assertEqual(value["pid"], os.getpid())
            self.assertEqual(value["cwd"], str(before_cwd))
            self.assertEqual(value["optimize"], 0)
            self.assertTrue(value["future_not_inherited"])
            self.assertEqual(stderr.getvalue(), "finite raw stderr\n")
            self.assertIs(sys.argv, before_argv)
            self.assertIs(sys.modules["__main__"], before_main)
            self.assertEqual(Path.cwd(), before_cwd)
            self.assertEqual(sys.path, before_path)
            self.assertEqual(signal.getitimer(signal.ITIMER_REAL), before_timer)
            self.assertTrue(sampler.started)
            self.assertEqual(sampler.outcomes, ["returned"])

    def test_original_exit_and_exceptions_propagate_with_real_frames(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            before = sys.argv
            path = fixture(root, "import sys\nsys.stderr.write('before exit\\n')\nraise SystemExit(7)\n")
            stderr = io.StringIO()
            sampler = StubSampler()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as caught:
                    D.run_original([str(path)], sampler)
            self.assertEqual(caught.exception.code, 7)
            self.assertEqual(stderr.getvalue(), "before exit\n")
            self.assertEqual(sampler.outcomes, ["SystemExit"])
            self.assertIs(sys.argv, before)
            fixture(root, "import sys\nsys.stderr.write('before failure\\n')\nraise ValueError('finite sentinel')\n")
            sampler = StubSampler()
            stderr = io.StringIO()
            names = []
            with contextlib.redirect_stderr(stderr):
                try:
                    D.run_original([str(path)], sampler)
                except ValueError as error:
                    self.assertEqual(str(error), "finite sentinel")
                    tb = error.__traceback__
                    while tb is not None:
                        names.append(tb.tb_frame.f_code.co_filename)
                        tb = tb.tb_next
                    del tb
                else:
                    self.fail("original ValueError did not propagate")
            self.assertEqual(stderr.getvalue(), "before failure\n")
            self.assertIn(str(path), names)
            self.assertTrue(any("runpy" in name for name in names))
            self.assertIn(str(Path(D.__file__)), names)
            self.assertEqual(sampler.outcomes, ["exception"])
            self.assertIs(sys.argv, before)

    def test_diagnostic_cleanup_failure_does_not_replace_original_result(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = fixture(root, "value = 1\n")
            sampler = StubSampler(fail_stop=True)
            D.run_original([str(path)], sampler)
            self.assertEqual(sampler.outcomes, ["returned"])
            fixture(root, "raise RuntimeError('original finite error')\n")
            sampler = StubSampler(fail_stop=True)
            with self.assertRaisesRegex(RuntimeError, "^original finite error$"):
                D.run_original([str(path)], sampler)
            self.assertEqual(sampler.outcomes, ["exception"])

    def test_no_external_inspection_signal_or_source_gate_replacement(self):
        tree = ast.parse(WRAPPER_RAW.decode("utf-8"), filename=PROGRAM["path"])
        attributes = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)]
        for forbidden in ("f_locals", "f_globals", "f_builtins", "signal", "setitimer",
                          "alarm", "kill", "killpg", "ptrace", "fork", "Popen", "execv"):
            self.assertNotIn(forbidden, attributes)
        imported = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.extend(item.name for item in node.names)
            if isinstance(node, ast.ImportFrom):
                imported.append(node.module)
        self.assertNotIn("subprocess", imported)
        self.assertNotIn("ctypes", imported)
        self.assertNotIn("faulthandler", imported)
        self.assertEqual(attributes.count("_current_frames"), 1)
        self.assertEqual(attributes.count("run_path"), 1)
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        self.assertFalse(any(isinstance(node.func, ast.Attribute)
                             and node.func.attr in ("bind", "run_source", "read_source",
                                                    "check_sources", "execute")
                             for node in calls))
        self.assertFalse(any(isinstance(node, ast.Constant) and isinstance(node.value, str)
                             and "/proc/" in node.value for node in ast.walk(tree)))
        self.assertEqual(sorted(name for name in dir(type(self)) if name.startswith("test_")),
                         sorted(METHODS))

    def test_footer_marks_missed_late_horizon_and_no_qualification(self):
        cases = (
            ([0], [], False, False, 0, "COMPLETE_OBSERVED_WINDOW_ONLY", None),
            ([3], [], False, False, 91, "INCOMPLETE_SAMPLES", "scheduled_slots_unobserved"),
            ([0], [0], False, False, 0, "INCOMPLETE_SAMPLES", "late_sample_observations"),
            ([0], [], True, False, 0, "INCOMPLETE_SAMPLES", "stack_or_text_truncated"),
            (list(range(20)), [], False, True, 571,
             "INCOMPLETE_SAMPLES", "sampling_horizon_reached"),
        )
        for slots, late, truncated, horizon, seconds, status, flag in cases:
            with self.subTest(flag=flag):
                sink = MemorySink()
                sampler = D.MainThreadSampler(sink, "source-batch", ["/tiny"], identity(b"tiny"))
                sampler.began_ns = time.monotonic_ns() - seconds * 1_000_000_000
                self.assertTrue(sampler.writer.header({"kind": "header"}))
                for slot in slots:
                    self.assertTrue(sampler.writer.sample({"kind": "sample", "slot": slot}))
                sampler.slots = list(slots)
                sampler.late = list(late)
                sampler.stack_incomplete = truncated
                sampler.horizon_reached = horizon
                sampler.stop("finite_fixture")
                footer = json.loads(bytes(sink.raw).splitlines()[-1])
                self.assertEqual(footer["kind"], "footer")
                self.assertEqual(footer["status"], status)
                if flag is not None:
                    self.assertIn(flag, footer["reason_flags"])
                self.assertFalse(footer["SOURCE_qualification"])
                self.assertFalse(footer["native_qualification"])
                self.assertFalse(footer["numerical_qualification"])
                self.assertFalse(footer["sampling_delay_cause_known"])
                self.assertLessEqual(len(sink.raw), D.MAX_BYTES)


def main():
    global D, WRAPPER_RAW
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    need(sys.platform == "linux" and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0, "finite Linux CPython3.12 -I -S -B")
    repository = Path(args.repository).resolve(strict=True)
    raw = Path(args.input).read_bytes()
    need(len(raw) <= 32_768 and hashlib.sha256(raw).hexdigest() == args.input_sha256,
         "complete finite input sha256 and bound")
    document = json.loads(raw)
    need(document["schema"] == "heptatorch.fixed-source-batch.own-main-thread-diagnostic.finite-input.v1"
         and document["program"] == PROGRAM
         and document["test_names"] == list(METHODS)
         and document["production_SOURCE_calls"] == 0
         and document["actual_reader_calls"] == 0,
         "fixed finite-only schema and exact test names")
    test_raw = read_pin(repository, document["test_program"])
    need(Path(__file__).resolve(strict=True) == repository / document["test_program"]["path"]
         and test_raw == Path(__file__).read_bytes(), "whole executing finite test")
    WRAPPER_RAW = read_pin(repository, PROGRAM)
    D = types.ModuleType("fixed_main_diagnostic_under_test")
    D.__file__ = str(repository / PROGRAM["path"])
    exec(compile(WRAPPER_RAW, D.__file__, "exec", dont_inherit=True, optimize=0), D.__dict__)
    actual = sorted(name for name in FiniteMainThreadDiagnostics.__dict__ if name.startswith("test_"))
    need(actual == sorted(METHODS) and len(METHODS) == 15, "exact fifteen finite methods")
    suite = unittest.TestSuite(FiniteMainThreadDiagnostics(name) for name in METHODS)
    result = unittest.TextTestRunner(verbosity=2, stream=sys.stderr).run(suite)
    ok = (result.wasSuccessful() and result.testsRun == len(METHODS)
          and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses)
    report = {
        "schema": "heptatorch.fixed-source-batch.own-main-thread-diagnostic.finite-result.v1",
        "status": "PASS_FINITE_DIAGNOSTIC_TESTS_ONLY" if ok else "FAIL_FINITE_DIAGNOSTIC_TESTS",
        "program": PROGRAM, "test_program": document["test_program"],
        "tests": result.testsRun, "test_names": list(METHODS),
        "failures": len(result.failures), "errors": len(result.errors),
        "skipped": len(result.skipped), "expected_failures": len(result.expectedFailures),
        "unexpected_successes": len(result.unexpectedSuccesses),
        "actual_CPython312": True, "production_SOURCE_calls": 0,
        "actual_reader_calls": 0, "native_calls": 0, "qualification_claimed": False,
    }
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
