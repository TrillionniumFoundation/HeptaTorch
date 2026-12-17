#!/usr/bin/env python3
"""Five complete cold builds and focused signed I64 gcd/lcm native qualification."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GATES = ROOT / "tests/rankn_i64_gcd_lcm_v1"
PRODUCTION = ROOT / "tools/current_runtime/rankn_i64_gcd_lcm_v1"
PREFIX = ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/prefix.py"
WORKFLOW = ROOT / ".github/workflows/hia-i64-gcd-lcm.yml"
PREFIX_SHA = "14879e4353c1ed13cdcd36699b2a19987f0353c7d8ee36272f5b9452d858efd2"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
PARENT_SHA = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
STATUS = "PASS_FIVE_COLD_BUILDS_FOCUSED_I64_GCD_LCM_AND_RETURNED_BOUNDARIES"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "complete imported source unchanged")
    return value


need(hashlib.sha256(PREFIX.read_bytes()).hexdigest() == PREFIX_SHA, "fixed complete nine-stage prefix")
prefix = load(PREFIX, "i64_gcd_lcm_fixed_nine_stage_prefix")
original = prefix.original
identity, save, complete_process = (
    getattr(original, name) for name in ("identity", "save", "complete_process"))


def fixed_inputs():
    lock, previous = original.fixed_inputs()
    paths = {ROOT / name for name in previous}
    paths.update((PREFIX, WORKFLOW, ROOT / "tests/current_runtime_process.py",
                  ROOT / "tools/current_runtime/linker_image16_v1/application_reader.py"))
    for directory in (HERE, GATES, PRODUCTION, ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1"):
        need(directory.is_dir() and not directory.is_symlink(), "ordinary complete source directory")
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "no source symlink")
            if path.is_file():
                paths.add(path)
    original_gate = load(GATES / "qualify.py", "i64_gcd_lcm_original_predicate_inventory")
    for name, expected in original_gate.PINS.items():
        path = ROOT / name
        need(identity(path)["sha256"] == expected, "fixed full original tensor/Owner helper: " + name)
        paths.add(path)
    need(identity(ROOT / "tests/current_runtime_process.py")["sha256"] == SUPERVISOR_SHA,
         "exact existing complete process-tree supervisor")
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for name in before:
        if name.endswith(".py"):
            compile((ROOT / name).read_bytes(), str(ROOT / name), "exec")
    inputs = load(GATES / "focused_cases.py", "i64_gcd_lcm_explicit_focused_input_population")
    rows = inputs.cases()
    need(rows and len({row["id"] for row in rows}) == len(rows), "entire explicit focused population")
    return lock, before, dict(cases=len(rows), calls=len(rows)*2, cases_sha256=inputs.digest(rows))


def make_plan(output, lock, before, population):
    prerequisite = prefix.make_plan(output, lock, before)
    stages = [dict(row, argv=list(row["argv"])) for row in prerequisite["stages"]]
    need([row["name"] for row in stages] == list(prefix.NAMES), "all nine original cold prerequisites")
    flags = [sys.executable, "-I", "-S", "-B"]
    compiler = output / "parent2662/native/toolchain/stack-module-compiler"
    linker = output / "parent2662/native/toolchain/stack-linker-session"
    parent = output / "common2711-build"
    build = output / "common2719-build"
    oracle = output / "fresh-oracle"
    python = oracle / "bin/python"
    reference = output / "focused-reference"
    common = ["--binary", str(build / "native/heptatorch"),
              "--build-report", str(build / "native/build.json"), "--reference", str(reference)]

    def stage(name, argv, timeout=1200):
        stages.append(dict(name=name, argv=argv, timeout_seconds=timeout))

    stage("cold-common2711", [*flags, str(ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py"),
        "--parent", str(output / "common2699-build/aggregate.hepta"), "--output", str(parent),
        "--compiler", str(compiler), "--linker-image16", str(linker)])
    stage("cold-common2719-gcd-lcm", [*flags, str(PRODUCTION / "build.py"),
        "--parent", str(parent / "aggregate.hepta"), "--output", str(build),
        "--compiler", str(compiler), "--linker-image16", str(linker)])
    stage("create-fresh-oracle", [sys.executable, "-I", "-B", "-m", "venv", "--copies", str(oracle)], 300)
    stage("install-official-fixed-oracle", [str(python), "-I", "-B", "-m", "pip", "--isolated",
        "install", "--disable-pip-version-check", "--no-cache-dir", "--no-compile", "--progress-bar", "off",
        "--report", str(output / "fresh-oracle-pip-report.json"), lock["official_wheel_url"], "numpy==2.3.5"], 900)
    stage("capture-focused-actual-torch", [*flags, str(GATES / "collect_focused.py"),
        "--python", str(python), "--output", str(reference), "--lock", str(output / "reference.lock")], 600)
    stage("focused-native-values-layout-owner", [*flags, str(GATES / "qualify_focused.py"),
        *common, "--output", str(output / "focused-native")])
    stage("isolated-min-returned-values-and-signals", [*flags, str(GATES / "probe_boundaries.py"),
        "--python", str(python), *common, "--output", str(output / "boundaries")], 1200)
    need(len(stages) == 16, "nine original prerequisites and seven candidate stages")
    return dict(schema="heptatorch.i64-gcd-lcm.hosted-plan.v1", stages=stages,
        source_inputs=before, output=str(output), parent_source_sha256=PARENT_SHA, functions=2719,
        complete_cold_builds=[2671,2678,2699,2711,2719], prefix_derivation=prefix.DERIVATION,
        focused_population=population, isolated_boundary_pairs=20, isolated_boundary_calls=40,
        current_arithmetic="signed remainder from unsigned magnitudes with original dividend sign",
        new_source_and_native_hashes_observed_only_after_cold_build=True,
        prior_numerical_gates_reexecuted=False, native_executed_by_plan=False,
        source_only_unsigned_historical_hashes_reused_for_current_candidate=False,
        whole_installation_readback_qualification_claimed=False,
        full_boundary_Torch_parity_qualified=False, full_pytorch_rewrite_complete=False)


def bind_build(output):
    binder = load(GATES / "build_binding.py", "i64_gcd_lcm_complete_current_cold_binder")
    build = output / "common2719-build"
    return binder.bind_build(build / "native/build.json", build / "native/heptatorch")


def cold_identities(output):
    records = {}
    for count in (2671, 2678, 2699, 2711, 2719):
        directory = output / ("common%d-build" % count)
        native = json.loads((directory / "native/build.json").read_bytes())
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
             and native["functions"] == count, "every complete actual cold native population")
        need(native["source_sha256"] == identity(directory / "aggregate.hepta")["sha256"]
             and native["native_sha256"] == identity(directory / "native/heptatorch")["sha256"],
             "each observed aggregate and ELF is the actual cold report identity")
        records[str(count)] = {name: identity(directory / name) for name in
                              ("aggregate.hepta", "build.json", "native/build.json", "native/heptatorch")}
    need(records["2711"]["aggregate.hepta"]["sha256"] == PARENT_SHA, "complete fixed common2711 source")
    return records


def census(directory):
    return {str(path.relative_to(directory)): identity(path)
            for path in sorted(directory.rglob("*")) if path.is_file()}


def execute(output, lock, before, population, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / "plan.json", plan)
    captures = output / "coordinator-producers"
    captures.mkdir()
    for name, expected in before.items():
        source, target = ROOT / name, captures / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == expected and target.stat().st_mode == source.stat().st_mode,
             "every initial whole source and mode retained")
    save(output / "producer-manifest.json", before)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, check=True)
    need(commit.stderr == b"", "actual checked-out commit")
    save(output / "runner.json", dict(commit=commit.stdout.decode().strip(),
        run_id=os.environ.get("GITHUB_RUN_ID"), run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
        repository=os.environ.get("GITHUB_REPOSITORY"), python=sys.executable,
        source_count=len(before), native_executed_at_capture=False))
    supervisor = load(ROOT / "tests/current_runtime_process.py", "i64_gcd_lcm_original_process_supervisor")
    processes, bound, cold_before, reference_before = [], None, None, None
    try:
        for planned in plan["stages"]:
            stage = dict(planned, argv=list(planned["argv"]))
            if stage["name"] == "create-fresh-oracle":
                (output / "fresh-oracle/lib64").mkdir(parents=True, exist_ok=False)
            if stage["name"] == "focused-native-values-layout-owner":
                bound = bind_build(output)
                cold_before = cold_identities(output)
                reference_before = census(output / "focused-reference")
                save(output / "complete-candidate-before.json", bound)
                save(output / "complete-cold-chain-before.json", cold_before)
                save(output / "focused-reference-before.json", reference_before)
            directory = output / "processes" / stage["name"]
            directory.mkdir(parents=True, exist_ok=False)
            save(directory / "request.json", stage)
            print(json.dumps(dict(stage=stage["name"], event="started"), sort_keys=True), flush=True)
            receipt = supervisor.execute(stage["argv"], directory, stage["timeout_seconds"], cwd=ROOT)
            save(directory / "process.json", receipt)
            processes.append(dict(name=stage["name"], receipt=receipt))
            save(output / "completed-processes.json", processes)
            complete_process(receipt, directory)
        need(bound is not None, "native cases preceded by complete fresh artifact binding")
        focused_path = output / "focused-native/report.json"
        boundary_path = output / "boundaries/report.json"
        focused = json.loads(focused_path.read_bytes())
        boundary = json.loads(boundary_path.read_bytes())
        need(focused["status"] == "PASS_FINITE_I64_GCD_LCM_ACTUAL_TORCH_NATIVE_OWNER_LIFETIME"
             and focused["cases"] == population["cases"] and focused["calls"] == population["calls"]
             and focused["native_executed"] is True and focused["real_Torch_executed_separately"] is True
             and focused["identity"]["build"] == bound,
             "entire focused native/reference/Owner population belongs to the same actual cold image")
        need(boundary["status"] == "PASS_RETURNED_TORCH_BOUNDARY_VALUES_WITH_ISOLATED_SIGNALS"
             and boundary["pairs"] == boundary["native_boundary_cases_passed"] == 20
             and boundary["calls"] == 40 and boundary["returned_Torch_mismatches"] == 0
             and boundary["actual_Torch_normal_returns"] + boundary["actual_Torch_SIGFPE"] == 40
             and boundary["build"] == bound, "all isolated boundary calls and every returning Torch value")
        after = bind_build(output)
        save(output / "complete-candidate-after.json", after)
        need(after == bound and cold_identities(output) == cold_before,
             "all complete current candidate products and five cold identities unchanged")
        need(census(output / "focused-reference") == reference_before, "every fresh reference byte unchanged")
        after_lock, current, after_population = fixed_inputs()
        need(after_lock == lock and current == before and after_population == population,
             "all source inputs and exact focused population unchanged")
        for name, expected in before.items():
            need(identity(captures / name) == expected, "every archived original source unchanged")
        report = dict(schema="heptatorch.i64-gcd-lcm.hosted-actual.v1", status=STATUS,
            functions=2719, source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
            complete_cold_builds=[2671,2678,2699,2711,2719], all_current_objects_cold_compiled=True,
            full_candidate_artifact_reader_passed=True, complete_parent_source_inverse=True,
            focused_population=population, focused_native_report=identity(focused_path),
            boundary_report=identity(boundary_path), actual_Torch_boundary_calls=40,
            actual_Torch_boundary_normal_returns=boundary["actual_Torch_normal_returns"],
            actual_Torch_boundary_SIGFPE=boundary["actual_Torch_SIGFPE"],
            returned_boundary_mismatches=0, upstream_crashes_not_counted_as_numerical_parity=True,
            original_full_reference_SIGFPE_evidence_preserved=True, processes=processes,
            complete_cold_chain=cold_before, whole_sources_unchanged=True,
            native_executed=True, fresh_actual_Torch_executed=True,
            current_arithmetic="signed remainder", parent_dispatcher_preserved=True,
            finite_I64_CPU_scope_only=True, minimum_int64_full_Torch_parity_qualified=False,
            full_dtype_device_contract_qualified=False, prior_numerical_gates_reexecuted=False,
            whole_installation_readback_qualification_claimed=False,
            full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, functions=2719, focused=population,
            returned_boundary_calls=boundary["actual_Torch_normal_returns"],
            upstream_SIGFPE=boundary["actual_Torch_SIGFPE"]), sort_keys=True), flush=True)
    except BaseException:
        save(output / "failure.json", dict(schema="heptatorch.i64-gcd-lcm.hosted-failure.v1",
            status="FAIL_CURRENT_CANDIDATE_ATTEMPT_PRESERVED", traceback=traceback.format_exc(),
            completed_processes=processes, source_inputs=before, outputs_deleted=False,
            native_pass_claimed=False, full_pytorch_rewrite_complete=False))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and not output.is_relative_to(ROOT) and output != ROOT.parent and not output.exists(),
         "new evidence root outside immutable source")
    lock, before, population = fixed_inputs()
    plan = make_plan(output, lock, before, population)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        execute(output, lock, before, population, plan)


if __name__ == "__main__":
    main()
