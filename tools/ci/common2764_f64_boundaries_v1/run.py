#!/usr/bin/env python3
"""Fresh seven-build joint F64 direct10 with the complete original capacity, numerical and pure predicates."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKFLOW = ROOT / ".github/workflows/hia-common2764-f64-boundaries.yml"
GATE = ROOT / "tests/common2712_f64_factory_successor_v1"
REFERENCE = ROOT / "tests/common2712_f64_seed_reference_v3"
LAYOUT_BOUNDARY = ROOT / "tests/common2713_f64_seed_boundaries_v1"
BOUNDARY = ROOT / "tests/common2764_f64_seed_boundaries_v1"
GENERATED = ROOT / "tests/rankn_clone_leaf_overlap_v1/execution-lock.json"
GENERATED_LAYOUT = LAYOUT_BOUNDARY / "execution-lock.json"
GENERATED_JOINT = BOUNDARY / "execution-lock.json"
SOURCE = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
NATIVE = None  # Set only after the actual new full cold-build observation; no invented ELF.
STATUS = "PASS_SEVEN_FRESH_COLD_BUILDS_COMPLETE24_REFERENCE_AND_DIRECT10_NATIVE_FULL_PURE"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole imported source unchanged: " + str(path))
    return module


previous = load(ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/run.py", "f64_fresh_complete_predecessor")
identity, save = previous.identity, previous.save


def gate_binding():
    return load(BOUNDARY / "binding.py", "layout_actual_six_build_gate_binding")


def reference_reader():
    return load(BOUNDARY/"reference_read.py","direct_boundary_complete_actual24_reader")


def verify_coordinator_inverse():
    proof_path=HERE/"source-derivation.json"
    proof_raw=proof_path.read_bytes();proof=json.loads(proof_raw)
    original_path=ROOT/proof["original_path"]
    raw=original_path.read_bytes()
    need(identity(original_path)==dict(bytes=proof["original_bytes"],sha256=proof["original_sha256"]),
         "whole original complete six-build capacity-correct coordinator")
    value=raw.decode()
    for edit in proof["edits"]:
        need(edit["before"] and edit["after"]
             and value.count(edit["before"])==edit["occurrences"] and edit["after"] not in value,
             "explicit complete coordinator forward site")
        value=value.replace(edit["before"],edit["after"])
    current=Path(__file__).read_bytes()
    need(value.encode()==current and len(current)==proof["derived_bytes"]
         and hashlib.sha256(current).hexdigest()==proof["derived_sha256"],
         "whole effective coordinator derivation")
    inverse=value
    for edit in reversed(proof["edits"]):
        need(inverse.count(edit["after"])==edit["occurrences"],"full coordinator inverse site")
        inverse=inverse.replace(edit["after"],edit["before"])
    need(inverse.encode()==raw and original_path.read_bytes()==raw
         and proof_path.read_bytes()==proof_raw,"entire successful original coordinator byte inverse")
    return dict(original=identity(original_path),effective=identity(Path(__file__)),
                complete_original_file_inverse=True,all_six_original_cold_build_bodies_preserved=True,additional2764_joint_cold_build=True,
                complete_process_resource_and_source_custody_preserved=True)


def fixed_inputs():
    verify_coordinator_inverse()
    lock = json.loads((HERE / "input-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2764.f64-boundary-fresh-inputs.v1"
         and lock["source_sha256"] == SOURCE and lock["native_identity_generated_only_after_complete_cold_readback"] is True,
         "exact actual previously cold-built F64 successor")
    old_lock, old_rows = previous.fixed_inputs()
    paths = {ROOT / name for name in old_rows}
    paths.update(path for path in gate_binding().source_paths() if path not in (GENERATED, GENERATED_LAYOUT, GENERATED_JOINT))
    for relative, pin in lock["frozen_additional_sources"].items():
        path = ROOT / relative
        need(identity(path) == pin, "every whole frozen F64 producer: " + relative)
        paths.add(path)
    paths.update(HERE / name for name in lock["coordinator_files"])
    paths.add(WORKFLOW)
    need(GENERATED not in paths and GENERATED_LAYOUT not in paths and GENERATED_JOINT not in paths, "only complete actual2711/2713/2764 observations generate their own native identities")
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return lock, before


def limits():
    result = previous.resource_limits()
    result["schema"] = "heptatorch.common2764.f64-boundary-fresh-resources.v1"
    result["group"] = "complete-seven-cold-builds-joint-f64-direct10"
    return result


def make_plan(output, lock, before):
    prior_lock, prior_rows = previous.original.fixed_inputs()
    prefix = previous.prefix.make_plan(output, prior_lock, prior_rows)
    stages = [dict(row, argv=list(row["argv"]), expected_exit=0) for row in prefix["stages"]]
    need([x["name"] for x in stages] == list(previous.prefix.NAMES), "all nine exact original prerequisites")
    flags = [sys.executable, "-I", "-S", "-B"]
    compiler = output / "parent2662/native/toolchain/stack-module-compiler"
    linker = output / "parent2662/native/toolchain/stack-linker-session"
    def stage(name, argv, timeout=1200, expected_exit=0):
        stages.append(dict(name=name, argv=argv, timeout_seconds=timeout, expected_exit=expected_exit))
    for count, package, parent in (
        (2711, "rankn_clone_leaf_overlap_v1", "common2699-build"),
        (2712, "f64_leaf_seed_version_v1", "common2711-build"),
        (2713, "f64_leaf_seed_layout_v1", "common2712-build"),
        (2764, "common2712_clone_union_v2", "common2712-build")):
        stage("cold-common" + str(count), [*flags, str(ROOT / "tools/current_runtime" / package / "build.py"),
              "--parent", str(output / parent / "aggregate.hepta"),
              "--output", str(output / ("common%d-build" % count)),
              "--compiler", str(compiler), "--linker-image16", str(linker)])
        if count == 2711:
            stage("observe-entire-cold2711", [*flags, str(previous.HERE / "observe_build.py"),
                "--execution-root", str(output), "--output", str(output / "cold-observation")])
        if count == 2713:
            stage("observe-entire-cold2713", [*flags, str(LAYOUT_BOUNDARY / "observe_build.py"),
                "--execution-root", str(output), "--output", str(output / "layout-cold-observation")])
        if count == 2764:
            stage("observe-entire-cold2764", [*flags, str(BOUNDARY / "observe_build.py"),
                "--execution-root", str(output), "--output", str(output / "joint-cold-observation")])
    stage("check-entire2712-source", [*flags, str(GATE / "check.py"),
        "--source", str(output / "common2712-build/aggregate.hepta"),
        "--ancestor-source", str(output / "common2699-build/aggregate.hepta"),
        "--output", str(output / "complete2712-source-check")])
    stage("check-entire-boundary-source", [*flags, str(BOUNDARY / "check.py"),
        "--output", str(output / "complete-boundary-source.json")])
    oracle = output / "fresh-oracle"
    python = oracle / "bin/python"
    stage("create-fresh-oracle", [sys.executable, "-I", "-B", "-m", "venv", "--copies", str(oracle)], 300)
    stage("install-official-fixed-oracle", [str(python), "-I", "-B", "-m", "pip", "--isolated",
        "install", "--disable-pip-version-check", "--no-cache-dir", "--no-compile", "--progress-bar", "off",
        "--report", str(output / "fresh-oracle-pip-report.json"),
        prior_lock["official_wheel_url"], "numpy==2.3.5"], 900)
    reference = output / "fresh-f64-reference"
    stage("fresh-f64-reference", [*flags, str(REFERENCE / "collect_reference.py"),
        "--python", str(python), "--output", str(reference), "--timeout", "600"], 900)
    build = output / "common2764-build"
    common = ["--binary", str(build / "native/heptatorch"), "--build-report", str(build / "native/build.json"),
        "--parent-source", str(output / "common2712-build/aggregate.hepta"),
        "--parent-build-report", str(output / "common2712-build/native/build.json"),
        "--seed-parent-source", str(output / "common2711-build/aggregate.hepta"),
        "--seed-parent-build-report", str(output / "common2711-build/native/build.json"),
        "--ancestor-source", str(output / "common2699-build/aggregate.hepta"),
        "--ancestor-build-report", str(output / "common2699-build/native/build.json"),
        "--base-build-report", str(output / "common2678-build/native/build.json"),
        "--common-build-report", str(output / "common2671-build/native/build.json"),
        "--donor-parent-source", str(output / "donor2553/aggregate.hepta"),
        "--reference", str(reference), "--temporary-root", str(output / "temporary"),
        "--layout-build-report", str(output / "common2713-build/native/build.json")]
    for mode in ("native", "replay"):
        argv = [*flags, str(BOUNDARY / "run.py"), "--mode", mode, *common,
                "--output", str(output / ("f64-" + mode))]
        if "replay" in mode:
            argv += ["--evidence", str(output / ("f64-legacy" if mode.startswith("legacy") else "f64-native"))]
        stage("f64-" + mode, argv, 1200, 1 if mode == "legacy" else 0)
    need(len(stages) == 23, "nine original prerequisites, all six prior cold builds plus final2764, both source gates, fresh complete24 and direct10 native/pure")
    return dict(schema="heptatorch.common2764.f64-boundary-fresh-plan.v1", stages=stages,
        output=str(output), source_inputs=before, source_sha256=SOURCE, native_sha256=NATIVE,
        complete_cold_builds=[2671,2678,2699,2711,2712,2713,2764], actual_reference_cases=24,
        actual_reference_events=96, diagnostic_reference_backward_calls=72, direct_native_cases=10, direct_native_backward_calls=30, original_prefix_derivation=previous.prefix.DERIVATION,
        original_numeric_reference_and_lifetime_bodies_unchanged=True, explicit_align16_owner_capacity_correction=True, hosted_resource_profile=limits(),
        original_local_guards_modified=False, previous_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)


def complete_process(receipt, directory, expected_exit):
    need(expected_exit in (0,1), "explicit exit classification")
    need(receipt["started"] is True and receipt["exit_code"] == expected_exit
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and receipt["forced_cleanup"] is False
         and not receipt.get("timed_out", False) and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == [],
         "expected exit, complete EOF, empty stderr and exact owned-process cleanup")
    need(json.loads((directory / "runner.json").read_bytes()) == receipt
         == json.loads((directory / "process.json").read_bytes()), "both original supervisor receipts agree")
    for channel in ("stdout", "stderr"):
        need(identity(directory / ("runner." + channel)) == dict(
            bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
            "every complete original process stream")


def qualify_report(report, mode):
    need(mode in ("native","replay"),"only direct10 native or full pure")
    status=("PASS_ALL10_ACTUAL_DIRECT_LAYOUTS_AND_COMPLETE_OWNER" if mode=="native"
            else "PASS_ALL10_DIRECT_LAYOUTS_AND_EVERY_RAW_OWNER_REPLAYED")
    need(report["schema"]=="heptatorch.common2764.f64-direct-layout-boundaries."+mode+".v1"
         and report["status"]==status and report["failures"]==0,
         "exact complete native10 or pure report, never an arbitrary terminal")
    need(report["source_sha256"]==SOURCE and report["native_sha256"]==gate_binding().execution()["native_sha256"]
         and report["cases"]==report["sessions"]==len(report["results"])==10
         and report["actual_reference_cases"]==24 and report["actual_reference_events"]==96
         and report["explicitly_selected_direct_cases"]==10 and report["actual_backward_calls"]==30,
         "same image and every actual scoped boundary")
    need(report["complete_seven_build_source_reference_before_after_equal"] is True
         and report["native_executed"] is (mode=="native") and report["Torch_executed"] is False
         and report["all24_native_cases_or_nonleaf_clone_qualification_claimed"] is False
         and report["numerical_qualification_granted"] is True,
         "whole original custody and explicit finite scope")
    need(report["whole_boundary_source_inverse"]["status"]==
         "PASS_COMPLETE_CAPACITY_MODEL_INVERSES_FIXED24_ALL10_AND38_CORRUPTIONS"
         and report["whole_original_owner_model_inverse"]["every84_descriptor_word_and_every8_live_table_predicate_preserved"]
         and report["current_reference_empty_stderr_predicate_preserved"] is True,
         "all complete Owner and source predicates")
    rows=load(REFERENCE/"cases.py","direct_boundary_qualifier_fixed_cases").cases()
    selected=[(index,row) for index,row in enumerate(rows) if row["target"]=="direct"]
    need(len(selected)==10,"all ten fixed direct cases")
    for row,(index,sample) in zip(report["results"],selected):
        need(row["reference_index"]==index and row["id"]==sample["id"] and row["error"] is None,
             "every fixed direct record without filtering or hidden failure")
        value=row["result"]
        need(value["status"]=="PASS_EXACT_DIRECT_LAYOUT_AND_ALL_OWNER_TABLES"
             and value["actual_backward_calls"]==3 and value["successful_prefix_rollbacks"]==7
             and value["all84_words_all8_tables_and_private_gradients_preserved"] is True
             and value["nonleaf_or_clone_qualification_claimed"] is False
             and len(value["complete_backwards"])==3,
             "entire three backward, rollback, Owner and lifetime contract")
    need(sum(row["result"]["successful_prefix_rollbacks"] for row in report["results"])==70
         and report["frames"]==sum(row["transport"]["frames"] for row in report["results"])>0
         and report["owner_reads"]==sum(row["transport"]["owner_reads"] for row in report["results"])>0,
         "complete physical stream and control census")
    return {key:report[key] for key in ("status","cases","sessions","frames","owner_reads","actual_backward_calls")}


def check_results(output):
    global NATIVE
    actual_layout=json.loads((output/"layout-cold-observation/report.json").read_bytes())
    need(actual_layout["status"]=="PASS_OBSERVED_COMPLETE_COLD2713_AND_ALL_FIVE_BASE_BUILDS",
         "all six complete cold builds and actual new native identity")
    layout_binding=load(LAYOUT_BOUNDARY/"binding.py","joint_independent_six_build_layout_binding")
    need(actual_layout["observed_execution"]==layout_binding.execution(),"complete separately observed2713 baseline identity")
    actual_joint=json.loads((output/"joint-cold-observation/report.json").read_bytes())
    need(actual_joint["status"]=="PASS_OBSERVED_COMPLETE_COLD2764_AND_ALL_SIX_BASE_BUILDS",
         "final actual2764 cold plus every original six-build predicate")
    NATIVE=gate_binding().execution()["native_sha256"]
    need(actual_joint["observed_execution"]==gate_binding().execution(),"same entire actual2764 observation")
    observed=json.loads((output/"cold-observation/report.json").read_bytes())
    need(observed["status"]=="PASS_OBSERVED_COMPLETE_COLD2711_AND_ALL_THREE_BASE_BUILDS",
         "complete observed four-parent cold admission")
    source=json.loads((output/"complete2712-source-check/report.json").read_bytes())
    need(source["status"]=="PASS_WHOLE_SOURCE_INVERSES_AND_UNCHANGED_ORIGINAL_F64_MODEL_ONLY",
         "complete actual2712 original source gate")
    boundary=json.loads((output/"complete-boundary-source.json").read_bytes())
    need(boundary["status"]=="PASS_COMPLETE_CAPACITY_MODEL_INVERSES_FIXED24_ALL10_AND38_CORRUPTIONS",
         "whole direct-boundary source admission")
    rows,values,reference=reference_reader().read_reference(output/"fresh-f64-reference",gate_binding())
    need(len(rows)==len(values)==24 and len([x for x in rows if x["target"]=="direct"])==10,
         "all24 actual reference rows before direct10 selection")
    summaries,reports,admission={}, {},None
    for mode in ("native","replay"):
        directory=output/("f64-"+mode)
        report=json.loads((directory/"report.json").read_bytes())
        summaries[mode]=qualify_report(report,mode);reports[mode]=report
        before=(directory/"complete-build-before.json").read_bytes()
        need(before==(directory/"complete-build-after.json").read_bytes(),
             "entire seven-build admission unchanged before and after "+mode)
        if admission is None:admission=before
        need(before==admission,"same complete fresh seven-build chain")
    need(reports["native"]["results"]==reports["replay"]["results"]
         and reports["native"]["source_files"]==reports["replay"]["source_files"],
         "every original actual predicate and captured producer equals the complete raw replay")
    return dict(populations=summaries,complete_admission=dict(bytes=len(admission),
        sha256=hashlib.sha256(admission).hexdigest()),actual_reference=reference,
        complete_boundary_source=boundary,actual_layout_cold_observation=actual_layout,actual_joint_cold_observation=actual_joint,whole_coordinator_inverse=verify_coordinator_inverse(),
        old_four_case_qualification_transferred=False,remaining14_native_qualification_claimed=False)


def execute(output, lock, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / "plan.json", plan)
    old_lock, unused = previous.fixed_inputs()
    resources = previous.resource_module(old_lock)
    profile = limits()
    initial = resources.observation(output, output)
    save(output / "resource-startup.json", dict(profile=profile, observation=initial))
    need(resources.violation(initial, profile, startup=True) is None,
         "original fresh hosted8GiB disk/3GiB memory startup")
    need(not GENERATED.exists() and not GENERATED_LAYOUT.exists() and not GENERATED_JOINT.exists(), "fresh checkout has no observed2711/2713/2764 native locks")
    (output / "temporary").mkdir()
    (output / "requests").mkdir()
    (ROOT / "build").mkdir(exist_ok=True)
    captures = output / "coordinator-producers"
    for relative, pin in before.items():
        src, dst = ROOT / relative, captures / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        need(identity(dst) == pin and dst.stat().st_mode == src.stat().st_mode,
             "whole initial input bytes and modes")
    save(output / "producer-manifest.json", before)
    processes, observations = [], []
    try:
        for stage in plan["stages"]:
            if stage["name"] == "create-fresh-oracle":
                (output / "fresh-oracle/lib64").mkdir(parents=True, exist_ok=False)
            obs = resources.observation(output, output)
            need(resources.violation(obs, profile) is None, "unchanged continuous resource reserve")
            observations.append(dict(stage=stage["name"], before=obs))
            save(output / "resource-observations.json", observations)
            directory = output / "processes" / stage["name"]
            save(output / "requests" / (stage["name"] + ".json"), stage)
            receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                        output, output, profile)
            save(directory / "request.json", stage)
            save(directory / "process.json", receipt)
            processes.append(dict(name=stage["name"], receipt=receipt, expected_exit=stage["expected_exit"]))
            save(output / "completed-processes.json", processes)
            complete_process(receipt, directory, stage["expected_exit"])
            rr = json.loads((directory / "resource-report.json").read_bytes())
            need(receipt.get("resource_violation") is None and rr["actual_process_resource_violation"] is None
                 and rr["final_resource_violation"] is None and rr["profile"] == profile,
                 "entire sampled process resources and original guards")
            observations[-1]["after"] = resources.observation(output, output)
            need(resources.violation(observations[-1]["after"], profile) is None, "final stage resource reserve")
            save(output / "resource-observations.json", observations)
            # Only the complete direct10 native and pure populations are executed here.
        result = check_results(output)
        after_lock, after = fixed_inputs()
        need(after_lock == lock and after == before, "all complete declared source inputs unchanged")
        for relative, pin in before.items():
            need(identity(captures / relative) == pin, "whole initial source custody unchanged")
        need(GENERATED.read_bytes() == (output / "cold-observation/observed-execution-lock.json").read_bytes(),
             "original generated2711 input equals actual full cold observation")
        need(GENERATED_LAYOUT.read_bytes() == (output / "layout-cold-observation/observed-execution-lock.json").read_bytes(),
             "separate layout input equals actual full2713 cold observation")
        need(GENERATED_JOINT.read_bytes() == (output / "joint-cold-observation/observed-execution-lock.json").read_bytes(),
             "new joint input equals actual full2764 cold observation")
        report = dict(schema="heptatorch.common2764.f64-boundary-fresh-result.v1", status=STATUS,
            source_sha256=SOURCE, native_sha256=NATIVE, functions=2764,
            complete_cold_builds=[2671,2678,2699,2711,2712,2713,2764], all_current_objects_cold_compiled=True,
            actual_fresh_Torch_executed=True, actual_reference_cases=24, actual_reference_events=96,
            direct_native_cases=10, direct_native_backward_calls=30,
            processes=processes, source_inputs=before, all_inputs_unchanged=True,
            complete_fresh_oracle_retained=True, generated_observed_input=identity(GENERATED),
            new_generated_layout_input=identity(GENERATED_LAYOUT),new_generated_joint_input=identity(GENERATED_JOINT),
            original_boundary_numerical_and_lifetime_predicates_modified=False,
            exact_owner_align16_capacity_correction_explicit=True,
            original_historical_failures_reclassified=False,
            hosted_resource_profile=profile, hosted_resource_observations=observations,
            original_local_guards_modified=False, complete_results=result,
            full_original35_qualified=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, processes=len(processes), cases=10, actual_reference_cases=24)))
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_COMPLETE_FRESH_F64_BOUNDARY_ATTEMPT_PRESERVED",
             traceback=traceback.format_exc(), completed_processes=processes,
             source_inputs=before, original_outputs_deleted=False, original_failures_reclassified=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.absolute()
    need(out == out.resolve() and out.is_relative_to(ROOT.parent) and out != ROOT.parent
         and not out.is_relative_to(ROOT) and not out.exists(), "fresh evidence root outside immutable inputs")
    lock, before = fixed_inputs()
    plan = make_plan(out, lock, before)
    if args.plan:
        print(json.dumps(plan,indent=2,sort_keys=True))
    else:
        execute(out,lock,before,plan)


if __name__ == "__main__":
    main()
