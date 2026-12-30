#!/usr/bin/env python3
"""Production entry regression checks. No native tool or Torch process runs."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
ENTRY = ROOT / "tools/current_runtime/current110.py"
PACKAGE = ROOT / "runtime/current110"
spec = importlib.util.spec_from_file_location("_current110_entry_test_subject", ENTRY)
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)


class EntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory(prefix="heptatorch-current110-entry-")
        cls.root = Path(cls.directory.name)
        cls.package = cls.root / "source"
        shutil.copytree(PACKAGE, cls.package)
        cls.profile = E.parse((cls.package / "PROFILE.json").read_bytes())

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    @contextlib.contextmanager
    def changed(self, relative, raw):
        path = self.package / relative
        old = path.read_bytes()
        try:
            path.write_bytes(raw)
            yield path
        finally:
            path.write_bytes(old)

    def test_01_complete_source_and_all_original_limits(self):
        with mock.patch("subprocess.Popen", side_effect=AssertionError("source check launched a process")):
            result = E.check(E.load(self.package))
        self.assertEqual(result["status"], "PASS_COMPLETE110_SOURCE_ONLY")
        self.assertEqual(result["source_files"], 110)
        self.assertEqual(result["source_bytes"], 32967803)
        self.assertEqual(result["source"]["functions"], 4470)
        self.assertEqual(result["source"]["complete_core_bodies_matched"], 4470)
        self.assertEqual(result["source"]["units_planned"], 64)
        self.assertEqual(result["source"]["blocks"], 44441)
        self.assertEqual(result["source"]["instructions"], 210404)
        self.assertEqual(len(result["original14_limits"]), 14)
        self.assertFalse(result["native_tools_executed"])
        self.assertFalse(result["runtime_qualified"])
        self.assertIsNone(result["native_sha256"])
        self.assertIsNone(result["expected_native_sha256"])

    def test_02_explicit_both_client_paths(self):
        for name, folder in (("matching", "client14"), ("canonical", "canonical-client14")):
            with self.subTest(client=name), contextlib.redirect_stdout(io.StringIO()) as output:
                code = E.main(["--package", str(self.package), "client-path", "--client", name])
            self.assertEqual(code, 0)
            self.assertEqual(output.getvalue(), str(self.package / folder) + "\n")

    def test_03_same_size_client_tamper_rejected(self):
        name = "client14/heptatorch/_tensor.py"
        raw = (self.package / name).read_bytes()
        with self.changed(name, b"!" + raw[1:]):
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                E.load(self.package)

    def test_04_missing_original_unit_rejected(self):
        path = self.package / "source82/tools/current_runtime/source/units/owners.hepta"
        saved = self.root / "owners.saved"
        path.rename(saved)
        try:
            with self.assertRaisesRegex(ValueError, "membership differs"):
                E.load(self.package)
        finally:
            saved.rename(path)

    def test_05_extra_executable_source_rejected(self):
        for name in ("client14/heptatorch/_extra.py", "source82/tools/current_runtime/source/units/extra.hepta"):
            path = self.package / name
            with self.subTest(path=name):
                path.write_bytes(b"extra\n")
                try:
                    with self.assertRaisesRegex(ValueError, "membership differs"):
                        E.load(self.package)
                finally:
                    path.unlink()

    def test_06_source_symlink_rejected(self):
        path = self.package / "client14/heptatorch/_grad_mode.py"
        saved = self.root / "grad_mode.saved"
        path.rename(saved)
        try:
            path.symlink_to(saved)
            with self.assertRaises(ValueError):
                E.load(self.package)
        finally:
            path.unlink()
            saved.rename(path)

    def test_07_generated_builder_cache_is_never_executed(self):
        folder = self.package / "source82/tools/current_runtime/__pycache__"
        folder.mkdir(exist_ok=True)
        cache = folder / ("build." + sys.implementation.cache_tag + ".pyc")
        cache.write_bytes(b"not executable Python bytecode")
        try:
            context = E.load(self.package)
            self.assertEqual(context["ignored"], [cache.relative_to(self.package).as_posix()])
            self.assertEqual(context["builder"].LIMITS, self.profile["original14_limits"])
        finally:
            cache.unlink()
            folder.rmdir()


    def test_08_same_bytes_replacement_after_snapshot_rejected(self):
        context = E.load(self.package)
        path = self.package / "client14/heptatorch/_grad_mode.py"
        raw = path.read_bytes()
        before = path.stat()
        path.write_bytes(raw)
        os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns + 1))
        with self.assertRaisesRegex(ValueError, "production input changed"):
            E.recheck(context)

    def test_09_alien_tool_rejected_before_output(self):
        tool = self.root / "unrecognized-compiler"
        tool.write_bytes(b"x" * 729088)
        output = self.root / "refused-native"
        context = E.load(self.package)
        with mock.patch("subprocess.Popen", side_effect=AssertionError("unrecognized tool executed")):
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                E.build(context, tool, tool, output)
        self.assertFalse(output.exists())
        tool.unlink()

    def test_10_missing_tool_rejected_before_output(self):
        output = self.root / "missing-tool-output"
        with self.assertRaises(FileNotFoundError):
            E.build(E.load(self.package), self.root / "absent", self.root / "absent2", output)
        self.assertFalse(output.exists())

    def test_11_existing_or_in_source_output_refused(self):
        context = E.load(self.package)
        existing = self.root / "existing-output"
        existing.mkdir()
        (existing / "keep").write_bytes(b"unchanged")
        for output in (existing, self.package / "new-output"):
            with self.subTest(output=str(output)):
                with self.assertRaisesRegex(ValueError, "fresh build output"):
                    E.build(context, self.root / "absent", self.root / "absent", output)
        self.assertEqual((existing / "keep").read_bytes(), b"unchanged")
        self.assertFalse((self.package / "new-output").exists())

    def test_12_profile_claim_and_helper_tamper_refused(self):
        profile_path = "PROFILE.json"
        raw = (self.package / profile_path).read_bytes()
        with self.changed(profile_path, raw.replace(b'"runtime_qualified": false', b'"runtime_qualified": true')):
            with self.assertRaises(ValueError):
                E.load(self.package)
        helper = self.profile["builder"]["path"]
        raw = (self.package / helper).read_bytes()
        with self.changed(helper, raw.replace(b"9bfa0583", b"00000000")):
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                E.load(self.package)

    def test_13_canonical_relative_paths_only(self):
        for name in ("", "/tmp/outside", "../outside", "a/../outside", "a//b"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    E.relative(self.package, name)

    def test_14_optimized_interpreter_refused(self):
        process = subprocess.run([sys.executable, "-I", "-S", "-B", "-O", str(ENTRY),
                                  "--package", str(self.package), "check"],
                                 capture_output=True, timeout=15, cwd=self.root)
        self.assertEqual(process.returncode, 1)
        result = json.loads(process.stderr)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("assertions must be enabled", result["error"])

    def test_15_original_default_and_optional_make_target(self):
        raw = (ROOT / "Makefile").read_bytes()
        self.assertEqual(E.identity(raw[:127772])["sha256"],
                         "5c7a0d16675bcca8650360a467884c2b3d02361efb3ab616d87bf9fe6dd3e968")
        process = subprocess.run(["make", "--no-print-directory", "-n", "current110-source"],
                                 cwd=ROOT, capture_output=True, timeout=15)
        self.assertEqual(process.returncode, 0, process.stderr.decode())
        self.assertIn(b"python3 -I -S -B tools/current_runtime/current110.py check", process.stdout)
        self.assertIn(b".DEFAULT_GOAL := all", raw)
        self.assertIn(b"all: current-runtime", raw)


if __name__ == "__main__":
    unittest.main(verbosity=2)
