#!/usr/bin/env python3
"""Fresh common2757 and two complete workspace32 cold builds for original131."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREFIX = ROOT / "tests/generator_workspace32_abi59_ci_v1/run.py"
PREFIX_BLOB = "68f57e1ee921749c0b3b0d1225d306575c1c0836"
SHARED = ROOT / "tests/common_frontier2757_v1/binding.py"
SHARED_SHA = "8321d1f69cd198c15be1023fc48716ddf7f664b66285913c172eea8dad68f12f"
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
IMAGE = "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a"
COMPONENTS = {
    "common2711-build": "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53",
    "typed2748-source": "8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e",
    "gcd2719-source": "c11d8cbfda0cac223ff2a8ef3d9619a05c48e75dedf4d5361a55c4e75aa5aea6",
    "f64-source": "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire loaded producer unchanged")
    return value


def prefix():
    raw = PREFIX.read_bytes()
    actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    need(len(raw) == 18832 and actual == PREFIX_BLOB, "whole executed original workspace32 cold coordinator")
    module = load(PREFIX, "generator2757_original_workspace32_cold_coordinator")
    module.check_sources()
    return module


def make_plan(output, upstream):
    original = prefix()
    old = original.plan(output, upstream)
    need([row["name"] for row in old["stages"][-5:]] == [
        "cold-workspace32-first", "cold-workspace32-second", "strict-pair-before", "execute-original59", "strict-pair-after"],
        "the fixed original native build prefix and its separately scoped59 gate")
    stages = [dict(row, argv=list(row["argv"])) for row in old["stages"][:10]]
    flags = [sys.executable, "-I", "-S", "-B"]
    parent = output / "common2711-build/aggregate.hepta"

    def add(name, script, options, timeout=900):
        stages.append(dict(name=name, argv=[*flags, str(script), *map(str, options)],
                           timeout_seconds=timeout, cwd=str(ROOT)))

    add("restore-fixed-typed2732-source-capsule", ROOT / "artifacts/current_runtime/typed_clone2732_v1/restore.py",
        ["--output", output / "typed-capsule"])
    add("compose-complete-typed2748-source", ROOT / "tools/current_runtime/typed_clone_common2711_v1/compose.py",
        ["--parent", parent, "--typed-candidate", output / "typed-capsule/runtime/aggregate.hepta",
         "--output", output / "typed2748-source"])
    add("compose-complete-signed2719-source", ROOT / "tools/current_runtime/rankn_i64_gcd_lcm_v1/compose.py",
        ["--parent", parent, "--output", output / "gcd2719-source"])
    add("compose-complete-f64-2712-source", ROOT / "tools/current_runtime/f64_leaf_seed_version_v1/compose.py",
        ["--parent", parent, "--expected-parent-sha256", COMPONENTS["common2711-build"],
         "--output", output / "f64-source"])
    add("cold-complete-common2757", ROOT / "tools/current_runtime/common_frontier2757_v1/build.py",
        ["--parent", parent, "--typed", output / "typed2748-source/aggregate.hepta",
         "--gcd", output / "gcd2719-source/aggregate.hepta", "--f64", output / "f64-source/aggregate.hepta",
         "--compiler", output / "toolchain/hepta-stack-budget/native/stack-module-compiler",
         "--linker-image16", output / "linker-image16/generator-session-linker-image16",
         "--output", output / "common2757-build"], 2400)
    stages.extend(dict(row, argv=list(row["argv"])) for row in old["stages"][10:13])
    need(len(stages) == len({row["name"] for row in stages}) == 18,
         "all eighteen real source/tool/native stages; original131 remains a separate mandatory execution")
    return dict(schema="heptatorch.common2757.generator131.fresh-build-plan.v1",
        stages=stages, upstream=str(upstream), output=str(output),
        retained_original_workspace32_coordinator=dict(bytes=18832, git_blob=PREFIX_BLOB),
        retained_original_workspace32_stage_names=[row["name"] for row in old["stages"][:13]],
        source_sha256=SOURCE, native_sha256=IMAGE, current_native_units=52,
        actual_application_cold_builds=[2711, 2757], workspace32_cold_builds=2,
        source_only_composed_populations=[2671, 2678, 2699, 2719, 2748, 2712],
        historical_ancestor_cold_builds_claimed=False, original59_will_run_inside_complete131=True,
        numerical_gates_executed_by_build_plan=False, full_Generator131_qualified=False,
        full_pytorch_rewrite_complete=False)


def bind_current(output):
    need(hashlib.sha256(SHARED.read_bytes()).hexdigest() == SHARED_SHA,
         "complete strict shared2757 build reader")
    reader = load(SHARED, "generator2757_full_cold_application_reader")
    build = output / "common2757-build/native"
    result = reader.bind(build / "build.json", build / "heptatorch")
    need(result["functions"] == 2757 and result["source_sha256"] == SOURCE
         and result["native_sha256"] == IMAGE and len(result["objects"]) == 52,
         "the actual complete52-unit common2757 application")
    return result


def check_results(output, original):
    for directory, expected in COMPONENTS.items():
        need(original.identity(output / directory / "aggregate.hepta")["sha256"] == expected,
             "whole fixed composed component: " + directory)
    typed = json.loads((output / "typed-capsule/restore-report.json").read_bytes())
    need(typed["status"] == "PASS_COMPLETE_PINNED_CAPSULE_RESTORE"
         and typed["all_bytes_and_modes_restored"] is True and typed["native_executed"] is False,
         "complete typed source capsule with no inherited numerical qualification")
    pair = json.loads((output / "pair-before.json").read_bytes())
    need(pair["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1"
         and pair["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and pair["original_inputs"] == 422 and pair["additional_inputs"] == 3
         and pair["total_input_files"] == 425 and pair["native_processes"] == 20
         and pair["total_artifacts"] == 108 and pair["identical_nonreport_artifact_pairs"] == 53
         and pair["all_full_streams_and_source_inverses_verified"] is True
         and pair["all_inputs_and_artifacts_stable"] is True
         and pair["ABI59_qualified"] is False and pair["Generator131_qualified"] is False,
         "entire current strict pair without any numerical qualification transfer")
    need([row["path"] for row in pair["builds"]] == [str(output / "abi-first"), str(output / "abi-second")],
         "the two actual same-run cold ABI tool outputs")
    current = bind_current(output)
    return current, dict(pair=original.identity(output / "pair-before.json"),
        components={name: original.identity(output / name / "aggregate.hepta") for name in COMPONENTS},
        application=original.identity(output / "common2757-build/native/heptatorch"))


def execute(output, upstream, plan):
    original = prefix()
    output.mkdir(parents=True, exist_ok=False)
    original.save(output / "plan.json", plan)
    before = dict(repository=original.inventory(ROOT), upstream=original.inventory(upstream))
    original.save(output / "complete-source-inputs.json", before)
    report = dict(schema="heptatorch.common2757.generator131.fresh-build-result.v1", status="RUNNING",
        commit=os.environ.get("GITHUB_SHA"), run_id=os.environ.get("GITHUB_RUN_ID"),
        processes=[], full_Generator131_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        for stage in plan["stages"]:
            report["processes"].append(original.execute_stage(stage, output))
            original.save(output / "report.json", report)
        complete, products = check_results(output, original)
        original.save(output / "complete-build-before.json", complete)
        need(before == dict(repository=original.inventory(ROOT), upstream=original.inventory(upstream)),
             "all complete checkout/upstream source bytes, modes and physical identities remain unchanged")
        report.update(status="PASS_FRESH_COMMON2757_AND_WORKSPACE32_BUILDS_ONLY",
            source_sha256=SOURCE, native_sha256=IMAGE, native_units=52,
            actual_application_cold_builds=[2711, 2757], workspace32_cold_builds=2,
            strict_pair_inputs=425, strict_pair_artifacts=108, strict_pair_native_processes=20,
            strict_pair_identical_artifact_pairs=53, products=products,
            complete_current_build=original.identity(output / "complete-build-before.json"),
            all_source_inputs_unchanged=True, native_compiler_and_linkers_executed=True,
            numerical_native_or_Torch_executed=False, historical_numerical_qualification_transferred=False)
    except BaseException:
        report.update(status="FAIL_ACTUAL_COMMON2757_BUILD_ATTEMPT_RETAINED", traceback=traceback.format_exc(),
                      outputs_deleted=False, historical_failures_reclassified=False)
        raise
    finally:
        original.save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256",
                                                 "full_Generator131_qualified")}, sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    modes.add_argument("--recheck", action="store_true")
    parser.add_argument("--upstream", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    output = args.output.absolute()
    if args.recheck:
        need(output.resolve(strict=True) == output and args.report is not None and not args.report.exists(),
             "actual complete build root and fresh recheck report")
        complete = bind_current(output)
        need(json.loads((output / "complete-build-before.json").read_bytes()) == complete,
             "entire original cold admission before and after original131 is equal")
        prefix().save(args.report, complete)
        print(json.dumps(dict(status="PASS_COMPLETE_COMMON2757_BUILD_RECHECK", source_sha256=SOURCE,
                              native_sha256=IMAGE, native_executed=False), sort_keys=True))
        return
    need(args.upstream is not None and args.report is None, "explicit upstream for a new plan/build")
    upstream = args.upstream.resolve(strict=True)
    need(output == output.resolve() and not output.exists()
         and all(not output.is_relative_to(path) and not path.is_relative_to(output) for path in (ROOT, upstream)),
         "fresh canonical output separate from all immutable sources")
    plan = make_plan(output, upstream)
    if args.plan:
        print(json.dumps(plan, sort_keys=True, indent=2))
    else:
        execute(output, upstream, plan)


if __name__ == "__main__":
    main()
