#!/usr/bin/env python3
"""Complete source transplant regressions in an isolated repository fixture."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "runtime/current110"


def snapshot(root, names):
    result = {}
    for name in names:
        path = root / name
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        old = tuple(getattr(before, field) for field in fields)
        new = tuple(getattr(after, field) for field in fields)
        if old != new:
            raise AssertionError("fixture input changed during snapshot: " + name)
        result[name] = (len(raw), hashlib.sha256(raw).hexdigest(), new)
    return result


class SourceTransplantTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="heptatorch-source-transplant-")
        self.addCleanup(self.temporary.cleanup)
        self.work = Path(self.temporary.name)
        self.repository = self.work / "checkout"
        self.package = self.repository / "runtime/current110"
        self.package.mkdir(parents=True)
        self.profile = json.loads((PACKAGE / "PROFILE.json").read_bytes())
        self.plan = json.loads((PACKAGE / "SOURCE_TRANSPLANT.json").read_bytes())
        self.assertEqual(len(self.profile["files"]), 110)
        self.assertEqual(len(self.plan["operations"]), 58)
        self.assertEqual(sum(row["bytes"] for row in self.profile["files"].values()), 32967803)
        self.source_names = sorted(self.profile["files"])
        payload_names = [
            "PROFILE.json", "SOURCE_TRANSPLANT.json", *self.source_names,
            self.profile["builder"]["path"], self.profile["stack_inspector"]["path"],
        ]
        for name in payload_names:
            target = self.package / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PACKAGE / name, target)
        inputs = [
            "tools/current_runtime/current110.py",
            "tools/current_runtime/materialize_current110.py",
            self.plan["base_index"]["path"],
            *self.plan["base_archive_parts"],
        ]
        for name in inputs:
            target = self.repository / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        self.cache_relative = (
            "client14/heptatorch/__pycache__/_grad_mode."
            + sys.implementation.cache_tag + ".pyc"
        )
        self.cache = self.package / self.cache_relative
        self.cache.parent.mkdir(parents=True, exist_ok=True)
        self.cache_bytes = b"this is observed data, not executable Python bytecode\n"
        self.cache.write_bytes(self.cache_bytes)
        self.before = snapshot(self.package, self.source_names)
        self.output = self.work / "restored"

    def run_transplant(self):
        return subprocess.run(
            [sys.executable, "-I", "-S", "-B",
             str(self.repository / "tools/current_runtime/materialize_current110.py"),
             "--repository", str(self.repository), "--output", str(self.output),
             "--install-missing"],
            cwd=self.repository, capture_output=True, timeout=120,
        )

    def test_01_existing_exact_sources_and_generated_cache_are_accepted(self):
        process = self.run_transplant()
        self.assertEqual(process.returncode, 0, process.stderr.decode())
        report = json.loads((self.output / "SOURCE_TRANSPLANT_REPORT.json").read_bytes())
        self.assertEqual(report["status"], "PASS_COMPLETE110_PRODUCTION_SOURCE_MATERIALIZED_ONLY")
        self.assertEqual(report["whole_source_files"], 110)
        self.assertEqual(report["whole_source_bytes"], 32967803)
        self.assertEqual(report["complete_forward_steps"], 58)
        self.assertEqual(report["complete_reverse_steps"], 58)
        self.assertEqual(report["unchanged_source_files"], 97)
        self.assertEqual(len(report["changed_source_files"]), 13)
        self.assertEqual(report["python_AST_and_compile"], 45)
        self.assertTrue(report["complete_reverse_equals_original110"])
        self.assertTrue(report["canonical_checkout_checked"])
        self.assertTrue(report["all_inputs_unchanged"])
        self.assertEqual(report["canonical_checkout_new_members"], [])
        self.assertFalse(report["canonical_existing_files_overwritten"])
        self.assertFalse(report["native_tools_executed"])
        self.assertFalse(report["runtime_qualified"])
        staged = report["original_complete_source_check"]
        canonical = report["canonical_complete_source_check"]
        self.assertEqual(staged["ignored_generated_bytecode_caches"], [])
        self.assertEqual(canonical["ignored_generated_bytecode_caches"], [self.cache_relative])
        comparison = dict(canonical)
        comparison["ignored_generated_bytecode_caches"] = []
        self.assertEqual(comparison, staged)
        self.assertEqual(snapshot(self.package, self.source_names), self.before)
        self.assertEqual(self.cache.read_bytes(), self.cache_bytes)
        self.assertFalse((self.output / "heptatorch").exists())
        self.assertEqual(len(report["files"]), 113)
        restored = snapshot(self.output, self.source_names)
        self.assertEqual(
            {name: value[:2] for name, value in restored.items()},
            {name: value[:2] for name, value in self.before.items()},
        )

    def test_02_generated_cache_does_not_allow_extra_source(self):
        extra = self.package / "client14/heptatorch/_unlisted_source.py"
        extra.write_bytes(b"raise RuntimeError('must never execute')\n")
        process = self.run_transplant()
        self.assertEqual(process.returncode, 1)
        failure = json.loads(process.stderr)
        self.assertEqual(failure["status"], "FAIL")
        self.assertIn("complete source membership differs: client14", failure["error"])
        self.assertFalse((self.output / "SOURCE_TRANSPLANT_REPORT.json").exists())
        self.assertEqual(snapshot(self.package, self.source_names), self.before)
        self.assertEqual(self.cache.read_bytes(), self.cache_bytes)
        self.assertEqual(extra.read_bytes(), b"raise RuntimeError('must never execute')\n")
        # The already verified atomic source package remains for diagnosis.
        restored = snapshot(self.output, self.source_names)
        self.assertEqual(
            {name: value[:2] for name, value in restored.items()},
            {name: value[:2] for name, value in self.before.items()},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
