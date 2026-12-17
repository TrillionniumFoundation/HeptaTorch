#!/usr/bin/env python3
"""Cold-build the three exact-parent profiles through the public runtime CLI."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKFLOW = ROOT / ".github/workflows/hia-runtime-cli-cold.yml"
CLI_PATH = ROOT / "tools/runtime_cli/build.py"
STATUS = "PASS_THREE_CLI_NATIVE_BUILDS_FROM_FRESH_PARENTS"
PROFILES = (
    ("common2699", "common2678-build", 2699),
    ("common2711", "common2699-build", 2711),
    ("common2712", "common2711-build", 2712),
)


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete imported source unchanged: " + str(path))
    return module


f64 = load(ROOT / "tools/ci/common2712_f64_fresh_v1/run.py", "cli_cold_original_f64_coordinator")
previous = f64.previous
identity, save = f64.identity, f64.save


def fixed_inputs():
    lock, before = f64.fixed_inputs()
    paths = (
        Path(__file__).resolve(), WORKFLOW, CLI_PATH,
        ROOT / "tools/runtime_cli/README.md",
        ROOT / "tests/runtime_cli/test_build.py",
        ROOT / ".github/workflows/hia-runtime-cli.yml",
    )
    for path in paths:
        before[str(path.relative_to(ROOT))] = identity(path)
    return lock, dict(sorted(before.items()))


def make_plan(output):
    old_lock, old_rows = previous.original.fixed_inputs()
    prefix = previous.prefix.make_plan(output, old_lock, old_rows)
    need([row["name"] for row in prefix["stages"]] == list(previous.prefix.NAMES),
         "whole original nine-stage prerequisite plan")
    # Keep the first eight prerequisites byte-for-byte. The ninth build is
    # executed through the new public CLI, followed by its two exact successors.
    stages = [dict(row, argv=list(row["argv"]), expected_exit=0) for row in prefix["stages"][:-1]]
    need(stages[-1]["name"] == "cold-common2678", "exact common2678 native parent is built first")
    flags = [sys.executable, "-I", "-S", "-B"]
    compiler = output / "parent2662/native/toolchain/stack-module-compiler"
    linker = output / "parent2662/native/toolchain/stack-linker-session"
    for profile, parent, count in PROFILES:
        stages.append(dict(name="cli-cold-" + profile, expected_exit=0, timeout_seconds=2100,
            argv=[*flags, str(CLI_PATH), "--profile", profile,
                  "--parent", str(output / parent / "aggregate.hepta"),
                  "--output", str(output / (profile + "-build")),
                  "--compiler", str(compiler), "--linker-image16", str(linker)]))
    need(len(stages) == 11, "eight exact prerequisites and three public CLI native builds")
    return dict(schema="heptatorch.runtime-cli.cold-plan.v1", stages=stages,
        original_prefix_derivation=previous.prefix.DERIVATION,
        original_prefix_stages_executed=list(previous.prefix.NAMES[:-1]),
        original_common2699_builder_invoked_via_public_CLI=True,
        native_profiles=[row[0] for row in PROFILES], output=str(output),
        runtime_numerical_qualification_planned=False,
        full_pytorch_rewrite_complete=False)


def check_builds(output):
    cli = load(CLI_PATH, "cli_cold_complete_public_launcher")
    results = []
    for name, parent, count in PROFILES:
        profile = cli.PROFILES[name]
        build = output / (name + "-build")
        outer = json.loads((build / "build.json").read_bytes())
        inner = json.loads((build / "native/build.json").read_bytes())
        need(outer["schema"] == profile.fixed_parent_schema
             and outer["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
             and outer["functions"] == count, "actual original outer receipt: " + name)
        need(inner["schema"] == "heptatorch.complete-runtime-build.v1"
             and inner["status"] == "PASS_NATIVE_BUILD_ONLY"
             and inner["objects_reused"] is False and inner["all_inputs_unchanged"] is True
             and inner["functions"] == count and inner["complete_core_bodies_matched"] == count,
             "all original complete native units were cold compiled: " + name)
        source = identity(build / "aggregate.hepta")
        native = identity(build / "native/heptatorch")
        need(source["sha256"] == profile.source_sha256 == inner["source_sha256"]
             and native["sha256"] == profile.native_sha256 == inner["native_sha256"],
             "actual source and machine-code identities through the public launcher: " + name)
        units = inner["units_planned"]
        need(type(units) is int and units > 0 and len(inner["units"]) == units
             and len(inner["processes"]) == units + 1,
             "complete native compilation and link populations: " + name)
        for unit in inner["units"]:
            unit_name = unit["name"]
            need(Path(unit_name).name == unit_name and unit_name not in (".", ".."),
                 "plain original unit name")
            need(identity(build / "native" / (unit_name + ".hepta"))["sha256"] == unit["source_sha256"]
                 and identity(build / "native" / (unit_name + ".o"))["sha256"] == unit["object_sha256"]
                 and unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0,
                 "whole original source and object for every compiled unit")
        results.append(dict(profile=name, functions=count, units=units,
            source=source, native=native, original_report=identity(build / "build.json"),
            complete_native_report=identity(build / "native/build.json"),
            native_application_built=True, runtime_qualified=False))
    return results


def execute(output, lock, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / "plan.json", plan)
    old_lock, unused = previous.fixed_inputs()
    resources = previous.resource_module(old_lock)
    profile = previous.resource_limits()
    profile["schema"] = "heptatorch.runtime-cli.cold-resources.v1"
    profile["group"] = "public-cli-three-native-builds"
    initial = resources.observation(output, output)
    save(output / "resource-startup.json", dict(profile=profile, observation=initial))
    need(resources.violation(initial, profile, startup=True) is None,
         "unchanged 8GiB disk and 3GiB memory startup requirements")
    (output / "requests").mkdir()
    (output / "temporary").mkdir()
    (ROOT / "build").mkdir(exist_ok=True)
    captures = output / "coordinator-producers"
    for relative, pin in before.items():
        source, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == pin and target.stat().st_mode == source.stat().st_mode,
             "whole original source bytes and mode")
    save(output / "producer-manifest.json", before)
    processes, observations = [], []
    try:
        for stage in plan["stages"]:
            observation = resources.observation(output, output)
            need(resources.violation(observation, profile) is None, "original continuous resource reserve")
            observations.append(dict(stage=stage["name"], before=observation))
            save(output / "resource-observations.json", observations)
            directory = output / "processes" / stage["name"]
            save(output / "requests" / (stage["name"] + ".json"), stage)
            receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                        output, output, profile)
            save(directory / "request.json", stage)
            save(directory / "process.json", receipt)
            processes.append(dict(name=stage["name"], receipt=receipt, expected_exit=0))
            save(output / "completed-processes.json", processes)
            f64.complete_process(receipt, directory, 0)
            resource_report = json.loads((directory / "resource-report.json").read_bytes())
            need(receipt.get("resource_violation") is None
                 and resource_report["actual_process_resource_violation"] is None
                 and resource_report["final_resource_violation"] is None
                 and resource_report["profile"] == profile, "whole actual process resource observations")
            observations[-1]["after"] = resources.observation(output, output)
            need(resources.violation(observations[-1]["after"], profile) is None, "final stage reserve")
            save(output / "resource-observations.json", observations)
            print(json.dumps(dict(stage=stage["name"], status="PASS_COMPLETE_PROCESS")), flush=True)
        results = check_builds(output)
        after_lock, after = fixed_inputs()
        need(after_lock == lock and after == before, "all immutable original producers unchanged")
        for relative, pin in before.items():
            need(identity(captures / relative) == pin, "whole initial source copy unchanged")
        report = dict(schema="heptatorch.runtime-cli.cold-result.v1", status=STATUS,
            complete_cold_builds=[2671,2678,2699,2711,2712], results=results,
            processes=processes, source_inputs=before, all_inputs_unchanged=True,
            hosted_resource_profile=profile, hosted_resource_observations=observations,
            historical_local_interrupted_run_reclassified=False,
            runtime_numerical_qualification_added=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, profiles=[r["profile"] for r in results],
                              functions=[r["functions"] for r in results], processes=len(processes)),
                         sort_keys=True), flush=True)
    except BaseException:
        save(output / "failure.json", dict(schema="heptatorch.runtime-cli.cold-failure.v1",
            status="FAIL_ACTUAL_CLI_COLD_ATTEMPT_RETAINED", traceback=traceback.format_exc(),
            completed_processes=processes, source_inputs=before,
            original_outputs_deleted=False, original_failures_reclassified=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B without optimization")
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and output != ROOT.parent and not output.is_relative_to(ROOT) and not output.exists(),
         "fresh evidence root outside immutable source inputs")
    lock, before = fixed_inputs()
    plan = make_plan(output)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        execute(output, lock, before, plan)


if __name__ == "__main__":
    main()
