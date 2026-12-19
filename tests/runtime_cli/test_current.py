"""Public launcher tests. All generated native records are bounded protocol fixtures."""
import contextlib
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("heptatorch_current_cli", ROOT / "tools/runtime_cli/current.py")
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)


class CurrentLauncherTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="hia current cli ")
        self.root = Path(self.temporary.name).resolve()
        self.addCleanup(self.temporary.cleanup)
        self.profile = copy.deepcopy(M.catalog()["profiles"]["main3777"])

    def plan(self, profile=None, name="fresh output"):
        return M.Plan(profile or self.profile, self.root / "producer", self.root / "baseline",
                      self.root / "upstream", self.root / name, Path(sys.executable))

    def test_actual_catalog_and_whole_image_identity(self):
        self.assertEqual(self.profile["functions"], 3777)
        self.assertEqual(self.profile["units"], 63)
        self.assertEqual(self.profile["native"], {
            "bytes": 13737984,
            "sha256": "8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"})
        self.assertEqual(self.profile["source"]["sha256"],
                         "038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42")
        self.assertEqual(len(self.profile["fixed_controller_inputs"]), 15)
        self.assertFalse(self.profile["runtime_qualified"])

    def test_plan_preserves_paths_interpreter_and_original_argv(self):
        args = M.parser().parse_args([
            "--profile", "main3777", "--baseline-root", "base with spaces",
            "--upstream-root", "upstream", "--repo-root", "producer",
            "--output", "new output", "--python", "venv/bin/python3", "--dry-run"])
        with mock.patch.object(M, "read_file", side_effect=AssertionError("plan read build input")), \
             mock.patch.object(subprocess, "run", side_effect=AssertionError("plan executed child")):
            plan = M.make_plan(args, {"main3777": self.profile}, self.root)
            result = plan.describe()
        self.assertEqual(plan.python, self.root / "venv/bin/python3")
        self.assertFalse(plan.output.exists())
        self.assertEqual([r["phase"] for r in result["commands"]], list(M.PHASES))
        command = result["commands"][0]["argv"]
        self.assertEqual(command[:4], [str(plan.python), "-I", "-S", "-B"])
        self.assertEqual(command[command.index("--base") + 1], str(self.root / "base with spaces"))
        self.assertTrue(result["commands"][-1]["always_after_attempt"])
        self.assertFalse(result["input_bytes_verified"])

    def test_missing_and_incompatible_options_are_errors(self):
        for flags in ([], ["--profile", "main3777"], ["--source-only"], ["--timeout", "1"],
                      ["--profile", "main3870"]):
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                try:
                    args = M.parser().parse_args(flags)
                except SystemExit as error:
                    self.assertEqual(error.code, 2)
                else:
                    with self.assertRaises(ValueError):
                        M.make_plan(args, {"main3777": self.profile}, self.root)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                M.main(["--list", "--output", str(self.root / "out")])
        self.assertEqual(error.exception.code, 2)

    def test_real_list_and_dry_run_from_another_directory(self):
        command = [sys.executable, "-I", "-S", "-B", str(ROOT / "tools/runtime_cli/current.py")]
        listed = subprocess.run(command + ["--list"], cwd=self.root, capture_output=True, check=False)
        self.assertEqual(listed.returncode, 0, listed.stderr.decode())
        self.assertEqual(set(json.loads(listed.stdout)["profiles"]), {"main3777", "main3908"})
        out = self.root / "not created"
        planned = subprocess.run(command + ["--profile", "main3777",
            "--baseline-root", "missing baseline", "--upstream-root", "missing upstream",
            "--output", str(out), "--dry-run"], cwd=self.root, capture_output=True, check=False)
        self.assertEqual(planned.returncode, 0, planned.stderr.decode())
        self.assertEqual(json.loads(planned.stdout)["status"], "PLAN_ONLY")
        self.assertFalse(out.exists())

    def test_successful_phase_order_and_always_custody(self):
        plan, called = self.plan(), []
        def runner(argv, **options):
            phase = argv[argv.index("--phase") + 1]
            called.append(phase)
            self.assertEqual(options, {"cwd": plan.baseline, "stdin": subprocess.DEVNULL, "check": False})
            plan.output.mkdir(exist_ok=True)
            return types.SimpleNamespace(returncode=0)
        code, rows = M.run_phases(plan, runner)
        self.assertEqual(code, 0)
        self.assertEqual(called, list(M.PHASES))
        self.assertTrue(all(row["status"] == "PASS" for row in rows))

    def test_each_original_failure_stops_later_work_and_preserves_its_exit(self):
        for index, failed in enumerate(M.PHASES[:-1]):
            with self.subTest(failed=failed):
                plan, called = self.plan(name="failure " + str(index)), []
                def runner(argv, **options):
                    phase = argv[argv.index("--phase") + 1]
                    called.append(phase)
                    plan.output.mkdir(exist_ok=True)
                    return types.SimpleNamespace(returncode=37 if phase == failed else 0)
                code, rows = M.run_phases(plan, runner)
                self.assertEqual(code, 37)
                self.assertEqual(called, list(M.PHASES[:index + 1]) + ["custody"])
                self.assertEqual(rows[-1]["status"], "PASS")
                self.assertTrue(all(row["status"] == "NOT_ATTEMPTED" for row in rows[index + 1:-1]))

    def test_custody_cannot_replace_primary_failure(self):
        plan = self.plan()
        def runner(argv, **options):
            phase = argv[argv.index("--phase") + 1]
            plan.output.mkdir(exist_ok=True)
            return types.SimpleNamespace(returncode=41 if phase == "source" else 99)
        code, rows = M.run_phases(plan, runner)
        self.assertEqual(code, 41)
        self.assertEqual(rows[-1]["exit_status"], 99)

    def test_failed_start_creates_no_output_and_signal_is_preserved(self):
        plan = self.plan()
        with mock.patch.object(subprocess, "run", side_effect=OSError("fixture failed start")):
            code, rows = M.run_phases(plan)
        self.assertEqual(code, 1)
        self.assertFalse(plan.output.exists())
        self.assertEqual(rows[-1]["status"], "NOT_ATTEMPTED")
        self.assertEqual(M.exit_status(-9), 137)
        def interrupt(argv, **options):
            phase = argv[argv.index("--phase") + 1]
            plan.output.mkdir(exist_ok=True)
            if phase == "source":
                raise KeyboardInterrupt
            return types.SimpleNamespace(returncode=0)
        code, rows = M.run_phases(plan, interrupt)
        self.assertEqual(code, 130)
        self.assertEqual(rows[-1]["status"], "PASS")

    def fixture_inputs(self, profile=None):
        p = copy.deepcopy(self.profile if profile is None else profile)
        p["controller"], p["contract"] = "controller.py", "contract.json"
        plan = self.plan(p)
        for directory in (plan.repository, plan.baseline, plan.upstream):
            directory.mkdir()
        controller = b"# bounded source admission fixture\n"
        contract = {
            "native_execution_enabled": True, "candidate": p["source"], "functions": p["functions"],
            "units": p["units"], "cold_builds": 2,
            "expected_application_compiler_linker_children": 2 * (p["units"] + 1),
            "limits": p["limits"], "outer_phase_timeout_seconds": 1800,
            "original_toolchain_phase_timeout_seconds": 600, "native_tool_timeout_seconds": 120}
        raw = (json.dumps(contract) + "\n").encode()
        (plan.repository / p["controller"]).write_bytes(controller)
        (plan.repository / p["contract"]).write_bytes(raw)
        p["fixed_controller_inputs"] = {p["controller"]: M.identity(controller), p["contract"]: M.identity(raw)}
        return plan

    def test_preflight_refuses_wrong_bytes_existing_output_and_symlink(self):
        plan = self.fixture_inputs()
        snapshots = M.check_inputs(plan)
        self.assertEqual(len(snapshots), 2)
        plan.output.mkdir()
        with self.assertRaises(ValueError):
            M.check_inputs(plan)
        plan.output.rmdir()
        source = plan.repository / plan.profile["controller"]
        source.write_bytes(b"changed fixture")
        with self.assertRaises(ValueError):
            M.check_inputs(plan)
        with self.assertRaises(ValueError):
            M.check_unchanged(plan, snapshots)
        source.unlink()
        source.symlink_to(plan.repository / plan.profile["contract"])
        with self.assertRaises(ValueError):
            M.check_inputs(plan)

    def fixture_completed(self, name="report fixture", profile=None):
        """Create small, explicitly synthetic records; no compiler or image is executed."""
        p = copy.deepcopy(self.profile if profile is None else profile)
        p["units"] = 1
        source = b"bounded synthetic source for reader tests\n"
        binary = b"\x7fELF bounded synthetic bytes; never executed\n"
        p["source"], p["native"] = M.identity(source), M.identity(binary)
        plan = self.plan(p, name)
        plan.output.mkdir()
        def put(path, raw):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            return M.identity(raw)
        def put_json(path, value):
            return put(path, (json.dumps(value, sort_keys=True) + "\n").encode())
        put(plan.output / "admission/complete-source/composed.hepta", source)
        files = {"heptatorch": binary, "runtime.hepta": source, "manifest.json": b"{}\n",
                 "link.request.bin": b"fixture request", "fixture_unit.hepta": b"fixture unit",
                 "fixture_unit.o": b"fixture object"}
        products = []
        for filename, raw in files.items():
            for side in ("a", "b"):
                path = plan.output / "cold" / side / "native" / filename
                put(path, raw)
                if filename == "heptatorch":
                    path.chmod(0o755)
            products.append({"path": filename, "identity": M.identity(raw), "distinct_inodes": True})
        build = {"units": [{"name": "fixture_unit"}], "source_sha256": p["source"]["sha256"],
                 "functions": p["functions"], "blocks": 1, "instructions": 1, "units_planned": 1,
                 "complete_core_bodies_matched": p["functions"], "global_exports": 1,
                 "module_dependencies": {}, "limits": p["limits"],
                 "native_sha256": p["native"]["sha256"], "native_bytes": p["native"]["bytes"],
                 "stack": {}, "linker_image16_derivation": {},
                 "qualified_streamed_linker_derivation": {}, "processes": [{}, {}]}
        build_pins = {side: put_json(plan.output / "cold" / side / "native/build.json", build)
                      for side in ("a", "b")}
        cold = {"status": p["phases"][6]["status"], "native": p["native"], "source": p["source"],
                "functions": p["functions"], "units_per_cold": 1, "independently_produced_objects": 2,
                "application_compiler_linker_children": 4, "separately_recorded_fresh_linker_children": 8,
                "original_global_source_prediction_accepted": p.get("original_global_source_prediction_accepted", False),
                "application_executed": False,
                "Torch_executed": False, "runtime_qualified": False,
                "original_build_reports": build_pins, "complete_compared_files": products}
        rows = []
        for phase in p["phases"]:
            value = cold if phase["name"] == "cold" else {"status": phase["status"]}
            pin = put_json(plan.output / phase["path"], value)
            rows.append({"phase": phase["name"], "status": "PASS", "report_path": phase["path"],
                         "producer_status": phase["status"], "all_fixed_inputs_unchanged": True,
                         "complete_producer_report": pin})
        registry = {"schema": p["run_schema"], "status": p["run_status"], "source": p["source"],
                    "failed_phases": [], "phases": rows, "runtime_qualified": False,
                    "full_pytorch_rewrite_complete": False, "application_executed": False,
                    "Torch_executed": False}
        put_json(plan.output / "run.json", registry)
        return plan, registry, cold, build, put_json

    def test_complete_fixture_readback_and_product_count(self):
        plan, unused_registry, unused_cold, unused_build, unused_write = self.fixture_completed()
        result = M.verify_completed(plan)
        self.assertEqual(result["whole_cold_products_compared"], 6)
        self.assertEqual(result["fresh_runtime_children"], 4)
        self.assertFalse(result["runtime_qualified"])
        self.assertFalse(result["canonical_default_changed"])

    def test_changed_source_and_image_are_refused(self):
        for index, path in enumerate(("admission/complete-source/composed.hepta", "cold/b/native/heptatorch")):
            with self.subTest(path=path):
                plan, *unused = self.fixture_completed("tampered " + str(index))
                target = plan.output / path
                target.write_bytes(target.read_bytes() + b"changed")
                with self.assertRaises(ValueError):
                    M.verify_completed(plan)

    def test_same_inode_cannot_serve_as_two_cold_products(self):
        plan, *unused = self.fixture_completed()
        a = plan.output / "cold/a/native/fixture_unit.o"
        b = plan.output / "cold/b/native/fixture_unit.o"
        b.unlink()
        os.link(a, b)
        with self.assertRaises(ValueError):
            M.verify_completed(plan)

    def test_missing_phase_and_changed_native_limits_are_refused(self):
        plan, registry, cold, build, put_json = self.fixture_completed("missing phase")
        registry["phases"].pop(2)
        put_json(plan.output / "run.json", registry)
        with self.assertRaises(ValueError):
            M.verify_completed(plan)
        plan, registry, cold, build, put_json = self.fixture_completed("changed limit")
        build["limits"] = dict(build["limits"], image_bytes=33554432)
        for side in ("a", "b"):
            cold["original_build_reports"][side] = put_json(
                plan.output / "cold" / side / "native/build.json", build)
        registry["phases"][6]["complete_producer_report"] = put_json(plan.output / "cold/result.json", cold)
        put_json(plan.output / "run.json", registry)
        with self.assertRaises(ValueError):
            M.verify_completed(plan)

    def test_failure_record_retains_primary_returncode_and_never_runs_reader(self):
        plan = self.plan()
        def runner(argv, **options):
            phase = argv[argv.index("--phase") + 1]
            plan.output.mkdir(exist_ok=True)
            return types.SimpleNamespace(returncode=29 if phase == "source" else 0)
        def reject_reader(unused):
            self.fail("native success reader called after original failure")
        code, result = M.execute(plan, {}, runner, reject_reader)
        self.assertEqual(code, 29)
        saved = json.loads((plan.output / "public-cli.json").read_bytes())
        self.assertEqual(saved, result)
        self.assertEqual(saved["exit_status"], 29)
        self.assertEqual(saved["status"], "FAIL_ORIGINAL_CURRENT_NATIVE_BUILD")
        self.assertEqual(saved["phases"][-1]["status"], "PASS")

    def test_main3908_real_catalog_and_dry_run(self):
        p = M.catalog()["profiles"]["main3908"]
        self.assertEqual((p["functions"], p["units"]), (3908, 64))
        self.assertEqual(len(p["fixed_controller_inputs"]), 20)
        self.assertEqual(p["native"], {"bytes": 14401536,
            "sha256": "29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"})
        self.assertEqual(p["relocation_expectation"],
                         {"all_source_calls": 43583, "external_calls": 32732, "strict_limit": 32768})
        output = self.root / "main3908 planned only"
        result = subprocess.run([sys.executable, "-I", "-S", "-B",
            str(ROOT / "tools/runtime_cli/current.py"), "--profile", "main3908",
            "--baseline-root", "missing baseline", "--upstream-root", "missing upstream",
            "--output", str(output), "--dry-run"], cwd=self.root, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        plan = json.loads(result.stdout)
        self.assertEqual((plan["functions"], plan["units"]), (3908, 64))
        self.assertEqual([row["phase"] for row in plan["commands"]], list(M.PHASES))
        self.assertTrue(all(row["argv"][4].endswith(p["controller"]) for row in plan["commands"]))
        self.assertFalse(output.exists())

    def test_main3908_preflight_requires_all130_original_children(self):
        plan = self.fixture_inputs(M.catalog()["profiles"]["main3908"])
        self.assertEqual(len(M.check_inputs(plan)), 2)
        path = plan.repository / plan.profile["contract"]
        contract = json.loads(path.read_bytes())
        contract["expected_application_compiler_linker_children"] = 128
        raw = (json.dumps(contract) + "\n").encode()
        path.write_bytes(raw)
        plan.profile["fixed_controller_inputs"][plan.profile["contract"]] = M.identity(raw)
        with self.assertRaisesRegex(ValueError, "exact activated controller"):
            M.check_inputs(plan)

    def relocation_fixture(self):
        """Bounded synthetic reader interface; real64-object audits are a separate native CI gate."""
        p = copy.deepcopy(M.catalog()["profiles"]["main3908"])
        p["contract"], p["relocation_reader"] = "contract.json", "reader.py"
        plan = self.plan(p)
        plan.repository.mkdir()
        def put(name, raw):
            path = plan.repository / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            return M.identity(raw)
        source = (json.dumps({"unit_roster": [{"name": "bounded_fixture"}]}) + "\n").encode()
        source_pin = put("source-plan.json", source)
        contract = {"source_plan_path": "source-plan.json",
                    "repository_inputs": {"source-plan.json": source_pin},
                    "original_global_source_prediction": {
                        "accepted": True, "external_calls": 32732,
                        "predicate": "external_calls < 32768", "threshold": 32768}}
        reader = (
            "def readback(directory, contract, plan, original_report, expected):\n"
            "    assert plan['unit_roster'] == [{'name': 'bounded_fixture'}]\n"
            "    assert original_report['side'] == directory.parent.name\n"
            "    if (directory / 'fixture-audit.bin').read_bytes() != b'complete bounded fixture':\n"
            "        raise ValueError('original reader refused its complete input')\n"
            "    return expected\n").encode()
        p["fixed_controller_inputs"] = {
            p["contract"]: put(p["contract"], (json.dumps(contract) + "\n").encode()),
            p["relocation_reader"]: put(p["relocation_reader"], reader)}
        expected = {"status": "PASS_COMPLETE_ACTUAL_ELF_ROWS_AND_ORIGINAL_MACHINE_STACK",
                    "actual_ELF_relocation_rows": 32732, "all_source_calls": 43583,
                    "strict_limit": 32768, "original_machine_stack": {"synthetic": True},
                    "complete_forwarder_frame_records": [{"synthetic": True}]}
        cold = {"predicted_external_source_calls": 32732,
                "actual_ELF_relocation_rows_independently_counted_here": True,
                "actual_ELF_relocation_rows_per_cold": 32732,
                "unchanged_strict_global_relocation_limit": 32768,
                "parent_original_global_source_prediction_accepted": False,
                "complete_actual_ELF_and_stack_audits": {side: copy.deepcopy(expected) for side in ("a", "b")}}
        builds = {}
        for side in ("a", "b"):
            directory = plan.output / "cold" / side / "native"
            directory.mkdir(parents=True)
            (directory / "fixture-audit.bin").write_bytes(b"complete bounded fixture")
            builds[side] = {"side": side}
        return plan, cold, builds

    def test_main3908_fixed_original_reader_receives_both_complete_cold_inputs(self):
        plan, cold, builds = self.relocation_fixture()
        result = M.verify_relocations(plan, cold, builds)
        self.assertEqual(result["actual_ELF_relocation_rows_per_cold"], 32732)
        self.assertEqual(result["complete_original_relocation_readbacks"],
                         cold["complete_actual_ELF_and_stack_audits"])
        source = plan.repository / "source-plan.json"
        source.write_bytes(source.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "whole file identity"):
            M.verify_relocations(plan, cold, builds)

    def test_main3908_original_reader_refusal_and_strict_limit_propagate(self):
        plan, cold, builds = self.relocation_fixture()
        audit = plan.output / "cold/b/native/fixture-audit.bin"
        audit.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "original reader refused"):
            M.verify_relocations(plan, cold, builds)
        audit.write_bytes(b"complete bounded fixture")
        cold["complete_actual_ELF_and_stack_audits"]["b"]["actual_ELF_relocation_rows"] = 32768
        with self.assertRaisesRegex(ValueError, "complete original actual relocation"):
            M.verify_relocations(plan, cold, builds)
        audit.unlink()
        with self.assertRaises(FileNotFoundError):
            M.verify_relocations(plan, cold, builds)

    def test_main3908_complete_public_readback_delegates_original_audit(self):
        p = M.catalog()["profiles"]["main3908"]
        plan, unused_registry, cold, build, unused_write = self.fixture_completed(profile=p)
        audit = {"bounded_reader_interface": True}
        with mock.patch.object(M, "verify_relocations", return_value=audit) as reader:
            result = M.verify_completed(plan)
        reader.assert_called_once_with(plan, cold, {"a": build, "b": build})
        self.assertEqual(result["status"], "PASS_CURRENT3908_PUBLIC_DOUBLE_COLD_BUILD_ONLY")
        self.assertTrue(result["bounded_reader_interface"])
        with mock.patch.object(M, "verify_relocations", side_effect=ValueError("original audit refused")):
            with self.assertRaisesRegex(ValueError, "original audit refused"):
                M.verify_completed(plan)
        self.assertFalse(result["runtime_qualified"])

    def test_main3908_original_prediction_cannot_reuse_parent_false(self):
        plan, registry, cold, unused_build, put_json = self.fixture_completed(
            profile=M.catalog()["profiles"]["main3908"])
        cold["original_global_source_prediction_accepted"] = False
        registry["phases"][6]["complete_producer_report"] = put_json(plan.output / "cold/result.json", cold)
        put_json(plan.output / "run.json", registry)
        with mock.patch.object(M, "verify_relocations", side_effect=AssertionError("reader must not start")):
            with self.assertRaisesRegex(ValueError, "complete original current native build population"):
                M.verify_completed(plan)

    def test_strict_metadata_and_relative_paths(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}'):
            with self.assertRaises(ValueError):
                M.decode(raw)
        for name in ("../outside", "/absolute", "x/../y", "x\\y", "./x"):
            with self.assertRaises(ValueError):
                M.relative(self.root, name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
