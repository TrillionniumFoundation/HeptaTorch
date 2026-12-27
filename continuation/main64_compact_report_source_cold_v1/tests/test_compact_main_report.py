#!/usr/bin/env python3
"""Eight bounded SOURCE fixtures for the complete compact main report.

Run only by an explicitly authorized finite-test caller:
  python3.12 -I -S -B <this-file> --repository <root> --input <relative-input> --input-sha256 <sha256>

Only fixed P JSON/custody/report definitions and the three actual Q report
functions are compiled. The Q require_bound/calculate dependencies are private
fixture doubles; production bootstrap, calculate, run, cold tools, readers of
production output, HIA and network code are never loaded or called. One fixture
uses the real 64 MiB report boundary; no contract limit is reduced for testing.
"""
import argparse
import ast
import copy
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile
import time
import types
import unittest

METHODS = (
    "test_01_same_complete_value_and_ASCII_bytes",
    "test_02_nonfinite_and_strict_JSON_rejection",
    "test_03_large_integers_negative_zero_and_fresh_inputs",
    "test_04_complete_physical_write_read_and_exclusive_paths",
    "test_05_actual_reader_recomputes_and_requires_exact_bytes",
    "test_06_real_64MiB_boundary_with_complete_write_read",
    "test_07_compact_over_64MiB_fails_before_output_creation",
    "test_08_complete_source_inverse_and_unchanged_other_functions",
)
IDS = ("blob_sha", "bytes", "sha256")
P_FUNCTIONS = {"need", "encode", "identity", "unique", "decode", "same",
               "no_links", "fields", "put_report"}
P_CLASSES = {"Custody"}
P_CONSTANTS = {"STAT_FIELDS", "REPORT_LIMIT"}
Q_FUNCTIONS = {"require", "encode_main_report", "put_main_report", "read_complete"}
Q_CONSTANTS = {"READ_STATUS"}
SOURCE_LIMIT = 1 << 20
REPORT_LIMIT = 64 << 20
MAX_FIXTURE_ENCODED_BYTES = REPORT_LIMIT + 1
CONFIG = RAW = INPUT_IDENTITY = None


def need(ok, message):
    if not ok:
        raise ValueError("compact-report-fixture: " + message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw,
        usedforsecurity=False).hexdigest(),
        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def checked_file(repository, name, limit=SOURCE_LIMIT):
    need(type(name) is str and name and "\\" not in name, "relative SOURCE path")
    pure = PurePosixPath(name)
    need(not pure.is_absolute() and str(pure) == name
         and all(part not in ("", ".", "..") for part in pure.parts),
         "normalized SOURCE path")
    path = repository.joinpath(*pure.parts)
    need(path.resolve(strict=True) == path
         and all(not parent.is_symlink() for parent in (path, *path.parents)),
         "SOURCE path without symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "bounded single regular SOURCE")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
                "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, k) == getattr(os.fstat(stream.fileno()), k)
                 for k in keys), "SOURCE unchanged before open")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    need(len(raw) == before.st_size
         and all(getattr(before, k) == getattr(after, k) == getattr(path.lstat(), k)
                 for k in keys), "complete stable SOURCE read")
    return raw


def selected(raw, filename, functions, classes, constants, namespace):
    tree = ast.parse(raw, filename=filename)
    nodes, found_functions, found_classes, found_constants = [], set(), set(), set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            nodes.append(node)
            found_functions.add(node.name)
        elif isinstance(node, ast.ClassDef) and node.name in classes:
            nodes.append(node)
            found_classes.add(node.name)
        elif isinstance(node, ast.Assign):
            names = {target.id for target in node.targets if isinstance(target, ast.Name)}
            if names and names <= constants and len(names) == len(node.targets):
                nodes.append(node)
                found_constants.update(names)
    need(found_functions == functions and found_classes == classes
         and found_constants == constants, "exact selected definition population")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), filename, "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace


def isolated():
    p = dict(__name__="private_fixed_report_utilities", json=json, hashlib=hashlib,
             os=os, stat=stat, Path=Path)
    selected(RAW["utilities"], CONFIG["sources"]["utilities"]["path"],
             P_FUNCTIONS, P_CLASSES, P_CONSTANTS, p)
    P = types.SimpleNamespace(**p)
    need(P.REPORT_LIMIT == REPORT_LIMIT, "original fixed64MiB report limit")
    q = dict(__name__="private_selected_compact_report", os=os, Path=Path)
    selected(RAW["after_Q"], CONFIG["sources"]["after_Q"]["path"],
             Q_FUNCTIONS, set(), Q_CONSTANTS, q)
    need(not {"bootstrap", "run", "source_state", "verify_cold", "compare_builds",
              "commands", "main", "calculate", "require_bound"} & set(q),
         "production entry and dependency graph excluded")
    need(not {"build_profile", "read_profile", "materialize", "run_process",
              "load_module", "main"} & set(p), "P production entry points excluded")
    return P, q


def function_sources(raw):
    text = raw.decode("utf-8")
    return {node.name: ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}


class CompactMainReportFixtures(unittest.TestCase):
    def setUp(self):
        self.P, self.q = isolated()
        temporary = tempfile.TemporaryDirectory(prefix="hepta-compact-main-report-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve(strict=True)
        self.calculate_calls = []
        self.require_bound_calls = 0
        self.q["require_bound"] = self.fixture_require_bound
        self.q["calculate"] = self.fixture_calculate

    def fixture_require_bound(self):
        self.require_bound_calls += 1

    def fixture_calculate(self, bound, output):
        self.calculate_calls.append((bound, output))
        return copy.deepcopy(self.fixture_value)

    def read(self, directory, value):
        self.fixture_value = value
        custody = self.P.Custody()
        bound = (None, None, self.P, None, None, None, None, None, None, None, None, custody)
        result = self.q["read_complete"](bound, directory)
        self.assertIs(self.calculate_calls[-1][0], bound)
        self.assertEqual(self.calculate_calls[-1][1], directory)
        return result

    @staticmethod
    def value():
        return {
            "schema": "private.complete-report-fixture",
            "status": "TEST_ONLY",
            "nested": {"a": [None, True, False, 0, 1, -1, 0.5],
                       "z": {"empty_object": {}, "empty_array": []}},
            "text": "space  and\nnewline\tquote\" backslash\\ nul\0 \u00e9 \U0001f600",
            "whole_values": [{"ordinal": n, "bytes": n * 7} for n in range(7)],
        }

    def test_01_same_complete_value_and_ASCII_bytes(self):
        value = self.value()
        before = self.P.encode(value)
        compact = self.q["encode_main_report"](self.P, value)
        self.assertLess(len(compact), len(before))
        self.assertTrue(compact.endswith(b"\n"))
        compact.decode("ascii")
        self.assertIn(b"\\u00e9", compact)
        self.assertIn(b"\\ud83d\\ude00", compact)
        self.assertTrue(self.P.same(self.P.decode(before), self.P.decode(compact)))
        self.assertTrue(self.P.same(self.P.decode(compact), value))
        self.assertEqual(self.P.identity(compact), identity(compact))
        self.assertEqual(self.P.encode(value), before)
        self.assertEqual(set(self.P.decode(compact)), set(value))
        self.assertEqual(self.P.decode(compact)["text"], value["text"])

    def test_02_nonfinite_and_strict_JSON_rejection(self):
        for number in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(number=repr(number)):
                with self.assertRaises(ValueError):
                    self.q["encode_main_report"](self.P, {"number": number})
                destination = self.root / "NONFINITE.json"
                with self.assertRaises(ValueError):
                    self.q["put_main_report"](self.P, destination, {"number": number})
                self.assertFalse(destination.exists())
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}',
                    b'{"x":-Infinity}'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    self.P.decode(raw)
        self.assertFalse(self.P.same(1, True))
        self.assertFalse(self.P.same(1, 1.0))

    def test_03_large_integers_negative_zero_and_fresh_inputs(self):
        values = [9007199254740993, 1798271250503688509, -(2 ** 127), 10 ** 80]
        value = {"integers": values, "negative_zero": -0.0, "positive_zero": 0.0,
                 "boolean": False, "nested": {"mutable": [1, 2]}}
        original = self.P.encode(value)
        raw = self.q["encode_main_report"](self.P, value)
        for number in values:
            self.assertIn(str(number).encode("ascii"), raw)
        decoded = self.P.decode(raw)
        self.assertTrue(self.P.same(value, decoded))
        self.assertIs(type(decoded["negative_zero"]), float)
        self.assertEqual(math.copysign(1.0, decoded["negative_zero"]), -1.0)
        self.assertEqual(math.copysign(1.0, decoded["positive_zero"]), 1.0)
        self.assertIn(b'"negative_zero":-0.0', raw)
        self.assertEqual(self.P.encode(value), original)
        value["nested"]["mutable"].append(3)
        changed = self.q["encode_main_report"](self.P, value)
        self.assertNotEqual(changed, raw)
        self.assertEqual(self.P.decode(raw)["nested"]["mutable"], [1, 2])
        value["nested"]["mutable"].pop()
        self.assertEqual(self.q["encode_main_report"](self.P, value), raw)

    def test_04_complete_physical_write_read_and_exclusive_paths(self):
        value = self.value()
        path = self.root / "REPORT.json"
        expected = self.q["encode_main_report"](self.P, value)
        receipt = self.q["put_main_report"](self.P, path, value)
        self.assertEqual(receipt, {"path": str(path), **identity(expected)})
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(path.stat().st_nlink, 1)
        self.assertEqual(self.P.Custody().read(path, identity(expected), REPORT_LIMIT), expected)
        with self.assertRaises(FileExistsError):
            self.q["put_main_report"](self.P, path, {"replacement": True})
        self.assertEqual(path.read_bytes(), expected)
        real = self.root / "real"
        real.mkdir()
        link = self.root / "linked-parent"
        link.symlink_to(real, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlinked path"):
            self.q["put_main_report"](self.P, link / "REPORT.json", value)
        self.assertFalse((real / "REPORT.json").exists())

    def test_05_actual_reader_recomputes_and_requires_exact_bytes(self):
        value = self.value()
        receipt = self.q["put_main_report"](self.P, self.root / "REPORT.json", value)
        first = self.read(self.root, value)
        second = self.read(self.root, value)
        self.assertEqual(len(self.calculate_calls), 2)
        self.assertEqual(self.require_bound_calls, 2)
        self.assertEqual(first["status"], self.q["READ_STATUS"])
        self.assertEqual(first["report"], receipt)
        self.assertTrue(self.P.same(first, second))
        self.assertIsNot(first["value"], second["value"])
        self.assertIsNot(first["value"], value)
        self.assertFalse(first["numerical_qualification"])
        self.assertFalse(first["linked_HIA_image_executed"])
        pretty = self.root / "pretty"
        pretty.mkdir()
        self.P.put_report(pretty / "REPORT.json", value)
        with self.assertRaisesRegex(ValueError, "entire independently recomputed"):
            self.read(pretty, value)
        changed = self.root / "changed"
        changed.mkdir()
        self.q["put_main_report"](self.P, changed / "REPORT.json", {"different": value})
        with self.assertRaisesRegex(ValueError, "entire independently recomputed"):
            self.read(changed, value)

    def test_06_real_64MiB_boundary_with_complete_write_read(self):
        overhead = len(self.q["encode_main_report"](self.P, {"payload": ""}))
        value = {"payload": "x" * (REPORT_LIMIT - overhead)}
        self.assertEqual(len(self.q["encode_main_report"](self.P, value)), REPORT_LIMIT)
        self.assertGreater(len(self.P.encode(value)), REPORT_LIMIT)
        with self.assertRaisesRegex(ValueError, "fixed64MiB contract"):
            self.P.put_report(self.root / "PRETTY.json", value)
        self.assertFalse((self.root / "PRETTY.json").exists())
        receipt = self.q["put_main_report"](self.P, self.root / "REPORT.json", value)
        self.assertEqual(receipt["bytes"], REPORT_LIMIT)
        self.assertEqual((self.root / "REPORT.json").stat().st_size, REPORT_LIMIT)
        checked = self.read(self.root, value)
        self.assertEqual(checked["report"], receipt)
        self.assertTrue(self.P.same(checked["value"], value))
        self.assertEqual(len(self.calculate_calls), 1)
        self.assertEqual(self.P.REPORT_LIMIT, REPORT_LIMIT)

    def test_07_compact_over_64MiB_fails_before_output_creation(self):
        overhead = len(self.q["encode_main_report"](self.P, {"payload": ""}))
        value = {"payload": "x" * (MAX_FIXTURE_ENCODED_BYTES - overhead)}
        self.assertEqual(len(self.q["encode_main_report"](self.P, value)),
                         MAX_FIXTURE_ENCODED_BYTES)
        with self.assertRaisesRegex(ValueError, "fixed64MiB contract"):
            self.q["put_main_report"](self.P, self.root / "REPORT.json", value)
        self.assertFalse((self.root / "REPORT.json").exists())
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(self.P.REPORT_LIMIT, REPORT_LIMIT)
        malformed = self.root / "oversized-reader-input"
        malformed.mkdir()
        with (malformed / "REPORT.json").open("wb") as stream:
            stream.seek(REPORT_LIMIT)
            stream.write(b"\n")
        self.assertEqual((malformed / "REPORT.json").stat().st_size, REPORT_LIMIT + 1)
        with self.assertRaisesRegex(ValueError, "complete file exceeds fixed byte bound"):
            self.read(malformed, {"private_fixture": True})

    def test_08_complete_source_inverse_and_unchanged_other_functions(self):
        before = RAW["before_Q"].decode("utf-8")
        after = RAW["after_Q"].decode("utf-8")
        rebuilt = before
        for row in CONFIG["complete_Q_literals"]:
            self.assertEqual(rebuilt.count(row["before"]), 1)
            rebuilt = rebuilt.replace(row["before"], row["after"], 1)
        self.assertEqual(rebuilt, after)
        inverse = after
        for row in reversed(CONFIG["complete_Q_literals"]):
            self.assertEqual(inverse.count(row["after"]), 1)
            inverse = inverse.replace(row["after"], row["before"], 1)
        self.assertEqual(inverse, before)
        old, new = function_sources(RAW["before_Q"]), function_sources(RAW["after_Q"])
        self.assertEqual(set(new) - set(old), {"encode_main_report", "put_main_report"})
        self.assertEqual(set(old) - set(new), set())
        self.assertEqual({name for name in old if old[name] != new[name]},
                         {"run", "read_complete"})
        self.assertEqual(new["run"].replace(
            'put_main_report(P, output / "REPORT.json", value)',
            'P.put_report(output / "REPORT.json", value)'), old["run"])
        self.assertIn('report_raw == P.encode(admission["report"]["value"])',
                      new["source_state"])
        self.assertIn('P.put_report(output / "FAILURE.json", failure)', new["run"])
        self.assertEqual(new["calculate"], old["calculate"])
        self.assertEqual(new["output_tree"], old["output_tree"])
        self.assertEqual(new["commands"], old["commands"])
        self.assertEqual(self.P.REPORT_LIMIT, 64 << 20)


def main():
    global CONFIG, RAW, INPUT_IDENTITY
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and sys.flags.isolated == 1
         and sys.flags.no_site == 1 and sys.dont_write_bytecode
         and sys.flags.optimize == 0, "CPython3.12 -I -S -B assertions")
    repository = Path(args.repository).resolve(strict=True)
    input_raw = checked_file(repository, args.input, 65536)
    INPUT_IDENTITY = identity(input_raw)
    need(INPUT_IDENTITY["sha256"] == args.input_sha256, "complete finite input SHA256")
    CONFIG = json.loads(input_raw)
    need(CONFIG["schema"] == "heptatorch.compact-main-report.finite-input.v1"
         and CONFIG["methods"] == list(METHODS)
         and CONFIG["report_limit_bytes"] == REPORT_LIMIT
         and CONFIG["maximum_fixture_encoded_bytes"] == MAX_FIXTURE_ENCODED_BYTES,
         "fixed bounded eight-method domain")
    pins = dict(CONFIG["sources"])
    pins["test"] = CONFIG["test"]
    need(set(CONFIG["sources"]) == {"utilities", "before_Q", "after_Q"}
         and len({pin["path"] for pin in pins.values()}) == len(pins),
         "exact complete fixed SOURCE population")
    RAW = {}
    for role, pin in pins.items():
        need(set(pin) == {"path", *IDS}, "complete four-field SOURCE pin")
        raw = checked_file(repository, pin["path"])
        need(identity(raw) == {key: pin[key] for key in IDS},
             "whole fixed SOURCE identity: " + role)
        RAW[role] = raw
    need(Path(__file__).resolve(strict=True) == repository / CONFIG["test"]["path"],
         "actual fixed fixture source")
    need(unittest.defaultTestLoader.getTestCaseNames(CompactMainReportFixtures) == list(METHODS),
         "exact eight methods no hidden population")
    started = time.monotonic()
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CompactMainReportFixtures))
    passed = (result.testsRun == 8 and result.wasSuccessful() and not result.skipped
              and not result.expectedFailures and not result.unexpectedSuccesses)
    print(json.dumps(dict(
        schema="heptatorch.compact-main-report.finite-result.v1",
        status="PASS" if passed else "FAIL", tests_run=result.testsRun,
        expected_methods=list(METHODS), failures=len(result.failures), errors=len(result.errors),
        skipped=len(result.skipped), expected_failures=len(result.expectedFailures),
        unexpected_successes=len(result.unexpectedSuccesses),
        source_files_verified=len(pins), full_source_bytes=sum(p["bytes"] for p in pins.values()),
        input_identity=INPUT_IDENTITY, elapsed_seconds=time.monotonic() - started,
        report_limit_bytes=REPORT_LIMIT,
        maximum_fixture_encoded_bytes=MAX_FIXTURE_ENCODED_BYTES,
        actual_report_value_reconstructed=False, actual_report_size_fit_proven=False,
        production_calculate_executed=False, production_run_executed=False,
        native_or_numerical_qualification=False, qualification_transferred=False),
        sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
