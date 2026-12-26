"""Eight static source-contract tests; no client module, native process, or donor execution."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import sys
import unittest

PREFIX = "continuation/main64_item_len_error_component_v1/"
VERIFIER_PIN = {"path":"continuation/main64_item_len_error_component_v1/static/verify_current_source.py","blob_sha":"2449e96f8e4e98b04579c57cd3804e66a227ce56","bytes":18447,"sha256":"66566388ac3b900df8c0c1a2d2f8fdbe4245fbd901773bd78d6ff5a784872f77"}
EXPECTED = (
    "test_01_complete_forward_inverse_and_commutation",
    "test_02_missing_original_is_rejected",
    "test_03_duplicate_original_is_rejected",
    "test_04_partial_or_already_applied_is_rejected",
    "test_05_corrupt_successor_is_rejected",
    "test_06_collateral_source_change_is_rejected",
    "test_07_other_client_change_or_omission_is_rejected",
    "test_08_full_tensor_protected_method_ast",
)
V = None
EDITS = None
MANIFEST = None
BODIES = None


def exact_read(root, pin):
    raw = (root / pin["path"]).read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {k: pin[k] for k in actual}:
        raise ValueError("static test input identity: " + pin["path"])
    return raw


def text_fixture():
    return (b"class Tensor:\n" + EDITS[0][0] + b"\n" + EDITS[1][0]
            + b"\n    def untouched(self):\n        return self.marker\n")


class SourceContractTests(unittest.TestCase):
    def test_01_complete_forward_inverse_and_commutation(self):
        before = text_fixture()
        after = V.apply_exact(before, EDITS)
        V.verify_round_trip(before, after, EDITS)
        self.assertEqual(V.inverse_exact(after, EDITS), before)
        self.assertEqual(after, V.apply_exact(before, tuple(reversed(EDITS))))
        self.assertIn(b"return self.marker", after)

    def test_02_missing_original_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique complete original"):
            V.apply_exact(text_fixture().replace(EDITS[0][0], b"", 1), EDITS)

    def test_03_duplicate_original_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique complete original"):
            V.apply_exact(text_fixture() + EDITS[0][0], EDITS)

    def test_04_partial_or_already_applied_is_rejected(self):
        before = text_fixture()
        with self.assertRaisesRegex(ValueError, "unique complete original"):
            V.apply_exact(before.replace(EDITS[0][0], EDITS[0][1], 1), EDITS)
        with self.assertRaisesRegex(ValueError, "unique complete original"):
            V.apply_exact(V.apply_exact(before, EDITS), EDITS)

    def test_05_corrupt_successor_is_rejected(self):
        after = V.apply_exact(text_fixture(), EDITS)
        self.assertIn(b"cannot be converted to Scalar", after)
        altered = after.replace(b"cannot be converted to Scalar", b"cannot be converted", 1)
        with self.assertRaisesRegex(ValueError, "inverse requires unique complete successor"):
            V.inverse_exact(altered, EDITS)

    def test_06_collateral_source_change_is_rejected(self):
        before = text_fixture()
        after = V.apply_exact(before, EDITS) + b"# unrelated source change\n"
        with self.assertRaisesRegex(ValueError, "complete forward bytes"):
            V.verify_round_trip(before, after, EDITS)

    def test_07_other_client_change_or_omission_is_rejected(self):
        old = copy.deepcopy(MANIFEST["before_client14"])
        new = copy.deepcopy(MANIFEST["after_client14"])
        expected = {x["logical_path"]: {k: x["pin"][k] for k in ("blob_sha", "bytes", "sha256")} for x in old}
        V.validate_client_rows(old, new, expected)
        changed = copy.deepcopy(new)
        changed[0]["pin"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "other client whole pin unchanged"):
            V.validate_client_rows(old, changed, expected)
        with self.assertRaisesRegex(ValueError, "complete client14 rows"):
            V.validate_client_rows(old, new[:-1], expected)

    def test_08_full_tensor_protected_method_ast(self):
        old = next(x["pin"] for x in MANIFEST["before_client14"] if x["logical_path"] == "heptatorch/_tensor.py")
        new = next(x["pin"] for x in MANIFEST["after_client14"] if x["logical_path"] == "heptatorch/_tensor.py")
        before, after = BODIES[old["path"]], BODIES[new["path"]]
        rows = V.verify_tensor_ast(before, after)
        self.assertEqual(sum(x["name"] == "requires_grad" for x in rows), 3)
        for name in ("metadata", "_metadata_native", "numel", "_values", "__bool__", "backward"):
            self.assertEqual(sum(x["name"] == name for x in rows), 1)
        original = b"Boolean value of Tensor with no values is ambiguous"
        self.assertEqual(after.count(original), 1)
        with self.assertRaisesRegex(ValueError, "complete unchanged Tensor method: __bool__"):
            V.verify_tensor_ast(before, after.replace(original, b"changed error", 1))


def main():
    global V, EDITS, MANIFEST, BODIES
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    if platform.python_implementation() != "CPython" or sys.version_info[:2] != (3, 12):
        raise ValueError("CPython3.12 required")
    if not (sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode):
        raise ValueError("isolated -I -S -B required")
    root = Path(args.root).resolve(strict=True)
    if args.input != PREFIX + "static/input.json":
        raise ValueError("fixed static input required")
    input_raw = (root / args.input).read_bytes()
    if len(input_raw) > 65536:
        raise ValueError("static input byte bound")
    data = json.loads(input_raw)
    if data["program"] != VERIFIER_PIN:
        raise ValueError("fixed verifier identity")
    exact_read(root, VERIFIER_PIN)
    if Path(__file__).resolve() != root / data["test_program"]["path"]:
        raise ValueError("actual test source path")
    exact_read(root, data["test_program"])
    spec = importlib.util.spec_from_file_location("_item_len_source_verifier", root / VERIFIER_PIN["path"])
    V = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(V)  # Only this fixed static utility; never a client or donor.
    data = V.strict_json(input_raw)
    MANIFEST = V.strict_json(V.read_pin(root, data["manifest"]))
    if data["manifest"] != V.MANIFEST_PIN:
        raise ValueError("fixed manifest")
    EDITS = tuple(V.donor_literals(V.read_pin(root, row["carrier"])) for row in MANIFEST["donors"])
    wanted = [x["pin"] for x in MANIFEST["before_client14"] + MANIFEST["after_client14"] if x["logical_path"] == "heptatorch/_tensor.py"]
    BODIES = {pin["path"]: V.read_pin(root, pin) for pin in wanted}
    names = tuple(unittest.TestLoader().getTestCaseNames(SourceContractTests))
    if names != EXPECTED:
        raise ValueError("exact eight test methods required")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(SourceContractTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    bad = len(result.failures) + len(result.errors) + len(result.skipped) + len(result.expectedFailures) + len(result.unexpectedSuccesses)
    passed = result.wasSuccessful() and result.testsRun == 8 and bad == 0
    packet = {"schema": "heptatorch.current4403.item-len.static-tests.v1",
              "status": "PASS_SOURCE_ONLY" if passed else "FAIL",
              "expected_tests": 8, "tests_run": result.testsRun, "methods": list(names),
              "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
              "expected_failures": len(result.expectedFailures), "unexpected_successes": len(result.unexpectedSuccesses),
              "fixture_scope": "seven source-text or manifest boundary tests plus one full pinned Tensor AST preservation test",
              "client_imported": False, "donor_transform_executed": False, "native_executed": False,
              "actual_CPython_source_tests": True, "python": sys.version}
    print(json.dumps(packet, sort_keys=True))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
