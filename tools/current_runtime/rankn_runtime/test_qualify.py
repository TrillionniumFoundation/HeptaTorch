"""Real-process failure controls for the finite candidate coordinator."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest


PATH = Path(__file__).resolve().with_name("qualify.py")
SPEC = importlib.util.spec_from_file_location("rankn_coordinator_controls", PATH)
Q = importlib.util.module_from_spec(SPEC)
exec(compile(PATH.read_bytes(), str(PATH), "exec"), Q.__dict__)


class ProcessEvidence(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.run = Q.Run(self.root / "run", 5, True)

    def tearDown(self):
        self.temporary.cleanup()

    def command(self, source):
        return [sys.executable, "-I", "-S", "-B", "-c", source]

    def test_nonzero_exit_keeps_both_exact_streams_and_failure(self):
        command = self.command("import sys; sys.stdout.buffer.write(b'prefix\\x00payload'); sys.stderr.buffer.write(b'original error\\n'); sys.exit(9)")
        with self.assertRaises(ValueError):
            self.run.run("nonzero", command)
        row = Q.document(self.run.output / "processes/nonzero.json")
        self.assertEqual(row["exit_code"], 9)
        self.assertTrue(row["started"] and row["stdout_EOF"] and row["stderr_EOF"])
        self.assertEqual((self.run.output / "processes/nonzero.stdout.bin").read_bytes(), b"prefix\x00payload")
        self.assertEqual((self.run.output / "processes/nonzero.stderr.bin").read_bytes(), b"original error\n")
        report = Q.document(self.run.output / "report.json")
        self.assertEqual(report["status"], "FAIL_RANKN_FINITE_QUALIFICATION")
        self.assertFalse(report["native_executed"] or report["torch_reference_executed"])

    def test_successful_child_with_stderr_is_preserved_but_not_final_qualification(self):
        row = self.run.run("diagnostic", self.command("import sys; print('complete'); print('test diagnostics',file=sys.stderr)"))
        self.assertEqual(row["exit_code"], 0)
        self.assertGreater(row["stderr_bytes"], 0)
        self.assertTrue(row["stdout_EOF"] and row["stderr_EOF"])
        report = Q.document(self.run.output / "report.json")
        self.assertEqual(report["status"], "FAIL_RANKN_FINITE_QUALIFICATION")
        self.assertFalse(report["original35_qualified"] or report["full_pytorch_rewrite_complete"])

    def test_timeout_kills_descendant_with_inherited_streams(self):
        # A descendant holds both pipes open. Killing only its parent would
        # block communicate() until that descendant exited 60 seconds later.
        source = "import subprocess,sys,time; subprocess.Popen([sys.executable,'-I','-S','-B','-c','import time; time.sleep(60)']); print('started',flush=True); time.sleep(60)"
        started = time.monotonic()
        with self.assertRaises(ValueError):
            self.run.run("timeout", self.command(source), timeout=1)
        self.assertLess(time.monotonic() - started, 10)
        row = Q.document(self.run.output / "processes/timeout.json")
        self.assertTrue(row["timed_out"] and row["stdout_EOF"] and row["stderr_EOF"])
        self.assertNotEqual(row["exit_code"], 0)
        self.assertEqual((self.run.output / "processes/timeout.stdout.bin").read_bytes(), b"started\n")

    def test_launch_failure_does_not_fabricate_a_child_or_eof(self):
        with self.assertRaises(FileNotFoundError):
            self.run.run("missing", [self.root / "absent-executable"])
        row = Q.document(self.run.output / "processes/missing.json")
        self.assertFalse(row["started"] or row["stdout_EOF"] or row["stderr_EOF"])
        self.assertIsNone(row["exit_code"])
        self.assertNotIn("pid", row)
        self.assertEqual(row["stdout_bytes"], 0)
        self.assertEqual(row["stderr_bytes"], 0)
        self.assertIn("FileNotFoundError", row["exception"])

    def test_existing_run_cannot_overwrite_original_report(self):
        original = (self.run.output / "report.json").read_bytes()
        with self.assertRaises(FileExistsError):
            Q.Run(self.run.output, 5, False)
        self.assertEqual((self.run.output / "report.json").read_bytes(), original)

    def test_duplicate_json_and_symlinked_evidence_refused(self):
        path = self.root / "value.json"
        for raw in (b'{"status":"PASS","status":"FAIL"}', b'{"value":NaN}', b'{"value":Infinity}'):
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                Q.document(path)
        path.write_text(json.dumps({"status": "FAIL"}))
        link = self.root / "link.json"
        link.symlink_to(path)
        with self.assertRaises(ValueError):
            Q.document(link)


if __name__ == "__main__":
    unittest.main()
