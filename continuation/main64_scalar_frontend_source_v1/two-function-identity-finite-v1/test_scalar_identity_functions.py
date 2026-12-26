#!/usr/bin/env python3
"""Finite SOURCE tests for two fixed pure identity-reuse functions only.

The complete pinned modules are read as data. Only the reviewed function
definitions and the real fixed builder's parser/constants are made callable.
No producer, physical read gate, main/run/read entry, HIA tool, client import,
network operation, original artifact or qualified native runtime is executed.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time
import types
import unittest

METHODS = (
    "test_01_complete_literal_inverses_and_selected_scope",
    "test_02_input_values_real_C2_C3_C4_and_canonical_bytes",
    "test_03_input_values_sorted_basename_collision_and_empty",
    "test_04_input_values_fresh_calls_changed_bytes_and_no_mutation",
    "test_05_input_values_exception_frontiers",
    "test_06_complete_callers_real_parser_values_and_identity_count",
    "test_07_complete_callers_zero_match_and_empty_targets",
    "test_08_complete_callers_per_caller_and_unit_scope",
    "test_09_complete_callers_signature_precedes_first_identity",
    "test_10_complete_callers_ABI_failure_follows_identity",
    "test_11_complete_callers_fresh_rows_and_independent_calls",
    "test_12_complete_callers_late_failure_preserves_access_order",
)
IDENTITY_KEYS = ("blob_sha", "bytes", "sha256")
FORBIDDEN = {
    "main", "run", "read", "construct", "produce", "preserve", "bind",
    "read_file", "complete", "check_sources", "module", "source_file",
}
CONFIG = RAW = INPUT_IDENTITY = None

def need(ok, message):
    if not ok:
        raise ValueError("two-function identity finite: " + message)

def identity(raw):
    return {
        "blob_sha": hashlib.sha1(
            b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw,
            usedforsecurity=False).hexdigest(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }

def unique_object(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value

def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
        parse_constant=lambda value: (_ for _ in ()).throw(
            ValueError("non-finite JSON: " + value)))

def checked_file(repository, pin, maximum=1000000):
    name = pin["path"]
    need(type(name) is str, "source path is a string")
    relative = PurePosixPath(name)
    need(str(relative) == name and not relative.is_absolute()
         and "\\" not in name
         and all(p not in ("", ".", "..") for p in relative.parts),
         "canonical relative source path")
    path = repository / name
    need(repository in path.parents and path.resolve(strict=True) == path
         and all(not p.is_symlink() for p in (path, *path.parents)),
         "whole repository source without symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and type(pin["bytes"]) is int and 0 <= before.st_size <= maximum,
         "bounded single regular SOURCE")
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
              "st_size", "st_mtime_ns", "st_ctime_ns")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        need(all(getattr(opened, k) == getattr(before, k) for k in fields),
             "opened fixed source is the inspected file")
        chunks, count = [], 0
        while True:
            chunk = os.read(fd, min(65536, maximum + 1 - count))
            if not chunk:
                break
            chunks.append(chunk)
            count += len(chunk)
            need(count <= maximum, "whole source byte bound")
        final = os.fstat(fd)
    finally:
        os.close(fd)
    after = path.lstat()
    need(all(getattr(value, k) == getattr(before, k)
             for value in (final, after) for k in fields),
         "full source stable across independent physical read")
    raw = b"".join(chunks)
    need(len(raw) == before.st_size
         and identity(raw) == {k: pin[k] for k in IDENTITY_KEYS},
         "complete fixed source three identities")
    need(raw.decode("utf-8").encode("utf-8") == raw, "whole source UTF8")
    return raw

def definitions(text):
    tree = ast.parse(text)
    result = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            need(node.name not in result, "unique top-level function")
            result[node.name] = node
    return tree, result

def selected(role, names, constants=()):
    text = RAW[role].decode("utf-8")
    tree, functions = definitions(text)
    need(set(names) <= functions.keys(), "all selected real definitions present")
    chosen, found_constants = [], set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            need(not node.decorator_list and not node.type_params,
                 "reviewed selected definition has no decorators or type parameters")
            chosen.append(node)
        elif isinstance(node, ast.Assign):
            assigned = {n.id for target in node.targets for n in ast.walk(target)
                        if isinstance(n, ast.Name)}
            if assigned and assigned <= set(constants):
                need(not (assigned & found_constants), "unique selected constant")
                chosen.append(node)
                found_constants |= assigned
    need(found_constants == set(constants), "all fixed parser constants present")
    namespace = {"json": json, "hashlib": hashlib, "re": re}
    exec(compile(ast.Module(body=chosen, type_ignores=[]),
                 CONFIG["sources"][role]["path"], "exec",
                 dont_inherit=True, optimize=0), namespace)
    need(not (FORBIDDEN & namespace.keys()), "production entrypoints absent")
    return namespace

def function_text(raw, name):
    text = raw.decode("utf-8")
    _, functions = definitions(text)
    return ast.get_source_segment(text, functions[name])

def tiny_source(callers):
    """A real fixed-parser envelope; no claim of compiled HIA semantics."""
    names = [name for name, _ in callers]
    callees = sorted({target for _, targets in callers for target in targets})
    lines = [b"hia-asm.v1 hepta.hia.program.v8 finite_identity\n",
             ("exports(" + ",".join(names) + ")\n").encode("ascii")]
    for target in callees:
        lines.append(("fn " + target + "(x:f32) -> (f32) "
                      "effects(read,write) external()\n").encode("ascii"))
    for caller, targets in callers:
        lines.append(("fn " + caller + "(x:f32) -> (f32) "
                      "effects(write,read) entry(start)\n"
                      "block start(x:f32)\n").encode("ascii"))
        for ordinal, target in enumerate(targets):
            lines.append(("  v%d = call(x) "%ordinal
                          + '{"function":"' + target + '"}\n').encode("ascii"))
        lines.append(b"  return(x)\nend\n")
    return b"".join(lines)

class ScalarIdentityReuseFixtures(unittest.TestCase):
    maxDiff = 3000

    def setUp(self):
        self.R = selected("recovery", (
            "require", "identity", "unique_object", "decode", "encode", "same"))
        self.B = types.SimpleNamespace(**selected("builder", (
            "require", "signature", "parse_source"),
            ("LIMITS", "NAME", "HEADER", "CALL")))
        self.scalar = {
            side: selected("input_values_" + side, ("input_values",))
            for side in ("before", "after")
        }
        self.callers = {
            side: selected("complete_callers_" + side, ("identity", "complete_callers"))
            for side in ("before", "after")
        }

    def counter(self, real_identity):
        seen = []
        def counted(raw):
            self.assertIs(type(raw), bytes)
            seen.append(raw)
            fact = real_identity(raw)
            self.assertEqual(list(fact), list(IDENTITY_KEYS))
            return fact
        return counted, seen

    def input_call(self, side, values):
        counter, seen = self.counter(self.callers["before"]["identity"])
        result = self.scalar[side]["input_values"](values, counter)
        return result, seen

    def caller_call(self, side, units, targets):
        namespace = self.callers[side]
        original = namespace["identity"]
        counter, seen = self.counter(original)
        namespace["identity"] = counter
        try:
            value = namespace["complete_callers"](self.B, units, targets)
            return value, seen
        finally:
            namespace["identity"] = original

    def caller_error(self, side, units, targets):
        namespace = self.callers[side]
        original = namespace["identity"]
        counter, seen = self.counter(original)
        namespace["identity"] = counter
        try:
            try:
                namespace["complete_callers"](self.B, units, targets)
            except (KeyError, UnicodeDecodeError) as error:
                return error, seen
            self.fail("expected the original exact signature/ABI failure")
        finally:
            namespace["identity"] = original

    def units(self, calls=(("caller", ("callee_b", "callee_a", "callee_b")),),
              unit_name="tiny"):
        raw = tiny_source(calls)
        parsed = self.B.parse_source(raw, unit=True)
        return [({"name": unit_name}, raw, parsed)]

    def assert_full_callers(self, left, right):
        self.assertEqual(left, right)
        self.assertTrue(self.R["same"](left[0], right[0]))
        self.assertEqual(self.R["encode"](left[0]), self.R["encode"](right[0]))
        self.assertEqual(list(left[0]), list(right[0]))
        self.assertEqual(list(left[1]), list(right[1]))
        for target in left[0]:
            self.assertEqual(list(left[0][target]), list(right[0][target]))
        # This sorted-set projection is finite-only; the production logical
        # return is a dict of sets and is compared as such immediately above.
        projection = lambda result: {
            "callers": result[0],
            "logical": {name: sorted(callers) for name, callers in result[1].items()},
        }
        self.assertEqual(self.R["encode"](projection(left)),
                         self.R["encode"](projection(right)))

    def test_01_complete_literal_inverses_and_selected_scope(self):
        self.assertEqual(len(CONFIG["literal_operations"]), 2)
        for operation in CONFIG["literal_operations"]:
            before = RAW[operation["before_role"]]
            after = RAW[operation["after_role"]]
            old = operation["before"].encode("utf-8")
            new = operation["after"].encode("utf-8")
            self.assertEqual(before.count(old), 1)
            self.assertEqual(after.count(new), 1)
            self.assertEqual(before.replace(old, new, 1), after)
            self.assertEqual(after.replace(new, old, 1), before)
            name = operation["function"]
            self.assertEqual(function_text(before, name), operation["before"].rstrip("\n"))
            self.assertEqual(function_text(after, name), operation["after"].rstrip("\n"))
        for role, entries in CONFIG["reviewed_definitions"].items():
            for name, expected in entries.items():
                self.assertEqual(function_text(RAW[role], name), expected.rstrip("\n"))
        for namespace in [self.R, *self.scalar.values(), *self.callers.values()]:
            self.assertFalse(FORBIDDEN & namespace.keys())
        self.assertFalse(FORBIDDEN & vars(self.B).keys())
        self.assertEqual(self.B.CALL.pattern,
            rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}')
        self.assertEqual(self.B.CALL.flags, 0)

    def test_02_input_values_real_C2_C3_C4_and_canonical_bytes(self):
        authority = self.R["decode"](RAW["domain_authority"])
        self.assertEqual(list(CONFIG["domains"]), ["C2", "C3", "C4"])
        for domain in CONFIG["domains"]:
            with self.subTest(domain=domain):
                fixed = CONFIG["domains"][domain]
                self.assertEqual(fixed["source13"], authority["domains"][domain]["source13"])
                values = {name: RAW[role] for name, role in fixed["source_roles"].items()}
                self.assertEqual(len(values), 13)
                original = copy.deepcopy(values)
                expected = {
                    name.rsplit("/", 1)[-1]: {
                        "bytes": pin["bytes"], "sha256": pin["sha256"]}
                    for name, pin in sorted(fixed["source13"].items())
                }
                for name, raw in values.items():
                    self.assertEqual(self.R["identity"](raw), fixed["source13"][name])
                before, old_calls = self.input_call("before", values)
                after, new_calls = self.input_call("after", values)
                self.assertTrue(self.R["same"](before, expected))
                self.assertTrue(self.R["same"](after, expected))
                self.assertEqual(list(before), list(expected))
                self.assertEqual(list(after), list(expected))
                self.assertTrue(all(list(row) == ["bytes", "sha256"] for row in after.values()))
                encoded = self.R["encode"](after)
                self.assertEqual(self.R["encode"](before), encoded)
                self.assertEqual(encoded, RAW[fixed["client_inputs_role"]])
                self.assertEqual(self.R["identity"](encoded),
                    {k: authority["domains"][domain]["CLIENT_INPUTS"][k] for k in IDENTITY_KEYS})
                ordered = [raw for _, raw in sorted(values.items())]
                self.assertEqual(old_calls, [raw for raw in ordered for _ in range(2)])
                self.assertEqual(new_calls, ordered)
                self.assertEqual(len(old_calls), 26)
                self.assertEqual(len(new_calls), 13)
                self.assertEqual(values, original)

    def test_03_input_values_sorted_basename_collision_and_empty(self):
        values = {"z/shared.py": b"last\n", "a/shared.py": b"first\n",
                  "middle/other.py": b"other\n"}
        expected = {
            "shared.py": {k: self.callers["before"]["identity"](b"last\n")[k]
                          for k in ("bytes", "sha256")},
            "other.py": {k: self.callers["before"]["identity"](b"other\n")[k]
                         for k in ("bytes", "sha256")},
        }
        before, old_calls = self.input_call("before", values)
        after, new_calls = self.input_call("after", values)
        self.assertEqual(before, expected)
        self.assertEqual(after, expected)
        self.assertEqual(list(before), ["shared.py", "other.py"])
        self.assertEqual(list(after), ["shared.py", "other.py"])
        self.assertEqual(old_calls, [b"first\n"]*2 + [b"other\n"]*2 + [b"last\n"]*2)
        self.assertEqual(new_calls, [b"first\n", b"other\n", b"last\n"])
        for side in ("before", "after"):
            first, calls1 = self.input_call(side, {})
            second, calls2 = self.input_call(side, {})
            self.assertEqual(first, {})
            self.assertEqual(calls1 + calls2, [])
            self.assertIsNot(first, second)

    def test_04_input_values_fresh_calls_changed_bytes_and_no_mutation(self):
        values = {"b/same.py": b"same\n", "a/other.py": b"same\n"}
        original = copy.deepcopy(values)
        for side, count in (("before", 4), ("after", 2)):
            first, seen1 = self.input_call(side, values)
            second, seen2 = self.input_call(side, values)
            self.assertEqual(first, second)
            self.assertEqual(len(seen1), count)
            self.assertEqual(len(seen2), count)
            self.assertIsNot(first, second)
            self.assertIsNot(first["same.py"], first["other.py"])
            self.assertIsNot(first["same.py"], second["same.py"])
            first["same.py"]["sha256"] = "local mutation"
            self.assertNotEqual(first, second)
            changed = dict(values)
            changed["b/same.py"] += b"x"
            third, seen3 = self.input_call(side, changed)
            self.assertEqual(len(seen3), count)
            self.assertEqual(third["other.py"], second["other.py"])
            self.assertNotEqual(third["same.py"], second["same.py"])
            self.assertEqual(values, original)

    def test_05_input_values_exception_frontiers(self):
        # These narrow negative contexts compare the same original exception
        # frontier; successful equivalence remains fixed str paths/bytes only.
        for values, expected_type in (
                ({0: b"x"}, AttributeError),
                ({"a": b"x", 0: b"y"}, TypeError)):
            errors = []
            for side in ("before", "after"):
                counted, seen = self.counter(self.callers["before"]["identity"])
                with self.assertRaises(expected_type) as caught:
                    self.scalar[side]["input_values"](values, counted)
                self.assertEqual(seen, [])
                errors.append(caught.exception)
            self.assertIs(type(errors[0]), type(errors[1]))
            self.assertEqual(errors[0].args, errors[1].args)

    def test_06_complete_callers_real_parser_values_and_identity_count(self):
        units = self.units()
        original = copy.deepcopy(units)
        targets = ("callee_b", "absent", "callee_a", "callee_b")
        before, old_calls = self.caller_call("before", units, targets)
        after, new_calls = self.caller_call("after", units, targets)
        self.assert_full_callers(before, after)
        body = units[0][2]["definitions"]["caller"]
        fact = self.callers["before"]["identity"](body)
        row = lambda count: {
            "function": fact.copy(), "call_count": count,
            "typed_ABI": [["f32"], ["f32"], ["read", "write"]],
        }
        self.assertEqual(after[0], {
            "callee_b": {"tiny::caller": row(2)}, "absent": {},
            "callee_a": {"tiny::caller": row(1)},
        })
        self.assertEqual(after[1], {
            "callee_b": {"tiny::caller"}, "callee_a": {"tiny::caller"},
        })
        self.assertEqual(list(after[0]), ["callee_b", "absent", "callee_a"])
        self.assertEqual(list(after[1]), ["callee_b", "callee_a"])
        for rows in after[0].values():
            for actual in rows.values():
                self.assertEqual(list(actual), ["function", "call_count", "typed_ABI"])
                self.assertEqual(list(actual["function"]), list(IDENTITY_KEYS))
                self.assertIs(type(actual["typed_ABI"]), list)
                self.assertTrue(all(type(part) is list for part in actual["typed_ABI"]))
        self.assertEqual(old_calls, [body, body])
        self.assertEqual(new_calls, [body])
        self.assertEqual(units, original)

    def test_07_complete_callers_zero_match_and_empty_targets(self):
        for targets in ((), ("absent",)):
            units = self.units()
            del units[0][2]["signatures"]["caller"]
            original = copy.deepcopy(units)
            before, old_calls = self.caller_call("before", units, targets)
            after, new_calls = self.caller_call("after", units, targets)
            self.assert_full_callers(before, after)
            self.assertEqual(old_calls + new_calls, [])
            self.assertEqual(after[0], {target: {} for target in targets})
            self.assertEqual(after[1], {
                "callee_b": {"tiny::caller"}, "callee_a": {"tiny::caller"},
            })
            self.assertEqual(units, original)
        units = self.units((("silent", ()),))
        before, old_calls = self.caller_call("before", units, ("callee_a",))
        after, new_calls = self.caller_call("after", units, ("callee_a",))
        self.assert_full_callers(before, after)
        self.assertEqual(after, ({"callee_a": {}}, {}))
        self.assertEqual(old_calls + new_calls, [])

    def test_08_complete_callers_per_caller_and_unit_scope(self):
        calls = (("first", ("callee_a", "callee_b")),
                 ("second", ("callee_b", "callee_a", "callee_a")))
        units = self.units(calls, "unit_z") + self.units(calls, "unit_a")
        original = copy.deepcopy(units)
        before, old_calls = self.caller_call("before", units, ("callee_b", "callee_a"))
        after, new_calls = self.caller_call("after", units, ("callee_b", "callee_a"))
        self.assert_full_callers(before, after)
        bodies = [body for _, _, parsed in units for body in parsed["definitions"].values()]
        self.assertEqual(old_calls, [body for body in bodies for _ in range(2)])
        self.assertEqual(new_calls, bodies)
        self.assertEqual(len(new_calls), 4)
        for rows in after[0].values():
            self.assertEqual(list(rows), [
                "unit_z::first", "unit_z::second", "unit_a::first", "unit_a::second"])
        self.assertEqual(units, original)

    def test_09_complete_callers_signature_precedes_first_identity(self):
        units = self.units()
        del units[0][2]["signatures"]["caller"]
        original = copy.deepcopy(units)
        before, old_calls = self.caller_error("before", units, ("callee_a", "callee_b"))
        after, new_calls = self.caller_error("after", units, ("callee_a", "callee_b"))
        self.assertIs(type(before), KeyError)
        self.assertIs(type(after), KeyError)
        self.assertEqual(before.args, ("caller",))
        self.assertEqual(after.args, before.args)
        self.assertEqual(old_calls + new_calls, [])
        self.assertEqual(units, original)

    def test_10_complete_callers_ABI_failure_follows_identity(self):
        for slot in (0, 1, 2):
            with self.subTest(slot=slot):
                units = self.units()
                parts = list(units[0][2]["signatures"]["caller"])
                parts[slot] = (b"\xff",)
                units[0][2]["signatures"]["caller"] = tuple(parts)
                original = copy.deepcopy(units)
                before, old_calls = self.caller_error("before", units, ("callee_b", "callee_a"))
                after, new_calls = self.caller_error("after", units, ("callee_b", "callee_a"))
                self.assertIs(type(before), UnicodeDecodeError)
                self.assertIs(type(after), UnicodeDecodeError)
                self.assertEqual(before.args, after.args)
                self.assertEqual(str(before), str(after))
                self.assertEqual(before.encoding, "ascii")
                body = units[0][2]["definitions"]["caller"]
                self.assertEqual(old_calls, [body])
                self.assertEqual(new_calls, [body])
                self.assertEqual(units, original)

    def test_11_complete_callers_fresh_rows_and_independent_calls(self):
        units = self.units()
        original = copy.deepcopy(units)
        for side, count in (("before", 2), ("after", 1)):
            first, seen1 = self.caller_call(side, units, ("callee_b", "callee_a"))
            second, seen2 = self.caller_call(side, units, ("callee_b", "callee_a"))
            self.assert_full_callers(first, second)
            left = first[0]["callee_b"]["tiny::caller"]
            right = first[0]["callee_a"]["tiny::caller"]
            separate = second[0]["callee_b"]["tiny::caller"]
            self.assertIsNot(left["function"], right["function"])
            self.assertIsNot(left["function"], separate["function"])
            self.assertIsNot(left["typed_ABI"], right["typed_ABI"])
            for slot in range(3):
                self.assertIsNot(left["typed_ABI"][slot], right["typed_ABI"][slot])
            saved_right, saved_separate = copy.deepcopy(right), copy.deepcopy(separate)
            left["function"]["sha256"] = "only this finite row"
            left["typed_ABI"][0].append("local change")
            self.assertEqual(right, saved_right)
            self.assertEqual(separate, saved_separate)
            third, seen3 = self.caller_call(side, units, ("callee_b", "callee_a"))
            self.assert_full_callers(second, third)
            self.assertEqual([len(seen1), len(seen2), len(seen3)], [count]*3)
            self.assertEqual(units, original)

    def test_12_complete_callers_late_failure_preserves_access_order(self):
        units = self.units((
            ("first", ("callee_a", "callee_b")),
            ("later", ("callee_b", "callee_a"))))
        del units[0][2]["signatures"]["later"]
        original = copy.deepcopy(units)
        before, old_calls = self.caller_error("before", units, ("callee_a", "callee_b"))
        after, new_calls = self.caller_error("after", units, ("callee_a", "callee_b"))
        self.assertIs(type(before), KeyError)
        self.assertIs(type(after), KeyError)
        self.assertEqual(before.args, ("later",))
        self.assertEqual(after.args, before.args)
        first_body = units[0][2]["definitions"]["first"]
        later_body = units[0][2]["definitions"]["later"]
        self.assertEqual(old_calls, [first_body, first_body])
        self.assertEqual(new_calls, [first_body])
        self.assertNotIn(later_body, old_calls + new_calls)
        self.assertEqual(units, original)

def main():
    global CONFIG, RAW, INPUT_IDENTITY
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.flags.optimize == 0
         and sys.dont_write_bytecode, "CPython3.12 Linux -I -S -B without optimization")
    repository = Path(args.repository).resolve(strict=True)
    # The invocation's complete input pin is embedded by its fixed roster/workflow.
    input_relative = PurePosixPath(args.input)
    need(str(input_relative) == args.input and not input_relative.is_absolute()
         and "\\" not in args.input
         and all(part not in ("", ".", "..") for part in input_relative.parts),
         "canonical relative finite input")
    input_path = repository / args.input
    need(repository in input_path.parents and input_path.resolve(strict=True) == input_path
         and all(not p.is_symlink() for p in (input_path, *input_path.parents)),
         "fixed input path without symlinks")
    before = input_path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 < before.st_size <= 65536, "bounded ordinary finite input")
    raw = input_path.read_bytes()
    after = input_path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields)
         and len(raw) == before.st_size, "complete stable finite input")
    INPUT_IDENTITY = identity(raw)
    need(INPUT_IDENTITY["sha256"] == args.input_sha256, "full finite input SHA256")
    CONFIG = decode(raw)
    need(CONFIG["schema"] == "heptatorch.scalar-source.two-function-identity-reuse.finite-input.v1"
         and CONFIG["methods"] == list(METHODS), "fixed SOURCE finite domain")
    pins = dict(CONFIG["sources"])
    pins["test"] = CONFIG["test"]
    need(len({p["path"] for p in pins.values()}) == len(pins), "unique complete source paths")
    RAW = {role: checked_file(repository, pin) for role, pin in pins.items()}
    need(Path(__file__).resolve(strict=True) == repository / CONFIG["test"]["path"],
         "actual fixed test source")
    need(unittest.defaultTestLoader.getTestCaseNames(ScalarIdentityReuseFixtures) == list(METHODS),
         "exact twelve methods with no hidden population")
    started = time.monotonic()
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(ScalarIdentityReuseFixtures))
    complete = (result.testsRun == 12 and result.wasSuccessful()
                and not result.skipped and not result.expectedFailures
                and not result.unexpectedSuccesses)
    report = dict(
        schema="heptatorch.scalar-source.two-function-identity-reuse.finite-result.v1",
        status="PASS" if complete else "FAIL", tests_run=result.testsRun,
        expected_methods=list(METHODS), failures=len(result.failures),
        errors=len(result.errors), skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures),
        unexpected_successes=len(result.unexpectedSuccesses),
        source_files_verified=len(pins),
        full_source_bytes=sum(p["bytes"] for p in pins.values()),
        input_identity=INPUT_IDENTITY, elapsed_seconds=time.monotonic() - started,
        actual_Python=dict(implementation=sys.implementation.name,
            version=list(sys.version_info[:3]), isolated=sys.flags.isolated,
            no_site=sys.flags.no_site, optimize=sys.flags.optimize),
        complete_source_module_imports=0, selected_pure_definitions_only=True,
        real_fixed_builder_parser_used=True, production_entrypoints_executed=False,
        HIA_or_native_executed=False, client_modules_imported=False,
        actual_network_or_archive_accessed=False,
        native_or_numerical_qualification=False,
        performance_or_600_second_completion_claimed=False,
    )
    encoded = (json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False)
               + "\n").encode("utf-8")
    need(len(encoded) <= 2*1024**2, "complete finite result within original report bound")
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()
    return 0 if complete else 1

if __name__ == "__main__":
    raise SystemExit(main())
