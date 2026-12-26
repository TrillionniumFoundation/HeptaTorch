"""Eight C4 SOURCE and isolated-method fixtures; never import a client or execute native code."""
import argparse
import ast
import copy
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import struct
import sys
import threading
import types
import unittest

PREFIX = "continuation/main64_int_scalar_admission_v1/"
VERIFIER_PIN = {"path":"continuation/main64_int_scalar_admission_v1/static/verify_current_source.py","blob_sha":"79f16ec48e03d492766151c2a265bd5d7d53942b","bytes":25797,"sha256":"51fa2680a995728d262755422e14205fc391b610800307df046bfb8ccf0cf49f"}
EXPECTED = ["test_01_complete_insertion_inverse_and_728_bytes","test_02_missing_duplicate_applied_or_fake_slot_rejected","test_03_real_tensor_ast_methods_properties_and_helper","test_04_other_client_change_or_omission_rejected","test_05_f32_truncation_zero_bool_and_unbounded_integer","test_06_non_scalar_numel_rejected_before_item","test_07_f32_nan_and_infinity_python_exceptions","test_08_original_item_exception_and_reentrant_lock_exit"]
V = None
CONTEXT = None
ISOLATED = None
_CHECKS = 0


def need(condition, message):
    global _CHECKS
    if not condition:
        raise ValueError("int-scalar finite SOURCE: " + message)
    _CHECKS += 1


def identity(raw):
    need(type(raw) is bytes, "identity requires original bytes")
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def strict_json(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def validate_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "complete pin fields")
    need(type(pin["path"]) is str, "pin path")
    path = PurePosixPath(pin["path"])
    need(not path.is_absolute() and str(path) == pin["path"] and len(path.parts) > 1, "canonical relative path")
    need(all(part not in ("", ".", "..") for part in path.parts), "safe path components")
    need(pin["path"].startswith("continuation/"), "fixed continuation source path")
    need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 1048576, "fixed source byte bound")
    need(type(pin["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None, "git blob identity")
    need(type(pin["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None, "SHA256 identity")


def stable_read(root, relative, expected_bytes=None, bound=1048576):
    path = PurePosixPath(relative)
    need(not path.is_absolute() and str(path) == relative and all(x not in ("", ".", "..") for x in path.parts), "read relative path")
    cursor = root
    for part in path.parts[:-1]:
        cursor = cursor / part
        mode = cursor.lstat().st_mode
        need(stat.S_ISDIR(mode) and not stat.S_ISLNK(mode), "physical directory")
    final = cursor / path.parts[-1]
    before = final.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= bound, "regular bounded single-link source")
    if expected_bytes is not None:
        need(before.st_size == expected_bytes, "exact source size before open")
    with final.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need((opened.st_dev, opened.st_ino, opened.st_size, opened.st_mode, opened.st_mtime_ns, opened.st_ctime_ns) ==
             (before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns, before.st_ctime_ns), "source open stability")
        raw = stream.read(bound + 1)
        ended = os.fstat(stream.fileno())
    after = final.lstat()
    stamp = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mode, value.st_nlink, value.st_mtime_ns, value.st_ctime_ns)
    need(stamp(before) == stamp(ended) == stamp(after) and len(raw) == before.st_size, "whole source stability")
    return raw


def read_pin(root, pin):
    validate_pin(pin)
    raw = stable_read(root, pin["path"], pin["bytes"])
    need(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}, "complete source identity: " + pin["path"])
    return raw


def f32(value):
    return struct.unpack("<f", struct.pack("<f", value))[0]


def isolated_integer_class(raw, expected_method):
    text = raw.decode("utf-8")
    tree = ast.parse(text, filename="<fixed-C4-source-only>")
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Tensor"]
    need(len(classes) == 1, "unique real Tensor AST")
    methods = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == "__int__"]
    need(len(methods) == 1, "unique real integer method AST")
    original = methods[0]
    need(V.node_raw(text.splitlines(keepends=True), original) == expected_method, "isolated method is the complete fixed donor")
    method = copy.deepcopy(original)
    ast.increment_lineno(method, 2 - method.lineno)
    shell = ast.ClassDef(name="IsolatedInt", bases=[], keywords=[], body=[method],
                         decorator_list=[], type_params=[])
    shell.lineno, shell.col_offset = 1, 0
    shell.end_lineno, shell.end_col_offset = method.end_lineno + 1, 0
    module = ast.fix_missing_locations(ast.Module(body=[shell], type_ignores=[]))
    namespace = {"math": math, "__builtins__": __builtins__}
    exec(compile(module, "<isolated-fixed-C4-int>", "exec", flags=0, dont_inherit=True, optimize=0), namespace)
    return namespace["IsolatedInt"]


class TrackedRLock:
    def __init__(self):
        self.lock = threading.RLock()
        self.depth = 0
        self.events = []

    def __enter__(self):
        self.lock.acquire()
        self.depth += 1
        self.events.append(("enter", self.depth))
        return self

    def __exit__(self, kind, value, traceback):
        self.events.append(("exit", self.depth, None if kind is None else kind.__name__))
        self.depth -= 1
        self.lock.release()
        return False


def instance(value, count=1, error=None):
    obj = ISOLATED()
    gate = TrackedRLock()
    state = {"numel_calls": 0, "item_calls": 0, "nested_depths": []}
    obj._session = types.SimpleNamespace(_gate=gate)

    def numel(self):
        state["numel_calls"] += 1
        return count

    def item(self):
        state["item_calls"] += 1
        with gate:
            state["nested_depths"].append(gate.depth)
            if error is not None:
                raise error
            return value

    obj.numel = types.MethodType(numel, obj)
    obj.item = types.MethodType(item, obj)
    return obj, gate, state


class IntScalarFiniteTests(unittest.TestCase):
    def assert_released(self, gate):
        self.assertEqual(gate.depth, 0)
        self.assertFalse(gate.lock._is_owned())
        self.assertEqual(sum(event[0] == "enter" for event in gate.events),
                         sum(event[0] == "exit" for event in gate.events))

    def test_01_complete_insertion_inverse_and_728_bytes(self):
        before, after = CONTEXT["before"], CONTEXT["after"]
        anchor, method = CONTEXT["anchor"], CONTEXT["method"]
        self.assertEqual(len(anchor), 410)
        self.assertEqual(len(method), 727)
        self.assertEqual(len(after) - len(before), 728)
        self.assertTrue(V.apply_exact(before, anchor, method) == after)
        self.assertTrue(V.inverse_exact(after, anchor, method) == before)
        V.verify_round_trip(before, after, anchor, method)
        altered = after.replace(method, method.replace(b"return int(value)\n", b"return 0\n", 1), 1)
        with self.assertRaisesRegex(ValueError, "inverse requires unique complete integer insertion"):
            V.inverse_exact(altered, anchor, method)

    def test_02_missing_duplicate_applied_or_fake_slot_rejected(self):
        before, anchor, method = CONTEXT["before"], CONTEXT["anchor"], CONTEXT["method"]
        variants = [
            before.replace(anchor, b"", 1),
            before + anchor,
            CONTEXT["after"],
            before.replace(anchor, anchor + b"\n    def __int__(self):\n        return 7\n", 1),
        ]
        for label, raw in zip(("missing", "duplicate", "already-applied", "independent-fake-slot"), variants):
            with self.subTest(boundary=label):
                with self.assertRaisesRegex(ValueError, "unique original anchor and absent integer slot"):
                    V.apply_exact(raw, anchor, method)

    def test_03_real_tensor_ast_methods_properties_and_helper(self):
        before, after, method = CONTEXT["before"], CONTEXT["after"], CONTEXT["method"]
        rows = V.verify_tensor_ast(before, after, method)
        self.assertEqual(len(rows), 169)
        self.assertEqual(sum(row["name"] == "requires_grad" for row in rows), 3)
        for name in ("item", "__len__", "__bool__", "metadata", "_metadata_native", "numel", "_values", "backward"):
            self.assertEqual(sum(row["name"] == name for row in rows), 1)
        token = b"Boolean value of Tensor with no values is ambiguous"
        self.assertEqual(after.count(token), 1)
        with self.assertRaisesRegex(ValueError, "complete unchanged Tensor method: __bool__"):
            V.verify_tensor_ast(before, after.replace(token, b"changed error", 1), method)
        helper = b"return session.tensor(data, **options)"
        self.assertEqual(after.count(helper), 1)
        with self.assertRaisesRegex(ValueError, "complete top-level tensor helper preserved"):
            V.verify_tensor_ast(before, after.replace(helper, b"return None", 1), method)

    def test_04_other_client_change_or_omission_rejected(self):
        manifest = CONTEXT["manifest"]
        before, after = copy.deepcopy(manifest["before_client14"]), copy.deepcopy(manifest["after_client14"])
        expected = {row["logical_path"]: {key: row["pin"][key] for key in ("blob_sha", "bytes", "sha256")} for row in before}
        V.validate_client_rows(before, after, expected)
        changed = copy.deepcopy(after)
        changed[0]["pin"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "other client whole pin unchanged"):
            V.validate_client_rows(before, changed, expected)
        with self.assertRaisesRegex(ValueError, "complete client14 rows"):
            V.validate_client_rows(before, after[:-1], expected)
        duplicated = copy.deepcopy(after)
        duplicated[1] = copy.deepcopy(duplicated[0])
        with self.assertRaisesRegex(ValueError, "exact ordered client14 domain"):
            V.validate_client_rows(before, duplicated, expected)

    def test_05_f32_truncation_zero_bool_and_unbounded_integer(self):
        values = [f32(2.7), f32(-2.7), f32(0.0), f32(-0.0), f32(2 ** 80), f32(-(2 ** 80)), True, False]
        self.assertLess(math.copysign(1.0, values[3]), 0.0)
        self.assertGreater(abs(int(values[4])), (1 << 63) - 1)
        for ordinal, value in enumerate(values):
            with self.subTest(sample=ordinal):
                obj, gate, state = instance(value)
                converted = int(obj)
                self.assertIs(type(converted), int)
                self.assertEqual(converted, int(value))
                self.assertEqual(state, {"numel_calls": 1, "item_calls": 1, "nested_depths": [2]})
                self.assertEqual(gate.events, [("enter", 1), ("enter", 2), ("exit", 2, None), ("exit", 1, None)])
                self.assert_released(gate)

    def test_06_non_scalar_numel_rejected_before_item(self):
        for count in (0, 2):
            with self.subTest(numel=count):
                obj, gate, state = instance(f32(1.0), count=count)
                with self.assertRaisesRegex(ValueError, "^only one element tensors can be converted to Python scalars$"):
                    int(obj)
                self.assertEqual(state, {"numel_calls": 1, "item_calls": 0, "nested_depths": []})
                self.assertEqual(gate.events, [("enter", 1), ("exit", 1, "ValueError")])
                self.assert_released(gate)

    def test_07_f32_nan_and_infinity_python_exceptions(self):
        for label, value in (("nan", f32(float("nan"))), ("positive-infinity", f32(float("inf"))), ("negative-infinity", f32(float("-inf")))):
            with self.subTest(sample=label):
                try:
                    int(value)
                except (ValueError, OverflowError) as baseline:
                    expected_type, expected_message = type(baseline), str(baseline)
                else:
                    self.fail("Python reference scalar unexpectedly converted")
                obj, gate, state = instance(value)
                with self.assertRaises(expected_type) as observed:
                    int(obj)
                self.assertEqual(str(observed.exception), expected_message)
                self.assertEqual(state["item_calls"], 1)
                self.assertEqual(state["nested_depths"], [2])
                self.assertEqual(gate.events[-1], ("exit", 1, expected_type.__name__))
                self.assert_released(gate)

    def test_08_original_item_exception_and_reentrant_lock_exit(self):
        class OriginalItemError(RuntimeError):
            pass
        original = OriginalItemError("original item failure")
        obj, gate, state = instance(f32(1.0), error=original)
        with self.assertRaises(OriginalItemError) as observed:
            int(obj)
        self.assertIs(observed.exception, original)
        self.assertEqual(state, {"numel_calls": 1, "item_calls": 1, "nested_depths": [2]})
        self.assertEqual(gate.events, [("enter", 1), ("enter", 2),
                                      ("exit", 2, "OriginalItemError"), ("exit", 1, "OriginalItemError")])
        self.assert_released(gate)


def main():
    global V, CONTEXT, ISOLATED
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12), "CPython3.12")
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode and sys.flags.optimize == 0, "isolated -I -S -B and optimize zero")
    root = Path(args.root).resolve(strict=True)
    need(args.input == PREFIX + "static/input.json", "fixed C4 input path")
    input_raw = stable_read(root, args.input, bound=65536)
    data = strict_json(input_raw)
    need(data["program"] == VERIFIER_PIN, "fixed new verifier identity")
    verifier_raw = read_pin(root, VERIFIER_PIN)
    need(data["test_program"]["path"] == PREFIX + "static/test_int_scalar.py" and Path(__file__).resolve() == root / data["test_program"]["path"], "actual finite test source path")
    read_pin(root, data["test_program"])
    V = types.ModuleType("_fixed_c4_int_scalar_source_verifier")
    V.__file__ = str(root / VERIFIER_PIN["path"])
    code = compile(verifier_raw, V.__file__, "exec", flags=0, dont_inherit=True, optimize=0)
    exec(code, V.__dict__)  # Verified static utility only; no import or unchecked re-read.
    CONTEXT = V.prepare(root, data)
    ISOLATED = isolated_integer_class(CONTEXT["after"], CONTEXT["method"])
    names = list(unittest.TestLoader().getTestCaseNames(IntScalarFiniteTests))
    need(names == EXPECTED, "exact eight finite test methods")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(IntScalarFiniteTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    bad = len(result.failures) + len(result.errors) + len(result.skipped) + len(result.expectedFailures) + len(result.unexpectedSuccesses)
    passed = result.wasSuccessful() and result.testsRun == 8 and bad == 0
    packet = {"schema": "heptatorch.current4403.int-scalar.finite-tests.v1",
              "status": "PASS_SOURCE_AND_ISOLATED_METHOD_ONLY" if passed else "FAIL",
              "expected_tests": 8, "tests_run": result.testsRun, "methods": names,
              "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
              "expected_failures": len(result.expectedFailures), "unexpected_successes": len(result.unexpectedSuccesses),
              "source_files_verified": data["file_count"], "full_source_bytes": data["full_file_bytes"],
              "input_identity": identity(input_raw), "method_identity": V.identity(CONTEXT["method"]),
              "source_contract_test_count": 4, "isolated_method_test_count": 4,
              "fixture_scope": "fixed C3/C4 source preservation plus isolated original __int__ with F32 roundtrip values and bool scalar stubs",
              "parent_C3_checker_invocations": 0, "client_imported": False,
              "donor_transform_executed": False, "isolated_method_executed": True,
              "native_executed": False, "complex_F64_highrank_exercised": False,
              "native_qualification": False, "numerical_qualification": False,
              "actual_CPython_source_and_isolated_method_tests": True, "python": sys.version}
    raw = (json.dumps(packet, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    need(len(raw) <= data["report_byte_limit"], "complete finite packet at most two MiB")
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
