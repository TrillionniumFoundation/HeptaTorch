"""Reject stale HIA units even when their assembly index has been regenerated."""
from copy import deepcopy
import hashlib
import importlib.util
from pathlib import Path
import unittest

ENTRY = Path(__file__).absolute().parents[1] / "tools/current_runtime/native_build_binding_r48.py"
SPEC = importlib.util.spec_from_file_location("native_unit_binding", ENTRY)
B = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(B)


def fixture():
    runtime = {"path": "runtime.hepta", "sha256": "f" * 64, "functions": 64, "blocks": 64, "instructions": 128}
    index = {"source82": {B.PREFIX + "runtime.hepta": {"bytes": 100, "sha256": runtime["sha256"]},
                          B.PREFIX + "manifest.json": {"bytes": 200, "sha256": "e" * 64}}}
    manifest = {"runtime": runtime, "units": []}
    cold = {"units": [], "complete_core_bodies_matched": 64, "manifest_sha256": "e" * 64,
            "source_sha256": runtime["sha256"], **{key: runtime[key] for key in ("functions", "blocks", "instructions")}}
    for number in range(64):
        name = "unit_%02d" % number
        digest = hashlib.sha256(name.encode()).hexdigest()
        path = "units/" + name + ".hepta"
        index["source82"][B.PREFIX + path] = {"bytes": len(name), "sha256": digest}
        manifest["units"].append({"name": name, "path": path, "sha256": digest})
        cold["units"].append({"name": name, "source_sha256": digest, "compiler_exit": 0, "compiler_stderr_bytes": 0})
    return index, manifest, cold


class NativeBuildBindingTests(unittest.TestCase):
    def test_complete_valid_binding(self):
        index, manifest, cold = fixture()
        result = B.validate_records(index, manifest, cold)
        self.assertEqual(len(result), 64)
        self.assertEqual(result["unit_00"]["sha256"], cold["units"][0]["source_sha256"])

    def test_regenerated_index_cannot_hide_changed_unit(self):
        index, manifest, cold = fixture()
        index["source82"][B.PREFIX + "units/unit_00.hepta"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "unit source/index/manifest/cold"):
            B.validate_records(index, manifest, cold)

    def test_regenerated_index_and_manifest_cannot_reuse_old_cold_unit(self):
        index, manifest, cold = fixture()
        index["source82"][B.PREFIX + "units/unit_00.hepta"]["sha256"] = "0" * 64
        manifest["units"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "unit source/index/manifest/cold"):
            B.validate_records(index, manifest, cold)

    def test_duplicate_missing_and_failed_units_are_rejected(self):
        original = fixture()
        for kind in ("duplicate_name", "duplicate_path", "missing", "failed", "stderr", "unknown"):
            index, manifest, cold = deepcopy(original)
            if kind == "duplicate_name":
                cold["units"][1]["name"] = cold["units"][0]["name"]
            elif kind == "duplicate_path":
                manifest["units"][1]["path"] = manifest["units"][0]["path"]
            elif kind == "missing":
                cold["units"].pop()
            elif kind == "failed":
                cold["units"][0]["compiler_exit"] = 1
            elif kind == "stderr":
                cold["units"][0]["compiler_stderr_bytes"] = 1
            else:
                cold["units"][0]["name"] = "different_unit"
            with self.assertRaises(ValueError, msg=kind):
                B.validate_records(index, manifest, cold)

    def test_runtime_counts_paths_and_core_body_gate_are_bound(self):
        original = fixture()
        for kind in ("count", "runtime", "path", "core_bodies", "manifest"):
            index, manifest, cold = deepcopy(original)
            if kind == "count":
                cold["instructions"] += 1
            elif kind == "runtime":
                cold["source_sha256"] = "0" * 64
            elif kind == "path":
                manifest["units"][0]["path"] = "../unit.hepta"
            elif kind == "core_bodies":
                cold["complete_core_bodies_matched"] = False
            else:
                cold["manifest_sha256"] = "0" * 64
            with self.assertRaises(ValueError, msg=kind):
                B.validate_records(index, manifest, cold)


if __name__ == "__main__":
    unittest.main()
