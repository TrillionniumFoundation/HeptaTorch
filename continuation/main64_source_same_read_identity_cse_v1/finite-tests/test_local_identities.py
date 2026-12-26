#!/usr/bin/env python3
"""Eight bounded SOURCE fixtures for local identity CSE; no production entry."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import types
import unittest

PREFIX = "continuation/main64_source_same_read_identity_cse_v1"
INPUT_PATH = PREFIX + "/finite-tests/input.json"
METHODS = (
    "test_complete_source_inverse_and_unchanged_gates",
    "test_bind_same_complete_fact_and_fresh_reads",
    "test_bind_failure_and_physical_guards",
    "test_caller_values_counts_and_canonical_bytes",
    "test_caller_exception_order_and_fresh_containers",
    "test_scope_exact_original_code_globals_and_cleanup",
    "test_scope_rejects_mismatched_admission_and_respects_other_writer",
    "test_scope_coverage_and_bind_timing",
)
STAT_KEYS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
             "st_mtime_ns", "st_ctime_ns")
CONTEXT = None


def require(ok, message):
    if not ok:
        raise ValueError("local-identities-finite: " + message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    value = {}
    for key, item in pairs:
        require(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def source_read(root, pin):
    require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
            "complete four-field SOURCE pin")
    relative = pin["path"]
    require(type(relative) is str and relative and "\\" not in relative
            and not PurePosixPath(relative).is_absolute()
            and str(PurePosixPath(relative)) == relative
            and all(part not in ("", ".", "..") for part in relative.split("/"))
            and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 1048576,
            "bounded normalized SOURCE path")
    path = root
    for part in relative.split("/"):
        path /= part
        require(not path.is_symlink(), "no SOURCE symlink")
    before_path = path.lstat()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and before.st_size == pin["bytes"]
                and all(getattr(before, k) == getattr(before_path, k) for k in STAT_KEYS),
                "stable single-link whole SOURCE")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(pin["bytes"] + 1)
        after = os.fstat(fd)
        final = path.lstat()
        require(all(getattr(before, k) == getattr(after, k) == getattr(final, k)
                    for k in STAT_KEYS), "SOURCE metadata unchanged through read")
    finally:
        os.close(fd)
    require(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "complete SOURCE three identities")
    raw.decode("utf-8", errors="strict")
    return raw


def function_regions(raw):
    text = raw.decode("utf-8")
    starts = list(re.finditer(r"^def ([A-Za-z_]\w*)\(", text, re.M))
    ending = re.search(r"^if __name__", text, re.M)
    return {match[1]: text[match.start():
            starts[index + 1].start() if index + 1 < len(starts)
            else ending.start() if ending else len(text)]
            for index, match in enumerate(starts)}


def definitions(raw, filename):
    complete = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    codes = {}
    for item in complete.co_consts:
        if type(item) is types.CodeType:
            require(item.co_name not in codes, "unique selected code name")
            codes[item.co_name] = item
    return codes


def selected_module(raw, filename, name, names, constants=()):
    module = types.ModuleType(name)
    namespace = module.__dict__
    namespace.update(__file__=filename, hashlib=hashlib, json=json, os=os,
                     Path=Path, PurePosixPath=PurePosixPath, re=re, stat=stat,
                     sys=sys, types=types)
    tree = ast.parse(raw, filename=filename)
    assignments = []
    for node in tree.body:
        if (type(node) is ast.Assign and len(node.targets) == 1
                and type(node.targets[0]) is ast.Name
                and node.targets[0].id in constants):
            assignments.append(node)
    require(len(assignments) == len(constants), "exact selected SOURCE constants")
    if assignments:
        # Only the requested constant assignments; no original imports or entry.
        unit = ast.Module(body=assignments, type_ignores=[])
        exec(compile(unit, filename, "exec", dont_inherit=True, optimize=0), namespace)
    codes = definitions(raw, filename)
    for function_name in names:
        require(function_name in codes and not codes[function_name].co_freevars,
                "selected top-level pure function has no closure")
        namespace[function_name] = types.FunctionType(
            codes[function_name], namespace, function_name)
    if "parse_source" in names:
        namespace["parse_source"].__defaults__ = (False,)
    if "complete" in names:
        namespace["complete"].__defaults__ = (None,)
    return module


def instrument_identity(module):
    original = module.identity
    calls = []
    def counted(raw):
        calls.append((len(raw), hashlib.sha256(raw).hexdigest()))
        return original(raw)
    module.identity = counted
    return calls, original


def captured_error(function, *args):
    try:
        function(*args)
    except Exception as error:
        return type(error), str(error)
    raise AssertionError("expected the original rejection")


class FiniteLocalIdentities(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = CONTEXT
        cls.root = CONTEXT["root"]
        cls.I = CONTEXT["input"]
        cls.raws = CONTEXT["raws"]
        cls.pins = CONTEXT["roles"]
        cls.D = decode(cls.raws[cls.pins["derivation"]["path"]])
        cls.helper = types.ModuleType("fixed_local_identity_fixture_helper")
        cls.helper.__file__ = str(cls.root / cls.pins["helper"]["path"])
        exec(compile(cls.body("helper"), cls.helper.__file__, "exec",
                     dont_inherit=True, optimize=0), cls.helper.__dict__)
        cls.builder = selected_module(
            cls.body("builder"), str(cls.root / cls.pins["builder"]["path"]),
            "fixed_tiny_source_parser", ("require", "signature", "parse_source"),
            ("LIMITS", "NAME", "HEADER", "CALL"))
        cls.json_utility = selected_module(
            cls.body("recovery_before"), str(cls.root / cls.pins["recovery_before"]["path"]),
            "fixed_json_only", ("require", "unique_object", "decode", "encode", "same"))

    @classmethod
    def body(cls, role):
        return cls.raws[cls.pins[role]["path"]]

    @classmethod
    def callers(cls, label, after=False, name="fixture"):
        role = label + ("_scope_after" if after else "_before")
        return selected_module(cls.body(role), str(cls.root / cls.pins[role]["path"]),
                               name, ("identity", "all_unit_callers"))

    @classmethod
    def units(cls):
        header = b"hia-asm.v1 hepta.hia.program.v8 tiny\nexports(caller)\n"
        externals = (b"fn target_a(x:F32) -> (F32) effects() external()\n"
                     b"fn target_b(x:F32) -> (F32) effects() external()\n"
                     b"fn unselected(x:F32) -> (F32) effects() external()\n")
        function = (b"fn caller(x:F32) -> (F32) effects() entry(entry)\n"
                    b"block entry(x:F32)\n"
                    b" a:F32 = call(x) {\"function\":\"target_a\"}\n"
                    b" b:F32 = call(x) {\"function\":\"target_b\"}\n"
                    b" c:F32 = call(x) {\"function\":\"target_a\"}\n"
                    b" d:F32 = call(x) {\"function\":\"unselected\"}\nend\n")
        raw = header + externals + function
        return [({"name": name}, raw, cls.builder.parse_source(raw, unit=True))
                for name in ("unit_a", "unit_b")]

    @classmethod
    def recovery(cls, raw, filename, name):
        return selected_module(
            raw, filename, name,
            ("require", "identity", "unique_object", "decode", "encode", "same",
             "physical", "complete", "relative", "bind"),
            ("SCHEMA", "ORIGIN", "COUNTS", "LIMITS", "STAT"))

    def recovery_fixture(self, directory):
        root = Path(directory).resolve(strict=True)
        program = root / "recover_source.py"
        program.write_bytes(self.body("recovery_before"))
        before = self.recovery(self.body("recovery_before"), str(program), "before_recovery")
        after = self.recovery(self.body("recovery_after"), str(program), "after_recovery")
        inp = {"schema": before.SCHEMA, "origin": before.ORIGIN,
               "counts": before.COUNTS, "limits": before.LIMITS,
               "program": {"path": program.name, **identity(program.read_bytes())}}
        path = root / "input.json"
        path.write_bytes(before.encode(inp))
        return root, program, path, inp, before, after

    def test_complete_source_inverse_and_unchanged_gates(self):
        for item in self.D["standalone_complete_candidates"]:
            before = self.body(item["label"] + "_before").decode("utf-8")
            after = self.body(item["label"] + "_after").decode("utf-8")
            parent = next(row for row in self.D["parent_sources"]
                          if row["pin"] == item["before"])
            self.assertEqual(parent["complete_source"], before)
            forward = before
            for region in item["complete_function_regions"]:
                self.assertEqual(forward.count(region["before"]), 1)
                forward = forward.replace(region["before"], region["after"])
            self.assertEqual(forward, after)
            reverse = after
            for region in reversed(item["complete_function_regions"]):
                self.assertEqual(reverse.count(region["after"]), 1)
                reverse = reverse.replace(region["after"], region["before"])
            self.assertEqual(reverse, before)
            changed = {region["name"] for region in item["complete_function_regions"]}
            old, new = function_regions(before.encode()), function_regions(after.encode())
            self.assertEqual(set(old), set(new))
            for name in old.keys() - changed:
                self.assertEqual(old[name], new[name], (item["label"], name))
        for item in self.D["scope_only_candidates"]:
            old = self.body(item["label"] + "_before").decode()
            new = self.body(item["label"] + "_scope_after").decode()
            self.assertEqual(old.count(item["whole_before_region"]), 1)
            self.assertEqual(old.replace(item["whole_before_region"], item["whole_after_region"]), new)
            self.assertEqual(new.replace(item["whole_after_region"], item["whole_before_region"]), old)
            self.assertEqual(len(new.encode()) - len(old.encode()), 54)
            a, b = function_regions(old.encode()), function_regions(new.encode())
            for name in a.keys() - {"all_unit_callers"}:
                self.assertEqual(a[name], b[name], name)
        batch = self.D["Batch_scope_candidate"]
        before, after = self.body("Batch_before").decode(), self.body("Batch_after").decode()
        self.assertEqual(before, batch["complete_before_source"])
        current = before
        for region in batch["complete_literal_regions"]:
            if region["name"] == "new fixed constants":
                offset = region["before_offset"]
                current = current[:offset] + region["after"] + current[offset:]
            else:
                self.assertEqual(current.count(region["before"]), 1)
                current = current.replace(region["before"], region["after"])
        self.assertEqual(current, after)
        for region in reversed(batch["complete_literal_regions"]):
            self.assertEqual(current.count(region["after"]), 1)
            current = current.replace(region["after"], region["before"])
        self.assertEqual(current, before)
        old, new = function_regions(before.encode()), function_regions(after.encode())
        for name in old.keys() - {"bind", "parser_scope"}:
            self.assertEqual(old[name], new[name], name)
        self.assertEqual(set(new) - set(old), {"local_identity_scope"})
        self.assertEqual(self.body("helper").decode(), self.D["new_helper"]["complete_source"])

    def test_bind_same_complete_fact_and_fresh_reads(self):
        with tempfile.TemporaryDirectory(prefix="identity-bind-") as directory:
            root, program, path, inp, before, after = self.recovery_fixture(directory)
            old_calls, _ = instrument_identity(before)
            new_calls, _ = instrument_identity(after)
            original_raw = path.read_bytes()
            sha = identity(original_raw)["sha256"]
            expected = before.bind(root, path, sha)
            observed = after.bind(root, path, sha)
            self.assertEqual(observed, expected)
            self.assertTrue(before.same(observed[1], expected[1]))
            self.assertEqual(before.encode(observed[1]), before.encode(expected[1]))
            self.assertEqual(before.encode(observed[2]), before.encode(expected[2]))
            self.assertEqual(len(old_calls), 3)
            self.assertEqual(len(new_calls), 2)
            self.assertEqual(old_calls, [new_calls[0], new_calls[0], new_calls[1]])
            old_fact = observed[2]
            inp["fixture_revision"] = 1
            path.write_bytes(before.encode(inp))
            changed = path.read_bytes()
            expected = before.bind(root, path, identity(changed)["sha256"])
            observed = after.bind(root, path, identity(changed)["sha256"])
            self.assertEqual(observed, expected)
            self.assertNotEqual(observed[2]["sha256"], old_fact["sha256"])
            self.assertEqual(len(old_calls), 6)
            self.assertEqual(len(new_calls), 4)
            self.assertEqual(observed[1]["fixture_revision"], 1)

    def test_bind_failure_and_physical_guards(self):
        with tempfile.TemporaryDirectory(prefix="identity-reject-") as directory:
            root, program, path, inp, before, after = self.recovery_fixture(directory)
            raw = path.read_bytes()
            sha = identity(raw)["sha256"]
            wrong = ("1" if sha[0] != "1" else "2") + sha[1:]
            error = captured_error(before.bind, root, path, wrong)
            self.assertEqual(error, (ValueError, "externally fixed complete input SHA-256"))
            self.assertEqual(captured_error(after.bind, root, path, wrong), error)
            duplicated = b'{"schema":"first","schema":"second"}\n'
            path.write_bytes(duplicated)
            sha = identity(duplicated)["sha256"]
            error = captured_error(before.bind, root, path, sha)
            self.assertEqual(error, (ValueError, "duplicate JSON key: schema"))
            self.assertEqual(captured_error(after.bind, root, path, sha), error)
            path.write_bytes(raw)
            symlink = root / "source-link"
            symlink.symlink_to(path)
            error = captured_error(before.complete, symlink)
            self.assertEqual(error, (ValueError, "complete absolute regular file required"))
            self.assertEqual(captured_error(after.complete, symlink), error)
            symlink.unlink()
            hardlink = root / "source-hardlink"
            os.link(path, hardlink)
            error = captured_error(before.complete, path)
            self.assertEqual(error, (ValueError, "single-link regular file required"))
            self.assertEqual(captured_error(after.complete, path), error)
            hardlink.unlink()
            bad_input = decode(raw)
            pin = bad_input["program"]
            pin["sha256"] = ("1" if pin["sha256"][0] != "1" else "2") + pin["sha256"][1:]
            changed = before.encode(bad_input)
            path.write_bytes(changed)
            sha = identity(changed)["sha256"]
            error = captured_error(before.bind, root, path, sha)
            self.assertEqual(error, (ValueError, "complete file identity differs: " + str(program)))
            self.assertEqual(captured_error(after.bind, root, path, sha), error)
        # In the other complete bind functions, no code between the physical
        # complete() and its same-call SHA guard has been introduced or removed.
        for label in ("batchnorm", "dropout", "pure-shrink"):
            old = function_regions(self.body(label + "_before"))["bind"]
            new = function_regions(self.body(label + "_after"))["bind"]
            self.assertEqual(old.count('identity(raw)["sha256"] == input_sha256'), 1)
            self.assertEqual(old.replace('identity(raw)["sha256"] == input_sha256',
                                         'input_fact["sha256"] == input_sha256'), new)
            self.assertIn('raw, input_fact = R.complete(path)\n    require(input_fact["sha256"]',
                          new)

    def test_caller_values_counts_and_canonical_bytes(self):
        targets = ("target_b", "target_a")
        for label in ("batchnorm", "pure-shrink"):
            before = self.callers(label, name="before_" + label.replace("-", "_"))
            after = self.callers(label, after=True, name="after_" + label.replace("-", "_"))
            old_calls, _ = instrument_identity(before)
            new_calls, _ = instrument_identity(after)
            expected = before.all_unit_callers(self.builder, self.units(), targets)
            observed = after.all_unit_callers(self.builder, self.units(), targets)
            self.assertEqual(observed, expected)
            self.assertTrue(self.json_utility.same(observed[0], expected[0]))
            self.assertEqual(self.json_utility.encode(observed[0]),
                             self.json_utility.encode(expected[0]))
            self.assertEqual(list(observed[0]), list(targets))
            self.assertEqual(list(observed[0]["target_a"]), ["unit_a::caller", "unit_b::caller"])
            self.assertEqual(observed[0]["target_a"]["unit_a::caller"]["call_count"], 2)
            self.assertEqual(observed[0]["target_b"]["unit_a::caller"]["call_count"], 1)
            self.assertEqual(observed[1]["unselected"], {"caller"})
            self.assertEqual(len(old_calls), 8)
            self.assertEqual(len(new_calls), 4)
            self.assertEqual(old_calls[::2], new_calls)
            self.assertEqual(old_calls[1::2], new_calls)
            self.assertEqual(before.all_unit_callers(self.builder, self.units(), ()),
                             after.all_unit_callers(self.builder, self.units(), ()))
            self.assertEqual(len(old_calls), 8)
            self.assertEqual(len(new_calls), 4)

    def test_caller_exception_order_and_fresh_containers(self):
        for label in ("batchnorm", "pure-shrink"):
            before = self.callers(label, name="errors_before")
            after = self.callers(label, after=True, name="errors_after")
            old_calls, _ = instrument_identity(before)
            new_calls, _ = instrument_identity(after)
            units = self.units()[:1]
            del units[0][2]["signatures"]["caller"]
            error = captured_error(before.all_unit_callers, self.builder, units, ("target_a",))
            self.assertEqual(error, (KeyError, "'caller'"))
            self.assertEqual(captured_error(after.all_unit_callers, self.builder, units,
                                            ("target_a",)), error)
            self.assertEqual((len(old_calls), len(new_calls)), (0, 0))
            self.assertEqual(before.all_unit_callers(self.builder, units, ()),
                             after.all_unit_callers(self.builder, units, ()))
            self.assertEqual((len(old_calls), len(new_calls)), (0, 0))
            units = self.units()[:1]
            sig = units[0][2]["signatures"]["caller"]
            units[0][2]["signatures"]["caller"] = ((b"\xff",), sig[1], sig[2])
            error = captured_error(before.all_unit_callers, self.builder, units, ("target_a",))
            self.assertIs(error[0], UnicodeDecodeError)
            self.assertEqual(captured_error(after.all_unit_callers, self.builder, units,
                                            ("target_a",)), error)
            self.assertEqual((len(old_calls), len(new_calls)), (2, 1))
            result, _ = after.all_unit_callers(self.builder, self.units(),
                                              ("target_a", "target_b"))
            a = result["target_a"]["unit_a::caller"]
            b = result["target_b"]["unit_a::caller"]
            c = result["target_a"]["unit_b::caller"]
            for left, right in ((a, b), (a, c), (b, c)):
                self.assertIsNot(left["function"], right["function"])
                self.assertIsNot(left["typed_ABI"], right["typed_ABI"])
                self.assertIsNot(left["typed_ABI"][0], right["typed_ABI"][0])
            correct = dict(b["function"])
            a["function"]["bytes"] = -1
            a["typed_ABI"][0].append("tiny-mutation")
            self.assertEqual(b["function"], correct)
            self.assertEqual(c["function"], correct)
            self.assertNotIn("tiny-mutation", b["typed_ABI"][0])
            self.assertNotIn("tiny-mutation", c["typed_ABI"][0])
            again, _ = after.all_unit_callers(self.builder, self.units(),
                                             ("target_a", "target_b"))
            self.assertEqual(again["target_a"]["unit_a::caller"]["function"], correct)
            altered_units = []
            for unit, raw, _ in self.units():
                changed = raw.replace(b"\nend\n", b"\n# tiny changed byte body\nend\n")
                altered_units.append((unit, changed, self.builder.parse_source(changed, unit=True)))
            fresh, _ = after.all_unit_callers(self.builder, altered_units,
                                             ("target_a", "target_b"))
            expected, _ = before.all_unit_callers(self.builder, altered_units,
                                                  ("target_a", "target_b"))
            self.assertEqual(fresh, expected)
            self.assertEqual(self.json_utility.encode(fresh), self.json_utility.encode(expected))
            self.assertNotEqual(fresh["target_a"]["unit_a::caller"]["function"], correct)

    def scope_attach(self, scope, label, target):
        return scope.attach(
            label, target, self.body(label + "_before"), self.body(label + "_scope_after"),
            str(self.root / self.pins[label + "_before"]["path"]),
            str(self.root / self.pins[label + "_scope_after"]["path"]))

    def test_scope_exact_original_code_globals_and_cleanup(self):
        targets = [self.callers(label, name="scope_" + label.replace("-", "_"))
                   for label in ("batchnorm", "pure-shrink")]
        originals = [target.all_unit_callers for target in targets]
        for exceptional in (False, True):
            scope = self.helper.ScopedLocalIdentities()
            try:
                for label, target, original in zip(("batchnorm", "pure-shrink"),
                                                   targets, originals):
                    self.assertTrue(self.scope_attach(scope, label, target))
                    installed = target.all_unit_callers
                    self.assertIsNot(installed, original)
                    self.assertIs(installed.__globals__, original.__globals__)
                    self.assertEqual(installed.__defaults__, original.__defaults__)
                    self.assertEqual(installed.__code__.co_filename,
                                     str(self.root / self.pins[label + "_scope_after"]["path"]))
                    self.assertEqual(installed.__code__.co_flags & self.helper.FUTURE_FLAGS,
                                     original.__code__.co_flags & self.helper.FUTURE_FLAGS)
                    self.assertEqual(installed(self.builder, self.units(), ("target_a",)),
                                     original(self.builder, self.units(), ("target_a",)))
                if exceptional:
                    raise LookupError("tiny scope exception")
            except LookupError as error:
                self.assertTrue(exceptional)
                self.assertEqual(str(error), "tiny scope exception")
            finally:
                scope.clear()
            for target, original in zip(targets, originals):
                self.assertIs(target.all_unit_callers, original)
            self.assertEqual(scope._handles, [])
            self.assertEqual(scope._labels, set())
            self.assertTrue(scope._closed)
            self.assertEqual(captured_error(self.scope_attach, scope, "batchnorm", targets[0]),
                             (ValueError, "scoped-local-identities: one attachment per fixed target in this scope"))

    def test_scope_rejects_mismatched_admission_and_respects_other_writer(self):
        label = "batchnorm"
        old_raw, new_raw = self.body(label + "_before"), self.body(label + "_scope_after")
        old_path = str(self.root / self.pins[label + "_before"]["path"])
        new_path = str(self.root / self.pins[label + "_scope_after"]["path"])
        cases = (
            ("raw", b"!" + old_raw[1:], old_path, "complete unchanged before and candidate SOURCE identities"),
            ("path", old_raw, old_path + ".wrong", "both fixed sources belong to the same absolute repository"),
            ("code", old_raw, old_path, "complete original function code including filename and lines"),
            ("identity", old_raw, old_path, "fixed pure bytes identity and original globals"),
        )
        for case, before_raw, original_path, message in cases:
            target = self.callers(label, name="bad_" + case)
            if case == "code":
                original = target.all_unit_callers
                target.all_unit_callers = types.FunctionType(
                    original.__code__.replace(co_firstlineno=original.__code__.co_firstlineno + 1),
                    target.__dict__, original.__name__)
            elif case == "identity":
                original = target.identity
                target.identity = types.FunctionType(
                    original.__code__.replace(co_firstlineno=original.__code__.co_firstlineno + 1),
                    target.__dict__, original.__name__)
            saved = target.all_unit_callers
            scope = self.helper.ScopedLocalIdentities()
            try:
                error = captured_error(scope.attach, label, target, before_raw, new_raw,
                                       original_path, new_path)
                self.assertEqual(error, (ValueError, "scoped-local-identities: " + message))
                self.assertIs(target.all_unit_callers, saved)
                self.assertEqual(scope._handles, [])
            finally:
                scope.clear()
        target = self.callers(label, name="other_writer")
        scope = self.helper.ScopedLocalIdentities()
        self.scope_attach(scope, label, target)
        self.assertEqual(captured_error(self.scope_attach, scope, label, target),
                         (ValueError, "scoped-local-identities: one attachment per fixed target in this scope"))
        replacement = lambda *args: ("external replacement", args)
        target.all_unit_callers = replacement
        scope.clear()
        self.assertIs(target.all_unit_callers, replacement)
        first, second = (self.callers(name, name="rollback_" + name.replace("-", "_"))
                         for name in ("batchnorm", "pure-shrink"))
        saved = first.all_unit_callers
        scope = self.helper.ScopedLocalIdentities()
        try:
            self.scope_attach(scope, "batchnorm", first)
            self.assertRaises(ValueError, scope.attach, "pure-shrink", second,
                              self.body("pure-shrink_before") + b" ",
                              self.body("pure-shrink_scope_after"),
                              str(self.root / self.pins["pure-shrink_before"]["path"]),
                              str(self.root / self.pins["pure-shrink_scope_after"]["path"]))
        finally:
            scope.clear()
        self.assertIs(first.all_unit_callers, saved)

    def test_scope_coverage_and_bind_timing(self):
        admitted = self.callers("pure-shrink", name="admitted_parent")
        fresh_copy = self.callers("pure-shrink", name="independent_copy")
        original, untouched = admitted.all_unit_callers, fresh_copy.all_unit_callers
        before_batch = function_regions(self.body("Batch_before"))
        after_batch = function_regions(self.body("Batch_after"))
        for name in ("main", "run_source", "read_source", "deadline", "checked_read",
                     "calculate", "_run_source", "_read_source"):
            self.assertEqual(before_batch[name], after_batch[name], name)
        main = after_batch["main"]
        self.assertLess(main.index("bound = bind("),
                        main.index("(run_source if args.mode"))
        self.assertNotIn("local_identity_scope", after_batch["bind"])
        self.assertIn("with local_identity_scope(bound):", after_batch["parser_scope"])
        self.assertIn('raw == R.encode(report["value"])', after_batch["checked_read"])
        scope = self.helper.ScopedLocalIdentities()
        parent = types.SimpleNamespace(module=admitted)
        def nested():
            return parent.module.all_unit_callers(self.builder, self.units(), ("target_a",))
        try:
            self.scope_attach(scope, "pure-shrink", admitted)
            later_copy = self.callers("pure-shrink", name="loaded_after_scope")
            later_original = later_copy.all_unit_callers
            self.assertTrue(self.helper.same_code(later_original.__code__, original.__code__))
            self.assertTrue(all(handle[0] is not later_copy for handle in scope._handles))
            self.assertIsNot(admitted.all_unit_callers, original)
            self.assertIs(fresh_copy.all_unit_callers, untouched)
            self.assertEqual(nested(), original(self.builder, self.units(), ("target_a",)))
            self.assertEqual(nested(), fresh_copy.all_unit_callers(
                self.builder, self.units(), ("target_a",)))
            self.assertEqual(nested(), later_copy.all_unit_callers(
                self.builder, self.units(), ("target_a",)))
            self.assertEqual(len(scope._handles), 1)
        finally:
            scope.clear()
        self.assertIs(admitted.all_unit_callers, original)
        self.assertIs(fresh_copy.all_unit_callers, untouched)
        self.assertIs(later_copy.all_unit_callers, later_original)


def prepare(args):
    require(sys.platform == "linux" and sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.dont_write_bytecode and sys.flags.optimize == 0 and __debug__,
            "actual CPython3.12 -I -S -B optimize zero on Linux")
    root = Path(args.root)
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            "complete absolute repository")
    require(args.input == INPUT_PATH and type(args.input_bytes) is int
            and 0 < args.input_bytes <= 1048576
            and re.fullmatch(r"[0-9a-f]{40}", args.input_blob_sha)
            and re.fullmatch(r"[0-9a-f]{64}", args.input_sha256),
            "external exact four-field input pin")
    input_pin = {"path": args.input, "blob_sha": args.input_blob_sha,
                 "bytes": args.input_bytes, "sha256": args.input_sha256}
    I = decode(source_read(root, input_pin))
    require(set(I) == {"schema", "profile", "scope", "program", "files", "file_count",
                       "full_file_bytes", "python_files", "sources", "methods",
                       "static_budget", "report_schema", "qualification", "coverage"},
            "exact finite SOURCE input fields")
    require(I["schema"] == "heptatorch.source-local-identities.finite-input.v1"
            and I["profile"] == "LOCAL_IDENTITY_CSE_EIGHT_SOURCE_FIXTURES"
            and I["scope"] == "SOURCE_ONLY_SELECTED_FUNCTIONS_AND_TINY_TEMPORARY_FILES"
            and I["report_schema"] == "heptatorch.source-local-identities.finite-result.v1"
            and I["methods"] == list(METHODS)
            and I["static_budget"] == {"process_seconds": 120, "kill_grace_seconds": 10,
                                      "job_minutes": 6, "result_bytes": 2097152}
            and I["qualification"] == {"production_SOURCE_executed": False,
                                      "cold_build_executed": False, "native_executed": False,
                                      "numerical_qualification": False,
                                      "actual_600_second_source_passed": False}
            and I["coverage"] == {"scope_module_objects": 2,
                                 "initial_bind_covered_by_scope": False,
                                 "later_module_copies_intercepted": False,
                                 "cross_read_results_cached": False},
            "fixed scope, methods, unchanged budgets and no qualification")
    role_names = {
        "recovery_before", "recovery_after", "batchnorm_before", "batchnorm_after",
        "dropout_before", "dropout_after", "pure-shrink_before", "pure-shrink_after",
        "batchnorm_scope_after", "pure-shrink_scope_after", "helper", "derivation",
        "finite_plan", "Batch_before", "Batch_after", "builder",
    }
    require(type(I["sources"]) is dict and set(I["sources"]) == role_names,
            "all complete old/new function authorities")
    expected = {}
    for pin in (*I["sources"].values(), I["program"]):
        require(pin["path"] not in expected or expected[pin["path"]] == pin,
                "one SOURCE identity per path")
        expected[pin["path"]] = pin
    pins = I["files"]
    require(type(pins) is list and [pin["path"] for pin in pins] == sorted(expected)
            and all(pin == expected[pin["path"]] for pin in pins)
            and len(pins) == I["file_count"] == 17
            and sum(pin["bytes"] for pin in pins) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in pins) == I["python_files"] == 15
            and input_pin["path"] not in expected,
            "complete sorted exact SOURCE union")
    require(root / I["program"]["path"] == Path(__file__).resolve(strict=True),
            "the fixed finite test source itself")
    raws = {}
    for pin in pins:
        raw = source_read(root, pin)
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
        raws[pin["path"]] = raw
    return {"root": root, "input": I, "roles": I["sources"], "raws": raws}


def main():
    global CONTEXT
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-blob-sha", required=True)
    parser.add_argument("--input-bytes", required=True, type=int)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    CONTEXT = prepare(args)
    suite = unittest.TestSuite(FiniteLocalIdentities(name) for name in METHODS)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
    failures, errors = len(result.failures), len(result.errors)
    skipped = len(result.skipped)
    expected_failures, unexpected_successes = len(result.expectedFailures), len(result.unexpectedSuccesses)
    complete = (result.testsRun == len(METHODS) == 8
                and failures == errors == skipped == expected_failures == unexpected_successes == 0)
    report = {
        "schema": "heptatorch.source-local-identities.finite-result.v1",
        "status": "PASS_SOURCE_LOCAL_IDENTITIES_EIGHT_FINITE_ONLY" if complete
                  else "FAIL_SOURCE_LOCAL_IDENTITIES_EIGHT_FINITE_ONLY",
        "tests": result.testsRun,
        "failures": failures,
        "errors": errors,
        "skipped": skipped,
        "expected_failures": expected_failures,
        "unexpected_successes": unexpected_successes,
        "methods": list(METHODS),
        "source_files_verified": CONTEXT["input"]["file_count"],
        "full_source_bytes": CONTEXT["input"]["full_file_bytes"],
        "actual_CPython312": True,
        "production_SOURCE_calls": 0,
        "actual_reader_calls": 0,
        "native_calls": 0,
        "qualification_claimed": False,
    }
    encoded = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    require(len(encoded) <= CONTEXT["input"]["static_budget"]["result_bytes"],
            "complete finite result within unchanged 2MiB result bound")
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()
    CONTEXT = None
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
