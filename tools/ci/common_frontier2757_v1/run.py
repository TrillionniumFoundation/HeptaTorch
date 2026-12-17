#!/usr/bin/env python3
"""One common2757 cold build followed by every unchanged component regression."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKFLOW = ROOT / ".github/workflows/hia-common-frontier2757.yml"
GCD_CI = ROOT / "tools/ci/i64_gcd_lcm_v1/run.py"
PARENT_CI = ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/run.py"
GENERATED = ROOT / "tests/rankn_clone_leaf_overlap_v1/execution-lock.json"
TYPED_PACKAGE = ROOT / "artifacts/current_runtime/typed_clone2732_v1"
NORMAL_PACKAGE = ROOT / "reports/native_typed_clone2732_normal4_cloud_complete_v1"
SHARED = ROOT / "tests/common_frontier2757_v1"
F64_GATES = ROOT / "tests/common2757_f64_factory_successor_v1"
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
NATIVE = "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a"
TYPED_SOURCE = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
TYPED_NATIVE = "db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df"
STATUS = "PASS_COMMON2757_ONE_COLD_IMAGE_ALL_ORIGINAL_GCD_F64_TYPED_F32_AND_FRESH_RETAINED48"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire imported source unchanged")
    return value


gcd = load(GCD_CI, "frontier2757_complete_original_gcd_coordinator")
previous = load(PARENT_CI, "frontier2757_complete_original_clone2711_coordinator")
identity, save, complete_process = gcd.identity, gcd.save, gcd.complete_process


def f64_paths():
    names = json.loads((HERE / "f64-source-paths.json").read_bytes())
    need(len(names) == len(set(names)) == 211 and names == sorted(names)
         and str(GENERATED.relative_to(ROOT)) in names,
         "complete declared original/current F64 source population and sole observed producer")
    return [ROOT / name for name in names]


def fixed_inputs():
    gcd_lock, gcd_before, population = gcd.fixed_inputs()
    parent_lock, parent_before = previous.fixed_inputs()
    paths = {ROOT / name for name in gcd_before} | {ROOT / name for name in parent_before}
    paths.update(f64_paths())
    paths.update((WORKFLOW, GCD_CI, PARENT_CI,
                  ROOT / "tools/ci/common2748_typed_clone_merge_v1/run.py",
                  ROOT / "tools/ci/common2748_typed_clone_merge_v1/differential.py",
                  ROOT / ".github/workflows/hia-common2748-typed-clone-merge.yml"))
    directories = (HERE, SHARED, F64_GATES, TYPED_PACKAGE, NORMAL_PACKAGE,
        ROOT / "tools/current_runtime/common_frontier2757_v1",
        ROOT / "tools/runtime_cli",
        ROOT / "tools/current_runtime/typed_clone_common2711_v1",
        ROOT / "tools/current_runtime/typed_clone2732_normal4_ci_v1",
        ROOT / "tools/current_runtime/f64_leaf_seed_version_v1",
        ROOT / "tests/typed_clone_retained_lifecycle_v1")
    for directory in directories:
        need(directory.is_dir() and not directory.is_symlink(), "whole ordinary source package: " + str(directory))
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "ordinary source package member")
            if path.is_file():
                paths.add(path)
    # This is precisely the original2711 coordinator's allowed observed producer.
    # Its bytes must later equal observe_build's actual cold receipt, not an input guess.
    paths.discard(GENERATED)
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for name in before:
        if name.endswith(".py"):
            compile((ROOT / name).read_bytes(), str(ROOT / name), "exec")
    need(population["cases"] == 135 and population["calls"] == 270,
         "the complete original focused gcd population remains unchanged")
    return dict(gcd=gcd_lock, parent=parent_lock), before, population


def make_plan(output, locks, before, population):
    base = output / "base"
    old_gcd_lock, old_gcd_inputs, old_population = gcd.fixed_inputs()
    old_parent_lock, old_parent_inputs = previous.fixed_inputs()
    need(old_gcd_lock == locks["gcd"] and old_parent_lock == locks["parent"]
         and old_population == population, "unchanged original planner inputs")
    original_gcd = gcd.make_plan(base, old_gcd_lock, old_gcd_inputs, old_population)
    parent = previous.make_plan(base, old_parent_lock, old_parent_inputs)
    parent_stages = {row["name"]: row for row in parent["stages"]}
    need(len(original_gcd["stages"]) == 16 and
         original_gcd["complete_cold_builds"] == [2671, 2678, 2699, 2711, 2719],
         "complete unchanged sixteen-stage gcd execution")
    flags = [sys.executable, "-I", "-S", "-B"]
    typed = output / "typed-capsule"
    source2748 = output / "typed2748-source"
    source2712 = output / "f64-source"
    build = output / "common2757-build"
    oracle = base / "fresh-oracle/bin/python"
    restored = output / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
    diff = ROOT / "tools/ci/common2748_typed_clone_merge_v1/differential.py"
    common = ["--binary", str(build / "native/heptatorch"),
              "--build-report", str(build / "native/build.json")]
    f64 = [*common, "--ancestor-source", str(base / "common2699-build/aggregate.hepta"),
           "--reference", str(output / "f64-reference"), "--temporary-root", str(output / "temporary")]
    stages = []

    def stage(name, argv, timeout=1200, **extra):
        stages.append(dict(name=name, argv=list(map(str, argv)), timeout_seconds=timeout, **extra))

    def original(name):
        old = parent_stages[name]
        row = dict(old, argv=list(old["argv"]))
        stages.append(row)

    stage("complete-original-gcd-sixteen-stages", [*flags, GCD_CI, "--execute", "--output", base], 10800)
    original("observe-entire-cold2711")
    stage("restore-typed2732-portable", [*flags, TYPED_PACKAGE / "restore.py",
          "--output", typed], 600)
    stage("restore-complete-normal4-and-original-pure", [*flags,
          ROOT / "tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py",
          "--package", NORMAL_PACKAGE, "--output", output / "normal4-originals"], 1200)
    stage("compose-typed2748-source", [*flags, ROOT / "tools/current_runtime/typed_clone_common2711_v1/compose.py",
          "--parent", base / "common2711-build/aggregate.hepta",
          "--typed-candidate", typed / "runtime/aggregate.hepta", "--output", source2748])
    stage("compose-f64-2712-source", [*flags, ROOT / "tools/current_runtime/f64_leaf_seed_version_v1/compose.py",
          "--parent", base / "common2711-build/aggregate.hepta", "--expected-parent-sha256",
          "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53",
          "--output", source2712])
    stage("cold-common2757", [*flags, ROOT / "tools/runtime_cli/build.py", "--profile", "common2757",
          "--parent", base / "common2711-build/aggregate.hepta", "--typed", source2748 / "aggregate.hepta",
          "--gcd", base / "common2719-build/aggregate.hepta", "--f64", source2712 / "aggregate.hepta",
          "--compiler", base / "parent2662/native/toolchain/stack-module-compiler",
          "--linker-image16", base / "parent2662/native/toolchain/stack-linker-session",
          "--output", build], 2400)
    stage("common2757-gcd-focused", [*flags, SHARED / "gcd_lcm.py", "--gate", "focused", *common,
          "--reference", base / "focused-reference", "--output", output / "gcd-focused"], 1200)
    stage("common2757-gcd-boundaries", [*flags, SHARED / "gcd_lcm.py", "--gate", "boundaries",
          "--python", oracle, *common, "--reference", base / "focused-reference",
          "--output", output / "gcd-boundaries"], 1200)
    stage("capture-original-f64-four-case-reference", [*flags,
          ROOT / "tests/common2699_f64_factory_successor_v1/collect_reference.py",
          "--python", oracle, "--output", output / "f64-reference"], 600)
    stage("common2757-f64-native", [*flags, F64_GATES / "run.py", "--mode", "native",
          *f64, "--output", output / "f64-native"], 1200)
    stage("common2757-f64-pure", [*flags, F64_GATES / "run.py", "--mode", "replay",
          *f64, "--evidence", output / "f64-native", "--output", output / "f64-pure"], 1200)
    stage("typed2732-and2757-normal4-native", [*flags, diff,
          "--source", restored / "cloud-normal2732-four-v5/native4-v1",
          "--parent-binary", typed / "native/heptatorch", "--candidate-binary", build / "native/heptatorch",
          "--expected-sessions", "4", "--expected-frames", "56", "--expected-witnesses", "64",
          "--output", output / "native-comparison/typed-normal4"], 600)
    for name in ("capture-fresh-reference8", "probe8-native", "probe8-pure"):
        original(name)
    stage("common2711-and2757-overlap8-native", [*flags, diff,
          "--source", base / "probe8-native", "--parent-binary", base / "common2711-build/native/heptatorch",
          "--candidate-binary", build / "native/heptatorch", "--expected-sessions", "16",
          "--expected-frames", "@ORIGINAL_PROBE8_FRAMES@", "--expected-witnesses", "@ORIGINAL_PROBE8_OWNERS@",
          "--output", output / "native-comparison/f32-overlap8"], 1200,
          bind_original_probe8_population_at_execution=True)
    stage("capture-fresh-typed-retained48", ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2",
          "OMP_NUM_THREADS=1", "MKL_NUM_THREADS=1", oracle, "-I", "-B",
          ROOT / "tests/typed_clone_retained_lifecycle_v1/reference.py",
          "--output", output / "typed-retained48-reference"], 600)
    stage("common2757-typed-retained48-native", [*flags,
          ROOT / "tests/typed_clone_retained_lifecycle_v1/run.py",
          "--binary", build / "native/heptatorch", "--reference", output / "typed-retained48-reference",
          "--owner-source", restored / "cloud-normal2732-four-v5/source",
          "--output", output / "typed-retained48-native"], 1200)
    need(len(stages) == 19 and len({row["name"] for row in stages}) == 19,
         "nineteen ordered coordinator stages including all original sixteen prerequisites")
    need(sum(row["name"] == "cold-common2757" for row in stages) == 1,
         "the common2757 image is built exactly once")
    return dict(schema="heptatorch.common2757.complete-coexistence-plan.v1",
        output=str(output), stages=stages, original_gcd_plan=original_gcd,
        source_inputs=before, functions=2757, source_sha256=SOURCE, native_sha256=NATIVE,
        actual_cold_build_populations=[2671,2678,2699,2711,2719,2757],
        source_only_component_populations=[2748,2712],
        sole_generated_source=str(GENERATED.relative_to(ROOT)),
        generated_source_policy="exact original observe_build output from this actual cold2711 image",
        original_gcd_sixteen_stages_retained=True, original_numeric_and_Owner_predicates_removed=False,
        typed_normal4_original_pure_and_both_native_images_required=True,
        f32_probe8_original_native_pure_and_both_native_images_required=True,
        f64_original_four_case_native_and_complete_replay_required=True,
        fresh_typed_retained48_is_separate_from_historical_desktop48=True,
        native_executed_by_plan=False, component_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def read_report(path, status):
    value = json.loads(path.read_bytes())
    need(value["status"] == status, "actual complete report: " + str(path))
    return value


def check_results(output, combined):
    base = output / "base"
    old_gcd = read_report(base / "report.json", gcd.STATUS)
    need(old_gcd["source_sha256"] == "c11d8cbfda0cac223ff2a8ef3d9619a05c48e75dedf4d5361a55c4e75aa5aea6"
         and old_gcd["functions"] == 2719, "entire independently executed original gcd pipeline")
    focused = read_report(output / "gcd-focused/common2757-adapter.json",
                          "PASS_COMMON2757_COMPLETE_ORIGINAL_FOCUSED_GCD_LCM")
    boundary = read_report(output / "gcd-boundaries/common2757-adapter.json",
                           "PASS_COMMON2757_COMPLETE_ORIGINAL_BOUNDARIES_GCD_LCM")
    need(focused["population"]["cases"] == 135 and focused["population"]["calls"] == 270
         and focused["population"]["frames"] == 588, "all original135 cases and actual native frames")
    need(boundary["population"]["calls"] == 40 and boundary["population"]["pairs"] == 20
         and boundary["population"]["returned_Torch_mismatches"] == 0,
         "every original isolated boundary return and signal observation")
    for report in (focused, boundary):
        need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
             and report["native_executed"] is True
             and report["complete_original_gate_inverse"]["complete_original_gate_inverse"] is True,
             "every original gcd predicate executed on this complete common image")
    f64_native = read_report(output / "f64-native/report.json", "PASS_ALL4_EXPLICIT_F64_FACTORY_SUCCESSOR_CASES")
    f64_pure = read_report(output / "f64-pure/report.json", "PASS_ALL4_AND_EVERY_PHYSICAL_OWNER_REPLAYED")
    for report in (f64_native, f64_pure):
        need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
             and report["cases"] == report["sessions"] == 4
             and report["frames"] == 540 and report["owner_reads"] == 1426
             and [report[key] for key in ("backward_calls", "leaf_retain_noops",
                                          "prefix_rollbacks", "stale_capability_refusals")] == [12,8,26,26],
             "all original F64 values, Owner reads, versions, rollbacks and stale capabilities")
    need(f64_native["native_executed_here"] is True and f64_pure["native_executed_here"] is False
         and f64_native["results"] == f64_pure["results"], "complete physical replay of the actual F64 native run")
    baseline = read_report(base / "probe8-native/report.json",
                           "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS")
    pure = read_report(base / "probe8-pure/report.json", "PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY")
    need(baseline["cases"] == 8 and baseline["sessions"] == 16 and baseline["backward_calls"] == 32
         and baseline["retained_overlap_refusals"] == 8
         and pure["native_report_sha256"] == identity(base / "probe8-native/report.json")["sha256"],
         "entire original fresh F32 eight-case native and raw replay qualification")
    diffs = {}
    for name, sessions, frames, owners in (
        ("typed-normal4",4,56,64),
        ("f32-overlap8",16,baseline["frames"],baseline["owner_observations"])):
        value = read_report(output / ("native-comparison/" + name + "/report.json"),
                             "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS")
        need(value["sessions_per_image"] == sessions and value["frames_per_image"] == frames
             and value["original_owner_witnesses"] == owners and value["native_processes"] == sessions*2
             and value["binaries"]["candidate"] == dict(bytes=10452992,sha256=NATIVE)
             and value["native_executed"] is True
             and value["parent_qualification_assumed_without_execution"] is False,
             "every original/parent/common response and Owner byte for " + name)
        diffs[name] = value
    retained = read_report(output / "typed-retained48-native/report.json",
                           "PASS_FRESH_TYPED_RETAINED48_COMPLETE_OWNER_LIFECYCLE")
    need(retained["cases"] == 48 and retained["clone_calls"] == retained["retain_grad_calls"] == 96
         and retained["backward_calls"] == 144 and retained["frames"] == 888
         and retained["owner_observations"] == 672 and retained["checked_owner_bytes"] == 469744128
         and retained["native"] == dict(bytes=10452992,sha256=NATIVE)
         and retained["all_owners_reclaimed"] is True
         and retained["original_desktop48_capture_claimed"] is False,
         "complete separate fresh typed retained48 lifecycle and full Owner population")
    need(combined["source_sha256"] == SOURCE and combined["native_sha256"] == NATIVE
         and combined["functions"] == 2757 and len(combined["objects"]) == 52,
         "all populations belong to the same complete52-unit cold image")
    return dict(original_gcd=identity(base / "report.json"),
        gcd_focused=identity(output / "gcd-focused/common2757-adapter.json"),
        gcd_boundaries=identity(output / "gcd-boundaries/common2757-adapter.json"),
        f64_native=identity(output / "f64-native/report.json"), f64_pure=identity(output / "f64-pure/report.json"),
        f32_original_native=identity(base / "probe8-native/report.json"),
        f32_original_pure=identity(base / "probe8-pure/report.json"),
        typed_normal4=diffs["typed-normal4"], f32_overlap8=diffs["f32-overlap8"],
        typed_retained48=identity(output / "typed-retained48-native/report.json"))


def execute(output, locks, before, population, plan):
    need(not GENERATED.exists(), "no prior or guessed generated2711 native identity is accepted")
    output.mkdir(parents=True, exist_ok=False)
    (output / "temporary").mkdir()
    (ROOT / "build").mkdir(exist_ok=True)
    save(output / "plan.json", plan)
    captures = output / "coordinator-producers"
    captures.mkdir()
    for relative, expected in before.items():
        source, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == expected and target.stat().st_mode == source.stat().st_mode,
             "complete initial source bytes and modes")
    save(output / "producer-manifest.json", before)
    supervisor = load(ROOT / "tests/current_runtime_process.py", "frontier2757_original_complete_process_supervisor")
    shared = load(SHARED / "binding.py", "frontier2757_shared_full_admission")
    processes, bound, parent_bound, observed_lock, f64_census_checked = [], None, None, None, False
    base = output / "base"
    try:
        for planned in plan["stages"]:
            stage = dict(planned, argv=list(planned["argv"]))
            name = stage["name"]
            if name == "restore-typed2732-portable":
                observed = base / "cold-observation/observed-execution-lock.json"
                need(GENERATED.read_bytes() == observed.read_bytes(),
                     "sole generated producer is exactly the actually observed cold2711 identity")
                observed_lock = identity(GENERATED)
                parent_bound = previous.bind_build(base)
                save(output / "complete-parent-before.json", parent_bound)
                f64_binding = load(F64_GATES / "binding.py", "frontier2757_exact_f64_source_census")
                need(set(f64_binding.source_paths()) == set(f64_paths()),
                     "all211 actual F64 dependencies equal the declared complete source census")
                f64_census_checked = True
            if name == "compose-typed2748-source":
                typed = output / "typed-capsule"
                need(identity(typed / "runtime/aggregate.hepta")["sha256"] == TYPED_SOURCE
                     and identity(typed / "native/heptatorch")["sha256"] == TYPED_NATIVE,
                     "entire fixed typed2732 portable source and executable")
                restored = output / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
                need((restored / "cloud-candidate2732-v1/paired-v1/composed/aggregate.hepta").read_bytes()
                     == (typed / "runtime/aggregate.hepta").read_bytes()
                     and (restored / "cloud-candidate2732-v1/paired-v1/native-first/heptatorch").read_bytes()
                     == (typed / "native/heptatorch").read_bytes(),
                     "whole independently packaged normal4 donor source and native match")
            if name == "common2757-gcd-focused":
                build = output / "common2757-build"
                bound = shared.bind(build / "native/build.json", build / "native/heptatorch")
                save(output / "complete-common2757-before.json", bound)
            if "bind_actual_native_report_sha256_at_execution" in stage:
                actual = identity(base / stage["bind_actual_native_report_sha256_at_execution"])
                stage["argv"] += ["--native-report-sha256", actual["sha256"]]
                stage["actual_original_native_report"] = actual
            if stage.get("bind_original_probe8_population_at_execution"):
                report = read_report(base / "probe8-native/report.json",
                                     "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS")
                values = {"@ORIGINAL_PROBE8_FRAMES@":str(report["frames"]),
                          "@ORIGINAL_PROBE8_OWNERS@":str(report["owner_observations"])}
                need(all(stage["argv"].count(token) == 1 for token in values),
                     "exact original population placeholders")
                stage["argv"] = [values.get(value, value) for value in stage["argv"]]
                stage["actual_original_native_report"] = identity(base / "probe8-native/report.json")
            directory = output / "processes" / name
            directory.mkdir(parents=True, exist_ok=False)
            save(directory / "request.json", stage)
            print(json.dumps(dict(stage=name,state="started"),sort_keys=True),flush=True)
            receipt = supervisor.execute(stage["argv"], directory, stage["timeout_seconds"], cwd=ROOT)
            save(directory / "process.json", receipt)
            processes.append(dict(name=name,receipt=receipt))
            save(output / "completed-processes.json", processes)
            complete_process(receipt,directory)
            print(json.dumps(dict(stage=name,state="passed"),sort_keys=True),flush=True)
        need(bound is not None and parent_bound is not None and observed_lock is not None
             and f64_census_checked, "every actual image and generated dependency was fully admitted")
        populations = check_results(output,bound)
        build = output / "common2757-build"
        after = shared.bind(build / "native/build.json",build / "native/heptatorch")
        need(after == bound and previous.bind_build(base) == parent_bound,
             "all complete combined and baseline build products unchanged")
        save(output / "complete-common2757-after.json",after)
        need(identity(GENERATED) == observed_lock and
             GENERATED.read_bytes() == (base / "cold-observation/observed-execution-lock.json").read_bytes(),
             "sole generated producer retained every actually observed byte")
        current_locks,current,current_population = fixed_inputs()
        need(current_locks == locks and current == before and current_population == population,
             "every original and current static producer unchanged")
        for relative,expected in before.items():
            need(identity(captures / relative) == expected, "every complete initial source copy unchanged")
        report = dict(schema="heptatorch.common2757.complete-coexistence-actual.v1",status=STATUS,
            commit=os.environ.get("GITHUB_SHA"),run_id=os.environ.get("GITHUB_RUN_ID"),
            functions=2757,source_sha256=SOURCE,native_sha256=NATIVE,native_units=52,
            cold_builds=[2671,2678,2699,2711,2719,2757],common2757_cold_builds=1,
            original_gcd_sixteen_stages_fully_executed=True,all_original_gates_retained=True,
            populations=populations,processes=processes,
            complete_common2757_before=identity(output / "complete-common2757-before.json"),
            complete_common2757_after=identity(output / "complete-common2757-after.json"),
            sole_generated_source=dict(path=str(GENERATED.relative_to(ROOT)),**observed_lock),
            all_static_sources_unchanged=True,all_declared_native_populations_reexecuted=True,
            fresh_actual_Torch_executed=True,typed2732_original_normal4_pure_reexecuted=True,
            upstream_SIGFPE_not_counted_as_numerical_parity=True,
            original_desktop48_capture_claimed=False,component_numerical_qualification_transferred=False,
            all_dtype_device_contracts_qualified=False,full_pytorch_rewrite_complete=False)
        save(output / "report.json",report)
        print(json.dumps({key:report[key] for key in ("status","functions","source_sha256","native_sha256")}),
              flush=True)
    except BaseException:
        save(output / "failure.json",dict(status="FAIL_COMMON2757_COMPLETE_COEXISTENCE_ATTEMPT_PRESERVED",
            traceback=traceback.format_exc(),completed_processes=processes,source_inputs=before,
            original_assertions_removed=False,outputs_deleted=False,full_pytorch_rewrite_complete=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan",action="store_true")
    modes.add_argument("--execute",action="store_true")
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and not output.is_relative_to(ROOT) and output != ROOT.parent and not output.exists(),
         "fresh evidence directory outside immutable repository inputs")
    locks,before,population = fixed_inputs()
    plan = make_plan(output,locks,before,population)
    if args.plan:
        print(json.dumps(plan,indent=2,sort_keys=True))
    else:
        execute(output,locks,before,population,plan)


if __name__ == "__main__":
    main()
