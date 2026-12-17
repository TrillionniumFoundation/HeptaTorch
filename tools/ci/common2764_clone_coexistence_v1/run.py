#!/usr/bin/env python3
"""Run original typed4, F32 8/300, and F64 clone2 on the same complete joint2764 ELF."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
TYPED_SOURCE = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
TYPED_NATIVE = "db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df"
CORE = ROOT / "tools/ci/common2764_f64_boundaries_v1/run.py"
GATE = ROOT / "tests/common2764_f64_seed_boundaries_v1/binding.py"
ORIGINAL = ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/run.py"
DIFFERENTIAL = ROOT / "tools/ci/common2748_typed_clone_merge_v1/differential.py"
TYPED_PACKAGE = ROOT / "artifacts/current_runtime/typed_clone2732_v1"
NORMAL_PACKAGE = ROOT / "reports/native_typed_clone2732_normal4_cloud_complete_v1"
F64CLONE_ORIGINAL = ROOT / "tests/f64_clone_autograd_smoke_v1"
F64CLONE_GATE = ROOT / "tests/common2764_f64_clone_smoke_v1"
OWN = ("run.py", "source_preflight.py", "input-lock.json", "README.md")
F32_STAGES = ("capture-fresh-reference8", "capture-fresh-reference300",
              "probe8-native", "probe8-pure", "full300-native", "full300-pure")
STATUS = "PASS_SAME_JOINT2764_ELF_TYPED4_COMPLETE_F32_8_300_AND_F64_CLONE2_WITH_ORIGINAL_PURE"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole imported producer unchanged: " + str(path))
    return value


def fixed_inputs():
    lock = json.loads((HERE / "input-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2764.clone-coexistence.inputs.v1"
         and lock["source_sha256"] == SOURCE, "explicit joint2764 coexistence profile")
    extra = {}
    for relative, expected in lock["fixed_files"].items():
        path = ROOT / relative
        need(path.is_file() and not path.is_symlink(), "ordinary complete frozen producer")
        raw = path.read_bytes()
        actual = dict(bytes=len(raw), git_blob_sha1=hashlib.sha1(
            b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
        need(actual == expected, "whole fixed Git producer: " + relative)
        extra[relative] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    core = load(CORE, "coexistence_complete_joint2764_core")
    need(core.SOURCE == SOURCE, "same exact joint source in the seven-build gate")
    core_lock, inherited = core.fixed_inputs()
    rows = dict(inherited)
    for relative, pin in extra.items():
        need(relative not in rows or rows[relative] == pin, "one exact complete input identity")
        rows[relative] = pin
    for relative in lock["authored_files"]:
        path = ROOT / relative
        need(path.is_file() and not path.is_symlink(), "ordinary complete same-image adapter source")
        rows[relative] = identity(path)
    for name in OWN:
        path = HERE / name
        rows[str(path.relative_to(ROOT))] = identity(path)
    return lock, core_lock, dict(sorted(rows.items())), core


def joint_binding(execution):
    gate = load(GATE, "coexistence_complete_seven_build_admission")
    candidate = execution / "common2764-build"
    args = SimpleNamespace(binary=candidate / "native/heptatorch",
        build_report=candidate / "native/build.json",
        parent_source=execution / "common2712-build/aggregate.hepta",
        parent_build_report=execution / "common2712-build/native/build.json",
        seed_parent_source=execution / "common2711-build/aggregate.hepta",
        seed_parent_build_report=execution / "common2711-build/native/build.json",
        ancestor_source=execution / "common2699-build/aggregate.hepta",
        ancestor_build_report=execution / "common2699-build/native/build.json",
        base_build_report=execution / "common2678-build/native/build.json",
        common_build_report=execution / "common2671-build/native/build.json",
        donor_parent_source=execution / "donor2553/aggregate.hepta",
        layout_build_report=execution / "common2713-build/native/build.json")
    result = gate.bind(args)
    need(result["source_sha256"] == SOURCE and result["functions"] == 2764,
         "complete actual joint source, ELF and all seven build ancestors")
    return result


def plan(execution, output):
    original = load(ORIGINAL, "coexistence_complete_original_f32_coordinator")
    old_lock, old_inputs = original.fixed_inputs()
    whole = original.make_plan(execution, old_lock, old_inputs)
    by_name = {row["name"]: row for row in whole["stages"]}
    flags = [sys.executable, "-I", "-S", "-B"]
    stages = [
        dict(name="restore-complete-typed2732", timeout_seconds=300,
             argv=[*flags, str(TYPED_PACKAGE / "restore.py"), "--output", str(output / "typed-capsule")]),
        dict(name="restore-complete-normal4-and-original-pure", timeout_seconds=1200,
             argv=[*flags, str(ROOT / "tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py"),
                   "--package", str(NORMAL_PACKAGE), "--output", str(output / "normal4-originals")]),
    ]
    for name in F32_STAGES:
        need(name in by_name, "every original F32 phase exists")
        row = dict(by_name[name], argv=list(by_name[name]["argv"]))
        stages.append(row)
    restored = output / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
    comparisons = (
        ("typed-normal4", restored / "cloud-normal2732-four-v5/native4-v1",
         output / "typed-capsule/native/heptatorch", 4, None),
        ("f32-probe8", execution / "probe8-native",
         execution / "common2711-build/native/heptatorch", 16, "probe8"),
        ("f32-full300", execution / "full300-native",
         execution / "common2711-build/native/heptatorch", 600, "full300"),
    )
    for name, source, parent, sessions, population in comparisons:
        argv = [*flags, str(DIFFERENTIAL), "--source", str(source),
                "--parent-binary", str(parent), "--candidate-binary",
                str(execution / "common2764-build/native/heptatorch"),
                "--expected-sessions", str(sessions),
                "--output", str(output / "native-comparison" / name)]
        if population is None:
            argv.extend(["--expected-frames", "56", "--expected-witnesses", "64"])
        stages.append(dict(name=name, argv=argv, timeout_seconds=1200,
            complete_original_population=population,
            frame_counts_bound_only_after_complete_original_qualification=population is not None))
    clone_reference = execution / "fresh-f64-clone-reference"
    stages.append(dict(name="capture-fresh-f64-clone-reference", timeout_seconds=900,
        argv=[*flags, str(F64CLONE_ORIGINAL / "collect_reference.py"),
              "--python", str(execution / "fresh-oracle/bin/python"),
              "--output", str(clone_reference), "--timeout", "600"]))
    clone_common = ["--binary", str(execution / "common2764-build/native/heptatorch"),
        "--build-report", str(execution / "common2764-build/native/build.json"),
        "--parent-source", str(execution / "common2712-build/aggregate.hepta"),
        "--reference", str(clone_reference)]
    for mode in ("native", "replay"):
        argv = [*flags, str(F64CLONE_GATE / "run.py"), "--mode", mode, *clone_common,
                "--output", str(execution / ("f64-clone-" + mode))]
        if mode == "replay":
            argv += ["--evidence", str(execution / "f64-clone-native")]
        stages.append(dict(name="f64-clone-" + mode, timeout_seconds=1200, argv=argv))
    need(len(stages) == 14 and [r["name"] for r in stages[2:8]] == list(F32_STAGES)
         and [r["name"] for r in stages[11:]] ==
         ["capture-fresh-f64-clone-reference", "f64-clone-native", "f64-clone-replay"],
         "two restorations, all six F32 phases, three whole-image comparisons and actual F64 clone2 reference/native/pure")
    return dict(schema="heptatorch.common2764.clone-coexistence.plan.v1", stages=stages,
        source_sha256=SOURCE, original_typed_cases=4, original_f32_cases=[8, 300],
        actual_f32_Torch_calls_planned=[40, 1500], original_f64_clone_cases=2,
        actual_f64_clone_Torch_calls_planned=8, original_differential=identity(DIFFERENTIAL),
        full_original_coordinator=identity(ORIGINAL), new_cold_builds=0,
        reused_actual_seven_cold_builds=[2671, 2678, 2699, 2711, 2712, 2713, 2764],
        original_native_or_Torch_execution_assumed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def qualify_comparison(value, population, candidate):
    count = {"typed-normal4": 4, "f32-probe8": 16, "f32-full300": 600}[population]
    need(value["status"] == "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS"
         and value["sessions_per_image"] == count and len(value["results"]) == count
         and value["native_processes"] == 2 * count and value["native_executed"] is True
         and value["binaries"]["candidate"] == candidate,
         "every exact original session on the same actual joint ELF")
    need(value["frames_per_image"] == sum(r["frames_per_image"] for r in value["results"])
         and value["original_owner_witnesses"] == sum(r["original_owner_witnesses"] for r in value["results"])
         and value["full_owner_bytes_compared"] == sum(r["compared_owner_bytes"] for r in value["results"]),
         "entire actual frame and Owner population without filtering")
    for row in value["results"]:
        need(row["candidate"] == candidate and row["parent_exit"] == row["candidate_exit"] == 0
             and row["native_processes"] == 2
             and all(row[k] is True for k in ("complete_stdout_stderr_EOF",
                 "all_response_bytes_equal", "all_live_owner_bytes_equal", "all_original_owner_bytes_equal")),
             "complete original responses, all live Owner bytes and all recorded Owner witnesses")
    if population == "typed-normal4":
        need(value["frames_per_image"] == 56 and value["original_owner_witnesses"] == 64
             and value["binaries"]["parent"]["sha256"] == TYPED_NATIVE,
             "entire fixed typed normal4 original execution")
    return value


def qualify_f64_clone(native, replay, candidate):
    for value, mode, status in (
        (native, "native", "PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS"),
        (replay, "replay", "PASS_TWO_NATIVE_F64_CLONE_DIAGNOSTICS_FULL_RAW_REPLAY")):
        need(value["status"] == status and value["mode"] == mode
             and value["source_sha256"] == SOURCE and value["native_sha256"] == candidate["sha256"],
             "entire original F64 clone population on the same admitted final ELF")
        need([value[k] for k in ("cases", "sessions", "failed_cases", "frames", "owner_reads",
                                "mapping_reads", "actual_backward_calls", "prefix_rollbacks")] ==
             [2, 2, 0, 294, 778, 32, 6, 16],
             "all original two-case F64 clone frames, Owner states, backward calls and bounded rollback controls")
        need(value["source_reference_and_cold_inputs_unchanged"] is True
             and value["all_frames_and_Owner_bytes_preserved"] is True
             and value["native_executed_here"] is (mode == "native")
             and value["Torch_executed_here"] is False,
             "whole original source/reference/build checks and actual native versus pure provenance")
        need(len(value["results"]) == 2 and
             [r["result"]["id"] for r in value["results"]] ==
             ["vector/generic-clone/held-explicit", "scalar/preserve-clone/implicit"],
             "both complete original F64 clone cases in order")
    need(native["results"] == replay["results"] and native["reference"] == replay["reference"]
         and native["source_files"] == replay["source_files"],
         "every original F64 clone result, raw stream, oracle binding and producer byte independently reconstructed")
    return dict(cases=2, sessions=2, frames=294, owner_reads=778, mapping_reads=32,
                actual_backward_calls=6, bounded_prefix_rollbacks=16, actual_Torch_reference_calls=8,
                complete_native_and_pure_results_equal=True, original_numerical_and_Owner_predicates_unchanged=True)


def execute(execution, output, lock, core_lock, before, core, whole_plan):
    need(execution.is_dir() and not execution.is_symlink() and not output.exists()
         and output.parent == execution, "fresh phase inside the original complete execution root")
    output.mkdir()
    save(output / "plan.json", whole_plan)
    original = load(ORIGINAL, "coexistence_complete_actual_original_f32_coordinator")
    old_lock, old_inputs = original.fixed_inputs()
    resources, limits = original.resource_module(old_lock), original.resource_limits()
    processes = []
    try:
        core_report = json.loads((execution / "report.json").read_bytes())
        need(core_report["status"] == core.STATUS and core_report["source_sha256"] == SOURCE,
             "complete preceding seven-build and direct10 native/pure gate actually passed")
        for key in ("startup_disk_bytes", "disk_reserve_bytes", "startup_memory_bytes",
                    "memory_reserve_bytes", "group_output_cap_bytes", "stop_before_group_bytes"):
            need(core_report["hosted_resource_profile"][key] == limits[key],
                 "same unchanged actual original resource floor and full-output bound")
        observation = resources.observation(execution, execution)
        save(output / "resource-before.json", dict(profile=limits, observation=observation))
        need(resources.violation(observation, limits) is None, "original complete-output resource reserve")
        captures = output / "producer"
        for relative, expected in before.items():
            source, target = ROOT / relative, captures / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            need(identity(target) == expected and source.stat().st_mode == target.stat().st_mode,
                 "every complete actual input byte and mode captured before execution")
        save(output / "source-inputs.json", before)
        initial_joint = joint_binding(execution)
        initial_f64 = core.check_results(execution)
        initial_f32 = original.bind_build(execution)
        save(output / "complete-seven-build-before.json", initial_joint)
        save(output / "complete-original-direct10-before.json", initial_f64)
        save(output / "complete-original-four-build-before.json", initial_f32)
        candidate = identity(execution / "common2764-build/native/heptatorch")
        need(candidate["sha256"] == initial_joint["native_sha256"], "same actually admitted candidate ELF")
        source_census, original_results = None, None
        for planned in whole_plan["stages"]:
            stage = dict(planned, argv=list(planned["argv"]))
            if stage["name"] == "typed-normal4":
                typed = output / "typed-capsule"
                restored = output / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
                need(identity(typed / "runtime/aggregate.hepta")["sha256"] == TYPED_SOURCE
                     and identity(typed / "native/heptatorch")["sha256"] == TYPED_NATIVE,
                     "whole fixed original typed source and ELF")
                need((typed / "runtime/aggregate.hepta").read_bytes() ==
                     (restored / "cloud-candidate2732-v1/paired-v1/composed/aggregate.hepta").read_bytes()
                     and (typed / "native/heptatorch").read_bytes() ==
                     (restored / "cloud-candidate2732-v1/paired-v1/native-first/heptatorch").read_bytes(),
                     "both complete independently packaged typed source and binary agree")
                original_results = original.check_results(execution, initial_f32)
                need(set(original_results) == {"probe8", "full300"}, "both entire original F32 gates")
                source_census = {name: original.reference_census(path) for name, path in (
                    ("typed-capsule", typed), ("normal4-originals", output / "normal4-originals"),
                    ("probe8-native", execution / "probe8-native"),
                    ("probe8-pure", execution / "probe8-pure"),
                    ("full300-native", execution / "full300-native"),
                    ("full300-pure", execution / "full300-pure"))}
                save(output / "all-original-evidence-before.json", source_census)
                save(output / "complete-original-f32-results.json", original_results)
            if stage.get("complete_original_population"):
                population = original_results[stage["complete_original_population"]]
                stage["argv"] += ["--expected-frames", str(population["frames"]),
                                  "--expected-witnesses", str(population["owners"])]
                stage["actual_complete_original_population"] = population
            if "bind_actual_native_report_sha256_at_execution" in stage:
                observed = identity(execution / stage["bind_actual_native_report_sha256_at_execution"])
                stage["argv"] += ["--native-report-sha256", observed["sha256"]]
                stage["actual_native_report"] = observed
            directory = output / "processes" / stage["name"]
            save(output / "requests" / (stage["name"] + ".json"), stage)
            print(json.dumps(dict(stage=stage["name"], state="started")), flush=True)
            receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                        execution, execution, limits)
            save(directory / "process.json", receipt)
            processes.append(dict(name=stage["name"], receipt=receipt))
            save(output / "completed-processes.json", processes)
            original.complete_process(receipt, directory)
            rr = json.loads((directory / "resource-report.json").read_bytes())
            need(receipt.get("resource_violation") is None and rr["actual_process_resource_violation"] is None
                 and rr["final_resource_violation"] is None and rr["profile"] == limits,
                 "every original process stream, owned-child cleanup and resource sample")
            print(json.dumps(dict(stage=stage["name"], state="passed")), flush=True)
        comparisons = {}
        for name in ("typed-normal4", "f32-probe8", "f32-full300"):
            comparisons[name] = qualify_comparison(json.loads(
                (output / "native-comparison" / name / "report.json").read_bytes()), name, candidate)
        clone_native = json.loads((execution / "f64-clone-native/report.json").read_bytes())
        clone_replay = json.loads((execution / "f64-clone-replay/report.json").read_bytes())
        clone_result = qualify_f64_clone(clone_native, clone_replay, candidate)
        clone_originals = {name: original.reference_census(execution / name) for name in
                           ("fresh-f64-clone-reference", "f64-clone-native", "f64-clone-replay")}
        save(output / "complete-original-f64-clone-results.json", clone_result)
        save(output / "all-f64-clone-evidence-before.json", clone_originals)
        need(original.check_results(execution, initial_f32) == original_results,
             "both complete original F32 reference/native/pure joins remain unchanged")
        for name, before_files in source_census.items():
            parent = output if name in ("typed-capsule", "normal4-originals") else execution
            need(original.reference_census(parent / name) == before_files,
                 "every original source, native, reference, CAS and pure evidence byte unchanged")
        for name, census in clone_originals.items():
            need(original.reference_census(execution / name) == census,
                 "every complete F64 clone reference, source, native and replay byte unchanged")
        need(qualify_f64_clone(json.loads((execution / "f64-clone-native/report.json").read_bytes()),
             json.loads((execution / "f64-clone-replay/report.json").read_bytes()), candidate) == clone_result,
             "complete original F64 clone pair still qualifies")
        final_joint = joint_binding(execution)
        final_f64 = core.check_results(execution)
        need(final_joint == initial_joint and final_f64 == initial_f64
             and original.bind_build(execution) == initial_f32,
             "entire same seven-build image and direct10 contract before and after all three populations")
        save(output / "complete-seven-build-after.json", final_joint)
        save(output / "complete-original-direct10-after.json", final_f64)
        after_lock, after_core_lock, after, unused = fixed_inputs()
        need((after_lock, after_core_lock, after) == (lock, core_lock, before),
             "all exact complete old and new producers unchanged")
        for relative, expected in before.items():
            need(identity(captures / relative) == expected, "all initial producer custody unchanged")
        need(identity(execution / "common2764-build/native/heptatorch") == candidate,
             "same complete joint ELF at every execution boundary")
        report = dict(schema="heptatorch.common2764.clone-coexistence.result.v1", status=STATUS,
            source_sha256=SOURCE, native=candidate, functions=2764,
            original_typed_cases=4, original_f32_cases=[8, 300], actual_f32_Torch_calls=[40, 1500],
            original_f64_clone_cases=2, actual_f64_clone_Torch_calls=8,
            original_f64_clone_results=clone_result, complete_f64_clone_source_native_pure_unchanged=True,
            retained_original_typed_pure_reexecuted=True, typed_Torch_reference_is_archived=True,
            all_original_F32_references_native_and_pure_fresh=True,
            all_same_ELF_live_Owner_and_recorded_witness_bytes_compared=True,
            complete_seven_build_before_after_equal=True, complete_direct10_before_after_equal=True,
            source_inputs=before, processes=processes, comparisons=comparisons,
            original_f32_results=original_results, original_process_resource_profile=limits,
            actual_native_executed=True, actual_Torch_executed=True,
            prior_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, processes=len(processes),
            typed_cases=4, f32_cases=[8, 300], f64_clone_cases=2, candidate_native_sessions=622)), flush=True)
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_COMPLETE_JOINT_CLONE_COEXISTENCE_RETAINED",
            traceback=traceback.format_exc(), processes=processes, source_inputs=before,
            failed_originals_deleted=False, original_failures_reclassified=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--execution-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    execution, output = args.execution_root.absolute(), args.output.absolute()
    need(execution == execution.resolve() and output == output.resolve()
         and execution.is_relative_to(ROOT.parent) and not execution.is_relative_to(ROOT)
         and output.parent == execution and not output.exists(), "fresh phase outside repository inputs")
    lock, core_lock, before, core = fixed_inputs()
    whole = plan(execution, output)
    if args.plan:
        print(json.dumps(whole, sort_keys=True, indent=2))
    else:
        execute(execution, output, lock, core_lock, before, core, whole)


if __name__ == "__main__":
    main()
