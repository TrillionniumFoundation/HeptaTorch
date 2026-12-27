"""Regression controls for the development coordinator's trust boundaries.

These tests exercise actual failed/timed-out subprocesses and independently
pinned source/client identity validation.  Native compilation is covered by the
development entry itself, not mocked and counted as native work here.
"""

import contextlib
import importlib.util
import io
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

    def test_current_profile_retains_exact_parent_clients_and_new_native(self):
        current = DEVELOPMENT.load_profile(DEVELOPMENT.PROFILE)
        parent = DEVELOPMENT.load_profile(DEVELOPMENT.MISH_PROFILE)
        self.assertEqual(current["client14"], parent["client14"])
        self.assertEqual(current["limits"], parent["limits"])
        self.assertEqual(current["native"]["sha256"],
                         "ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c")
        self.assertEqual(current["counts"]["instructions"], parent["counts"]["instructions"] + 1)

    def test_retained_rank_profile_preserves_its_complete_historical_endpoint(self):
        profile = DEVELOPMENT.load_profile(DEVELOPMENT.UNIFIED_PROFILE)
        self.assertEqual(profile["profile"], DEVELOPMENT.UNIFIED_PROFILE)
        self.assertEqual([row["name"] for row in DEVELOPMENT.successor_stages(profile)],
                         ["complex32-float8", "unified-dtype", "retained-rank"])
        parent = DEVELOPMENT.load_profile(DEVELOPMENT.MISH_PROFILE)
        self.assertEqual(profile["base_profile"], DEVELOPMENT.MISH_PROFILE)
        self.assertEqual(profile["limits"], parent["limits"])
        self.assertEqual(profile["counts"]["functions"], 4431)
        self.assertEqual(profile["native"]["sha256"],
                         "2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d")
        self.assertNotEqual(profile["client14"], parent["client14"])
        final = profile["stages"][-1]
        self.assertEqual(final["synthesized_index"], DEVELOPMENT.profile_index(profile))
        self.assertEqual(profile["assembly_report_file"], "APPLIED.json")
        with self.assertRaisesRegex(ValueError, "unsupported development profile"):
            DEVELOPMENT.load_profile("unregistered-successor")

    def test_default_profile_binds_composed_cast_source_and_int64_clients(self):
        profile = DEVELOPMENT.load_profile()
        parent = DEVELOPMENT.load_profile(DEVELOPMENT.UNIFIED_PROFILE)
        self.assertEqual(profile["profile"], DEVELOPMENT.CAST_INT64_PROFILE)
        self.assertEqual(DEVELOPMENT.DEFAULT_PROFILE_CHOICE, "cast-int64-r48")
        self.assertEqual(DEVELOPMENT.PROFILE_CHOICES["cast-int64-r48"], profile["profile"])
        self.assertEqual(profile["stages"][:-1], parent["stages"])
        self.assertEqual(profile["limits"], parent["limits"])
        self.assertEqual(profile["counts"], {"functions": 4433, "blocks": 45199,
                                           "instructions": 212469})
        self.assertEqual(profile["native"], {
            "bytes": 16613376,
            "sha256": "38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267",
        })
        self.assertEqual(len(profile["after_source82"]), 82)
        self.assertEqual(profile["assembly_report_file"], "REPORT.json")
        final = profile["stages"][-1]
        self.assertEqual(final["name"], "cast-int64")
        self.assertEqual(final["entry"], "current96_cast_int64_r48_v1/apply.py")
        self.assertEqual(final["report_fields"], profile["assembly_report_fields"])
        index = DEVELOPMENT.profile_index(profile)
        expected_index = (json.dumps(index, indent=2, sort_keys=True, allow_nan=False)
                          + "\n").encode()
        self.assertEqual(final["assembly_index"], DEVELOPMENT.identity(expected_index))
        for client in ("matching", "canonical"):
            self.assertEqual(len(profile["client14"][client]), 14)
            changed = {name for name, pin in profile["client14"][client].items()
                       if pin != parent["client14"][client][name]}
            self.assertEqual(changed, {"heptatorch/_tensor.py", "heptatorch/_functional_binary.py"})
        specification = "tools/current_runtime/current96_cast_int64_r48_v1/SPEC.json"
        spec = DEVELOPMENT.read_json(ROOT / specification, profile["overlay_files"][specification])
        self.assertEqual(index, spec["after"])
        self.assertEqual(spec["before"], DEVELOPMENT.profile_index(parent))
        self.assertIn("tools/current_runtime/native_build_binding_r48.py", profile["overlay_files"])

    def test_rewritten_intermediate_index_cannot_admit_a_changed_client(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assembly_fixture(root)
            stage = {"name": "unit-fixture", "assembly_index": DEVELOPMENT.identity(
                (root / "ASSEMBLED_FILES.json").read_bytes()),
                "report_fields": {"all110_expected_bytes_equal": True}}
            DEVELOPMENT.verify_successor(root, stage)
            client = root / "client14/member-00.txt"
            client.write_bytes(b"changed intermediate client")
            index = json.loads((root / "ASSEMBLED_FILES.json").read_bytes())
            index["client14"]["member-00.txt"] = DEVELOPMENT.identity(client.read_bytes())
            write_json(root / "ASSEMBLED_FILES.json", index)
            with self.assertRaisesRegex(ValueError, "file identity mismatch"):
                DEVELOPMENT.verify_successor(root, stage)

    def test_intermediate_original_gate_requires_boolean_true(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assembly_fixture(root)
            stage = {"name": "unit-fixture", "assembly_index": DEVELOPMENT.identity(
                (root / "ASSEMBLED_FILES.json").read_bytes()),
                "report_fields": {"original_typed64_checked": True}}
            report = json.loads((root / "REPORT.json").read_bytes())
            report["original_typed64_checked"] = 1
            write_json(root / "REPORT.json", report)
            with self.assertRaisesRegex(ValueError, "assembly gate"):
                DEVELOPMENT.verify_successor(root, stage)


class SuccessorReceiptTests(unittest.TestCase):
    def fixture(self, root):
        profile = assembly_fixture(root)
        index = json.loads((root / "ASSEMBLED_FILES.json").read_bytes())
        (root / "ASSEMBLED_FILES.json").unlink()
        (root / "REPORT.json").rename(root / "APPLIED.json")
        raw = (json.dumps(index, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        stage = {"name": "retained-fixture", "synthesized_index": index,
                 "assembly_index": DEVELOPMENT.identity(raw), "report_file": "APPLIED.json",
                 "report_fields": {"original_typed64_checked": True}}
        return profile, stage

    def test_missing_index_is_added_only_after_independent_tree_and_receipt_checks(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile, stage = self.fixture(root)
            original = (root / "APPLIED.json").read_bytes()
            DEVELOPMENT.materialize_successor_index(root, stage)
            checked = DEVELOPMENT.verify_successor(root, stage)
            self.assertEqual(checked["report_file"], "APPLIED.json")
            self.assertEqual((root / "APPLIED.json").read_bytes(), original)
            self.assertFalse((root / "REPORT.json").exists())
            profile["assembly_report_file"] = "APPLIED.json"
            self.assertEqual(DEVELOPMENT.verify_assembly(root, profile),
                             DEVELOPMENT.profile_index(profile))
            with self.assertRaisesRegex(ValueError, "cannot be overwritten"):
                DEVELOPMENT.materialize_successor_index(root, stage)

    def test_changed_source_is_rejected_before_creating_the_missing_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            unused, stage = self.fixture(root)
            (root / "source82/member-00.txt").write_bytes(b"modified source")
            with self.assertRaisesRegex(ValueError, "file identity mismatch"):
                DEVELOPMENT.materialize_successor_index(root, stage)
            self.assertFalse((root / "ASSEMBLED_FILES.json").exists())

    def test_failed_original_receipt_cannot_be_normalized_into_success(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            unused, stage = self.fixture(root)
            report = json.loads((root / "APPLIED.json").read_bytes())
            report["original_typed64_checked"] = False
            write_json(root / "APPLIED.json", report)
            with self.assertRaisesRegex(ValueError, "assembly gate"):
                DEVELOPMENT.materialize_successor_index(root, stage)
            self.assertFalse((root / "ASSEMBLED_FILES.json").exists())

    def test_read_only_validation_does_not_recreate_a_removed_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            unused, stage = self.fixture(root)
            with self.assertRaises(FileNotFoundError):
                DEVELOPMENT.verify_successor(root, stage)
            self.assertFalse((root / "ASSEMBLED_FILES.json").exists())


class CompleteAssemblyReuseTests(unittest.TestCase):
    fixture = SuccessorReceiptTests.fixture

    def test_selected_source_copy_normalizes_only_destination_and_excludes_objects(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            profile, stage = self.fixture(source)
            profile["assembly_report_file"] = "APPLIED.json"
            profile["stages"] = [stage]
            (source / "cold").mkdir()
            (source / "cold/heptatorch").write_bytes(b"old native image")
            (source / "cold/old.o").write_bytes(b"old native object")
            original_receipt = (source / "APPLIED.json").read_bytes()
            target = root / "copied"
            receipt = DEVELOPMENT.copy_selected_assembly(source, target, profile)
            self.assertIs(receipt["source_index_present"], False)
            self.assertIs(receipt["objects_copied"], False)
            self.assertIs(receipt["native_copied"], False)
            self.assertEqual(receipt["source_files"], 82)
            self.assertEqual(receipt["client_files"], 28)
            self.assertFalse((source / "ASSEMBLED_FILES.json").exists())
            self.assertEqual((source / "APPLIED.json").read_bytes(), original_receipt)
            self.assertFalse((target / "cold").exists())
            DEVELOPMENT.verify_successor(target, stage)
            DEVELOPMENT.verify_assembly(target, profile)

    def test_final_copy_rejects_changed_client_despite_rewritten_source_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            profile = assembly_fixture(source)
            client = source / "client14/member-00.txt"
            client.write_bytes(b"substituted final client")
            index = json.loads((source / "ASSEMBLED_FILES.json").read_bytes())
            index["client14"]["member-00.txt"] = DEVELOPMENT.identity(client.read_bytes())
            write_json(source / "ASSEMBLED_FILES.json", index)
            destination = root / "copied"
            with self.assertRaisesRegex(ValueError, "published profile"):
                DEVELOPMENT.copy_selected_assembly(source, destination, profile)
            self.assertFalse(destination.exists())

    def test_historical_source_cannot_omit_its_required_index(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            profile = assembly_fixture(source)
            (source / "ASSEMBLED_FILES.json").unlink()
            with self.assertRaisesRegex(ValueError, "missing required assembly index"):
                DEVELOPMENT.copy_selected_assembly(source, root / "copied", profile)

    def test_base_and_final_source_options_are_mutually_exclusive_before_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "must-not-be-created"
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit) as failure:
                    DEVELOPMENT.main(["--output", str(output), "--base-assembly", str(root / "base"),
                                      "--assembled-source", str(root / "final")])
            self.assertEqual(failure.exception.code, 2)
            self.assertIn("not allowed with argument", errors.getvalue())
            self.assertFalse(output.exists())


class CompleteStageProcessTests(unittest.TestCase):
    def successful_stage(self, root):
        runner = DEVELOPMENT.StageRunner(root, {"stages": []})
        stage = runner.run("actual", [sys.executable, "-I", "-S", "-B", "-c",
                                     "print('complete actual output')"], 10)
        DEVELOPMENT.verify_stage_receipts(root, [stage])
        return stage

    def test_success_label_cannot_admit_nonzero_unknown_or_boolean_exit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stage = self.successful_stage(root)
            for value in (7, None, False):
                with self.subTest(exit_code=value):
                    changed = dict(stage, exit_code=value)
                    with self.assertRaisesRegex(ValueError, "zero-exit stage"):
                        DEVELOPMENT.verify_stage_receipts(root, [changed])

    def test_rewritten_manifest_cannot_substitute_original_stage_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stage = self.successful_stage(root)
            original = (root / "logs/actual.json").read_bytes()
            (root / stage["stdout"]).write_bytes(b"substituted output")
            changed = dict(stage, stdout_identity=DEVELOPMENT.identity(b"substituted output"))
            with self.assertRaisesRegex(ValueError, "receipt differs"):
                DEVELOPMENT.verify_stage_receipts(root, [changed])
            self.assertEqual((root / "logs/actual.json").read_bytes(), original)

    def test_missing_process_receipt_is_not_reconstructed_from_success_label(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stage = self.successful_stage(root)
            (root / "logs/actual.json").unlink()
            with self.assertRaises(FileNotFoundError):
                DEVELOPMENT.verify_stage_receipts(root, [stage])
            self.assertFalse((root / "logs/actual.json").exists())

    def test_cold_build_binds_blocks_and_instructions_as_well_as_function_count(self):
        profile = DEVELOPMENT.load_profile(DEVELOPMENT.UNIFIED_PROFILE)
        actual = json.loads((ROOT / "validation/development-unified-r47/COLD_BUILD.json").read_bytes())
        self.assertEqual(actual["native_sha256"], profile["native"]["sha256"])
        for field in ("blocks", "instructions"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                changed = dict(actual)
                changed[field] += 1
                write_json(root / "build.json", changed)
                with self.assertRaisesRegex(ValueError, "wrong native source counts"):
                    DEVELOPMENT.verify_cold(root, profile)


if __name__ == "__main__":
    unittest.main()
