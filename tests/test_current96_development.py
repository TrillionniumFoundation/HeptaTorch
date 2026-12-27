"""Regression controls for the development coordinator's trust boundaries.

These tests exercise actual failed/timed-out subprocesses and independently
pinned source/client identity validation.  Native compilation is covered by the
development entry itself, not mocked and counted as native work here.
"""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "current96_development", ROOT / "tools/current_runtime/development.py")
DEVELOPMENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DEVELOPMENT)


def write_json(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def assembly_fixture(root):
    """An independent published index and a complete physical 110-file tree."""
    index = {}
    for group, directory in DEVELOPMENT.TREE_NAMES.items():
        count = 82 if group == "source82" else 14
        pins = {}
        for position in range(count):
            name = "member-%02d.txt" % position
            raw = (group + "-" + name).encode()
            path = root / directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            pins[name] = DEVELOPMENT.identity(raw)
        index[group] = pins
    profile = {
        "after_source82": index["source82"],
        "client14": {"matching": index["client14"], "canonical": index["canonical_client14"]},
        "counts": {"functions": 4415, "blocks": 44830, "instructions": 210314, "external_calls": 24275},
        "limits": {"objects": 64},
        "native": DEVELOPMENT.identity(b"fixed-native"),
    }
    report = {
        "status": "PASS_CURRENT96_MISH_P1_ASSEMBLY",
        "all110_expected_bytes_equal": True, "complete_source82_forward_inverse": True,
        "both_P1_client14_unchanged": True, "original_typed64_checked": True,
        "counts": profile["counts"], "original14_limits": profile["limits"],
        "recorded_native": profile["native"],
    }
    write_json(root / "ASSEMBLED_FILES.json", index)
    write_json(root / "REPORT.json", report)
    return profile


class ProcessEvidenceTests(unittest.TestCase):
    def test_failed_cold_build_records_compilers_that_already_executed(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "cold").mkdir()
            write_json(output / "cold/build.json", {
                "status": "FAIL", "processes": [
                    {"name": "rng03", "started": True, "exit_code": 0},
                    {"name": "next", "started": True, "exit_code": 2},
                ],
            })
            report = {"compiler_executed": False, "linker_executed": False}
            DEVELOPMENT.record_native_execution(output, report)
            self.assertIs(report["compiler_executed"], True)
            self.assertIs(report["linker_executed"], False)
            self.assertEqual(report["native_processes_recorded"], 2)

    def test_interrupted_child_with_no_terminal_record_remains_unknown(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "cold").mkdir()
            write_json(output / "cold/build.json", {
                "status": "COMPILING", "processes": [{"name": "rng03", "started": False}],
            })
            report = {}
            DEVELOPMENT.record_native_execution(output, report)
            self.assertIsNone(report["compiler_executed"])
            self.assertIs(report["linker_executed"], False)

    def test_failed_stage_retains_full_streams_exit_and_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            report = {"stages": []}
            runner = DEVELOPMENT.StageRunner(output, report)
            command = [sys.executable, "-I", "-S", "-B", "-c",
                       "import sys; print('complete stdout'); print('complete stderr', file=sys.stderr); sys.exit(7)"]
            with self.assertRaises(DEVELOPMENT.StageError):
                runner.run("failed", command, 10)
            stored = json.loads((output / "BUILD.json").read_text())["stages"][0]
            self.assertEqual(stored["exit_code"], 7)
            self.assertEqual(stored["status"], "FAIL")
            self.assertEqual((output / stored["stdout"]).read_bytes(), b"complete stdout\n")
            self.assertEqual((output / stored["stderr"]).read_bytes(), b"complete stderr\n")
            self.assertEqual(json.loads((output / "logs/failed.json").read_text()), stored)
            self.assertEqual(stored["stdout_identity"], DEVELOPMENT.identity(b"complete stdout\n"))

    def test_timeout_retains_output_and_terminates_child(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            runner = DEVELOPMENT.StageRunner(output, {"stages": []})
            command = [sys.executable, "-I", "-S", "-B", "-c",
                       "import time; print('before timeout', flush=True); time.sleep(20)"]
            with self.assertRaises(DEVELOPMENT.StageError):
                runner.run("timeout", command, 0.2)
            stored = json.loads((output / "logs/timeout.json").read_text())
            self.assertEqual(stored["status"], "TIMED_OUT")
            self.assertIsNotNone(stored["exit_code"])
            self.assertNotEqual(stored["exit_code"], 0)
            self.assertEqual((output / stored["stdout"]).read_bytes(), b"before timeout\n")

    def test_launch_failure_has_a_persistent_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            runner = DEVELOPMENT.StageRunner(output, {"stages": []})
            with self.assertRaises(FileNotFoundError):
                runner.run("missing", [str(output / "does-not-exist")], 1)
            stored = json.loads((output / "logs/missing.json").read_text())
            self.assertEqual(stored["status"], "LAUNCH_FAILED")
            self.assertIsNone(stored["exit_code"])
            self.assertEqual(stored["stdout_identity"], DEVELOPMENT.identity(b""))


class AssemblyIdentityTests(unittest.TestCase):
    def test_changed_client_cannot_be_admitted_by_rewriting_its_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = assembly_fixture(root)
            DEVELOPMENT.verify_assembly(root, profile)
            path = root / "client14/member-00.txt"
            path.write_bytes(b"changed client")
            index = json.loads((root / "ASSEMBLED_FILES.json").read_text())
            index["client14"]["member-00.txt"] = DEVELOPMENT.identity(path.read_bytes())
            write_json(root / "ASSEMBLED_FILES.json", index)
            with self.assertRaisesRegex(ValueError, "published profile"):
                DEVELOPMENT.verify_assembly(root, profile)

    def test_unindexed_client_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = assembly_fixture(root)
            (root / "client14/extra.py").write_text("pass\n")
            with self.assertRaisesRegex(ValueError, "membership"):
                DEVELOPMENT.verify_assembly(root, profile)

    def test_symlink_replacing_exact_member_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = assembly_fixture(root)
            path = root / "source82/member-00.txt"
            target = root / "same-bytes"
            path.rename(target)
            path.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink"):
                DEVELOPMENT.verify_assembly(root, profile)

    def test_assembly_copy_excludes_preexisting_native_objects(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            source = parent / "source"
            source.mkdir()
            profile = assembly_fixture(source)
            (source / "cold").mkdir()
            (source / "cold/heptatorch").write_bytes(b"old executable")
            destination = parent / "copied"
            DEVELOPMENT.copy_assembly(source, destination, profile)
            self.assertFalse((destination / "cold").exists())
            self.assertEqual(DEVELOPMENT.verify_assembly(destination, profile), DEVELOPMENT.profile_index(profile))

    def test_missing_original_assembly_gate_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = assembly_fixture(root)
            report = json.loads((root / "REPORT.json").read_text())
            report["original_typed64_checked"] = False
            write_json(root / "REPORT.json", report)
            with self.assertRaisesRegex(ValueError, "gates"):
                DEVELOPMENT.verify_assembly(root, profile)

    def test_published_profile_pin_is_valid_in_this_checkout(self):
        profile = DEVELOPMENT.load_profile(DEVELOPMENT.MISH_PROFILE)
        self.assertEqual(profile["native"]["sha256"],
                         "9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43")
        self.assertEqual(len(profile["after_source82"]), 82)

    def test_legacy_live_profile_retains_exact_parent_clients_and_new_native(self):
        current = DEVELOPMENT.load_profile(DEVELOPMENT.LIVE_PROFILE)
        parent = DEVELOPMENT.load_profile(DEVELOPMENT.MISH_PROFILE)
        self.assertEqual(current["client14"], parent["client14"])
        self.assertEqual(current["limits"], parent["limits"])
        self.assertEqual(current["native"]["sha256"],
                         "ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c")
        self.assertEqual(current["counts"]["instructions"], parent["counts"]["instructions"] + 1)


def unified_assembly_fixture(root):
    profile = assembly_fixture(root)
    published = DEVELOPMENT.load_profile()
    for key in ("profile", "counts", "limits", "native", "assembly_status",
                "assembly_true_fields", "assembly_limits_key"):
        profile[key] = published[key]
    (root / "ASSEMBLED_FILES.json").unlink()
    (root / "REPORT.json").unlink()
    write_json(root / "APPLIED.json", {
        "status": "PASS_COMPLETE_82_PLUS_TWO14_SOURCE_ASSEMBLY_ONLY",
        "source_files": 82, "client_files": 28, "functions_changed": 11,
        "matching_route_files_changed": 1, "counts": profile["counts"],
        "expected_native": profile["native"], "compiler_executed": False,
        "native_executed": False, "full_PyTorch_qualification": False,
    })
    stages = [{"name": row[0], "status": "PASS", "exit_code": 0}
              for row in DEVELOPMENT.UNIFIED_STAGES]
    return profile, stages


class UnifiedProfileTests(unittest.TestCase):
    def test_default_unified_profile_binds_the_published_2604_source_and_clients(self):
        profile = DEVELOPMENT.load_profile()
        self.assertEqual(profile["profile"], DEVELOPMENT.PROFILE)
        self.assertEqual(profile["native"]["sha256"],
                         "2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d")
        self.assertEqual(profile["counts"]["functions"], 4431)
        self.assertEqual(profile["counts"]["instructions"], 212200)
        self.assertEqual(len(profile["limits"]), 14)
        self.assertEqual([len(v) for v in DEVELOPMENT.profile_index(profile).values()],
                         [82, 14, 14])
        self.assertEqual(profile["source_entry_stages"],
                         ["complex32-float8", "unified-dtype", "retained-rank"])

    def test_unified_records_require_all_three_successful_source_entries(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile, stages = unified_assembly_fixture(root)
            with self.assertRaisesRegex(ValueError, "three immutable"):
                DEVELOPMENT.complete_unified_assembly(root, profile, stages[1:])
            stages[-1]["exit_code"] = 7
            with self.assertRaisesRegex(ValueError, "three immutable"):
                DEVELOPMENT.complete_unified_assembly(root, profile, stages)
            self.assertFalse((root / "REPORT.json").exists())
            stages[-1]["exit_code"] = 0
            DEVELOPMENT.complete_unified_assembly(root, profile, stages)
            self.assertEqual(DEVELOPMENT.verify_assembly(root, profile),
                             DEVELOPMENT.profile_index(profile))
            self.assertIs(json.loads((root / "REPORT.json").read_text())["native_executed"], False)

    def test_unified_source_record_cannot_select_another_native_image(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile, stages = unified_assembly_fixture(root)
            applied = json.loads((root / "APPLIED.json").read_text())
            applied["expected_native"] = DEVELOPMENT.identity(b"another-image")
            write_json(root / "APPLIED.json", applied)
            with self.assertRaisesRegex(ValueError, "native image"):
                DEVELOPMENT.complete_unified_assembly(root, profile, stages)
            self.assertFalse((root / "ASSEMBLED_FILES.json").exists())


if __name__ == "__main__":
    unittest.main()
