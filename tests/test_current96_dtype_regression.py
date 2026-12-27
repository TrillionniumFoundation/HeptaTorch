"""Integrity checks for portable workers; these are not native case results."""
from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import weakref

ENTRY = Path(__file__).absolute().parents[1] / "tools/current_runtime/dtype_regression_r47.py"
SPEC = importlib.util.spec_from_file_location("dtype_regression", ENTRY)
D = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)


class DtypeRegressionTests(unittest.TestCase):
    def test_all_three_original_workers_keep_every_test_function(self):
        with tempfile.TemporaryDirectory() as temporary:
            records = D.R.Records(Path(temporary), None)
            records.extended(D.R.MESSAGES_REFERENCE)
            archive = records.extended_archive
            for kind in D.COUNTS:
                descriptor = archive.pin_path(D.WORKER_ROOT + "NATIVE_" + kind.upper() + ".py")
                source = records.extended(descriptor)
                adapted, receipt = D.adapt_worker(source, kind)
                compile(adapted, str(ENTRY), "exec")
                self.assertEqual(D.functions(source), D.functions(adapted))
                self.assertTrue(receipt["all_original_functions_byte_identical"])
                self.assertFalse(receipt["test_population_changed"])
                self.assertFalse(receipt["numerical_tolerances_changed"])
                self.assertIn(b"VALIDATOR.check_inputs", adapted)
                self.assertIn(b'for e in list(watched.values()):read(e)', adapted)
                self.assertNotIn(b'H=json.loads(read(q["combined_handoff"]));', adapted)
                self.assertIn(b'report["replay"]=replay()', adapted)

    def test_missing_original_binding_anchor_is_rejected(self):
        with self.assertRaises(ValueError):
            D.adapt_worker(b'print("not an original dtype worker")\n', "all680")

    def test_six_group_population_is_explicit(self):
        self.assertEqual(set(D.REFERENCES), set(D.COUNTS))
        self.assertEqual(2 * sum(D.COUNTS.values()), 5176)

    def test_large_report_is_released_before_trace_archival(self):
        class ObservedReport(dict):
            pass

        observed = []

        def decode_report(raw):
            result = ObservedReport(status="PASS_ORIGINAL_WORKER", matched=680, captured=680,
                                    replay={"all_wire_bytes_equal": True})
            observed.append(weakref.ref(result))
            return result

        def archive(directory):
            self.assertIsNone(observed[0](), "large parsed report retained during compression")
            return {"status": "PASS"}

        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            (directory / "actual").mkdir()
            (directory / "actual/REPORT.json").write_text("{}\n")
            with patch.object(D.R, "run_process", return_value={"status": "PASS"}), \
                 patch.object(D.R, "decode", side_effect=decode_report), \
                 patch.object(D.R, "archive_cases", side_effect=archive), redirect_stdout(io.StringIO()):
                result = D.run_group(directory, {}, 680)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["matched"], 680)


if __name__ == "__main__":
    unittest.main()
