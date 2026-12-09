#!/usr/bin/env python3
"""Exercise the POSIX-name transport failure using real archives and files."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/archive_evidence.py"
SPEC = importlib.util.spec_from_file_location("archive_evidence", SCRIPT)
ARCHIVER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ARCHIVER)


class EvidenceArchiveTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="heptatorch-archive-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.evidence = self.root / "evidence"
        self.evidence.mkdir()
        self.output = self.root / "upload"

    def pack(self, includes=None):
        return ARCHIVER.pack(self.output, {"runner-temp": self.root},
                             includes or ["runner-temp/evidence"])

    def assert_no_partial_output(self):
        self.assertFalse(self.output.exists())
        self.assertEqual(list(self.root.glob(".upload-*")), [])

    def test_colons_long_paths_modes_binary_bytes_and_checksums(self):
        name = "isolated-" + "long-" * 24 + "foldslot:inner:1:0:7fc6f56d:ffc000ef.bin"
        source = self.evidence / name
        payload = b"\x00\xff\xfe" + bytes(range(256)) * 17
        source.write_bytes(payload)
        source.chmod(0o751)
        timestamp = 1_800_000_000_123_456_789
        os.utime(source, ns=(timestamp, timestamp))
        manifest = self.pack()
        archive = self.output / ARCHIVER.ARCHIVE
        with tarfile.open(archive) as tar:
            member = tar.getmember("runner-temp/evidence/" + name)
            self.assertEqual(member.mode, 0o751)
            self.assertEqual(member.pax_headers["mtime"], "1800000000.123456789")
            self.assertEqual(tar.extractfile(member).read(), payload)
            self.assertEqual(len(tar.getmembers()), 2)
        record = next(item for item in manifest["members"] if item["kind"] == "file")
        self.assertEqual(record["path"], "runner-temp/evidence/" + name)
        self.assertEqual(record["sha256"], hashlib.sha256(payload).hexdigest())
        self.assertEqual(record["mtime_ns"], timestamp)
        self.assertEqual(source.read_bytes(), payload)
        self.assertEqual(sorted(p.name for p in self.output.iterdir()),
                         sorted([ARCHIVER.ARCHIVE, ARCHIVER.MANIFEST, ARCHIVER.CHECKSUMS]))
        for line in (self.output / ARCHIVER.CHECKSUMS).read_text().splitlines():
            digest, filename = line.split("  ")
            self.assertEqual(digest, hashlib.sha256((self.output / filename).read_bytes()).hexdigest())
        self.assertEqual(json.loads((self.output / ARCHIVER.MANIFEST).read_text()), manifest)
        self.assertEqual(manifest["archive"]["sha256"], ARCHIVER.sha256_file(archive))

    def test_symlinks_and_hardlinks_preserve_identity_without_following_targets(self):
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "unrelated").write_bytes(b"not an evidence input")
        source = self.evidence / "original"
        source.write_bytes(b"native bytes")
        os.link(source, self.evidence / "shared")
        (self.evidence / "external-link").symlink_to(outside, target_is_directory=True)
        (self.evidence / "relative-link").symlink_to("original")
        (self.evidence / "broken-link").symlink_to("absent:target")
        manifest = self.pack()
        with tarfile.open(self.output / ARCHIVER.ARCHIVE) as tar:
            external = tar.getmember("runner-temp/evidence/external-link")
            self.assertTrue(external.issym())
            self.assertEqual(external.linkname, str(outside))
            self.assertTrue(tar.getmember("runner-temp/evidence/broken-link").issym())
            shared = tar.getmember("runner-temp/evidence/shared")
            self.assertTrue(shared.islnk())
            self.assertEqual(shared.linkname, "runner-temp/evidence/original")
            self.assertEqual(tar.extractfile(shared).read(), b"native bytes")
            self.assertFalse(any("unrelated" in name for name in tar.getnames()))
        self.assertEqual(sum(item["kind"] == "symlink" for item in manifest["members"]), 3)
        self.assertEqual(source.stat().st_ino, (self.evidence / "shared").stat().st_ino)

    def test_partial_failed_run_records_absent_inputs(self):
        (self.evidence / "compiler-stderr").write_text("compiler exited 2\n")
        manifest = self.pack(["runner-temp/evidence", "runner-temp/never-built"])
        self.assertEqual(manifest["missing_inputs"], ["runner-temp/never-built"])
        self.assertEqual(manifest["qualification"], "transport-only")

    def test_empty_and_all_missing_inputs_do_not_publish(self):
        for includes in (["runner-temp/evidence"], ["runner-temp/missing"]):
            with self.subTest(includes=includes), self.assertRaisesRegex(ValueError, "no evidence"):
                self.pack(includes)
            self.assert_no_partial_output()

    def test_special_file_failure_removes_the_incomplete_bundle(self):
        (self.evidence / "a-regular").write_bytes(b"already written before failure")
        os.mkfifo(self.evidence / "z-fifo")
        with self.assertRaisesRegex(ValueError, "unsupported evidence file type"):
            self.pack()
        self.assert_no_partial_output()

    def test_changing_file_fails_without_publishing_a_partial_tar(self):
        source = self.evidence / "changing"
        source.write_bytes(b"original")
        original_read = ARCHIVER.DigestReader.read

        def read_then_change(reader, size=-1):
            data = original_read(reader, size)
            with source.open("ab") as stream:
                stream.write(b"changed")
            return data

        with mock.patch.object(ARCHIVER.DigestReader, "read", read_then_change):
            with self.assertRaisesRegex(ValueError, "changed while reading"):
                self.pack()
        self.assert_no_partial_output()

    def test_include_cannot_traverse_a_symlink_or_escape_a_root(self):
        (self.root / "alias").symlink_to(self.evidence, target_is_directory=True)
        for includes in (["runner-temp/alias/file"], ["runner-temp/../outside"],
                         ["/runner-temp/evidence"], ["runner-temp/evidence//file"]):
            with self.subTest(includes=includes), self.assertRaises(ValueError):
                self.pack(includes)
            self.assert_no_partial_output()

    def test_overlapping_inputs_and_output_inside_input_are_rejected(self):
        (self.evidence / "data").write_bytes(b"data")
        with self.assertRaisesRegex(ValueError, "overlapping"):
            self.pack(["runner-temp/evidence", "runner-temp/evidence/data"])
        self.assert_no_partial_output()
        with self.assertRaisesRegex(ValueError, "output must not be inside"):
            ARCHIVER.pack(self.evidence / "upload", {"runner-temp": self.root},
                          ["runner-temp/evidence"])
        self.assertFalse((self.evidence / "upload").exists())

    def test_existing_bundle_is_not_overwritten(self):
        self.output.mkdir()
        sentinel = self.output / "keep"
        sentinel.write_bytes(b"existing evidence")
        with self.assertRaises(FileExistsError):
            self.pack()
        self.assertEqual(sentinel.read_bytes(), b"existing evidence")

    def test_command_line_writes_an_uploadable_bundle(self):
        (self.evidence / "case:1").write_bytes(b"case bytes")
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SCRIPT),
                                 "--root", "runner-temp=" + str(self.root),
                                 "--include", "runner-temp/evidence",
                                 "--output", str(self.output)],
                                capture_output=True, text=True, timeout=10, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        self.assertEqual(summary["status"], "EVIDENCE_ARCHIVED")
        self.assertEqual(summary["qualification"], "transport-only")

    def test_actual_workflow_archiver_preserves_every_original_evidence_input(self):
        gate_spec = importlib.util.spec_from_file_location(
            "native_evidence_gate", ROOT / "tests/test_native_evidence_gate.py")
        gate = importlib.util.module_from_spec(gate_spec)
        gate_spec.loader.exec_module(gate)
        workflow = (ROOT / ".github/workflows/native-extensions.yml").read_text()
        job = workflow.split("  native-integration:\n", 1)[1]
        steps = gate.steps(job)
        named = {gate.value(step, "name"): step for step in steps}
        archive = named["Archive complete native evidence with original POSIX names"]
        self.assertEqual(gate.value(archive, "if"), "always()")
        self.assertIsNone(gate.value(archive, "continue-on-error"))
        script = gate.literal(archive, "run")
        inputs = re.findall(r"--include ([a-zA-Z0-9_./-]+)", script)
        self.assertEqual(inputs, ["runner-temp/heptatorch-fixed858",
            "runner-temp/heptatorch-native-extensions",
            "runner-temp/heptatorch-pytorch-install.json",
            "runner-temp/heptatorch-oracle-preparation.json",
            "workspace/build/pytorch-install.json",
            "workspace/build/pytorch-reference-support-install.json",
            "workspace/build/pytorch-reference-wheel.whl",
            "workspace/build/pytorch-reference-installed"])
        uploads = [step for step in steps if gate.value(step, "uses") == gate.UPLOAD]
        self.assertEqual(len(uploads), 2)
        for upload in uploads:
            self.assertLess(steps.index(archive), steps.index(upload))
            self.assertEqual(gate.literal(upload, "path").splitlines(), [
                "${{ runner.temp }}/heptatorch-evidence-upload/" + name
                for name in (ARCHIVER.ARCHIVE, ARCHIVER.MANIFEST, ARCHIVER.CHECKSUMS)])
        self.assertEqual(workflow.count("      - tools/archive_evidence.py\n"), 2)
        self.assertIn("            /tools/archive_evidence.py\n", workflow)
        self.assertIn("            /tests/artifact_archive/\n", workflow)
        self.assertIn("python3.12 -I -S -B tests/artifact_archive/test_archive_evidence.py", workflow)
        native = self.root / "heptatorch-native-extensions"
        native.mkdir()
        (native / "foldslot:inner:1:0.bin").write_bytes(b"original workflow evidence")
        workspace = self.root / "workspace"
        workspace.mkdir()
        shim = self.root / "bin"
        shim.mkdir()
        (shim / "python3.12").symlink_to(sys.executable)
        env = {"PATH": str(shim) + os.pathsep + os.defpath, "LC_ALL": "C",
               "RUNNER_TEMP": str(self.root), "GITHUB_WORKSPACE": str(workspace)}
        result = subprocess.run([shutil.which("bash"), "--noprofile", "--norc", "-c", script],
                                cwd=ROOT, env=env, capture_output=True, text=True,
                                timeout=10, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((self.root / "heptatorch-evidence-upload/manifest.json").read_text())
        self.assertEqual(manifest["requested_inputs"], inputs)
        self.assertEqual(manifest["missing_inputs"], [item for item in inputs if item != inputs[1]])


if __name__ == "__main__":
    unittest.main(verbosity=2)
