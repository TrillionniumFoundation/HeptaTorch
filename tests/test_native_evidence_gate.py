#!/usr/bin/env python3
"""Execute the recovery and extension workflows' actual Bash evidence gates.

Only Python's standard library and Bash are required. The small extractor
accepts this workflow's explicit block layout; it is not a YAML interpreter.
Tests fail if the expected step structure changes, rather than executing a
separately copied approximation of the production gate.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/native-recovery.yml"
PRIMARY = "Retain exact native inputs, executed streams, and every failure"
RETRY = "Retry native evidence upload once after a transport failure"
GATE = "Require a finalized native evidence artifact"
PRODUCER = "Execute the pinned recovery scope and retain profile outcomes"
UPLOAD = "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
DIGEST = "a" * 64
FIELDS = ("PRIMARY_OUTCOME", "PRIMARY_ARTIFACT_ID", "PRIMARY_ARTIFACT_DIGEST",
          "RETRY_OUTCOME", "RETRY_ARTIFACT_ID", "RETRY_ARTIFACT_DIGEST")


def steps(text):
    if text.count("    steps:\n") != 1:
        raise ValueError("expected one recovery job with explicit steps")
    locations = list(re.finditer(r"^      - (?:name|uses): .+$", text, re.M))
    if not locations:
        raise ValueError("no explicit recovery steps")
    return [text[item.start():locations[i + 1].start()
                 if i + 1 < len(locations) else len(text)]
            for i, item in enumerate(locations)]


def value(step, key):
    matches = re.findall(r"^(?:      - |        )" + re.escape(key)
                         + r": ([^\n]*)$", step, re.M)
    if len(matches) > 1:
        raise ValueError("duplicate step property: " + key)
    return matches[0] if matches else None


def literal(step, key):
    lines = step.splitlines(keepends=True)
    markers = [(i, match.group(1)) for i, line in enumerate(lines)
               if (match := re.fullmatch(r"( {8}| {10})" + re.escape(key)
                                          + r": \|\n", line))]
    if len(markers) != 1:
        raise ValueError("expected one literal block: " + key)
    index, indentation = markers[0]
    body_prefix = indentation + "  "
    result = []
    for line in lines[index + 1:]:
        if not line.strip():
            result.append("\n")
        elif line.startswith(body_prefix):
            result.append(line[len(body_prefix):])
        else:
            break
    if not result:
        raise ValueError("empty literal block: " + key)
    return "".join(result).rstrip() + "\n"


class NativeEvidenceGateTest(unittest.TestCase):
    workflow = WORKFLOW
    job = None
    primary = PRIMARY
    retry = RETRY
    gate = GATE
    producer = PRODUCER
    compression = "0"
    artifact_name = "native-recovery-${{ matrix.scope }}-${{ github.sha }}"
    failure_message = "did not produce a finalized artifact"
    summary_prefix = "Native evidence finalized by "

    @classmethod
    def setUpClass(cls):
        cls.workflow_text = cls.workflow.read_text(encoding="utf-8")
        cls.text = cls.workflow_text
        if cls.job is not None:
            headers = list(re.finditer(r"^  ([A-Za-z][A-Za-z0-9_-]*):\n", cls.text, re.M))
            matches = [(i, header) for i, header in enumerate(headers)
                       if header.group(1) == cls.job]
            if len(matches) != 1:
                raise ValueError("expected one explicit workflow job: " + cls.job)
            index, header = matches[0]
            end = headers[index + 1].start() if index + 1 < len(headers) else len(cls.text)
            cls.text = cls.text[header.start():end]
        cls.steps = steps(cls.text)
        cls.named = {}
        for step in cls.steps:
            name = value(step, "name")
            if name is not None:
                if name in cls.named:
                    raise ValueError("duplicate step name: " + name)
                cls.named[name] = step
        cls.script = literal(cls.named[cls.gate], "run")
        cls.bash = shutil.which("bash")
        if cls.bash is None:
            raise RuntimeError("Bash is required to execute the real workflow gate")

    def execute_gate(self, expected_attempt=None, **overrides):
        with tempfile.TemporaryDirectory(prefix="native-evidence-gate-") as tmp:
            summary = Path(tmp) / "summary.md"
            env = {"PATH": os.defpath, "LC_ALL": "C", "GITHUB_STEP_SUMMARY": str(summary)}
            env.update({field: "" for field in FIELDS})
            env.update({"PRIMARY_OUTCOME": "skipped", "RETRY_OUTCOME": "skipped"})
            self.assertFalse(set(overrides) - set(FIELDS))
            env.update(overrides)
            result = subprocess.run(
                [self.bash, "--noprofile", "--norc", "-c", self.script],
                cwd=tmp, env=env, capture_output=True, text=True,
                timeout=10, check=False)
            observed_summary = summary.read_text() if summary.exists() else ""
            self.assertEqual(result.stdout, "")
            if expected_attempt is None:
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(self.failure_message, result.stderr)
                self.assertEqual(observed_summary, "")
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                prefix = "PRIMARY" if expected_attempt == "primary" else "RETRY"
                self.assertEqual(observed_summary,
                    self.summary_prefix + expected_attempt + " upload: artifact "
                    + env[prefix + "_ARTIFACT_ID"] + ", SHA-256 "
                    + env[prefix + "_ARTIFACT_DIGEST"] + ".\n")

    def test_real_bash_syntax(self):
        result = subprocess.run([self.bash, "--noprofile", "--norc", "-n"],
                                input=self.script, text=True, capture_output=True,
                                timeout=10, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_primary_success(self):
        self.execute_gate("primary", PRIMARY_OUTCOME="success",
                          PRIMARY_ARTIFACT_ID="16133472801", PRIMARY_ARTIFACT_DIGEST=DIGEST)

    def test_retry_success(self):
        self.execute_gate("retry", PRIMARY_OUTCOME="failure", RETRY_OUTCOME="success",
                          RETRY_ARTIFACT_ID="16133701326", RETRY_ARTIFACT_DIGEST="b" * 64)

    def test_primary_is_preferred_when_both_have_valid_receipts(self):
        self.execute_gate("primary", PRIMARY_OUTCOME="success", PRIMARY_ARTIFACT_ID="1",
                          PRIMARY_ARTIFACT_DIGEST=DIGEST, RETRY_OUTCOME="success",
                          RETRY_ARTIFACT_ID="2", RETRY_ARTIFACT_DIGEST="b" * 64)

    def test_no_successful_upload_is_rejected(self):
        for primary in ("", "skipped", "cancelled", "failure"):
            for retry in ("", "skipped", "cancelled", "failure"):
                with self.subTest(primary=primary, retry=retry):
                    self.execute_gate(PRIMARY_OUTCOME=primary, RETRY_OUTCOME=retry)

    def test_failure_with_stale_valid_outputs_is_rejected(self):
        self.execute_gate(PRIMARY_OUTCOME="failure", PRIMARY_ARTIFACT_ID="1",
                          PRIMARY_ARTIFACT_DIGEST=DIGEST, RETRY_OUTCOME="failure",
                          RETRY_ARTIFACT_ID="2", RETRY_ARTIFACT_DIGEST=DIGEST)

    def test_success_requires_a_valid_artifact_id(self):
        for prefix in ("PRIMARY", "RETRY"):
            for invalid in ("", "0", "-1", "01", "abc", "1 2", "12\n3"):
                with self.subTest(attempt=prefix, invalid=invalid):
                    self.execute_gate(**{prefix + "_OUTCOME": "success",
                        prefix + "_ARTIFACT_ID": invalid,
                        prefix + "_ARTIFACT_DIGEST": DIGEST})

    def test_success_requires_the_complete_digest(self):
        for prefix in ("PRIMARY", "RETRY"):
            for invalid in ("", "a" * 63, "a" * 65, "g" * 64,
                            "sha256:" + DIGEST, DIGEST + "\n"):
                with self.subTest(attempt=prefix, invalid=invalid):
                    self.execute_gate(**{prefix + "_OUTCOME": "success",
                        prefix + "_ARTIFACT_ID": "1",
                        prefix + "_ARTIFACT_DIGEST": invalid})

    def test_receipt_fields_cannot_be_combined_across_attempts(self):
        self.execute_gate(PRIMARY_OUTCOME="success", PRIMARY_ARTIFACT_ID="1",
                          RETRY_OUTCOME="success", RETRY_ARTIFACT_DIGEST=DIGEST)

    def test_failure_outcomes_cannot_borrow_another_attempts_fields(self):
        self.execute_gate(PRIMARY_OUTCOME="success", RETRY_OUTCOME="failure",
                          RETRY_ARTIFACT_ID="1", RETRY_ARTIFACT_DIGEST=DIGEST)

    def test_only_one_bounded_retry_uses_the_same_inputs(self):
        primary, retry = self.named[self.primary], self.named[self.retry]
        uploads = [step for step in self.steps if value(step, "uses") == UPLOAD]
        self.assertEqual(uploads, [primary, retry])
        self.assertEqual(value(primary, "id"), "native-evidence")
        self.assertEqual(value(retry, "id"), "native-evidence-retry")
        self.assertEqual(value(primary, "if"), "always()")
        self.assertEqual(value(retry, "if"),
                         "${{ always() && steps.native-evidence.outcome == 'failure' }}")
        self.assertEqual(literal(primary, "path"), literal(retry, "path"))
        for option in ("if-no-files-found: error", "compression-level: " + self.compression,
                       "retention-days: 14"):
            self.assertEqual(primary.count("          " + option + "\n"), 1)
            self.assertEqual(retry.count("          " + option + "\n"), 1)
        for step in uploads:
            self.assertNotRegex(step, r"(?m)^\s+overwrite:")
            self.assertEqual(value(step, "continue-on-error"), "true")
        self.assertIn("          name: " + self.artifact_name + "\n", primary)
        self.assertIn("          name: " + self.artifact_name + "-retry-${{ github.run_attempt }}\n", retry)

    def test_numeric_and_build_failures_cannot_be_masked(self):
        self.assertIn(self.producer, self.named)
        producer = self.named[self.producer]
        self.assertIn("set -euo pipefail\n", literal(producer, "run"))
        for step in self.steps:
            if value(step, "name") not in (self.primary, self.retry):
                with self.subTest(step=value(step, "name") or value(step, "uses")):
                    self.assertIsNone(value(step, "continue-on-error"))
        self.assertEqual(re.findall(r"(?m)^\s*continue-on-error:.*$", self.workflow_text),
                         ["        continue-on-error: true"] * 2)
        self.assertNotRegex(self.workflow_text, r"(?m)^\s*continue-on-error:\s*\$")

    def test_final_gate_is_unconditional_and_bound_to_action_outputs(self):
        gate = self.named[self.gate]
        self.assertEqual(self.steps[-1], gate)
        self.assertEqual(value(gate, "if"), "always()")
        self.assertEqual(value(gate, "shell"), "bash")
        observed = dict(re.findall(r"(?m)^          ([A-Z_]+): (.+)$", gate))
        expected = {}
        for prefix, step_id in (("PRIMARY", "native-evidence"), ("RETRY", "native-evidence-retry")):
            expected[prefix + "_OUTCOME"] = "${{ steps." + step_id + ".outcome }}"
            for field, output in (("ARTIFACT_ID", "artifact-id"), ("ARTIFACT_DIGEST", "artifact-digest")):
                expected[prefix + "_" + field] = "${{ steps." + step_id + ".outputs." + output + " }}"
        self.assertEqual(observed, expected)

    def test_complete_numeric_scope_is_retained(self):
        inventory = re.findall(r"(?m)^        scope: \[([^\]]+)\]$", self.text)
        self.assertEqual(len(inventory), 1)
        observed = [item.strip() for item in inventory[0].split(",")]
        expected = ["f32-bits", "f64-strided", "f64-quiet", "sign-frac", "half-abs",
                    "half-abs-rank2", "half-abs-transpose", "half-sign", "half-rounding",
                    "half-square", "half-reciprocal", "half-sqrt", "half-strided-view",
                    "half-view-arithmetic", "half-view-unary", "half-view-sqrt",
                    "half-view-abs", "half-sigmoid", "half-tanh", "half-exp",
                    "unary-strided", "square-strided", "reciprocal-autograd",
                    "empty-f32-view", "integration", "view-integration"]
        self.assertEqual(observed, expected)


class NativeExtensionEvidenceGateTest(NativeEvidenceGateTest):
    workflow = ROOT / ".github/workflows/native-extensions.yml"
    job = "native-integration"
    primary = "Retain complete native execution and failures"
    retry = "Retry a failed evidence upload once"
    gate = "Require the finalized execution artifact"
    producer = "Require all original 31 and complete LeakyReLU with three witnesses"
    compression = "6"
    artifact_name = "native-extensions-${{ github.sha }}"
    failure_message = "has no finalized artifact ID and digest"
    summary_prefix = "Native execution retained by "

    def test_complete_numeric_scope_is_retained(self):
        script = literal(self.named[self.producer], "run")
        self.assertIn("python3.12 -I -S -B tools/current_runtime/parameterized_leaky_relu_integration/ci.py", script)
        self.assertIn('--prepared-runtime "$RUNNER_TEMP/heptatorch-fixed858"', script)
        self.assertIn('--oracle-python "$RUNNER_TEMP/heptatorch-oracle/bin/python"', script)
        self.assertIn('--strict-oracle-python "$RUNNER_TEMP/heptatorch-oracle/bin/python"', script)
        self.assertIn('--oracle-lock "$RUNNER_TEMP/heptatorch-oracle.lock"', script)
        self.assertIn('--install-report "$RUNNER_TEMP/heptatorch-pytorch-install.json"', script)
        self.assertNotIn("continue-on-error", script)
        self.assertRegex(self.text, r"(?m)^    needs: evidence-gate$")
        self.assertEqual(self.text.count('      ATEN_CPU_CAPABILITY: avx2\n'), 1)
        for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            self.assertEqual(self.text.count('      ' + variable + ': "1"\n'), 1)
        excluded = "      - '!tools/current_runtime/**/evidence/**'\n"
        baseline = "      - tools/current_runtime/native_integration/evidence/qualify/qualification.json\n"
        path_blocks = re.findall(r"(?m)^    paths:\n((?:      - [^\n]+\n)+)", self.workflow_text)
        self.assertEqual(len(path_blocks), 2)
        for block in path_blocks:
            self.assertEqual(block.count(excluded), 1)
            self.assertEqual(block.count(baseline), 1)
            self.assertLess(block.index(excluded), block.index(baseline),
                            "the actual original-frame baseline must still trigger all32")
            for dependency in ("validation/unified-round-arg-20261204/archive.json",
                               "validation/unified-round-arg-20261204/evidence.tar.xz.part*"):
                self.assertEqual(block.count("      - " + dependency + "\n"), 1,
                                 "fixed native tool and parent recovery inputs must trigger all32")


if __name__ == "__main__":
    unittest.main(verbosity=2)
