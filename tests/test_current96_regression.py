"""Check comparison gates, exact recovery and lossless failure-preserving traces."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ENTRY = Path(__file__).absolute().parents[1] / "tools/current_runtime/regression_r47.py"
SPEC = importlib.util.spec_from_file_location("retained_regression_tests", ENTRY)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def case_directory(root):
    case = root / "actual/case"
    case.mkdir(parents=True)
    (case / "RESULT.json").write_text('{"status":"observed"}\n')
    (case / "wire.bin").write_bytes(bytes(range(256)) * 100)
    return case


class RegressionIntegrityTests(unittest.TestCase):
    def test_archive_preserves_every_member_and_case_result(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = case_directory(root)
            original = {p.relative_to(root / "actual").as_posix(): p.read_bytes() for p in case.iterdir()}
            result = R.archive_cases(root)
            self.assertEqual(result["status"], "PASS")
            self.assertTrue(result["all_members_verified"])
            self.assertFalse(case.exists())
            with tarfile.open(root / result["path"], "r:gz") as archive:
                actual = {m.name: archive.extractfile(m).read() for m in archive if m.isfile()}
            self.assertEqual(actual, original)
            self.assertEqual((root / "results/case.json").read_bytes(), original["case/RESULT.json"])

    def test_corrupt_archive_never_removes_raw_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = case_directory(root)
            original_pin = R.stream_pin

            def corrupt(stream):
                actual = original_pin(stream)
                return {**actual, "sha256": "0" * 64} if isinstance(stream, tarfile.ExFileObject) else actual

            with patch.object(R, "stream_pin", side_effect=corrupt):
                with self.assertRaisesRegex(ValueError, "archived member identity"):
                    R.archive_cases(root)
            self.assertTrue((case / "wire.bin").is_file())
            self.assertTrue((root / "actual-cases.tar.gz.writing").is_file())

    def test_source_mutation_during_archive_prevents_deletion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            case = case_directory(root)
            original_pin, changed = R.stream_pin, []

            def mutate(stream):
                result = original_pin(stream)
                if isinstance(stream, tarfile.ExFileObject) and not changed:
                    (case / "wire.bin").write_bytes(b"changed after packing")
                    changed.append(True)
                return result

            with patch.object(R, "stream_pin", side_effect=mutate):
                with self.assertRaisesRegex(ValueError, "raw trace changed"):
                    R.archive_cases(root)
            self.assertTrue(case.exists())

    def test_failed_process_keeps_complete_stdout_and_stderr(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = R.run_process([sys.executable, "-c",
                                    "import sys;print('out');print('err',file=sys.stderr);sys.exit(7)"],
                                   root, "failed", 10)
            self.assertEqual(result["status"], "FAIL")
            self.assertEqual(result["exit_code"], 7)
            self.assertEqual((root / "failed.stdout.log").read_bytes(), b"out\n")
            self.assertEqual((root / "failed.stderr.log").read_bytes(), b"err\n")
            self.assertEqual(json.loads((root / "failed.process.json").read_text()), result)

    def test_comparison_failure_is_not_overruled_by_passed_count(self):
        for report in ({"cases": 42, "passed": 42, "status": "FAIL"},
                       {"cases": 42, "passed": 42, "errors": ["numerical failure"]},
                       {"cases": 42, "passed": True}):
            with self.assertRaises(ValueError):
                R.comparison_counts(report)

    def test_helper_relocation_is_one_exact_inverse(self):
        for expression in R.OWNER_EXPRESSIONS:
            original = b"helper=" + expression + b"\n"
            adapted, inverse, receipt = R.relocate_worker(original)
            self.assertEqual(inverse, original)
            self.assertTrue(receipt["exact_inverse"])
            compile(adapted, "relocated-worker", "exec")
        with self.assertRaises(ValueError):
            R.relocate_worker(b"x=Path(P[\"owner\"][\"path\"])\ny=Path(P[\"owner\"][\"path\"])\n")

    def test_original_messages_comparator_enforces_cleanup_lifetime_and_transport(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = R.Records(Path(temporary), None)
            groups = R.decode(records.get(R.GROUP_INDEX))
            group = next(group for group in groups if group["group"] == "messages42")
            _, source = records.original(group["original_comparator"])
            plan = {"cases": [{"id": "case"}]}
            expected = {"id": "case", "status": "PASS_DIAGNOSTIC_CASE",
                        "semantic": {"value": [1.0], "metadata": "fixed"}}
            observed = {**deepcopy(expected), "cleanup_audit": True,
                        "lifetime": {"all_handles_revoked": True},
                        "transport": {"clean_eof": True, "exit_code": 0, "attempted_frames": 1,
                                      "completed_frames": 1, "stderr": {"bytes": 0}}}
            reference = {"backend": "torch", "cases": [expected]}
            actual = {"backend": "native", "cases": [observed]}
            self.assertEqual(R.compare_messages(plan, reference, actual, source)["passed"], 1)
            for kind in ("cleanup", "lifetime", "transport", "metadata", "number"):
                changed = deepcopy(actual)
                case = changed["cases"][0]
                if kind == "cleanup":
                    case["cleanup_audit"] = False
                elif kind == "lifetime":
                    case["lifetime"]["all_handles_revoked"] = False
                elif kind == "transport":
                    case["transport"]["completed_frames"] = 0
                elif kind == "metadata":
                    case["semantic"]["metadata"] = "different"
                else:
                    case["semantic"]["value"][0] = 2.0
                result = R.compare_messages(plan, reference, changed, source)
                self.assertEqual(result["passed"], 0, kind)
                self.assertTrue(result["errors"], kind)

    def test_missing_messages_reference_is_recovered_with_exact_pin(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = R.Records(Path(temporary), None)
            raw = records.extended(R.MESSAGES_REFERENCE)
            self.assertEqual(R.pin(raw), R.identity(R.MESSAGES_REFERENCE))
            report = R.decode(raw)
            self.assertEqual(report["backend"], "torch")
            self.assertEqual(len(report["cases"]), 42)
            corrupted = {**R.MESSAGES_REFERENCE, "sha256": "0" * 64}
            with self.assertRaises((ValueError, AssertionError)):
                records.extended(corrupted)


if __name__ == "__main__":
    unittest.main()
