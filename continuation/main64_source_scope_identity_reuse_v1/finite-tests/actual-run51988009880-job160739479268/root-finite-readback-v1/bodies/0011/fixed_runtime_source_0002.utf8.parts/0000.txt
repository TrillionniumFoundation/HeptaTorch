#!/usr/bin/env python3
"""Five isolated tests for the exact PureShrink scope-records source block.

The complete old/new sources are verified and reversed. Only their exact
scope_records block is executed under a small fixture function. This does
not execute verify_hia, a production SOURCE run/read entry or a native tool.
An external caller must enforce the declared 120-second plus 10-second budget.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types
import unittest

PREFIX = "continuation/main64_source_scope_identity_reuse_v1"
INPUT_PATH = PREFIX + "/finite-tests/input.json"
METHODS = (
    "test_complete_single_region_inverse_and_other_functions",
    "test_scope34_complete_values_bytes_and_unchanged_inputs",
    "test_exact_hash_sequence_and_independent_following",
    "test_original_errors_and_order",
    "test_fresh_return_containers_and_repeated_calls",
)
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
        "st_mtime_ns", "st_ctime_ns")
CONTEXT = None


def require(ok, message):
    if not ok:
        raise ValueError("ps-scope-finite: " + message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def whole(root, pin):
    require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
            "exact SOURCE pin")
    name = pin["path"]
    require(type(name) is str and name and "\\" not in name
            and not PurePosixPath(name).is_absolute()
            and str(PurePosixPath(name)) == name
            and all(part not in ("", ".", "..") for part in name.split("/"))
            and type(pin["bytes"]) is int and 0 < pin["bytes"] <= 1048576
            and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"])
            and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]),
            "normalized bounded complete SOURCE")
    path = root
    for part in name.split("/"):
        path /= part
        require(not path.is_symlink(), "no SOURCE symlinks")
    before_path = path.lstat()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and before.st_size == pin["bytes"]
                and all(getattr(before, key) == getattr(before_path, key) for key in STAT),
                "stable single-link complete SOURCE")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(pin["bytes"] + 1)
        after = os.fstat(fd)
        final = path.lstat()
        require(all(getattr(before, key) == getattr(after, key) == getattr(final, key)
                    for key in STAT), "SOURCE unchanged through physical read")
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


def selected_functions(raw, filename, label, names):
    complete = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    codes = {}
    for item in complete.co_consts:
        if type(item) is types.CodeType:
            require(item.co_name not in codes, "unique top-level SOURCE function")
            codes[item.co_name] = item
    module = types.ModuleType(label)
    namespace = module.__dict__
    namespace.update(__file__=filename, hashlib=hashlib, json=json)
    for name in names:
        require(name in codes and not codes[name].co_freevars,
                "selected fixed function without closure")
        namespace[name] = types.FunctionType(codes[name], namespace, name)
    return module


def capture_error(function, *args):
    try:
        function(*args)
    except Exception as error:
        return type(error), str(error)
    raise AssertionError("expected the original rejection")


class ScopeIdentityFinite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = CONTEXT
        cls.root = CONTEXT["root"]
        cls.I = CONTEXT["input"]
        cls.raws = CONTEXT["raws"]
        cls.sources = cls.I["sources"]
        cls.D = decode(cls.raws[cls.sources["derivation"]["path"]])
        cls.R = selected_functions(
            cls.raws[cls.sources["recovery"]["path"]],
            str(cls.root / cls.sources["recovery"]["path"]), "fixed_scope_fixture_R",
            ("require", "identity", "unique_object", "decode", "encode", "same"))
        cls.P = selected_functions(
            cls.raws[cls.sources["before"]["path"]],
            str(cls.root / cls.sources["before"]["path"]), "fixed_scope_fixture_P",
            ("require", "identity"))
        cls.targets = (
            "capacity_f32_elu_celu_gelu_forward_r46_v1", "native_f32_shrink",
            "native_gelu_onednn_forward", "native_gelu_onednn_minimax_coefficient",
            "native_rrelu_rng_refresh",
        )

    @classmethod
    def body(cls, role):
        return cls.raws[cls.sources[role]["path"]]

    @classmethod
    def block_function(cls, after):
        role = "after" if after else "before"
        pin = cls.sources[role]
        raw = cls.body(role)
        module = selected_functions(raw, str(cls.root / pin["path"]),
                                    "isolated_after" if after else "isolated_before",
                                    ("require", "identity"))
        block = cls.D["operation"][role]
        complete_function = function_regions(raw)["verify_hia"]
        require(raw.decode("utf-8").count(block) == 1
                and complete_function.count(block) == 1,
                "the exact single complete scope-records SOURCE block")
        wrapper = ("def selected_scope_records(R, scope, old, new, old_owners, D, TARGETS):\n"
                   + block + "    return scope_records\n")
        compiled = compile(wrapper, str(cls.root / pin["path"]) + "::scope-records",
                           "exec", dont_inherit=True, optimize=0)
        selected = [code for code in compiled.co_consts
                    if type(code) is types.CodeType and code.co_name == "selected_scope_records"]
        require(len(selected) == 1 and not selected[0].co_freevars,
                "one explicitly isolated SOURCE-block fixture function")
        function = types.FunctionType(selected[0], module.__dict__, "selected_scope_records")
        return module, function

    @classmethod
    def fixture(cls):
        names = list(cls.targets) + ["scope_fixture_" + str(i) for i in range(29)]
        scope, old, new, owners, expected = {}, {"definitions": {}}, {"definitions": {}}, {}, {}
        for index, name in enumerate(names):
            body = ("fn " + name + "(x:F32) -> (F32) effects() entry(entry)\n"
                    "block entry(x:F32)\n return x\nend\n").encode("ascii")
            following = body + b"# selected tiny target difference\n" if name in cls.targets else body
            old["definitions"][name] = body
            new["definitions"][name] = following
            owners[name] = "tiny_owner_" + str(index % 2)
            fact = cls.P.identity(body)
            scope[name] = {key: fact[key] for key in ("bytes", "sha256")}
            expected[name] = {"owner": owners[name], "original_identity": scope[name],
                              "before": cls.P.identity(body), "after": cls.P.identity(following)}
        return [scope, old, new, owners, {"complete_scope_functions": expected}]

    @classmethod
    def arguments(cls, fixture):
        scope, old, new, owners, derivation = fixture
        return cls.R, scope, old, new, owners, derivation, cls.targets

    @classmethod
    def instrument(cls, module):
        original = module.identity
        calls, facts = [], []
        def counted(raw):
            calls.append(raw)
            fact = original(raw)
            facts.append(fact)
            return fact
        module.identity = counted
        return calls, facts

    def assert_unchanged(self, value, snapshot):
        self.assertEqual(value, snapshot)
        for actual, original in zip(value, snapshot):
            self.assertEqual(list(actual), list(original))
        self.assertEqual(list(value[1]["definitions"]), list(snapshot[1]["definitions"]))
        self.assertEqual(list(value[2]["definitions"]), list(snapshot[2]["definitions"]))

    def test_complete_single_region_inverse_and_other_functions(self):
        before, after = self.body("before").decode("utf-8"), self.body("after").decode("utf-8")
        operation = self.D["operation"]
        self.assertEqual(self.D["before"]["pin"], self.sources["before"])
        self.assertEqual(self.D["after"]["pin"], self.sources["after"])
        self.assertEqual(self.D["before"]["complete_source"], before)
        self.assertEqual(self.D["after"]["complete_source"], after)
        self.assertEqual(before.count(operation["before"]), 1)
        self.assertEqual(after.count(operation["after"]), 1)
        self.assertEqual(before.replace(operation["before"], operation["after"]), after)
        self.assertEqual(after.replace(operation["after"], operation["before"]), before)
        old, new = function_regions(self.body("before")), function_regions(self.body("after"))
        self.assertEqual(list(old), list(new))
        self.assertEqual(len(old), 15)
        self.assertEqual([name for name in old if old[name] != new[name]], ["verify_hia"])
        for name in old.keys() - {"verify_hia"}:
            self.assertEqual(old[name], new[name], name)
        self.assertEqual(old["identity"], self.D["fixed_evidence"]["identity_complete_function"])
        self.assertIn(self.D["fixed_evidence"]["scope_guard"], before)
        self.assertIn(self.D["fixed_evidence"]["scope_guard"], after)
        target_literal = ('TARGETS = ("capacity_f32_elu_celu_gelu_forward_r46_v1", "native_f32_shrink",\n'
                          '           "native_gelu_onednn_forward", "native_gelu_onednn_minimax_coefficient",\n'
                          '           "native_rrelu_rng_refresh")')
        self.assertIn(target_literal, before)
        self.assertIn(target_literal, after)
        for name in ("read_source", "run_source", "calculate", "construct", "all_unit_callers"):
            self.assertEqual(old[name], new[name], name)
        self.assertIn('raw == R.encode(value) and R.same(R.decode(raw), value)', old["read_source"])

    def test_scope34_complete_values_bytes_and_unchanged_inputs(self):
        original, candidate = self.fixture(), self.fixture()
        old_snapshot, new_snapshot = copy.deepcopy(original), copy.deepcopy(candidate)
        _, before = self.block_function(False)
        _, after = self.block_function(True)
        expected = before(*self.arguments(original))
        observed = after(*self.arguments(candidate))
        self.assertEqual(len(expected), 34)
        self.assertTrue(self.R.same(observed, expected))
        self.assertEqual(self.R.encode(observed), self.R.encode(expected))
        self.assertEqual(list(observed), list(expected))
        for name in observed:
            self.assertEqual(list(observed[name]), list(expected[name]))
            self.assertEqual(list(observed[name]["before"]), ["blob_sha", "bytes", "sha256"])
            self.assertEqual(list(observed[name]["after"]), ["blob_sha", "bytes", "sha256"])
            self.assertIs(observed[name]["original_identity"], candidate[0][name])
        self.assert_unchanged(original, old_snapshot)
        self.assert_unchanged(candidate, new_snapshot)

    def test_exact_hash_sequence_and_independent_following(self):
        old_fixture, new_fixture = self.fixture(), self.fixture()
        old_module, before = self.block_function(False)
        new_module, after = self.block_function(True)
        old_calls, _ = self.instrument(old_module)
        new_calls, new_facts = self.instrument(new_module)
        expected = before(*self.arguments(old_fixture))
        observed = after(*self.arguments(new_fixture))
        expected_old, expected_new = [], []
        for name in old_fixture[0]:
            body, following = old_fixture[1]["definitions"][name], old_fixture[2]["definitions"][name]
            expected_old.extend((body, body, body, following))
            expected_new.extend((body, following))
        self.assertEqual(old_calls, expected_old)
        self.assertEqual(new_calls, expected_new)
        self.assertEqual((len(old_calls), len(new_calls)), (136, 68))
        self.assertTrue(self.R.same(observed, expected))
        for index, name in enumerate(observed):
            self.assertIsNot(observed[name]["before"], new_facts[2 * index])
            self.assertIs(observed[name]["after"], new_facts[2 * index + 1])
            self.assertIsNot(observed[name]["before"], observed[name]["after"])
            if name not in self.targets:
                self.assertEqual(observed[name]["before"], observed[name]["after"])
            else:
                self.assertNotEqual(observed[name]["before"], observed[name]["after"])

    def test_original_errors_and_order(self):
        first = self.targets[0]
        untouched = "scope_fixture_0"
        cases = (
            ("missing_old", KeyError, str(KeyError(first)), 0, 0),
            ("missing_new", KeyError, str(KeyError(first)), 0, 0),
            ("scope_pin", ValueError, "same complete current prestate satisfies original scope function pin", 2, 1),
            ("owner", KeyError, str(KeyError(first)), 2, 1),
            ("unselected_body", ValueError, "all unselected scope and guard bodies unchanged", 22, 11),
            ("complete_map", ValueError, "complete current before/after34 scope identities", 136, 68),
        )
        for case, error_type, message, old_count, new_count in cases:
            with self.subTest(case=case):
                original, candidate = self.fixture(), self.fixture()
                for fixture in (original, candidate):
                    scope, old, new, owners, derivation = fixture
                    if case == "missing_old":
                        del old["definitions"][first]
                    elif case == "missing_new":
                        del new["definitions"][first]
                    elif case == "scope_pin":
                        scope[first]["sha256"] = "0" * 64
                    elif case == "owner":
                        del owners[first]
                    elif case == "unselected_body":
                        new["definitions"][untouched] += b"# unexpected change\n"
                    elif case == "complete_map":
                        derivation["complete_scope_functions"][first]["before"]["bytes"] += 1
                old_snapshot, new_snapshot = copy.deepcopy(original), copy.deepcopy(candidate)
                old_module, before = self.block_function(False)
                new_module, after = self.block_function(True)
                old_calls, _ = self.instrument(old_module)
                new_calls, _ = self.instrument(new_module)
                self.assertEqual(capture_error(before, *self.arguments(original)), (error_type, message))
                self.assertEqual(capture_error(after, *self.arguments(candidate)), (error_type, message))
                self.assertEqual((len(old_calls), len(new_calls)), (old_count, new_count))
                self.assert_unchanged(original, old_snapshot)
                self.assert_unchanged(candidate, new_snapshot)

    def test_fresh_return_containers_and_repeated_calls(self):
        fixture = self.fixture()
        snapshot = copy.deepcopy(fixture)
        _, after = self.block_function(True)
        first = after(*self.arguments(fixture))
        second = after(*self.arguments(fixture))
        self.assertTrue(self.R.same(first, second))
        self.assertEqual(self.R.encode(first), self.R.encode(second))
        names = list(first)
        self.assertEqual(len({id(row["before"]) for row in first.values()}), 34)
        self.assertEqual(len({id(row["after"]) for row in first.values()}), 34)
        for name in names:
            self.assertIsNot(first[name], second[name])
            for key in ("before", "after"):
                self.assertIsNot(first[name][key], second[name][key])
                self.assertIsNot(first[name][key], fixture[4]["complete_scope_functions"][name][key])
            self.assertIsNot(first[name]["before"], first[name]["after"])
            self.assertIs(first[name]["original_identity"], fixture[0][name])
        second_bytes = self.R.encode(second)
        sibling_before = dict(first[names[1]]["before"])
        first[names[0]]["before"]["bytes"] = -1
        first[names[0]]["after"]["sha256"] = "changed-private-return"
        self.assertEqual(self.R.encode(second), second_bytes)
        self.assertEqual(first[names[1]]["before"], sibling_before)
        third = after(*self.arguments(fixture))
        self.assertEqual(self.R.encode(third), second_bytes)
        self.assert_unchanged(fixture, snapshot)


def prepare(args):
    require(sys.platform == "linux" and sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12) and sys.flags.isolated == 1
            and sys.flags.no_site == 1 and sys.dont_write_bytecode
            and sys.flags.optimize == 0 and __debug__,
            "actual CPython3.12 -I -S -B optimize zero on Linux")
    root = Path(args.root)
    require(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
            "complete absolute SOURCE root")
    require(args.input == INPUT_PATH, "fixed independent fixture input")
    input_pin = {"path": args.input, "blob_sha": args.input_blob_sha,
                 "bytes": args.input_bytes, "sha256": args.input_sha256}
    I = decode(whole(root, input_pin))
    require(set(I) == {"schema", "profile", "scope", "program", "sources", "files",
                       "file_count", "source_bytes", "python_files", "methods",
                       "budget", "qualification"},
            "exact finite input fields")
    require(I["schema"] == "heptatorch.ps-scope-local-identity.finite-input.v1"
            and I["profile"] == "PURE_SHRINK_SCOPE_RECORDS_FIVE_FINITE_ONLY"
            and I["scope"] == "EXACT_SCOPE_RECORDS_BLOCK_AND_COMPLETE_SOURCE_INVERSE_ONLY"
            and I["methods"] == list(METHODS)
            and I["budget"] == {"process_seconds": 120, "kill_grace_seconds": 10,
                               "job_minutes": 6, "result_bytes": 2097152}
            and I["qualification"] == {"full_verify_hia_executed": False,
                                      "production_SOURCE_executed": False,
                                      "native_executed": False,
                                      "performance_measured": False,
                                      "actual_600_second_fit": False},
            "fixed five cases and no production or timing qualification")
    require(type(I["sources"]) is dict
            and set(I["sources"]) == {"before", "after", "recovery", "derivation"},
            "exact complete source authorities")
    fixed = {}
    for pin in (*I["sources"].values(), I["program"]):
        require(pin["path"] not in fixed or fixed[pin["path"]] == pin,
                "one complete SOURCE identity per path")
        fixed[pin["path"]] = pin
    require(I["files"] == [fixed[path] for path in sorted(fixed)]
            and len(I["files"]) == I["file_count"] == 5
            and sum(pin["bytes"] for pin in I["files"]) == I["source_bytes"]
            and sum(pin["path"].endswith(".py") for pin in I["files"]) == I["python_files"] == 4
            and input_pin["path"] not in fixed
            and root / I["program"]["path"] == Path(__file__).resolve(strict=True),
            "exact five-file runtime union and fixed test program")
    raws = {}
    for pin in I["files"]:
        raw = whole(root, pin)
        if pin["path"].endswith(".py"):
            compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
        raws[pin["path"]] = raw
    return {"root": root, "input": I, "raws": raws}


def main():
    global CONTEXT
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-blob-sha", required=True)
    parser.add_argument("--input-bytes", type=int, required=True)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    CONTEXT = prepare(args)
    suite = unittest.TestSuite(ScopeIdentityFinite(name) for name in METHODS)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(suite)
    bad = {"failures": len(result.failures), "errors": len(result.errors),
           "skipped": len(result.skipped), "expected_failures": len(result.expectedFailures),
           "unexpected_successes": len(result.unexpectedSuccesses)}
    complete = result.testsRun == len(METHODS) == 5 and all(value == 0 for value in bad.values())
    report = {
        "schema": "heptatorch.ps-scope-local-identity.finite-result.v1",
        "status": "PASS_EXACT_SCOPE_RECORDS_FIVE_FINITE_ONLY" if complete
                  else "FAIL_EXACT_SCOPE_RECORDS_FIVE_FINITE_ONLY",
        "tests": result.testsRun,
        **bad,
        "methods": list(METHODS),
        "source_files_verified": CONTEXT["input"]["file_count"],
        "full_source_bytes": CONTEXT["input"]["source_bytes"],
        "actual_CPython312": True,
        "full_verify_hia_calls": 0,
        "production_SOURCE_calls": 0,
        "native_calls": 0,
        "performance_measured": False,
        "qualification_claimed": False,
    }
    encoded = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    require(len(encoded) <= CONTEXT["input"]["budget"]["result_bytes"],
            "complete finite result within unchanged 2MiB bound")
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()
    CONTEXT = None
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
