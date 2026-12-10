#!/usr/bin/env python3
"""Exercise hosted process failures and the full33 result boundary.

The small report fixtures exercise rejection logic only. They are never
written as native qualification evidence or admitted by the full33 observers.
"""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("successor_hosted_test_subject", HERE / "hosted.py")
HOSTED = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HOSTED)


def report_fixture():
    suites = [dict(suite=name, status=status, source_sha256=HOSTED.SOURCE,
                   native_sha256=HOSTED.IMAGE)
              for name, status in HOSTED.SUITE_STATUSES.items()]
    suites[-1].update(cases=9680, backward_cases=6952, runtime_controls=158)
    return dict(
        status="SCOPED_PASS", phase="complete", full_candidate_qualified=True,
        functions=1009, units=21, source_sha256=HOSTED.SOURCE, native_sha256=HOSTED.IMAGE,
        all_suites_same_image=True, all_additional_qualifications_same_image=True,
        two_cold_builds_identical=True, inputs_unchanged=True, canonical_credit=False,
        full_pytorch_rewrite_complete=False, suites=suites,
        additional_qualifications=[dict(name=name, cases=cases,
            source_sha256=HOSTED.SOURCE, native_sha256=HOSTED.IMAGE)
            for name, cases in HOSTED.SUPPLEMENTS.items()],
        threshold_physical_tail_readback_sha256="a" * 64)


class HostedProcessTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="heptatorch-hosted-controls-")
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name) / "execution"
        self.execution = HOSTED.Execution(self.output)

    def command(self, source):
        return [sys.executable, "-I", "-S", "-B", "-c", source]

    def receipt(self, name):
        return json.loads((self.output / "stages" / name / "runner.json").read_bytes())

    def test_actual_success_has_complete_process_receipt(self):
        result = self.execution.stage("success", self.command("print('actual child')"), 10)
        self.assertTrue(HOSTED.clean(result))
        self.assertEqual((self.output / "stages/success/runner.stdout").read_bytes(),
                         b"actual child\n")
        self.assertEqual(result, self.receipt("success"))
        self.assertFalse(self.execution.report["actual_complete33_qualified"])

    def test_actual_nonzero_exit_is_retained_and_rejected(self):
        with self.assertRaisesRegex(ValueError, "stage did not finish cleanly"):
            self.execution.stage("exit-nine", self.command("raise SystemExit(9)"), 10)
        receipt = self.receipt("exit-nine")
        self.assertEqual(receipt["exit_code"], 9)
        self.assertTrue(receipt["stdout_EOF"] and receipt["stderr_EOF"])
        self.assertFalse(HOSTED.clean(receipt))
        self.assertEqual(self.execution.report["stages"][0]["receipt"], receipt)

    def test_stderr_with_zero_exit_is_retained_and_rejected(self):
        with self.assertRaisesRegex(ValueError, "stage did not finish cleanly"):
            self.execution.stage("stderr", self.command(
                "import sys; sys.stderr.write('failure evidence\\n')"), 10)
        receipt = self.receipt("stderr")
        self.assertEqual(receipt["exit_code"], 0)
        self.assertEqual((self.output / "stages/stderr/runner.stderr").read_bytes(),
                         b"failure evidence\n")
        self.assertGreater(receipt["stderr_bytes"], 0)

    def test_timeout_cleans_actual_child_and_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "stage did not finish cleanly"):
            self.execution.stage("timeout", self.command("import time; time.sleep(60)"), 0.2)
        receipt = self.receipt("timeout")
        self.assertTrue(receipt["timed_out"] and receipt["forced_cleanup"])
        self.assertEqual(receipt["running_descendants_after_cleanup"], [])
        self.assertEqual(receipt["cleanup_errors"], [])
        self.assertTrue(receipt["stdout_EOF"] and receipt["stderr_EOF"])
        self.assertFalse(HOSTED.clean(receipt))

    def test_failed_launch_has_original_failure_receipt(self):
        with self.assertRaises(FileNotFoundError):
            self.execution.stage("missing-executable",
                                 [self.output / "executable-does-not-exist"], 10)
        receipt = self.receipt("missing-executable")
        self.assertFalse(receipt["started"])
        self.assertEqual(receipt["execution_error"]["type"], "FileNotFoundError")
        self.assertEqual(len(self.execution.report["stages"]), 1)

    def test_preflight_failure_writes_failure_and_nonzero_exit(self):
        output = Path(self.temporary.name) / "preflight"
        command = [sys.executable, "-I", "-S", "-B", HERE / "hosted.py", "run"]
        for name in ("prepared-runtime", "oracle-python", "strict-oracle-python",
                     "oracle-lock", "install-report"):
            command += ["--" + name, Path(self.temporary.name) / name]
        command += ["--output", output]
        result = subprocess.run([str(item) for item in command], capture_output=True,
                                cwd=HOSTED.ROOT, timeout=10, check=False)
        self.assertEqual(result.returncode, 1)
        failure = json.loads((output / "failure.json").read_bytes())
        report = json.loads((output / "report.json").read_bytes())
        self.assertEqual(failure["status"], "FAIL_HOSTED_FULL33")
        self.assertIn("FileNotFoundError", failure["traceback"])
        self.assertFalse(failure["actual_complete33_qualified"])
        self.assertEqual(report["status"], "FAIL_HOSTED_FULL33")
        self.assertFalse((output / "failure-reserve.bin").exists())


class HostedBoundaryTest(unittest.TestCase):
    def test_complete_shape_preserves_the_three_original_pass_spellings(self):
        HOSTED.verify_complete(report_fixture())
        self.assertEqual({name for name, value in HOSTED.SUITE_STATUSES.items()
                          if value == "PASS"}, {"unary", "square", "reciprocal-strided"})

    def test_incomplete_wrong_image_and_reduced_matrices_are_rejected(self):
        changes = [
            lambda report: report.update(status="RUNNING"),
            lambda report: report.update(phase="parameterized-threshold-f32"),
            lambda report: report.update(full_candidate_qualified=False),
            lambda report: report.update(functions=933),
            lambda report: report.update(native_sha256="b" * 64),
            lambda report: report["suites"].pop(),
            lambda report: report["suites"].__setitem__(0, copy.deepcopy(report["suites"][1])),
            lambda report: report["suites"][0].update(native_sha256="b" * 64),
            lambda report: report["suites"][-1].update(cases=9679),
            lambda report: report["suites"][-1].update(runtime_controls=157),
            lambda report: report["additional_qualifications"].pop(),
            lambda report: report["additional_qualifications"][1].update(cases=326),
            lambda report: report.update(threshold_physical_tail_readback_sha256=""),
            lambda report: report.update(threshold_physical_tail_readback_sha256="z" * 64),
        ]
        for index, change in enumerate(changes):
            with self.subTest(control=index):
                report = report_fixture()
                change(report)
                with self.assertRaises(ValueError):
                    HOSTED.verify_complete(report)


if __name__ == "__main__":
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError("hosted controls require the same CPython3.12 coordinator")
    unittest.main(verbosity=2)
