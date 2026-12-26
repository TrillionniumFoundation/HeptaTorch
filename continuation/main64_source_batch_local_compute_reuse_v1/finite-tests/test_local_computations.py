#!/usr/bin/env python3
"""Finite pure-Python comparisons; no SOURCE run/read, HIA or native execution."""
import argparse
import ast
import __future__
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

RAW_A = b'"""fresh module"""\nitems = []\ncounter = globals().get("counter", 0) + 1\ndef f(value: int = 1):\n    return value\ndef mutable(value=[]):\n    value.append(1)\n    return value\n'
RAW_B = b'items = ["second"]\ndef f(value: int = 2):\n    return value\n'
RAW_C = b'items = ["third"]\ndef f(value: int = 3):\n    return value\n'
ANNOTATIONS = __future__.annotations.compiler_flag
INPUT = ROOT = INPUT_PATH = INPUT_SHA256 = SOURCES = J = R = None
METHODS = (
    "test_fixed_original_modules_definition_loading_only",
    "test_original_loader_future_flags", "test_source_future_statement",
    "test_same_path_different_raw", "test_same_raw_different_path",
    "test_fresh_globals_functions_and_mutable_defaults",
    "test_syntax_errors_are_not_cached", "test_exec_errors_reexecute_and_restore",
    "test_preexisting_compile_attribute_is_preserved",
    "test_changed_original_loader_context_falls_back",
    "test_nonbytes_and_nonadmitted_raw_fall_back",
    "test_bounded_keys_and_entry_eviction", "test_scope_clear_after_repeated_calls",
    "test_all_three_optimization_environments",
    "test_same_call_whole_tree_bytes_and_empty_file",
    "test_changed_file_is_freshly_read_and_rejected",
    "test_original_single_link_physical_gate",
    "test_whole_tree_unknown_reader_and_identity_fallback",
    "test_local_report_encoding_original_bytes",
    "test_complete_batch_function_preservation",
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read_pin(pin):
    need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["bytes"]) is int and pin["bytes"] >= 0, "exact test source pin")
    name = pin["path"]
    need(type(name) is str and name and "\\" not in name
         and not name.startswith("/") and ".." not in Path(name).parts
         and str(Path(name)) == name, "normalized test source path")
    path = ROOT / name
    need(path.is_file() and not path.is_symlink(), "regular test source file")
    raw = path.read_bytes()
    need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
         "complete test source identity: " + name)
    return raw


def load_definition_module(raw, path, name, flags=0):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    code = compile(raw, str(path), "exec", flags=flags, dont_inherit=True, optimize=-1)
    exec(code, value.__dict__)
    return value


def original_A(flags=0):
    pin = INPUT["authorities"]["adamw"]
    return load_definition_module(SOURCES["adamw"], ROOT / pin["path"],
                                  "finite_original_adamw", flags)


def cache(A=None, raws=None, **bounds):
    return J.FixedLocalComputations(A if A is not None else original_A(), R,
                                   raws or (RAW_A, RAW_B, RAW_C), **bounds)


def function_text(raw, name):
    text = raw.decode("utf-8")
    tree = ast.parse(text)
    matches = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(matches) == 1, "unique original function " + name)
    node = matches[0]
    return "\n".join(text.splitlines()[node.lineno - 1:node.end_lineno]) + "\n"


class LocalComputationTests(unittest.TestCase):
    def test_fixed_original_modules_definition_loading_only(self):
        A = original_A(ANNOTATIONS)
        raws = tuple(SOURCES[name] for name in ("builder", "cfg", "pool"))
        C = cache(A, raws)
        try:
            for index, label in enumerate(("builder", "cfg", "pool")):
                path = ROOT / INPUT["authorities"][label]["path"]
                before = A.module(raws[index], path, "definition_only_" + label)
                first = C.module(raws[index], path, "definition_only_" + label)
                second = C.module(raws[index], path, "definition_only_" + label)
                self.assertEqual(set(before.__dict__), set(first.__dict__))
                self.assertIsNot(first, second)
                self.assertIsNot(first.__dict__, second.__dict__)
                for name, value in before.__dict__.items():
                    if type(value) is types.FunctionType:
                        self.assertEqual(value.__code__, first.__dict__[name].__code__)
                        self.assertIs(first.__dict__[name].__code__,
                                      second.__dict__[name].__code__)
                        self.assertIsNot(first.__dict__[name].__globals__,
                                         second.__dict__[name].__globals__)
                self.assertNotIn("compile", A.__dict__)
            self.assertEqual(len(C._cache), 3)
        finally:
            C.clear()

    def test_original_loader_future_flags(self):
        # Helper itself has annotations enabled; original loader decides flags.
        for flags in (0, ANNOTATIONS):
            A = original_A(flags)
            C = cache(A)
            try:
                before = A.module(RAW_A, "future.py", "before")
                first = C.module(RAW_A, "future.py", "after")
                second = C.module(RAW_A, "future.py", "again")
                self.assertEqual(before.f.__annotations__, first.f.__annotations__)
                self.assertEqual(first.f.__annotations__, second.f.__annotations__)
                self.assertEqual(first.f.__code__.co_flags & ANNOTATIONS, flags)
                self.assertEqual(next(iter(C._cache))[3], flags)
            finally:
                C.clear()

    def test_source_future_statement(self):
        body = b"from __future__ import annotations\ndef f(x: Missing):\n    return x\n"
        A = original_A()
        C = cache(A, (body, RAW_B, RAW_C))
        try:
            before = A.module(body, "source_future.py", "before")
            after = C.module(body, "source_future.py", "after")
            self.assertEqual(before.f.__annotations__, after.f.__annotations__)
            self.assertEqual(after.f.__annotations__, {"x": "Missing"})
        finally:
            C.clear()

    def test_same_path_different_raw(self):
        C = cache()
        try:
            first = C.module(RAW_A, "same.py", "one")
            second = C.module(RAW_B, "same.py", "two")
            self.assertEqual(first.f(), 1)
            self.assertEqual(second.f(), 2)
            self.assertEqual(len(C._cache), 2)
            self.assertEqual({key[0] for key in C._cache}, {RAW_A, RAW_B})
        finally:
            C.clear()

    def test_same_raw_different_path(self):
        C = cache()
        try:
            first = C.module(RAW_A, "one.py", "one")
            second = C.module(RAW_A, "two.py", "two")
            self.assertEqual(first.f.__code__.co_filename, "one.py")
            self.assertEqual(second.f.__code__.co_filename, "two.py")
            self.assertEqual(len(C._cache), 2)
        finally:
            C.clear()

    def test_fresh_globals_functions_and_mutable_defaults(self):
        C = cache()
        try:
            first = C.module(RAW_A, "fresh.py", "one")
            first.items.append("only first")
            self.assertEqual(first.mutable(), [1])
            second = C.module(RAW_A, "fresh.py", "two")
            self.assertEqual(second.items, [])
            self.assertEqual(second.mutable(), [1])
            self.assertEqual((first.counter, second.counter), (1, 1))
            self.assertEqual((first.__name__, second.__name__), ("one", "two"))
            self.assertIsNot(first.f, second.f)
            self.assertIs(first.f.__code__, second.f.__code__)
            self.assertIsNot(first.f.__globals__, second.f.__globals__)
            self.assertIsNot(first.mutable.__defaults__[0], second.mutable.__defaults__[0])
        finally:
            C.clear()

    def test_syntax_errors_are_not_cached(self):
        bad = b"def broken(:\n"
        A = original_A()
        C = cache(A, (bad, RAW_B, RAW_C))
        try:
            errors = []
            for loader in (A.module, C.module, C.module):
                try:
                    loader(bad, "broken.py", "broken")
                except SyntaxError as error:
                    errors.append((type(error), error.msg, error.filename,
                                   error.lineno, error.offset, error.text))
                else:
                    self.fail("invalid original Python must still fail")
                self.assertNotIn("compile", A.__dict__)
            self.assertEqual(errors[0], errors[1])
            self.assertEqual(errors[1], errors[2])
            self.assertEqual(len(C._cache), 0)
        finally:
            C.clear()

    def test_exec_errors_reexecute_and_restore(self):
        body = b'raise RuntimeError("original execution error")\n'
        A = original_A()
        C = cache(A, (body, RAW_B, RAW_C))
        try:
            for loader in (A.module, C.module, C.module):
                with self.assertRaisesRegex(RuntimeError, "original execution error"):
                    loader(body, "exec_error.py", "failed")
                self.assertNotIn("compile", A.__dict__)
                self.assertFalse(C._busy)
            # Reusing a successful compile never caches its failed exec.
            self.assertEqual(len(C._cache), 1)
        finally:
            C.clear()

    def test_preexisting_compile_attribute_is_preserved(self):
        A = original_A()
        C = cache(A)
        calls = []
        real_compile = compile

        def custom_compile(*args, **kwargs):
            calls.append((args, kwargs))
            return real_compile(*args, dont_inherit=True, **kwargs)

        A.compile = custom_compile
        try:
            value = C.module(RAW_A, "shadow.py", "shadow")
            self.assertEqual(value.f(), 1)
            self.assertIs(A.compile, custom_compile)
            self.assertEqual(len(calls), 1)
            self.assertEqual(len(calls[0][0]), 3)
            self.assertEqual(calls[0][1], {})
            self.assertEqual(len(C._cache), 0)
        finally:
            C.clear()
            self.assertIs(A.compile, custom_compile)

    def test_changed_original_loader_context_falls_back(self):
        A = original_A()
        C = cache(A)
        A.module.__code__ = original_A(ANNOTATIONS).module.__code__
        try:
            value = C.module(RAW_A, "changed_flags.py", "changed")
            self.assertEqual(value.f.__annotations__, {"value": "int"})
            self.assertEqual(len(C._cache), 0)
            self.assertNotIn("compile", A.__dict__)
        finally:
            C.clear()

    def test_nonbytes_and_nonadmitted_raw_fall_back(self):
        C = cache()
        try:
            for body in (RAW_A.decode("utf-8"), bytearray(RAW_A),
                         b'items = ["not admitted"]\n'):
                value = C.module(body, "fallback.py", "fallback")
                self.assertTrue(hasattr(value, "items"))
            self.assertEqual(len(C._cache), 0)
        finally:
            C.clear()

    def test_bounded_keys_and_entry_eviction(self):
        C = cache(max_entries=1)
        try:
            C.module(RAW_A, "one.py", "one")
            C.module(RAW_B, "two.py", "two")
            self.assertEqual(len(C._cache), 1)
            self.assertEqual(next(iter(C._cache))[0], RAW_B)
            self.assertEqual(C._charged, len(RAW_B) + len(b"two.py"))
        finally:
            C.clear()
        small = cache(max_key_bytes=1)
        try:
            self.assertEqual(small.module(RAW_A, "too_large.py", "x").f(), 1)
            self.assertEqual(len(small._cache), 0)
            self.assertEqual(small._charged, 0)
        finally:
            small.clear()
        for bounds in ({"max_entries": True}, {"max_key_bytes": 0},
                       {"max_entries": J.MAX_ENTRIES + 1}):
            with self.assertRaises(ValueError):
                cache(**bounds)

    def test_scope_clear_after_repeated_calls(self):
        A = original_A()
        C = cache(A)
        for index in range(12):
            value = C.module(RAW_A, "repeat.py", "repeat_" + str(index))
            self.assertEqual(value.counter, 1)
            self.assertNotIn("compile", A.__dict__)
        self.assertEqual(len(C._cache), 1)
        C.clear()
        C.clear()
        self.assertEqual(len(C._cache), 0)
        self.assertEqual(C._charged, 0)
        self.assertFalse(C._active)
        after = C.module(RAW_A, "repeat.py", "after_clear")
        self.assertEqual(after.counter, 1)
        self.assertEqual(len(C._cache), 0)
        self.assertNotIn("compile", A.__dict__)

    def test_all_three_optimization_environments(self):
        script = str(Path(__file__).resolve())
        for level, options in ((0, []), (1, ["-O"]), (2, ["-OO"])):
            argv = [sys.executable, "-I", "-S", "-B", *options, script,
                    "--repository", str(ROOT), "--input", str(INPUT_PATH),
                    "--input-sha256", INPUT_SHA256,
                    "--optimization-probe", str(level)]
            result = subprocess.run(argv, check=False, timeout=30)
            self.assertEqual(result.returncode, 0, "optimization probe " + str(level))

    def test_optimization_probe(self):
        body = b'"""original doc"""\ndef f():\n    return __debug__\ndef check():\n    assert False, "original assertion"\n'
        A = original_A(ANNOTATIONS)
        C = cache(A, (body, RAW_B, RAW_C))
        try:
            before = A.module(body, "optimize.py", "before")
            first = C.module(body, "optimize.py", "after")
            second = C.module(body, "optimize.py", "after2")
            self.assertEqual(first.__doc__, before.__doc__)
            self.assertEqual(first.f(), before.f())
            self.assertEqual(second.f(), before.f())
            self.assertEqual(next(iter(C._cache))[4], sys.flags.optimize)
            if sys.flags.optimize == 0:
                for module in (before, first, second):
                    with self.assertRaisesRegex(AssertionError, "original assertion"):
                        module.check()
            else:
                self.assertIsNone(first.check())
                self.assertIsNone(before.check())
            self.assertEqual(first.__doc__, None if sys.flags.optimize == 2 else "original doc")
        finally:
            C.clear()

    def test_same_call_whole_tree_bytes_and_empty_file(self):
        A = original_A()
        C = cache(A)
        try:
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                data = {"empty.bin": b"", "bytes.bin": bytes(range(256))}
                for name, raw in data.items():
                    (base / name).write_bytes(raw)
                expected = {name: identity(raw) for name, raw in data.items()}
                before = A.whole_tree(R, base, expected)
                after = C.whole_tree(R, base, expected)
                self.assertEqual(before, data)
                self.assertEqual(after, data)
                self.assertIsNot(before, after)
                self.assertEqual(len(C._cache), 0)
        finally:
            C.clear()

    def test_changed_file_is_freshly_read_and_rejected(self):
        A = original_A()
        C = cache(A)
        try:
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                target = base / "changed.bin"
                target.write_bytes(b"first")
                expected = {"changed.bin": identity(b"first")}
                self.assertEqual(C.whole_tree(R, base, expected)["changed.bin"], b"first")
                target.write_bytes(b"other")
                for whole in (A.whole_tree, C.whole_tree):
                    with self.assertRaisesRegex(ValueError, "complete fixed logical file"):
                        whole(R, base, expected)
        finally:
            C.clear()

    def test_original_single_link_physical_gate(self):
        A = original_A()
        C = cache(A)
        try:
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                (base / "one.bin").write_bytes(b"one")
                os.link(base / "one.bin", base / "alias.bin")
                expected = {"one.bin": identity(b"one")}
                for whole in (A.whole_tree, C.whole_tree):
                    with self.assertRaisesRegex(ValueError, "single-link regular file"):
                        whole(R, base, expected)
        finally:
            C.clear()

    def test_whole_tree_unknown_reader_and_identity_fallback(self):
        A = original_A()
        C = cache(A)
        seen = []
        real_identity = A.identity

        def tracked_identity(raw):
            seen.append(raw)
            return real_identity(raw)

        try:
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory).resolve()
                (base / "one.bin").write_bytes(b"one")
                expected = {"one.bin": identity(b"one")}
                other = types.ModuleType("other_reader")
                other.__dict__.update(R.__dict__)
                A.identity = tracked_identity
                self.assertEqual(C.whole_tree(other, base, expected), {"one.bin": b"one"})
                self.assertEqual(C.whole_tree(R, base, expected), {"one.bin": b"one"})
                self.assertEqual(seen, [b"one", b"one"])
        finally:
            C.clear()

    def test_local_report_encoding_original_bytes(self):
        old = function_text(SOURCES["batch_before"], "_run_source")
        new = function_text(SOURCES["batch_after"], "_run_source")
        before = ('        R.write_new(output / "REPORT.json", R.encode(value))\n'
                  '        saved, fact = R.complete(output / "REPORT.json")\n'
                  '        require(saved == R.encode(value) and R.same(R.decode(saved), value),')
        after = ('        encoded = R.encode(value)\n'
                 '        R.write_new(output / "REPORT.json", encoded)\n'
                 '        saved, fact = R.complete(output / "REPORT.json")\n'
                 '        require(saved == encoded and R.same(R.decode(saved), value),')
        self.assertEqual(old.count(before), 1)
        self.assertEqual(new.count(after), 1)
        self.assertEqual(old.replace(before, after), new)
        values = [None, True, 1, -0.0, 0.0, 9007199254740993,
                  {"unicode": "层🙂", "list": [1, 1.0, False], "integer": 2**80}]
        for value in values:
            first = R.encode(value)
            second = R.encode(value)
            self.assertEqual(first, second)
            self.assertEqual(first, (json.dumps(value, indent=2, sort_keys=True,
                                                allow_nan=False) + "\n").encode("utf-8"))
        self.assertNotEqual(R.encode(-0.0), R.encode(0.0))
        with self.assertRaises(ValueError):
            R.encode(float("nan"))

    def test_complete_batch_function_preservation(self):
        before, after = SOURCES["batch_before"], SOURCES["batch_after"]
        old_tree, new_tree = ast.parse(before), ast.parse(after)
        old = {n.name: function_text(before, n.name) for n in old_tree.body
               if isinstance(n, ast.FunctionDef)}
        new = {n.name: function_text(after, n.name) for n in new_tree.body
               if isinstance(n, ast.FunctionDef)}
        changed = {"bind", "_run_source", "parse_reuse_policy", "parser_scope"}
        self.assertEqual(set(old), set(new))
        self.assertEqual(len(old), 20)
        for name in old.keys() - changed:
            self.assertEqual(old[name], new[name], name)
        self.assertEqual(old["bind"].replace("    add(POOL_REUSE)\n",
                                            "    add(POOL_REUSE)\n    add(LOCAL_COMPUTATIONS)\n"),
                         new["bind"])
        for name in ("deadline", "checked_read", "_read_source", "calculate",
                     "run_source", "read_source", "main", "stage_arguments"):
            self.assertEqual(old[name], new[name], "unchanged original gate " + name)
        self.assertIn("compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0)",
                      new["bind"])
        scope = new["parser_scope"]
        self.assertEqual(scope.count("A.module = scoped_module"), 1)
        self.assertEqual(scope.count("A.module = original_module"), 1)
        self.assertEqual(scope.count("A.whole_tree = installed_whole_tree"), 1)
        self.assertEqual(scope.count("A.whole_tree = original_whole_tree"), 1)
        markers = ["A.module = original_module", "A.whole_tree = original_whole_tree",
                   "local_cache.clear()", "pool_cache.clear()", "lexical_cache.clear()",
                   "unit_cache.clear()", "restore_units()"]
        tail = scope[scope.index("    finally:\n        try:\n            A.module = original_module"):]
        positions = [tail.index(marker) for marker in markers]
        self.assertEqual(positions, sorted(positions))


def main(argv=None):
    global INPUT, ROOT, INPUT_PATH, INPUT_SHA256, SOURCES, J, R
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--optimization-probe", type=int, choices=(0, 1, 2))
    args = parser.parse_args(argv)
    need(sys.version_info[:2] == (3, 12) and sys.implementation.name == "cpython"
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "finite tests require CPython3.12 -I -S -B")
    need(sys.flags.optimize == (args.optimization_probe or 0),
         "explicit optimization probe only")
    ROOT = Path(args.repository).resolve(strict=True)
    INPUT_PATH = Path(args.input).resolve(strict=True)
    INPUT_SHA256 = args.input_sha256
    raw = INPUT_PATH.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == INPUT_SHA256, "complete finite test input SHA")
    INPUT = json.loads(raw)
    need(INPUT["schema"] == "heptatorch.fixed-source-local-computations-finite-tests.v1",
         "fixed finite test schema")
    need(INPUT["methods"] == list(METHODS), "exact twenty finite methods")
    need((ROOT / INPUT["program"]["path"]).resolve(strict=True) == Path(__file__).resolve(),
         "fixed executing finite test file")
    read_pin(INPUT["program"])
    SOURCES = {name: read_pin(pin) for name, pin in INPUT["authorities"].items()}
    for name, body in SOURCES.items():
        compile(body, str(ROOT / INPUT["authorities"][name]["path"]),
                "exec", dont_inherit=True, optimize=0)
    J = load_definition_module(SOURCES["helper"],
                               ROOT / INPUT["authorities"]["helper"]["path"],
                               "finite_local_computations", ANNOTATIONS)
    R = load_definition_module(SOURCES["recovery"],
                               ROOT / INPUT["authorities"]["recovery"]["path"],
                               "finite_original_recovery")
    methods = (["test_optimization_probe"] if args.optimization_probe is not None
               else list(METHODS))
    suite = unittest.TestSuite(LocalComputationTests(name) for name in methods)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    complete = (result.wasSuccessful() and result.testsRun == len(methods)
                and not result.skipped and not result.expectedFailures
                and not result.unexpectedSuccesses)
    print(json.dumps({"schema": "heptatorch.local-computations-finite-result.v1",
                      "status": "PASS" if complete else "FAIL",
                      "optimization_probe": args.optimization_probe,
                      "executed_methods": methods, "tests_run": result.testsRun,
                      "expected_tests": len(methods), "failures": len(result.failures),
                      "errors": len(result.errors), "skipped": len(result.skipped),
                      "expected_failures": len(result.expectedFailures),
                      "unexpected_successes": len(result.unexpectedSuccesses),
                      "optimization_children": 3 if args.optimization_probe is None else 0,
                      "SOURCE_or_native_executed": False,
                      "actual_600_second_fit": False}, sort_keys=True))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
