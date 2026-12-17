#!/usr/bin/env python3
"""Fresh common2831 and two complete workspace32 cold builds for original131."""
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
SHARED = HERE / "cold/binding.py"
BASE = ROOT / "tests/common2757_generator131_v1/build.py"
BASE_SHA = "e45ea726c442961f0fc7d1da4758b29aca55f274093bad047d732add58898507"
SHARED_SHA = "eadb38da6aaa3c2fbea5aad1b917f6a616d75ad87c22c13baadd532421988a86"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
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
    module = load(PREFIX, "generator2831_original_workspace32_cold_coordinator")
    module.check_sources()
    return module


def make_plan(output, upstream):
    need(hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA,
         "whole actual successful original eighteen-stage common2757 build coordinator")
    base = load(BASE, "generator2831_retained_whole_original2757_build")
    original = base.make_plan(output, upstream)
    need(len(original["stages"]) == 18
         and original["actual_application_cold_builds"] == [2711, 2757]
         and original["workspace32_cold_builds"] == 2,
         "all eighteen original stages and both complete workspace32 builds retained")
    stages = [dict(row, argv=list(row["argv"])) for row in original["stages"]]
    flags = [sys.executable, "-I", "-S", "-B"]
    stages.append(dict(name="restore-complete-parent2830-source",
        argv=[*flags,str(HERE / "restore_parent.py"),"--output",str(output / "frontier-parent2830")],
        timeout_seconds=900,cwd=str(ROOT)))
    stages.append(dict(name="cold-complete-current2831",
        argv=[*flags,str(ROOT / "tools/current_runtime/rankn_strided_sum2831_v1/build.py"),
              "--parent",str(output / "frontier-parent2830/aggregate.hepta"),
              "--compiler",str(output / "toolchain/hepta-stack-budget/native/stack-module-compiler"),
              "--linker-image16",str(output / "linker-image16/generator-session-linker-image16"),
              "--repo-root",str(ROOT),"--output",str(output / "common2831-build")],
        timeout_seconds=2400,cwd=str(ROOT)))
    need(stages[:18] == original["stages"]
         and len(stages) == len({row["name"] for row in stages}) == 20,
         "exact complete original eighteen stages plus actual source restore and cold2831")
    return dict(schema="heptatorch.common2831.generator131.fresh-build-plan.v1",
        stages=stages,upstream=str(upstream),output=str(output),
        complete_original_eighteen_stage_plan=original,
        original_coordinator=dict(path=str(BASE),bytes=len(BASE.read_bytes()),sha256=BASE_SHA),
        source_sha256=SOURCE,native_sha256=IMAGE,current_native_units=54,
        actual_application_cold_builds=[2711,2757,2831],workspace32_cold_builds=2,
        source_only_composed_populations=original["source_only_composed_populations"],
        separately_restored_fixed_source_only_parent=2830,
        historical_ancestor_cold_builds_claimed=False,original59_will_run_inside_complete131=True,
        numerical_gates_executed_by_build_plan=False,full_Generator131_qualified=False,
        full_pytorch_rewrite_complete=False)

def bind_current(output):
    need(hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA,
         "whole unchanged original2757 build producer")
    base = load(BASE, "generator2831_full_original2757_producer")
    original = base.bind_current(output)
    need(hashlib.sha256(SHARED.read_bytes()).hexdigest() == SHARED_SHA,
         "complete already-executed strict2831 cold reader")
    reader = load(SHARED, "generator2831_full_cold_application_reader")
    current = reader.verify_build(output / "common2831-build")
    artifacts = current["original_artifact_reader"]["artifacts"]
    objects = {name:pin for name,pin in artifacts.items() if name.endswith(".o")}
    need(current["profile"]["functions"] == 2831 and current["profile"]["source"] == SOURCE
         and current["profile"]["native"] == IMAGE and len(objects) == 54
         and current["complete_original_artifact_reader"] and current["source_recomposed_exactly"]
         and current["all_cold_inputs_unchanged"] and len(current["actual_external_inputs"]) == 14
         and current["numerical_qualification_transferred"] is False,
         "the actual complete54-unit common2831 and all actual cold inputs")
    return dict(schema="heptatorch.common2831.generator131.complete-cold-admission.v1",
        functions=2831,source_sha256=SOURCE,native_sha256=IMAGE,objects=objects,
        complete_original_common2757=original,complete_current_common2831=current,
        original_full_workspace32_builds_still_required=True,
        original_numerical_qualification_transferred=False,
        full_Generator131_qualified=False)

def check_results(output, original):
    need(hashlib.sha256(BASE.read_bytes()).hexdigest() == BASE_SHA,
         "entire original eighteen-stage result verifier")
    base = load(BASE, "generator2831_complete_original2757_results")
    prior, products = base.check_results(output, original)
    current = bind_current(output)
    need(current["complete_original_common2757"] == prior,
         "independent whole original2757 and strict425 pair proof remains identical")
    restored = json.loads((output / "frontier-parent2830/restore-report.json").read_bytes())
    need(restored["status"] == "PASS_COMPLETE_FIXED2830_SOURCE_CAPSULE_ONLY"
         and restored["source"]["bytes"] == 9251174
         and restored["source"]["sha256"] == "c084af1fc758538d153687f74d5b7c83cf3a5e6dd673e1d4f5b95a740f03c202"
         and restored["full_single_XZ_EOF_CRC_and_source_SHA_verified"] is True
         and restored["all_complete_inputs_unchanged"] is True
         and restored["ELF_or_objects_restored"] is False
         and restored["native_executed"] is False and restored["Torch_executed"] is False
         and restored["historical_numerical_qualification_transferred"] is False,
         "complete single-stream frozen source restore with no inherited runtime qualification")
    restorer = load(HERE / "restore_parent.py", "generator2831_complete_source_capsule_reader")
    need(restorer.identity(output / "frontier-parent2830/aggregate.hepta")[1] == restored["source"]
         and {path:restorer.identity(Path(path))[1] for path in restored["all_complete_inputs"]}
             == restored["all_complete_inputs"],
         "whole original parent and every source capsule physical identity unchanged")
    products.update(current_application=original.identity(output / "common2831-build/native/heptatorch"),
        current_parent=original.identity(output / "frontier-parent2830/aggregate.hepta"),
        source_restore=original.identity(output / "frontier-parent2830/restore-report.json"))
    return current, products

def execute(output, upstream, plan):
    original = prefix()
    output.mkdir(parents=True, exist_ok=False)
    original.save(output / "plan.json", plan)
    before = dict(repository=original.inventory(ROOT), upstream=original.inventory(upstream))
    original.save(output / "complete-source-inputs.json", before)
    report = dict(schema="heptatorch.common2831.generator131.fresh-build-result.v1", status="RUNNING",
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
        report.update(status="PASS_FRESH_COMMON2831_AND_WORKSPACE32_BUILDS_ONLY",
            source_sha256=SOURCE, native_sha256=IMAGE, native_units=54,
            actual_application_cold_builds=[2711, 2757, 2831], workspace32_cold_builds=2,
            strict_pair_inputs=425, strict_pair_artifacts=108, strict_pair_native_processes=20,
            strict_pair_identical_artifact_pairs=53, products=products,
            complete_current_build=original.identity(output / "complete-build-before.json"),
            all_source_inputs_unchanged=True, native_compiler_and_linkers_executed=True,
            numerical_native_or_Torch_executed=False, historical_numerical_qualification_transferred=False)
    except BaseException:
        report.update(status="FAIL_ACTUAL_COMMON2831_BUILD_ATTEMPT_RETAINED", traceback=traceback.format_exc(),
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
        print(json.dumps(dict(status="PASS_COMPLETE_COMMON2831_BUILD_RECHECK", source_sha256=SOURCE,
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
