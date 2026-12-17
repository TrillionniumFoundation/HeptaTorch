#!/usr/bin/env python3
"""Cold-build inline2765, then execute every original and new lifecycle gate."""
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
WORKFLOW = ROOT / ".github/workflows/hia-typed-inline2765.yml"
PARENT_CI = ROOT / "tools/ci/common_frontier2757_v1/run.py"
PARENT_BLOB = "63cb3a0875f7c7ce41bb6748c44113de34304e40"
SHARED = ROOT / "tests/typed_clone_inline_v1"
F64 = ROOT / "tests/inline2765_f64_factory_successor_v1"
SOURCE = "500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44"
NATIVE = "723fed5a9e2832d1fc6497b0d51dd205a212c0b5964d1f483e8e243663f104f0"
NATIVE_BYTES = 10465280
STATUS = "PASS_INLINE2765_ONE_COLD_IMAGE_ALL_ORIGINAL_GCD_F64_TYPED_F32_RETAINED48_AND_INLINE60"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire imported producer unchanged")
    return value


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


need(git_blob(PARENT_CI.read_bytes()) == PARENT_BLOB,
     "the entire reviewed nineteen-stage common2757 coordinator")
previous = load(PARENT_CI, "inline2765_entire_original2757_coordinator")
identity, save, complete_process = previous.identity, previous.save, previous.complete_process
GENERATED = previous.GENERATED


def fixed_inputs():
    locks, parent_inputs, population = previous.fixed_inputs()
    paths = {ROOT / name for name in parent_inputs}
    paths.update((WORKFLOW, PARENT_CI))
    for directory in (HERE, SHARED, F64, ROOT / "tools/current_runtime/typed_clone_inline_v1"):
        need(directory.is_dir() and not directory.is_symlink(), "entire ordinary successor source package")
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "ordinary successor source member")
            if path.is_file():
                paths.add(path)
    paths.discard(GENERATED)
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for relative in before:
        if relative.endswith(".py"):
            compile((ROOT / relative).read_bytes(), str(ROOT / relative), "exec",
                    dont_inherit=True, optimize=0)
    need(git_blob(PARENT_CI.read_bytes()) == PARENT_BLOB
         and population["cases"] == 135 and population["calls"] == 270,
         "complete pinned parent coordinator and original finite GCD population")
    return locks, before, population


def make_plan(output, locks, before, population):
    parent = output / "parent"
    base = parent / "base"
    old_locks, old_inputs, old_population = previous.fixed_inputs()
    need(old_locks == locks and old_population == population, "complete original parent planner inputs")
    parent_plan = previous.make_plan(parent, old_locks, old_inputs, old_population)
    need(len(parent_plan["stages"]) == 19 and parent_plan["functions"] == 2757,
         "every original common2757 stage remains executable")
    flags = [sys.executable, "-I", "-S", "-B"]
    build = output / "inline2765-build"
    oracle = base / "fresh-oracle/bin/python"
    restored = parent / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
    diff = ROOT / "tools/ci/common2748_typed_clone_merge_v1/differential.py"
    common = ["--binary", build / "native/heptatorch", "--build-report", build / "native/build.json"]
    f64 = [*common, "--ancestor-source", base / "common2699-build/aggregate.hepta",
        "--typed-source", parent / "typed2748-source/aggregate.hepta",
        "--f64-source", parent / "f64-source/aggregate.hepta",
        "--reference", parent / "f64-reference", "--temporary-root", output / "temporary"]
    stages = []

    def stage(name, argv, timeout=1200, **extra):
        stages.append(dict(name=name, argv=list(map(str, argv)), timeout_seconds=timeout, **extra))

    stage("complete-original-common2757-nineteen-stages",
          [*flags, PARENT_CI, "--execute", "--output", parent], 14400)
    stage("cold-inline2765-public-cli",
          [*flags, ROOT / "tools/runtime_cli/build.py", "--profile", "typed2765",
           "--parent", parent / "common2757-build/aggregate.hepta",
           "--compiler", base / "parent2662/native/toolchain/stack-module-compiler",
           "--linker-image16", base / "parent2662/native/toolchain/stack-linker-session",
           "--output", build], 2400)
    stage("inline2765-gcd-focused", [*flags, SHARED / "gcd_lcm.py", "--gate", "focused",
          *common, "--reference", base / "focused-reference", "--output", output / "gcd-focused"])
    stage("inline2765-gcd-boundaries", [*flags, SHARED / "gcd_lcm.py", "--gate", "boundaries",
          "--python", oracle, *common, "--reference", base / "focused-reference",
          "--output", output / "gcd-boundaries"])
    stage("inline2765-f64-native", [*flags, F64 / "run.py", "--mode", "native",
          *f64, "--output", output / "f64-native"])
    stage("inline2765-f64-pure", [*flags, F64 / "run.py", "--mode", "replay",
          *f64, "--evidence", output / "f64-native", "--output", output / "f64-pure"])
    stage("typed2732-and2765-normal4-native", [*flags, diff,
          "--source", restored / "cloud-normal2732-four-v5/native4-v1",
          "--parent-binary", parent / "typed-capsule/native/heptatorch",
          "--candidate-binary", build / "native/heptatorch",
          "--expected-sessions", "4", "--expected-frames", "56", "--expected-witnesses", "64",
          "--output", output / "native-comparison/typed-normal4"], 600)
    stage("common2711-and2765-overlap8-native", [*flags, diff,
          "--source", base / "probe8-native", "--parent-binary", base / "common2711-build/native/heptatorch",
          "--candidate-binary", build / "native/heptatorch", "--expected-sessions", "16",
          "--expected-frames", "@ORIGINAL_PROBE8_FRAMES@", "--expected-witnesses", "@ORIGINAL_PROBE8_OWNERS@",
          "--output", output / "native-comparison/f32-overlap8"],
          bind_original_probe8_population_at_execution=True)
    stage("inline2765-original-retained48-native", [*flags,
          ROOT / "tests/typed_clone_retained_lifecycle_v1/run.py",
          "--binary", build / "native/heptatorch", "--reference", parent / "typed-retained48-reference",
          "--owner-source", restored / "cloud-normal2732-four-v5/source",
          "--output", output / "typed-retained48-native"])
    stage("capture-fresh-inline60-reference",
          ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1", "MKL_NUM_THREADS=1",
           oracle, "-I", "-B", SHARED / "reference.py", "--output", output / "inline60-reference"], 600)
    stage("inline2765-inline60-native", [*flags, SHARED / "run.py",
          "--binary", build / "native/heptatorch", "--reference", output / "inline60-reference",
          "--owner-source", restored / "cloud-normal2732-four-v5/source",
          "--output", output / "inline60-native"])
    need(len(stages) == len({row["name"] for row in stages}) == 11,
         "all eleven successor stages, including the entire original nineteen-stage prerequisite")
    need(sum(row["name"] == "cold-inline2765-public-cli" for row in stages) == 1,
         "the exact successor image is cold-built once")
    return dict(schema="heptatorch.inline2765.complete-coexistence-plan.v1",
        output=str(output), stages=stages, original_common2757_plan=parent_plan,
        source_inputs=before, functions=2765, source_sha256=SOURCE, native_sha256=NATIVE,
        native_units=53, native_processes=54, outer_build_inputs=13, outer_build_processes=3,
        actual_cold_build_populations=[2671, 2678, 2699, 2711, 2719, 2757, 2765],
        original_common2757_nineteen_stages_retained=True,
        source_only_component_populations=[2748, 2712],
        sole_generated_source=str(GENERATED.relative_to(ROOT)),
        original_numeric_and_Owner_predicates_removed=False,
        every_successor_native_family_reexecuted=True, native_executed_by_plan=False,
        upstream_SIGFPE_never_counted_as_numerical_parity=True,
        component_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def read_report(path, status):
    value = json.loads(path.read_bytes())
    need(value["status"] == status, "entire actual report: " + str(path))
    return value


def reference_inputs(parent):
    restored = parent / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
    directories = [parent / "base/focused-reference", parent / "f64-reference",
        parent / "base/probe8-native", parent / "base/probe8-pure",
        restored / "cloud-normal2732-four-v5/native4-v1",
        restored / "cloud-normal2732-four-v5/source", parent / "typed-retained48-reference"]
    files = {parent / "report.json"}
    for directory in directories:
        need(directory.is_dir() and not directory.is_symlink(), "entire actually executed baseline directory")
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "ordinary original baseline member")
            if path.is_file():
                files.add(path)
    return {str(path.relative_to(parent)): identity(path) for path in sorted(files)}


def check_f64_source_census(before):
    old = set(previous.f64_paths())
    removed = {ROOT / relative for relative in (
        "tests/common_frontier2757_v1/binding.py", "tests/common_frontier2757_v1/binding-lock.json",
        "tools/current_runtime/common_frontier2757_v1/compose.py",
        "tools/current_runtime/common_frontier2757_v1/build.py")}
    added = {ROOT / relative for relative in (
        "tests/typed_clone_inline_v1/binding.py", "tests/typed_clone_inline_v1/binding-lock.json",
        "tools/current_runtime/typed_clone_inline_v1/compose.py",
        "tools/current_runtime/typed_clone_inline_v1/build.py",
        "tests/inline2765_f64_factory_successor_v1/adapter.py",
        "tests/inline2765_f64_factory_successor_v1/binding.py",
        "tests/inline2765_f64_factory_successor_v1/run.py")}
    need(removed <= old, "all four replaced complete build-admission producers are explicit")
    expected = (old - removed) | added
    module = load(F64 / "binding.py", "inline2765_complete_original_f64_source_population")
    actual = set(module.source_paths())
    need(actual == expected and len(actual) == 214,
         "all214 actual F64 model, original runner and current build-binding sources")
    need(actual - {GENERATED} <= {ROOT / name for name in before},
         "every complete F64 producer belongs to the immutable initial source census")
    return {str(path.relative_to(ROOT)): identity(path) for path in sorted(actual)}


def check_results(output, bound):
    image = dict(bytes=NATIVE_BYTES, sha256=NATIVE)
    focused = read_report(output / "gcd-focused/inline2765-adapter.json",
                          "PASS_INLINE2765_COMPLETE_ORIGINAL_FOCUSED_GCD_LCM")
    boundary = read_report(output / "gcd-boundaries/inline2765-adapter.json",
                           "PASS_INLINE2765_COMPLETE_ORIGINAL_BOUNDARIES_GCD_LCM")
    need(focused["population"] == dict(cases=135, calls=270, frames=588),
         "every original finite GCD/LCM case, operation and frame")
    counts = boundary["population"]
    need(counts["pairs"] == 20 and counts["calls"] == 40
         and counts["returned_Torch_mismatches"] == 0
         and counts["actual_Torch_normal_returns"] + counts["actual_Torch_SIGFPE"] == 40,
         "every actual boundary return and independently retained upstream signal")
    for report in (focused, boundary):
        need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
             and report["native_executed"] is True
             and report["complete_original_gate_inverse"]["complete_original_gate_inverse"] is True,
             "entire original GCD/LCM gates actually ran on this exact new ELF")
    need(boundary["full_boundary_Torch_parity_qualified"] is False,
         "upstream signals remain outside numerical parity qualification")
    f64_native = read_report(output / "f64-native/report.json", "PASS_ALL4_EXPLICIT_F64_FACTORY_SUCCESSOR_CASES")
    f64_pure = read_report(output / "f64-pure/report.json", "PASS_ALL4_AND_EVERY_PHYSICAL_OWNER_REPLAYED")
    for report in (f64_native, f64_pure):
        need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
             and report["cases"] == report["sessions"] == 4
             and report["frames"] == 540 and report["owner_reads"] == 1426
             and [report[key] for key in ("backward_calls", "leaf_retain_noops",
                  "prefix_rollbacks", "stale_capability_refusals")] == [12, 8, 26, 26],
             "all original F64 values, versions, physical Owner tables and lifetimes")
    need(f64_native["native_executed_here"] is True and f64_pure["native_executed_here"] is False
         and f64_native["results"] == f64_pure["results"],
         "every original physical F64 result is replayed from the new actual run")
    baseline = read_report(output / "parent/base/probe8-native/report.json",
                           "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS")
    need(baseline["cases"] == 8 and baseline["sessions"] == 16
         and baseline["backward_calls"] == 32 and baseline["retained_overlap_refusals"] == 8
         and baseline["frames"] == 240 and baseline["owner_observations"] == 320,
         "entire unchanged original F32 baseline population")
    diffs = {}
    for name, sessions, frames, owners in (("typed-normal4", 4, 56, 64), ("f32-overlap8", 16, 240, 320)):
        path = output / "native-comparison" / name / "report.json"
        value = read_report(path, "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS")
        need(value["sessions_per_image"] == sessions and value["frames_per_image"] == frames
             and value["original_owner_witnesses"] == owners and value["native_processes"] == sessions * 2
             and value["binaries"]["candidate"] == image and value["native_executed"] is True
             and value["parent_qualification_assumed_without_execution"] is False,
             "every full original response and Owner byte on both actually executed images: " + name)
        diffs[name] = value
    retained = read_report(output / "typed-retained48-native/report.json",
                           "PASS_FRESH_TYPED_RETAINED48_COMPLETE_OWNER_LIFECYCLE")
    inline = read_report(output / "inline60-native/report.json",
                         "PASS_FRESH_TYPED_INLINE60_COMPLETE_OWNER_LIFECYCLE")
    for report, counts in ((retained, (48, 96, 144, 888, 672, 469744128)),
                           (inline, (60, 120, 180, 1110, 840, 587180160))):
        cases, clones, backwards, frames, owners, owner_bytes = counts
        need(report["cases"] == cases and report["clone_calls"] == report["retain_grad_calls"] == clones
             and report["backward_calls"] == backwards and report["frames"] == frames
             and report["owner_observations"] == owners and report["checked_owner_bytes"] == owner_bytes
             and report["native"] == image and report["all_owners_reclaimed"] is True
             and report["original_desktop48_capture_claimed"] is False,
             "every original or new typed lifecycle and the whole physical Owner population")
    need(inline["complete_original_native_assertions_unchanged"] is True
         and inline["complete_original_owner_predicates_recovered_by_inverse"] is True
         and inline["all_84_descriptor_words_compared"] is True
         and inline["original_extended_geometry_population_not_replaced"] is True,
         "scalar and inline coverage preserves the entire existing Owner and case driver")
    need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == NATIVE
         and bound["functions"] == 2765 and len(bound["objects"]) == 53
         and bound["complete_outer_build"]["all_thirteen_outer_inputs_unchanged"] is True
         and bound["complete_outer_build"]["all_three_outer_processes_read_completely"] is True,
         "all numerical families belong to the same fully admitted53-object cold image")
    return dict(
        gcd_focused=identity(output / "gcd-focused/inline2765-adapter.json"),
        gcd_boundaries=identity(output / "gcd-boundaries/inline2765-adapter.json"),
        f64_native=identity(output / "f64-native/report.json"), f64_pure=identity(output / "f64-pure/report.json"),
        typed_normal4=diffs["typed-normal4"], f32_overlap8=diffs["f32-overlap8"],
        original_retained48=identity(output / "typed-retained48-native/report.json"),
        inline60=identity(output / "inline60-native/report.json"))


def execute(output, locks, before, population, plan):
    need(not GENERATED.exists(), "no inherited or guessed generated2711 execution lock")
    output.mkdir(parents=True, exist_ok=False)
    (output / "temporary").mkdir()
    save(output / "plan.json", plan)
    captures = output / "coordinator-producers"
    captures.mkdir()
    for relative, expected in before.items():
        source, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == expected and target.stat().st_mode == source.stat().st_mode,
             "every complete initial source byte and mode")
    save(output / "producer-manifest.json", before)
    supervisor = load(ROOT / "tests/current_runtime_process.py", "inline2765_original_full_process_supervisor")
    shared = load(SHARED / "binding.py", "inline2765_complete_current_build_admission")
    parent_shared = load(previous.SHARED / "binding.py", "inline2765_original_parent_build_admission")
    parent, build = output / "parent", output / "inline2765-build"
    bound, parent_bound, references, generated, f64_census = None, None, None, None, None
    processes = []
    try:
        for planned in plan["stages"]:
            stage = dict(planned, argv=list(planned["argv"]))
            name = stage["name"]
            if name == "cold-inline2765-public-cli":
                parent_report = read_report(parent / "report.json", previous.STATUS)
                need(parent_report["functions"] == 2757
                     and parent_report["source_sha256"] == previous.SOURCE
                     and parent_report["native_sha256"] == previous.NATIVE,
                     "every original common2757 gate completed in this same execution")
                parent_build = parent / "common2757-build"
                parent_bound = parent_shared.bind(parent_build / "native/build.json",
                                                   parent_build / "native/heptatorch")
                previous.check_results(parent, parent_bound)
                save(output / "complete-parent-before.json", parent_bound)
                need(GENERATED.read_bytes()
                     == (parent / "base/cold-observation/observed-execution-lock.json").read_bytes(),
                     "sole generated source is the exact newly observed original2711 identity")
                generated = identity(GENERATED)
                references = reference_inputs(parent)
                save(output / "complete-baselines-before.json", references)
                f64_census = check_f64_source_census(before)
                save(output / "complete-f64-source-census.json", f64_census)
            if name == "inline2765-gcd-focused":
                bound = shared.bind(build / "native/build.json", build / "native/heptatorch",
                                    parent / "common2757-build/aggregate.hepta")
                save(output / "complete-inline2765-before.json", bound)
            if stage.get("bind_original_probe8_population_at_execution"):
                old = read_report(parent / "base/probe8-native/report.json",
                                  "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS")
                values = {"@ORIGINAL_PROBE8_FRAMES@": str(old["frames"]),
                          "@ORIGINAL_PROBE8_OWNERS@": str(old["owner_observations"])}
                need(all(stage["argv"].count(token) == 1 for token in values),
                     "every original population placeholder occurs exactly once")
                stage["argv"] = [values.get(value, value) for value in stage["argv"]]
                stage["actual_original_native_report"] = identity(parent / "base/probe8-native/report.json")
            directory = output / "processes" / name
            directory.mkdir(parents=True, exist_ok=False)
            save(directory / "request.json", stage)
            print(json.dumps(dict(stage=name, state="started"), sort_keys=True), flush=True)
            receipt = supervisor.execute(stage["argv"], directory, stage["timeout_seconds"], cwd=ROOT)
            save(directory / "process.json", receipt)
            processes.append(dict(name=name, receipt=receipt))
            save(output / "completed-processes.json", processes)
            complete_process(receipt, directory)
            print(json.dumps(dict(stage=name, state="passed"), sort_keys=True), flush=True)
        need(all(value is not None for value in (bound, parent_bound, references, generated, f64_census)),
             "every actual build, baseline and producer was admitted before successor execution")
        populations = check_results(output, bound)
        after = shared.bind(build / "native/build.json", build / "native/heptatorch",
                            parent / "common2757-build/aggregate.hepta")
        need(after == bound, "all exact successor source, objects, requests and native bytes unchanged")
        save(output / "complete-inline2765-after.json", after)
        parent_build = parent / "common2757-build"
        need(parent_shared.bind(parent_build / "native/build.json", parent_build / "native/heptatorch")
             == parent_bound, "entire parent build preserved without transferring qualification")
        previous.check_results(parent, parent_bound)
        need(reference_inputs(parent) == references and check_f64_source_census(before) == f64_census,
             "every actually used baseline and full F64 model producer unchanged")
        save(output / "complete-baselines-after.json", references)
        need(identity(GENERATED) == generated and GENERATED.read_bytes()
             == (parent / "base/cold-observation/observed-execution-lock.json").read_bytes(),
             "complete exact original observed producer preserved")
        current_locks, current, current_population = fixed_inputs()
        need(current_locks == locks and current == before and current_population == population,
             "all original and successor static sources unchanged")
        for relative, expected in before.items():
            need(identity(captures / relative) == expected, "every original producer snapshot unchanged")
        report = dict(schema="heptatorch.inline2765.complete-coexistence-actual.v1", status=STATUS,
            commit=os.environ.get("GITHUB_SHA"), run_id=os.environ.get("GITHUB_RUN_ID"),
            functions=2765, source_sha256=SOURCE, native_sha256=NATIVE, native_units=53,
            native_processes=54, outer_build_inputs=13, outer_build_processes=3,
            cold_builds=[2671, 2678, 2699, 2711, 2719, 2757, 2765], inline2765_cold_builds=1,
            original_common2757_nineteen_stages_fully_executed=True,
            original_common2757_report=identity(parent / "report.json"),
            populations=populations, processes=processes,
            complete_inline2765_before=identity(output / "complete-inline2765-before.json"),
            complete_inline2765_after=identity(output / "complete-inline2765-after.json"),
            sole_generated_source=dict(path=str(GENERATED.relative_to(ROOT)), **generated),
            all_static_sources_unchanged=True, all_actual_baseline_inputs_unchanged=True,
            all_declared_native_populations_reexecuted=True, fresh_actual_Torch_executed=True,
            upstream_SIGFPE_not_counted_as_numerical_parity=True,
            original_desktop48_capture_claimed=False, component_numerical_qualification_transferred=False,
            all_dtype_device_contracts_qualified=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256", "native_sha256")},
                         sort_keys=True), flush=True)
    except BaseException:
        save(output / "failure.json",
             dict(status="FAIL_INLINE2765_COMPLETE_COEXISTENCE_ATTEMPT_PRESERVED",
                  traceback=traceback.format_exc(), completed_processes=processes, source_inputs=before,
                  original_assertions_removed=False, outputs_deleted=False, full_pytorch_rewrite_complete=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with every original assertion enabled")
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and not output.is_relative_to(ROOT) and output != ROOT.parent and not output.exists(),
         "fresh evidence directory outside immutable repository inputs")
    locks, before, population = fixed_inputs()
    plan = make_plan(output, locks, before, population)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        execute(output, locks, before, population, plan)


if __name__ == "__main__":
    main()
