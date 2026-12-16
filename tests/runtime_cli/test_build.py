#!/usr/bin/env python3
"""Exercise the runtime launcher without native compilation or numerical claims."""

from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
ENTRY = ROOT / "tools/runtime_cli/build.py"
SPEC = importlib.util.spec_from_file_location("heptatorch_runtime_cli_tested", ENTRY)
CLI = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CLI
SPEC.loader.exec_module(CLI)


class RuntimeCLITest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="heptatorch-runtime-cli-")
        self.directory = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def run_cli(self, *arguments):
        return subprocess.run([sys.executable, "-I", "-S", "-B", str(ENTRY), *map(str, arguments)],
                              cwd=self.directory, capture_output=True, text=True, timeout=30)

    def plan(self, *arguments):
        result = self.run_cli(*arguments, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        value = json.loads(result.stdout)
        self.assertEqual(value["status"], "PLAN_ONLY")
        self.assertFalse(value["inputs_verified"])
        self.assertFalse(value["builder_executed"])
        self.assertFalse(value["runtime_qualified"])
        self.assertFalse(value["canonical_default_changed"])
        self.assertFalse(Path(value["output"]).exists())
        return value

    def test_listing_has_explicit_profiles_and_recorded_image_identities(self):
        before = sorted(self.directory.iterdir())
        result = self.run_cli("--list")
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertIsNone(value["default_profile"])
        self.assertEqual([p["name"] for p in value["profiles"]],
                         ["common2019", "current2322", "strided2398", "chain2414",
                          "extensions2035", "extensions2431", "extensions2455", "extensions2484", "extensions2506", "extensions2527", "extensions2537", "extensions2544"])
        self.assertEqual([p["functions"] for p in value["profiles"]], [2019, 2322, 2398, 2414, 2035, 2431, 2455, 2484, 2506, 2527, 2537, 2544])
        self.assertEqual(value["profiles"][3]["native_sha256"],
                         "862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80")
        self.assertTrue(all(p["native_identity_recorded"] for p in value["profiles"]))
        self.assertEqual(sorted(self.directory.iterdir()), before)

    def test_source_only_from_unrelated_directory(self):
        value = self.plan("--profile", "common2019", "--source-only", "--output", "planned source")
        self.assertEqual(value["cwd"], str(ROOT))
        self.assertEqual(value["argv"], [str(Path(sys.executable).absolute()), "-I", "-S", "-B",
                         str(ROOT / "tools/current_runtime/source2019_v1/build.py"),
                         "--output", str(self.directory / "planned source")])
        self.assertEqual(value["executables"], [])
        self.assertEqual(value["stage_timeout_seconds"], 900)

    def test_native2019_routes_caller_paths_without_shell_expansion(self):
        value = self.plan("--profile", "common2019", "--compiler", "tools/$(touch unexpected)",
                          "--linker", "tools/linker with spaces", "--output", "fresh build")
        self.assertIn(str(self.directory / "tools/$(touch unexpected)"), value["argv"])
        self.assertIn(str(self.directory / "tools/linker with spaces"), value["argv"])
        self.assertEqual(value["executables"], [str(self.directory / "fresh build/native/heptatorch")])
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_history_routes_all_three_tools_and_explicit_timeout(self):
        expected = {
            "current2322": "triangle_integrated_v1",
            "strided2398": "rankn_strided_autograd_fix_v1",
            "chain2414": "rankn_strided_chained_autograd_fix_v1",
        }
        for profile, package in expected.items():
            with self.subTest(profile=profile):
                value = self.plan("--profile", profile, "--compiler", "compiler", "--linker", "input32",
                                  "--linker-image16", "image16", "--output", "output", "--timeout", "17")
                self.assertEqual(value["argv"][4], str(ROOT / "tools/current_runtime" / package / "build.py"))
                self.assertEqual(value["argv"][5:], ["--compiler", str(self.directory / "compiler"),
                                 "--linker", str(self.directory / "input32"), "--linker-image16",
                                 str(self.directory / "image16"), "--output", str(self.directory / "output"),
                                 "--timeout", "17"])
                self.assertEqual(value["stage_timeout_seconds"], 17)
                self.assertEqual(value["parent_mode"], "reconstruct_with_original_builder")
                self.assertEqual(len(value["executables"]), 2)

    def test_exact_parent_route_does_not_require_input32_linker(self):
        for profile, parent in (("current2322", 2305), ("strided2398", 2394), ("chain2414", 2409)):
            with self.subTest(profile=profile):
                value = self.plan("--profile", profile, "--compiler", "compiler", "--linker-image16", "image16",
                                  "--parent", "parent source.hepta", "--output", "output")
                self.assertNotIn("--linker", value["argv"])
                self.assertIn(str(self.directory / "parent source.hepta"), value["argv"])
                self.assertEqual(value["parent_mode"], "provided_exact_" + str(parent))
                self.assertEqual(value["stage_timeout_seconds"], 1800)

    def test_explicit_checkout_and_interpreter_paths(self):
        value = self.plan("--profile", "common2019", "--source-only", "--repo-root", "other checkout",
                          "--python", "python environment/bin/python3.12", "--output", "output")
        self.assertEqual(value["cwd"], str(self.directory / "other checkout"))
        self.assertEqual(value["argv"][0], str(self.directory / "python environment/bin/python3.12"))
        self.assertEqual(value["argv"][4], str(self.directory / "other checkout/tools/current_runtime/source2019_v1/build.py"))
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_extension_selection_routes_fixed_base_repair_and_tools(self):
        small = self.plan("--profile", "extensions2035", "--compiler", "compiler",
                          "--linker", "input32", "--output", "small")
        self.assertIn("common2019", small["argv"])
        self.assertNotIn("--legacy-f64-rounding", small["argv"])
        self.assertTrue(small["report"].endswith("/small/build.json"))
        large = self.plan("--profile", "extensions2431", "--compiler", "compiler",
                          "--linker-image16", "image16", "--parent", "exact2414.hepta",
                          "--output", "large")
        self.assertIn("chain2414", large["argv"])
        self.assertIn("--legacy-f64-rounding", large["argv"])
        self.assertNotIn("--linker", large["argv"])
        self.assertEqual(large["argv"][-2:], ["--timeout", "3600"])
        self.assertEqual(large["parent_mode"], "provided_exact_2414")
        self.assertEqual(len(large["executables"]), 1)

        for profile, generation in (("extensions2455", 2), ("extensions2484", 3), ("extensions2506", 4), ("extensions2527", 5), ("extensions2537", 6), ("extensions2544", 7)):
            with self.subTest(profile=profile):
                cumulative = self.plan("--profile", profile, "--compiler", "compiler",
                                       "--linker-image16", "image16", "--parent", "exact2414.hepta",
                                       "--output", profile)
                self.assertEqual(cumulative["argv"][4], str(ROOT / "tools/current_runtime" /
                                 ("rankn_extensions_v" + str(generation)) / "build.py"))
                self.assertNotIn("--legacy-f64-rounding", cumulative["argv"])
                self.assertNotIn("--linker", cumulative["argv"])
                self.assertEqual(cumulative["parent_mode"], "provided_exact_2414")
                self.assertEqual(cumulative["argv"][-2:], ["--timeout", "3600"])

    def test_extension_source_only_is_explicit_and_checks_parent_identity(self):
        for name in ("extensions2035", "extensions2431", "extensions2455", "extensions2484", "extensions2506", "extensions2527", "extensions2537", "extensions2544"):
            with self.subTest(profile=name):
                value = self.plan("--profile", name, "--source-only", "--parent", "parent.hepta",
                                  "--output", name)
                self.assertIn("--source-only", value["argv"])
                self.assertEqual(value["executables"], [])
                parent = self.directory / "parent.hepta"
                parent.write_text("incorrect complete parent\n")
                result = self.run_cli("--profile", name, "--source-only", "--parent", parent,
                                      "--output", name)
                self.assertEqual(result.returncode, 2)
                self.assertIn("fixed parent identity differs", result.stderr)
                self.assertFalse((self.directory / name).exists())

    def test_interpreter_symlink_path_preserves_environment_selection(self):
        interpreter = self.directory / "environment python"
        interpreter.symlink_to(sys.executable)
        value = self.plan("--profile", "common2019", "--source-only", "--python", "environment python",
                          "--output", "output")
        self.assertEqual(value["argv"][0], str(interpreter))
        self.assertTrue(interpreter.is_symlink())

    def test_invalid_combinations_fail_before_any_output(self):
        cases = [
            ("--dry-run", "--output", "output"),
            ("--profile", "unknown", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--source-only", "--dry-run"),
            ("--profile", "common2019", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--compiler", "compiler", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--source-only", "--compiler", "compiler", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--source-only", "--parent", "parent", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--compiler", "compiler", "--linker", "linker", "--linker-image16", "image16", "--output", "output", "--dry-run"),
            ("--profile", "current2322", "--source-only", "--output", "output", "--dry-run"),
            ("--profile", "current2322", "--compiler", "compiler", "--linker", "linker", "--output", "output", "--dry-run"),
            ("--profile", "strided2398", "--compiler", "compiler", "--linker-image16", "image16", "--output", "output", "--dry-run"),
            ("--profile", "common2019", "--source-only", "--output", "output", "--timeout", "0", "--dry-run"),
            ("--list", "--profile", "common2019"),
            ("--profile", "extensions2431", "--source-only", "--output", "output", "--dry-run"),
            ("--profile", "extensions2431", "--compiler", "compiler", "--linker-image16", "image16", "--output", "output", "--dry-run"),
            ("--profile", "extensions2035", "--compiler", "compiler", "--linker-image16", "image16", "--output", "output", "--dry-run"),
        ]
        for arguments in cases:
            with self.subTest(arguments=arguments):
                result = self.run_cli(*arguments)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("error:", result.stderr)
                self.assertEqual(list(self.directory.iterdir()), [])

    def test_wrong_native_tool_refused_without_running_it(self):
        tool = self.directory / "wrong compiler"
        tool.write_text("#!/bin/sh\ntouch should-not-exist\n")
        tool.chmod(0o755)
        result = self.run_cli("--profile", "common2019", "--compiler", tool,
                              "--linker", tool, "--output", "output")
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("fixed compiler identity differs", result.stderr)
        self.assertFalse((self.directory / "output").exists())
        self.assertFalse((self.directory / "should-not-exist").exists())

    def test_existing_output_refused_before_builder_start(self):
        output = self.directory / "existing"
        output.mkdir()
        sentinel = output / "keep.txt"
        sentinel.write_text("keep this exact output\n")
        result = self.run_cli("--profile", "common2019", "--source-only", "--output", output)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("output already exists", result.stderr)
        self.assertEqual(sentinel.read_text(), "keep this exact output\n")
        self.assertEqual(list(output.iterdir()), [sentinel])

    def fixture_result(self, paired=False, extension=False):
        source = b"native source fixture\n"
        image = b"native image fixture\n"
        original = CLI.PROFILES["extensions2431" if extension else "current2322" if paired else "common2019"]
        profile = replace(original, source_sha256=hashlib.sha256(source).hexdigest(),
                          native_sha256=hashlib.sha256(image).hexdigest())
        output = self.directory / "built"
        output.mkdir()
        source_path = output / profile.source_path
        source_path.parent.mkdir(exist_ok=True)
        source_path.write_bytes(source)
        for name in profile.executable_paths:
            path = output / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(image)
            path.chmod(0o755)
        report = dict(status=profile.build_status, functions=profile.functions,
                      source=dict(bytes=len(source), sha256=profile.source_sha256),
                      native_sha256=profile.native_sha256, all_inputs_unchanged=True,
                      complete_products_identical=paired, native_application_built=True,
                      native_application_executed=False, torch_executed=False,
                      runtime_qualified=False, full_pytorch_rewrite_complete=False)
        if extension:
            report.update(base=profile.extension_base, parent_functions=profile.parent_functions,
                          parent_sha256=profile.parent_sha256, legacy_f64_rounding=profile.legacy_f64_rounding,
                          all_bound_inputs_unchanged=True,
                          native=dict(bytes=len(image), sha256=profile.native_sha256))
            report.pop("native_sha256")
            report.pop("all_inputs_unchanged")
        (output / profile.report_path).write_text(json.dumps(report))
        plan = CLI.Plan(profile, ROOT, (), output, False, (), profile.default_stage_timeout)
        return plan, report

    def test_completed_result_checks_physical_source_and_image(self):
        plan, report = self.fixture_result()
        result = CLI.completed_result(plan)
        self.assertEqual(result["status"], "PASS_NATIVE_BUILD_ONLY")
        self.assertFalse(result["runtime_qualified"])
        self.assertEqual(result["native_products"][0]["sha256"], plan.profile.native_sha256)
        source = plan.output / plan.profile.source_path
        source.write_bytes(source.read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "complete source"):
            CLI.completed_result(plan)

    def test_paired_result_does_not_trust_report_for_second_image(self):
        plan, report = self.fixture_result(paired=True)
        result = CLI.completed_result(plan)
        self.assertEqual(len(result["native_products"]), 2)
        second = plan.output / plan.profile.executable_paths[1]
        second.write_bytes(b"different actual second executable")
        with self.assertRaisesRegex(ValueError, "complete native image"):
            CLI.completed_result(plan)

    def test_builder_report_cannot_promote_runtime_qualification(self):
        plan, report = self.fixture_result()
        report["runtime_qualified"] = True
        (plan.output / "report.json").write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "build-only scope"):
            CLI.completed_result(plan)

    def test_extension_result_checks_selected_base_and_complete_native_identity(self):
        plan, report = self.fixture_result(extension=True)
        self.assertEqual(CLI.completed_result(plan)["profile"], "extensions2431")
        for field, incorrect in (("base", "common2019"), ("legacy_f64_rounding", False),
                                 ("parent_sha256", "0" * 64)):
            changed = dict(report, **{field: incorrect})
            (plan.output / plan.profile.report_path).write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, "extension base or repair selection"):
                CLI.completed_result(plan)
        (plan.output / plan.profile.report_path).write_text(json.dumps(report))
        (plan.output / plan.profile.executable_paths[0]).write_bytes(b"different complete image")
        with self.assertRaisesRegex(ValueError, "complete native image"):
            CLI.completed_result(plan)

    def test_original_extension_stage_format_requires_complete_physical_records(self):
        plan, report = self.fixture_result(extension=True)
        directory = plan.output / "legacy_f64_rounding"
        directory.mkdir()
        (directory / "aggregate.hepta").write_bytes((plan.output / plan.profile.source_path).read_bytes())
        admission = directory / "source-admission.json"
        admission.write_text('{"fixture":true}\n')
        report["legacy_f64_rounding"] = {
            "source": CLI.identity(directory / "aggregate.hepta"),
            "admission": CLI.identity(admission),
        }
        (plan.output / plan.profile.report_path).write_text(json.dumps(report))
        self.assertEqual(CLI.completed_result(plan)["profile"], "extensions2431")
        admission.write_text('{"fixture":"changed"}\n')
        with self.assertRaisesRegex(ValueError, "legacy F64 stage differs"):
            CLI.completed_result(plan)

    def test_original_builder_help_accepts_the_registered_argument_surface(self):
        for profile in CLI.PROFILES.values():
            with self.subTest(profile=profile.name):
                result = subprocess.run([sys.executable, "-I", "-S", "-B", str(ROOT / profile.builder), "--help"],
                                        cwd=self.directory, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                for flag in ("--output", "--compiler", "--linker", "--timeout"):
                    self.assertIn(flag, result.stdout)
                if profile.uses_image16:
                    self.assertIn("--linker-image16", result.stdout)
                    self.assertIn("--parent", result.stdout)
                if profile.extension_base:
                    for flag in ("--base", "--source-only"):
                        self.assertIn(flag, result.stdout)
                    if profile.extension_generation == 1:
                        self.assertIn("--legacy-f64-rounding", result.stdout)
                self.assertEqual(list(self.directory.iterdir()), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
