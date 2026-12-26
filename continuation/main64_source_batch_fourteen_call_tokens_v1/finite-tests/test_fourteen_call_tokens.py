#!/usr/bin/env python3
"""Twelve tiny pure-computation tests; never run SOURCE or native entry points."""
import __future__
import argparse
import ast
import builtins
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types
import unittest

INPUT_SCHEMA = "heptatorch.fourteen-call-token.finite-input.v1"
RESULT_SCHEMA = "heptatorch.fourteen-call-token.finite-result.v1"
STATE = {}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                     + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "duplicate JSON key")
        out[k] = v
    return out

def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(
                          ValueError("nonfinite JSON")))

def full_read(path, pin=None):
    need(not path.is_symlink() and path.is_file(), "regular finite SOURCE input")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and all(getattr(before, x) == getattr(after, x) for x in fields),
         "whole finite input remained fixed")
    if pin is not None:
        need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
             "complete finite source three identities")
    return raw

def function_code(raw, filename, name, flags=0, optimize=0):
    code = compile(raw, filename, "exec", flags=flags,
                   dont_inherit=True, optimize=optimize)
    found = [x for x in code.co_consts
             if isinstance(x, types.CodeType) and x.co_name == name]
    need(len(found) == 1, "one fixed function")
    return found[0]

def cell(value):
    def capture():
        return value
    return capture.__closure__[0]

class CountingPattern:
    """Private tiny probe, never accepted by the production pattern guard."""
    def __init__(self, pattern, events=None, failures=0):
        self.pattern = pattern
        self.events = events if events is not None else []
        self.failures = failures
    def findall(self, body):
        self.events.append(("findall", body))
        if self.failures:
            self.failures -= 1
            raise ValueError("one tiny scanner failure")
        return self.pattern.findall(body)

class TinyFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.I, cls.raws, cls.root = STATE["input"], STATE["raws"], STATE["root"]
        hpin = cls.I["sources"]["helper"]
        H = types.ModuleType("finite_fixed_fourteen_tokens")
        H.__file__ = str(cls.root / hpin["path"])
        # Only the new small helper definitions execute. Original SOURCE modules
        # are compiled to code objects, never exec'd or run.
        exec(compile(cls.raws["helper"], H.__file__, "exec",
                     flags=0, dont_inherit=True, optimize=0), H.__dict__)
        cls.H = H
        cls.before_path = str(cls.root / cls.I["sources"]["before"]["path"])
        cls.after_path = str(cls.root / cls.I["sources"]["after"]["path"])
        cls.after_code = function_code(cls.raws["after"], cls.after_path, "verify_hia")
        cls.caller_code = next(c for c in cls.after_code.co_consts
                              if isinstance(c, types.CodeType) and c.co_name == "callers")
        cls.regex = re.compile(H.CALL_PATTERN)
        cls.body_a = b'prefix {"function":"a"} {"function":"b"} {"function":"a"} suffix'
        cls.body_b = b'prefix {"function":"b"} suffix'

    def callers(self, pattern=None, charge=0, cache=None):
        pattern = self.regex if pattern is None else pattern
        B = types.ModuleType("tiny_call_pattern")
        B.CALL = pattern
        values = {"B": B, "_call_charge": charge,
                  "_call_tokens": {} if cache is None else cache,
                  "_fixed_call_pattern": pattern}
        self.assertEqual(set(self.caller_code.co_freevars), set(values))
        cells = {k: cell(v) for k, v in values.items()}
        fn = types.FunctionType(self.caller_code,
                                {"__builtins__": builtins.__dict__}, "callers",
                                None, tuple(cells[k] for k in self.caller_code.co_freevars))
        return fn, B, cells

    def module_and_scope(self, flags=0):
        F = types.ModuleType("finite_original_fourteen")
        F.__file__ = self.before_path
        F.__dict__["__builtins__"] = builtins.__dict__
        code = function_code(self.raws["before"], self.before_path,
                             "verify_hia", flags=flags, optimize=sys.flags.optimize)
        F.verify_hia = types.FunctionType(code, F.__dict__, "verify_hia")
        F.verify_hia.__module__ = F.__name__
        scope = self.H.ScopedFourteenTokens(
            self.raws["before"], self.raws["after"], self.before_path, self.after_path)
        return F, scope

    def test_01_complete_source_forward_inverse_and_unchanged_tail(self):
        before, after = self.raws["before"].decode(), self.raws["after"].decode()
        current = before
        for op in self.I["function_operations"]:
            self.assertEqual(current.count(op["before"]), 1)
            current = current.replace(op["before"], op["after"], 1)
        self.assertEqual(current, after)
        for op in reversed(self.I["function_operations"]):
            self.assertEqual(current.count(op["after"]), 1)
            current = current.replace(op["after"], op["before"], 1)
        self.assertEqual(current, before)
        suffix = "    for name in set(T.ALL_KINDS) | set(T.OPTIN5_KINDS):"
        self.assertEqual(before.split(suffix, 1)[1], after.split(suffix, 1)[1])
        self.assertEqual(self.H.BEFORE, self.I["sources"]["before"])
        self.assertEqual(self.H.AFTER, self.I["sources"]["after"])

    def test_02_lazy_first_success_and_encode_order(self):
        events = []
        pattern = CountingPattern(self.regex, events)
        fn, B, cells = self.callers(pattern)
        body = self.body_a
        class Target:
            def encode(self):
                events.append(("encode", b"a"))
                return b"a"
        parsed = {"definitions": {"name": body}}
        self.assertEqual(events, [])
        self.assertEqual(fn(parsed, Target()), ["name"])
        self.assertEqual(events, [("encode", b"a"), ("findall", body)])
        self.assertEqual(fn(parsed, Target()), ["name"])
        self.assertEqual(events[-1], ("encode", b"a"))
        self.assertEqual(sum(x[0] == "findall" for x in events), 1)
        self.assertEqual(cells["_call_tokens"].cell_contents[body], (b"a", b"b", b"a"))

    def test_03_full_body_keys_alias_names_and_duplicate_tokens(self):
        pattern = CountingPattern(self.regex)
        fn, B, cells = self.callers(pattern)
        parsed = {"definitions": {"z": self.body_a, "a": self.body_a,
                                  "different": self.body_b}}
        self.assertEqual(fn(parsed, "a"), ["a", "z"])
        self.assertEqual(fn(parsed, "b"), ["a", "different", "z"])
        self.assertEqual(len(pattern.events), 2)
        self.assertEqual(len(cells["_call_tokens"].cell_contents), 2)
        changed = {"definitions": {"z": self.body_b + b' {"function":"c"}'}}
        self.assertEqual(fn(changed, "c"), ["z"])
        self.assertEqual(len(pattern.events), 3)

    def test_04_failures_are_not_cached_and_encode_precedes_scan(self):
        pattern = CountingPattern(self.regex, failures=1)
        fn, B, cells = self.callers(pattern)
        parsed = {"definitions": {"x": self.body_a}}
        with self.assertRaisesRegex(ValueError, "scanner failure"):
            fn(parsed, "a")
        self.assertEqual(cells["_call_tokens"].cell_contents, {})
        self.assertEqual(cells["_call_charge"].cell_contents, 0)
        self.assertEqual(fn(parsed, "a"), ["x"])
        self.assertEqual(len(pattern.events), 2)
        class BadTarget:
            def encode(self):
                raise RuntimeError("encode first")
        with self.assertRaisesRegex(RuntimeError, "encode first"):
            fn(parsed, BadTarget())
        self.assertEqual(len(pattern.events), 2)

    def test_05_three_domain_short_circuit_and_sorted_names(self):
        pattern = CountingPattern(self.regex)
        fn, B, cells = self.callers(pattern)
        historical = {"definitions": {"x": self.body_a}}
        old = {"definitions": {"different": self.body_a}}
        class NeverRead:
            def items(self):
                raise AssertionError("third domain must remain unvisited")
        new = {"definitions": NeverRead()}
        self.assertFalse(fn(historical, "a") == fn(old, "a") == fn(new, "a"))
        self.assertEqual(len(pattern.events), 1)
        equal = {"definitions": {"z": self.body_a, "a": self.body_b}}
        self.assertEqual(fn(equal, "b"), ["a", "z"])

    def test_06_fresh_local_cache_for_each_verifier_invocation(self):
        pattern = CountingPattern(self.regex)
        one, B1, state1 = self.callers(pattern)
        two, B2, state2 = self.callers(pattern)
        parsed = {"definitions": {"x": self.body_a}}
        self.assertEqual(one(parsed, "a"), ["x"])
        self.assertEqual(one(parsed, "a"), ["x"])
        self.assertEqual(two(parsed, "a"), ["x"])
        self.assertEqual(len(pattern.events), 2)
        self.assertIsNot(state1["_call_tokens"].cell_contents,
                         state2["_call_tokens"].cell_contents)
        tree = ast.parse(self.raws["after"])
        verify = next(n for n in tree.body
                      if isinstance(n, ast.FunctionDef) and n.name == "verify_hia")
        assigns = [n for n in verify.body if isinstance(n, ast.Assign)
                   and any(isinstance(x, ast.Name) and x.id == "_call_tokens"
                           for x in n.targets)]
        self.assertEqual(len(assigns), 1)
        self.assertIsInstance(assigns[0].value, ast.Dict)
        self.assertEqual(assigns[0].value.keys, [])

    def test_07_charged_byte_boundary_and_budget_fallback(self):
        charged = len(self.body_a) + sum(map(len, self.regex.findall(self.body_a)))
        pattern = CountingPattern(self.regex)
        # Tiny private closure precharge, never a production input or bypass.
        fn, B, cells = self.callers(
            pattern, charge=self.H.MAX_LOCAL_CHARGED_BYTES - charged)
        self.assertEqual(fn({"definitions": {"x": self.body_a}}, "a"), ["x"])
        self.assertEqual(cells["_call_charge"].cell_contents,
                         self.H.MAX_LOCAL_CHARGED_BYTES)
        self.assertIn(self.body_a, cells["_call_tokens"].cell_contents)
        other = {"definitions": {"y": self.body_b}}
        self.assertEqual(fn(other, "b"), ["y"])
        self.assertEqual(fn(other, "b"), ["y"])
        self.assertNotIn(self.body_b, cells["_call_tokens"].cell_contents)
        self.assertEqual(len(pattern.events), 3)

    def test_08_changed_pattern_and_nonbytes_use_original_path(self):
        fn, B, cells = self.callers()
        self.assertEqual(fn({"definitions": {"x": bytearray(self.body_a)}}, "a"), ["x"])
        self.assertEqual(cells["_call_tokens"].cell_contents, {})
        self.assertEqual(fn({"definitions": {"x": self.body_a}}, "a"), ["x"])
        changed = CountingPattern(re.compile(rb"never_match_this"))
        B.CALL = changed
        self.assertEqual(fn({"definitions": {"x": self.body_a}}, "a"), [])
        self.assertEqual(len(changed.events), 1)
        self.assertEqual(cells["_call_tokens"].cell_contents[self.body_a],
                         (b"a", b"b", b"a"))
        B.CALL = self.regex
        with self.assertRaises(TypeError):
            fn({"definitions": {"x": object()}}, "a")

    def test_09_exact_future_flags_globals_and_candidate_filename(self):
        for flags in (0, __future__.annotations.compiler_flag):
            F, scope = self.module_and_scope(flags)
            old = F.verify_hia
            try:
                self.assertTrue(scope.attach(F))
                self.assertIs(scope.derived.__globals__, F.__dict__)
                self.assertEqual(scope.future_flags, flags)
                self.assertEqual(scope.optimize, sys.flags.optimize)
                self.assertEqual(scope.after_code.co_filename, self.after_path)
                self.assertEqual(scope.before_code.co_filename, self.before_path)
                self.assertTrue(self.H.same_code(old.__code__, scope.before_code))
                self.assertEqual(scope.after_code.co_flags & self.H._FUTURE_MASK, flags)
            finally:
                scope.clear()
            self.assertIs(F.verify_hia, old)

    def test_10_context_admission_and_original_fallback(self):
        real = types.ModuleType("builder")
        real.CALL = self.regex
        self.assertTrue(self.H._fixed_pattern(real))
        real.CALL = CountingPattern(self.regex)
        self.assertFalse(self.H._fixed_pattern(real))
        real.CALL = re.compile(self.H.CALL_PATTERN, re.I)
        self.assertFalse(self.H._fixed_pattern(real))
        self.assertFalse(self.H._fixed_pattern(types.SimpleNamespace(CALL=self.regex)))
        F, scope = self.module_and_scope()
        F.verify_hia.__defaults__ = (None,)
        self.assertFalse(scope.attach(F))
        scope.clear()
        F, scope = self.module_and_scope()
        old = F.verify_hia
        self.assertTrue(scope.attach(F))
        code = old.__code__
        def fallback(*args):
            return "tiny-original-fallback"
        try:
            # Unsupported original-code change: only this tiny stub executes.
            old.__code__ = fallback.__code__
            self.assertEqual(F.verify_hia(*([None] * 13)), "tiny-original-fallback")
        finally:
            old.__code__ = code
            scope.clear()

    def test_11_exception_cleanup_foreign_replacement_and_escaped_wrapper(self):
        F, scope = self.module_and_scope()
        old = F.verify_hia
        self.assertTrue(scope.attach(F))
        escaped = F.verify_hia
        try:
            raise RuntimeError("tiny-scope-exception")
        except RuntimeError:
            pass
        finally:
            scope.clear()
        self.assertIs(F.verify_hia, old)
        self.assertFalse(scope.active)
        self.assertTrue(scope.closed)
        code = old.__code__
        def fallback(*args):
            return "inactive-original"
        try:
            old.__code__ = fallback.__code__
            self.assertEqual(escaped(*([None] * 13)), "inactive-original")
        finally:
            old.__code__ = code
        F, scope = self.module_and_scope()
        self.assertTrue(scope.attach(F))
        foreign = lambda *args: "foreign"
        F.verify_hia = foreign
        scope.clear()
        self.assertIs(F.verify_hia, foreign)

    def test_12_complete_batch_inverse_union_and_unchanged_gates(self):
        before, after = self.raws["batch_before"].decode(), self.raws["batch_after"].decode()
        current = before
        for op in self.I["batch_operations"]:
            self.assertEqual(current.count(op["before"]), 1)
            current = current.replace(op["before"], op["after"], 1)
        self.assertEqual(current, after)
        for op in reversed(self.I["batch_operations"]):
            self.assertEqual(current.count(op["after"]), 1)
            current = current.replace(op["after"], op["before"], 1)
        self.assertEqual(current, before)
        def bodies(text):
            return {n.name: ast.get_source_segment(text, n)
                    for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
        a, b = bodies(before), bodies(after)
        self.assertEqual({n for n in a if a[n] != b[n]},
                         {"bind", "parse_reuse_policy", "parser_scope"})
        self.assertEqual(set(b) - set(a), {"fourteen_call_token_scope"})
        for name in ("_run_source", "_read_source", "checked_read", "deadline",
                     "scope_paths", "stage_arguments", "source_union_header_scope", "main"):
            self.assertEqual(a[name], b[name])
        old, new = decode(self.raws["batch_input_before"]), decode(self.raws["batch_input_after"])
        expected = {p["path"]: p for p in old["files"]
                    if p["path"] != old["program"]["path"]}
        for key in ("batch_after", "helper", "after"):
            pin = self.I["sources"][key]
            self.assertNotIn(pin["path"], expected)
            expected[pin["path"]] = pin
        self.assertEqual(new["files"], [expected[k] for k in sorted(expected)])
        self.assertEqual(new["program"], self.I["sources"]["batch_after"])
        self.assertEqual(new["file_count"], len(expected))
        self.assertEqual(new["python_count"], sum(k.endswith(".py") for k in expected))
        self.assertEqual(new["full_file_bytes"], sum(p["bytes"] for p in expected.values()))
        for key in ("stage_rows", "base_conv", "original14_limits",
                    "process_seconds", "profile", "schema", "qualification"):
            self.assertEqual(old[key], new[key])
        self.assertEqual(new["process_seconds"], 600)
        self.assertEqual(len(new["stage_rows"]), 9)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repository", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--input-sha256", required=True)
    args = ap.parse_args(argv)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.flags.optimize == 0, "actual assertion-enabled CPython3.12 -I -S -B")
    root = Path(args.repository).resolve(strict=True)
    path = Path(args.input).resolve(strict=True)
    need(root in path.parents, "finite input under fixed repository")
    raw = full_read(path)
    need(identity(raw)["sha256"] == args.input_sha256, "complete finite input SHA")
    I = decode(raw)
    need(I["schema"] == INPUT_SCHEMA and I["expected_tests"] == 12,
         "fixed tiny SOURCE-only test domain")
    raws = {}
    for key, pin in I["sources"].items():
        rel = Path(pin["path"])
        need(not rel.is_absolute() and ".." not in rel.parts, "fixed relative input")
        p = root / rel
        body = full_read(p, pin)
        if pin["path"].endswith(".py"):
            compile(body, str(p), "exec", flags=0, dont_inherit=True, optimize=0)
        raws[key] = body
    full_read(Path(__file__).resolve(strict=True), I["program"])
    names = sorted(unittest.defaultTestLoader.getTestCaseNames(TinyFixtures))
    need(names == I["test_names"] and len(names) == 12, "exact twelve finite methods")
    STATE.update(input=I, raws=raws, root=root)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TinyFixtures)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
    ok = (result.wasSuccessful() and result.testsRun == 12
          and not result.skipped and not result.expectedFailures
          and not result.unexpectedSuccesses)
    report = {
        "schema": RESULT_SCHEMA, "status": "PASS" if ok else "FAIL",
        "tests_run": result.testsRun, "expected_tests": 12, "test_names": names,
        "failures": len(result.failures), "errors": len(result.errors),
        "skipped": len(result.skipped), "expected_failures": len(result.expectedFailures),
        "unexpected_successes": len(result.unexpectedSuccesses),
        "input_identity": identity(raw), "source_files_verified": len(I["sources"]) + 1,
        "full_source_bytes": sum(p["bytes"] for p in I["sources"].values()) + I["program"]["bytes"],
        "source_entry_executed": False, "native_executed": False,
        "qualification_claimed": False}
    print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
