#!/usr/bin/env python3
"""Fresh five-build F64 execution with complete original native, pure and retained failures."""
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
WORKFLOW = ROOT / ".github/workflows/hia-common2712-f64-fresh.yml"
GATE = ROOT / "tests/common2712_f64_factory_successor_v1"
REFERENCE = ROOT / "tests/common2699_f64_factory_successor_v1"
GENERATED = ROOT / "tests/rankn_clone_leaf_overlap_v1/execution-lock.json"
SOURCE = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
NATIVE = "dbd468dc988b3e323114cf6a0ba2a3846c09cb2c3c3c37102cb76f865ab06701"
STATUS = "PASS_FIVE_FRESH_COLD_BUILDS_FRESH_F64_FOUR_NATIVE_PURE_AND_RETAINED_FAILURE_REPLAY"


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
    return load(GATE / "binding.py", "f64_fresh_original_complete_gate_binding")


def reference_reader():
    """Load the entire original reader with its original package dependencies."""
    prior_path = list(sys.path)
    names = ("binding", "cases", "model", "reference_read")
    absent = object()
    prior = {name: sys.modules.get(name, absent) for name in names}
    try:
        for name in names:
            sys.modules.pop(name, None)
        sys.path.insert(0, str(REFERENCE))
        value = load(REFERENCE / "reference_read.py", "f64_fresh_original_reference_complete_reader")
        for name in ("binding", "cases", "model"):
            module = sys.modules[name]
            need(Path(module.__file__).resolve() == REFERENCE / (name + ".py"),
                 "original reference package dependency: " + name)
        return value
    finally:
        sys.path[:] = prior_path
        for name in names:
            if prior[name] is absent:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = prior[name]


def fixed_inputs():
    lock = json.loads((HERE / "input-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2712.f64-fresh-inputs.v1"
         and lock["source_sha256"] == SOURCE and lock["native_sha256"] == NATIVE,
         "exact actual previously cold-built F64 successor")
    old_lock, old_rows = previous.fixed_inputs()
    paths = {ROOT / name for name in old_rows}
    paths.update(path for path in gate_binding().source_paths() if path != GENERATED)
    for relative, pin in lock["frozen_additional_sources"].items():
        path = ROOT / relative
        need(identity(path) == pin, "every whole frozen F64 producer: " + relative)
        paths.add(path)
    paths.update(HERE / name for name in lock["coordinator_files"])
    paths.add(WORKFLOW)
    need(GENERATED not in paths, "only actual2711 observation can generate its native identity")
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    return lock, before


def limits():
    result = previous.resource_limits()
    result["schema"] = "heptatorch.common2712.f64-fresh-resources.v1"
    result["group"] = "complete-five-cold-builds-fresh-f64-four"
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
        (2712, "f64_leaf_seed_version_v1", "common2711-build")):
        stage("cold-common" + str(count), [*flags, str(ROOT / "tools/current_runtime" / package / "build.py"),
              "--parent", str(output / parent / "aggregate.hepta"),
              "--output", str(output / ("common%d-build" % count)),
              "--compiler", str(compiler), "--linker-image16", str(linker)])
        if count == 2711:
            stage("observe-entire-cold2711", [*flags, str(previous.HERE / "observe_build.py"),
                "--execution-root", str(output), "--output", str(output / "cold-observation")])
    stage("check-entire2712-source", [*flags, str(GATE / "check.py"),
        "--source", str(output / "common2712-build/aggregate.hepta"),
        "--ancestor-source", str(output / "common2699-build/aggregate.hepta"),
        "--output", str(output / "complete2712-source-check")])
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
    build = output / "common2712-build"
    common = ["--binary", str(build / "native/heptatorch"), "--build-report", str(build / "native/build.json"),
        "--parent-source", str(output / "common2711-build/aggregate.hepta"),
        "--parent-build-report", str(output / "common2711-build/native/build.json"),
        "--ancestor-source", str(output / "common2699-build/aggregate.hepta"),
        "--ancestor-build-report", str(output / "common2699-build/native/build.json"),
        "--base-build-report", str(output / "common2678-build/native/build.json"),
        "--common-build-report", str(output / "common2671-build/native/build.json"),
        "--donor-parent-source", str(output / "donor2553/aggregate.hepta"),
        "--reference", str(reference), "--temporary-root", str(output / "temporary")]
    for mode in ("native", "replay", "legacy", "legacy-replay"):
        argv = [*flags, str(GATE / "run.py"), "--mode", mode, *common,
                "--output", str(output / ("f64-" + mode))]
        if "replay" in mode:
            argv += ["--evidence", str(output / ("f64-legacy" if mode.startswith("legacy") else "f64-native"))]
        stage("f64-" + mode, argv, 1200, 1 if mode == "legacy" else 0)
    need(len(stages) == 20, "nine prerequisites, five cold builds, original source gate, fresh oracle and four modes")
    return dict(schema="heptatorch.common2712.f64-fresh-plan.v1", stages=stages,
        output=str(output), source_inputs=before, source_sha256=SOURCE, native_sha256=NATIVE,
        complete_cold_builds=[2671,2678,2699,2711,2712], actual_reference_cases=4,
        actual_reference_events=20, actual_backward_calls=12, original_prefix_derivation=previous.prefix.DERIVATION,
        original_four_case_native_pure_and_refusal_sources_unchanged=True, hosted_resource_profile=limits(),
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
    statuses = dict(native="PASS_ALL4_EXPLICIT_F64_FACTORY_SUCCESSOR_CASES",
        replay="PASS_ALL4_AND_EVERY_PHYSICAL_OWNER_REPLAYED",
        legacy="FAIL_ORIGINAL_F64_REFUSAL_PREDICATES_RETAINED",
        **{"legacy-replay":"PASS_PURE_REPLAY_OF_RETAINED_ORIGINAL_FAILURES"})
    old = mode.startswith("legacy")
    need(report["schema"] == "heptatorch.common2712.f64-factory-successor."
         + ("replay" if "replay" in mode else "native") + ".v1"
         and report["mode"] == mode and report["status"] == statuses[mode],
         "exact original numerical or retained-failure report, never arbitrary exit1")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == NATIVE
         and report["cases"] == report["sessions"] == (2 if old else 4)
         and len(report["results"]) == (2 if old else 4)
         and report["actual_reference_cases"] == 4 and report["actual_reference_events"] == 20,
         "entire same-image population and actual reference")
    for key in ("source_before_after_equal","reference_before_after_equal",
                "complete_five_build_before_after_equal","original_expected_status5_predicate_unchanged"):
        need(report[key] is True, "original complete source/reference/build predicate: " + key)
    need(report["original_failures_reclassified_as_numerical_success"] is False,
         "historical failures remain failures")
    if old:
        for row in report["results"]:
            result = row["result"]
            need(result["status"] == "FAIL_ORIGINAL_F64_REFUSAL_PREDICATE_RETAINED"
                 and result["expected_native_status"] == 5 and result["actual_native_status"] == 0
                 and result["source_and_assertion_unchanged"] is True
                 and result["original_predicate_failure"]["type"] == "ValueError",
                 "each original exact status5 predicate failed against the accepted original request")
    else:
        need([report[key] for key in ("backward_calls","leaf_retain_noops","prefix_rollbacks",
             "stale_capability_refusals")] == [12,8,26,26], "all original exact four-case counters")
    return {key:report[key] for key in ("status","cases","sessions","frames","owner_reads","mapping_reads")}


def check_results(output):
    observed = json.loads((output / "cold-observation/report.json").read_bytes())
    need(observed["status"] == "PASS_OBSERVED_COMPLETE_COLD2711_AND_ALL_THREE_BASE_BUILDS",
         "complete actual four-parent cold admission")
    source = json.loads((output / "complete2712-source-check/report.json").read_bytes())
    need(source["status"] == "PASS_WHOLE_SOURCE_INVERSES_AND_UNCHANGED_ORIGINAL_F64_MODEL_ONLY",
         "complete actual2712 source gate")
    refread = reference_reader()
    rows, values, reference = refread.read_reference(output / "fresh-f64-reference")
    need(len(rows) == len(values) == 4, "all four actual fresh reference observations")
    summaries, reports, admission = {}, {}, None
    for mode in ("native","replay","legacy","legacy-replay"):
        directory = output / ("f64-" + mode)
        report = json.loads((directory / "report.json").read_bytes())
        summaries[mode] = qualify_report(report, mode)
        reports[mode] = report
        before = (directory / "complete-build-before.json").read_bytes()
        need(before == (directory / "complete-build-after.json").read_bytes(),
             "entire five-build admission unchanged for mode " + mode)
        if admission is None:
            admission = before
        need(before == admission, "same complete five-build chain in all four modes")
    for raw, pure in (("native","replay"),("legacy","legacy-replay")):
        need(reports[raw]["results"] == reports[pure]["results"],
             "whole actual population equals all reexecuted physical predicates")
    return dict(populations=summaries, complete_admission=dict(bytes=len(admission),
        sha256=hashlib.sha256(admission).hexdigest()), actual_reference=reference,
        full_original_refusal_failures_retained=True)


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
    need(not GENERATED.exists(), "fresh checkout has no old observed2711 native lock")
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
            if stage["name"] == "f64-legacy":
                qualify_report(json.loads((output / "f64-legacy/report.json").read_bytes()), "legacy")
        result = check_results(output)
        after_lock, after = fixed_inputs()
        need(after_lock == lock and after == before, "all complete declared source inputs unchanged")
        for relative, pin in before.items():
            need(identity(captures / relative) == pin, "whole initial source custody unchanged")
        need(GENERATED.read_bytes() == (output / "cold-observation/observed-execution-lock.json").read_bytes(),
             "sole generated input equals actual full cold observation")
        report = dict(schema="heptatorch.common2712.f64-fresh-result.v1", status=STATUS,
            source_sha256=SOURCE, native_sha256=NATIVE, functions=2712,
            complete_cold_builds=[2671,2678,2699,2711,2712], all_current_objects_cold_compiled=True,
            actual_fresh_Torch_executed=True, actual_reference_cases=4, actual_reference_events=20,
            processes=processes, source_inputs=before, all_inputs_unchanged=True,
            complete_fresh_oracle_retained=True, generated_observed_input=identity(GENERATED),
            original_native_pure_reference_and_failure_predicates_modified=False,
            hosted_resource_profile=profile, hosted_resource_observations=observations,
            original_local_guards_modified=False, complete_results=result,
            full_original35_qualified=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, processes=len(processes), cases=4, original_failures_retained=2)))
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_COMPLETE_FRESH_F64_ATTEMPT_PRESERVED",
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
