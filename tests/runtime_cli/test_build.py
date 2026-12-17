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
from unittest import mock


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
                          "extensions2035", "extensions2431", "extensions2455", "extensions2484", "extensions2506", "extensions2527", "extensions2537", "extensions2544",
                          "common2699", "common2711", "common2712", "common2757", "typed2765", "typedview2776"])
        self.assertEqual([p["functions"] for p in value["profiles"]], [2019, 2322, 2398, 2414, 2035, 2431, 2455, 2484, 2506, 2527, 2537, 2544, 2699, 2711, 2712, 2757, 2765, 2776])
        self.assertEqual(value["profiles"][3]["native_sha256"],
                         "862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80")
        self.assertTrue(all(p["native_identity_recorded"] for p in value["profiles"]))
        self.assertEqual(sorted(self.directory.iterdir()), before)

    def test_listing_rejects_component_sources_for_both_aliases(self):
        for alias in ("--list", "--list-profiles"):
            for flag in ("--typed", "--gcd", "--f64", "--ancestor", "--view"):
                with self.subTest(alias=alias, flag=flag):
                    result = self.run_cli(alias, flag, "source which must not be opened.hepta")
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertIn("--list cannot be combined with build arguments", result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(list(self.directory.iterdir()), [])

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

    def test_fixed_parent_profiles_route_source_and_native_modes(self):
        for profile, parent in (("common2699", 2678), ("common2711", 2699), ("common2712", 2711)):
            with self.subTest(profile=profile):
                value = self.plan("--profile", profile, "--source-only", "--parent", "parent.hepta",
                                  "--output", "source")
                self.assertIn("--source-only", value["argv"])
                self.assertNotIn("--base", value["argv"])
                self.assertEqual(value["parent_mode"], "provided_exact_" + str(parent))
                self.assertTrue(value["report"].endswith("/source/build.json"))
                self.assertEqual(value["stage_timeout_seconds"], 1800)
                native = self.plan("--profile", profile, "--parent", "parent.hepta",
                                   "--compiler", "compiler", "--linker-image16", "image16",
                                   "--output", "native", "--timeout", "29")
                self.assertNotIn("--source-only", native["argv"])
                self.assertNotIn("--linker", native["argv"])
                self.assertEqual(native["argv"][-2:], ["--timeout", "29"])
                self.assertEqual(len(native["executables"]), 1)

    def test_fixed_parent_profiles_reject_another_source_before_building(self):
        parent = self.directory / "parent.hepta"
        parent.write_text("a different complete HIA application\n")
        for profile in ("common2699", "common2711", "common2712"):
            with self.subTest(profile=profile):
                result = self.run_cli("--profile", profile, "--source-only", "--parent", parent,
                                      "--output", profile)
                self.assertEqual(result.returncode, 2)
                self.assertIn("fixed parent identity differs", result.stderr)
                self.assertFalse((self.directory / profile).exists())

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
            ("--profile", "common2699", "--source-only", "--output", "output", "--dry-run"),
            ("--profile", "common2711", "--compiler", "compiler", "--linker-image16", "image16", "--output", "output", "--dry-run"),
            ("--profile", "common2712", "--source-only", "--parent", "parent", "--linker", "linker", "--output", "output", "--dry-run"),
            ("--profile", "common2712", "--compiler", "compiler", "--parent", "parent", "--linker", "linker", "--linker-image16", "image16", "--output", "output", "--dry-run"),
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


    def fixture_fixed_parent_result(self):
        output = self.directory / "fixed-parent"
        output.mkdir()

        def write(relative, raw, executable=False):
            path = output / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            if executable:
                path.chmod(0o755)
            return {"path": str(path.resolve()), **CLI.identity(path)}

        source = write("aggregate.hepta", b"fixture source\n")
        parent = write("parent.hepta", b"fixture parent\n")
        image = write("native/heptatorch", b"fixture image\n", True)
        tools = {name: write(name, (name + "\n").encode(), True)
                 for name in ("compiler", "linker_image16")}
        pins = {name: row["sha256"] for name, row in tools.items()}
        profile = replace(CLI.PROFILES["common2712"], source_sha256=source["sha256"],
                          parent_sha256=parent["sha256"], native_sha256=image["sha256"])
        admission = dict(functions=profile.functions, parent_functions=profile.parent_functions,
                         source_sha256=profile.source_sha256, parent_source_sha256=profile.parent_sha256)
        outer_processes = []
        for name in ("partition", "native"):
            outer_processes.append(dict(name=name, exit_code=0, timed_out=False,
                stdout_EOF=True, stderr_EOF=True, stdout=write(name + ".stdout", b""),
                stderr=write(name + ".stderr", b"")))
        native = dict(schema="heptatorch.complete-runtime-build.v1", status="PASS_NATIVE_BUILD_ONLY",
                      functions=profile.functions, complete_core_bodies_matched=profile.functions,
                      source_sha256=profile.source_sha256, native_sha256=profile.native_sha256,
                      all_inputs_unchanged=True, objects_reused=False, link_exit=0,
                      units_planned=2, units=[{}, {}], processes=[{}, {}, {}],
                      compiler_sha256=pins["compiler"], linker_sha256=pins["linker_image16"],
                      historical_runtime_executed=False, result_executable_executed=False,
                      torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
        file_record = lambda path: {"path": str(path.resolve()), **CLI.identity(path)}
        report = dict(schema=profile.fixed_parent_schema, status=profile.build_status,
                      functions=profile.functions, native_executed=False, runtime_qualified=False,
                      full_pytorch_rewrite_complete=False, source=source, parent=parent,
                      builder=file_record(ROOT / profile.builder),
                      original_build_driver=file_record(ROOT / "tools/current_runtime/rankn_logical_not_v2/build.py"),
                      source_admission=write("source-admission.json", json.dumps(admission).encode()),
                      tools=tools, processes=outer_processes, native=image, units=2)
        inputs = tuple((name, Path(row["path"])) for name, row in tools.items()) + (("parent", Path(parent["path"])),)
        plan = CLI.Plan(profile, ROOT, (), output, False, inputs, profile.default_stage_timeout)

        def save():
            report["native_build"] = write("native/build.json", json.dumps(native).encode())
            write("build.json", json.dumps(report).encode())

        save()
        return plan, report, native, pins, save

    def test_fixed_parent_nested_scope_cannot_conflict_with_launcher_result(self):
        plan, report, native, pins, save = self.fixture_fixed_parent_result()
        with mock.patch.dict(CLI.TOOL_SHA256, pins):
            self.assertEqual(CLI.completed_result(plan)["profile"], "common2712")
            for field in ("historical_runtime_executed", "result_executable_executed",
                          "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
                with self.subTest(field=field):
                    native[field] = True
                    save()
                    with self.assertRaisesRegex(ValueError, "native build-only scope"):
                        CLI.completed_result(plan)
                    native[field] = False
            native["schema"] = "unrelated.success"
            save()
            with self.assertRaisesRegex(ValueError, "complete native build receipt"):
                CLI.completed_result(plan)

    def test_fixed_parent_requires_nonempty_complete_unit_population(self):
        plan, report, native, pins, save = self.fixture_fixed_parent_result()
        with mock.patch.dict(CLI.TOOL_SHA256, pins):
            native.pop("units_planned")
            report.pop("units")
            save()
            with self.assertRaisesRegex(ValueError, "unit or process population"):
                CLI.completed_result(plan)
            for count, units, processes in ((0, [], [{}]), (True, [{}], [{}, {}]),
                                             (2, [{}], [{}, {}, {}]), (2, [{}, {}], [{}, {}])):
                native.update(units_planned=count, units=units, processes=processes)
                report["units"] = count
                save()
                with self.assertRaisesRegex(ValueError, "unit or process population"):
                    CLI.completed_result(plan)

    def test_common2757_routes_all_component_sources_and_fixed_stage_policy(self):
        arguments = ("--profile", "common2757", "--parent", "parent2711.hepta",
                     "--typed", "typed2748.hepta", "--gcd", "gcd2719.hepta",
                     "--f64", "f642712.hepta", "--compiler", "compiler",
                     "--linker-image16", "image16", "--output", "merged output")
        value = self.plan(*arguments)
        self.assertEqual(value["profile"]["functions"], 2757)
        self.assertFalse(value["profile"]["source_only_supported"])
        self.assertFalse(value["profile"]["timeout_override_supported"])
        self.assertEqual(set(value["profile"]["required_component_sources"]), {"typed", "gcd", "f64"})
        self.assertEqual(value["parent_mode"], "provided_exact_2711")
        for name, filename in (("typed", "typed2748.hepta"), ("gcd", "gcd2719.hepta"),
                               ("f64", "f642712.hepta")):
            index = value["argv"].index("--" + name)
            self.assertEqual(value["argv"][index + 1], str(self.directory / filename))
        self.assertEqual(value["argv"][-2:], ["--repo-root", str(ROOT)])
        for extra, message in ((("--source-only",), "source-only is not supported"),
                               (("--timeout", "30"), "fixed stage timeouts"),
                               (("--linker", "input32"), "does not accept --linker")):
            with self.subTest(extra=extra):
                result = self.run_cli(*arguments, *extra, "--dry-run")
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.directory / "merged output").exists())
        for name in ("typed", "gcd", "f64"):
            partial = list(arguments)
            index = partial.index("--" + name)
            del partial[index:index + 2]
            result = self.run_cli(*partial, "--dry-run")
            self.assertEqual(result.returncode, 2)
            self.assertIn("requires its exact --" + name, result.stderr)
        result = self.run_cli("--profile", "common2711", "--parent", "parent.hepta",
                              "--source-only", "--typed", "wrong.hepta", "--output", "old",
                              "--dry-run")
        self.assertEqual(result.returncode, 2)
        self.assertIn("common2711 does not accept --typed", result.stderr)

    def test_common2757_rejects_changed_component_before_creating_output(self):
        profile = CLI.PROFILES["common2757"]
        paths, pins = {}, {}
        for name in ("compiler", "linker_image16", "parent", "typed", "gcd", "f64"):
            path = self.directory / name
            path.write_bytes(("complete " + name).encode())
            if name in CLI.TOOL_SHA256:
                path.chmod(0o700)
            paths[name] = path
            pins[name] = CLI.identity(path)["sha256"]
        selected = replace(profile, parent_sha256=pins["parent"],
                           component_sources=tuple((name, pins[name]) for name in ("typed", "gcd", "f64")))
        arguments = ["--profile", "common2757", "--output", str(self.directory / "out")]
        for name, path in paths.items():
            arguments.extend(["--" + name.replace("_", "-"), str(path)])
        with mock.patch.dict(CLI.PROFILES, common2757=selected), mock.patch.dict(CLI.TOOL_SHA256,
                {name: pins[name] for name in ("compiler", "linker_image16")}):
            plan = CLI.make_plan(CLI.parser().parse_args(arguments))
            CLI.check_inputs(plan)
            for name in ("typed", "gcd", "f64"):
                original = paths[name].read_bytes()
                paths[name].write_bytes(original + b"changed")
                with self.assertRaisesRegex(ValueError, "fixed " + name + " identity differs"):
                    CLI.check_inputs(plan)
                self.assertFalse(plan.output.exists())
                paths[name].write_bytes(original)

    def test_typed2765_routes_one_exact_parent_and_complete_reader(self):
        arguments = ("--profile", "typed2765", "--parent", "common2757.hepta",
                     "--compiler", "compiler", "--linker-image16", "image16",
                     "--output", "inline build")
        value = self.plan(*arguments)
        self.assertEqual(value["profile"]["functions"], 2765)
        self.assertEqual(value["profile"]["required_component_sources"], {})
        self.assertEqual(value["profile"]["complete_receipt_reader"],
                         "tests/typed_clone_inline_v1/binding.py")
        self.assertFalse(value["profile"]["source_only_supported"])
        self.assertFalse(value["profile"]["source_only_requires_parent"])
        self.assertFalse(value["profile"]["timeout_override_supported"])
        self.assertEqual(value["parent_mode"], "provided_exact_2757")
        self.assertEqual(value["argv"][-2:], ["--repo-root", str(ROOT)])
        self.assertEqual(value["executables"], [str(self.directory / "inline build/native/heptatorch")])
        for extra, message in ((("--source-only",), "source-only is not supported"),
                               (("--timeout", "30"), "fixed stage timeouts"),
                               (("--typed", "irrelevant"), "does not accept --typed")):
            with self.subTest(extra=extra):
                result = self.run_cli(*arguments, *extra, "--dry-run")
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.directory / "inline build").exists())

    def test_typedview2776_routes_parent_and_both_complete_component_sources(self):
        arguments = ("--profile", "typedview2776", "--parent", "typed2765.hepta",
                     "--ancestor", "typed2732.hepta", "--view", "directview2743.hepta",
                     "--compiler", "compiler", "--linker-image16", "image16",
                     "--output", "typed view build")
        value = self.plan(*arguments)
        self.assertEqual(value["profile"]["functions"], 2776)
        self.assertEqual(set(value["profile"]["required_component_sources"]), {"ancestor", "view"})
        self.assertEqual(value["profile"]["complete_receipt_reader"],
                         "tests/typed_clone_view_common2765_v1/binding.py")
        self.assertEqual(value["parent_mode"], "provided_exact_2765")
        self.assertEqual(value["argv"][-2:], ["--repo-root", str(ROOT)])
        self.assertEqual(value["executables"], [str(self.directory / "typed view build/native/heptatorch")])
        for name, filename in (("parent", "typed2765.hepta"), ("ancestor", "typed2732.hepta"),
                               ("view", "directview2743.hepta")):
            index = value["argv"].index("--" + name)
            self.assertEqual(value["argv"][index + 1], str(self.directory / filename))
            partial = list(arguments)
            index = partial.index("--" + name)
            del partial[index:index + 2]
            result = self.run_cli(*partial, "--dry-run")
            self.assertEqual(result.returncode, 2)
            self.assertIn("requires its exact --" + name, result.stderr)
        for extra, message in ((("--source-only",), "source-only is not supported"),
                               (("--timeout", "30"), "fixed stage timeouts"),
                               (("--linker", "input32"), "does not accept --linker"),
                               (("--typed", "irrelevant"), "does not accept --typed"),
                               (("--gcd", "irrelevant"), "does not accept --gcd"),
                               (("--f64", "irrelevant"), "does not accept --f64")):
            with self.subTest(extra=extra):
                result = self.run_cli(*arguments, *extra, "--dry-run")
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.directory / "typed view build").exists())

    def test_typedview2776_rejects_changed_source_before_builder_start(self):
        profile = CLI.PROFILES["typedview2776"]
        paths, pins = {}, {}
        for name in ("compiler", "linker_image16", "parent", "ancestor", "view"):
            path = self.directory / name
            path.write_bytes(("complete " + name).encode())
            if name in CLI.TOOL_SHA256:
                path.chmod(0o700)
            paths[name] = path
            pins[name] = CLI.identity(path)["sha256"]
        selected = replace(profile, parent_sha256=pins["parent"],
                           component_sources=tuple((name, pins[name]) for name in ("ancestor", "view")))
        arguments = ["--profile", "typedview2776", "--output", str(self.directory / "out")]
        for name, path in paths.items():
            arguments.extend(["--" + name.replace("_", "-"), str(path)])
        with mock.patch.dict(CLI.PROFILES, typedview2776=selected), mock.patch.dict(CLI.TOOL_SHA256,
                {name: pins[name] for name in ("compiler", "linker_image16")}):
            plan = CLI.make_plan(CLI.parser().parse_args(arguments))
            CLI.check_inputs(plan)
            for name in ("parent", "ancestor", "view"):
                original = paths[name].read_bytes()
                paths[name].write_bytes(original + b"changed")
                with self.assertRaisesRegex(ValueError, "fixed " + name + " identity differs"):
                    CLI.check_inputs(plan)
                self.assertFalse(plan.output.exists())
                paths[name].write_bytes(original)

    def test_original_builder_help_accepts_the_registered_argument_surface(self):
        for profile in CLI.PROFILES.values():
            with self.subTest(profile=profile.name):
                result = subprocess.run([sys.executable, "-I", "-S", "-B", str(ROOT / profile.builder), "--help"],
                                        cwd=self.directory, capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                for flag in ("--output", "--compiler"):
                    self.assertIn(flag, result.stdout)
                if profile.complete_reader:
                    for name, unused in profile.component_sources:
                        self.assertIn("--" + name, result.stdout)
                    self.assertIn("--repo-root", result.stdout)
                    self.assertNotIn("--source-only", result.stdout)
                    self.assertNotIn("--timeout", result.stdout)
                else:
                    for flag in ("--linker", "--timeout"):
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
