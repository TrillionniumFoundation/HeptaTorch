#!/usr/bin/env python3
"""Four complete cold builds, fresh fixed Torch references, and the original8/300 gates."""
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
GATES = ROOT / "tests/rankn_clone_leaf_overlap_v1"
WORKFLOW = ROOT / ".github/workflows/hia-common2711-clone-overlap-fresh.yml"
STATUS = "PASS_FOUR_COLD_BUILDS_FRESH8_300_TORCH_AND_ALL_ORIGINAL_NATIVE_PURE_GATES"
SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole source unchanged while imported")
    return value


prefix = load(HERE / "prefix.py", "clone_overlap_fresh_original_cold_prefix")
original = prefix.original
identity, save, complete_process = (
    getattr(original, name) for name in ("identity", "save", "complete_process"))


def gate_modules():
    probe = load(GATES / "probe_successor.py", "clone_overlap_fresh_complete_original_probe")
    full = load(GATES / "run.py", "clone_overlap_fresh_complete_original300_native")
    return probe, full


def resource_limits():
    return dict(schema="heptatorch.common2711.fresh-hosted-resource.v1",
        group="complete-cold-and-fresh-clone2711", startup_disk_bytes=8*(1 << 30),
        disk_reserve_bytes=2*(1 << 30), startup_memory_bytes=3*(1 << 30),
        memory_reserve_bytes=2*(1 << 30), group_output_cap_bytes=4*(1 << 30),
        stop_before_group_bytes=7*(1 << 29), sample_interval_seconds=2,
        original_local_resource_profiles_modified=False,
        native_numeric_Owner_or_rollback_predicates_modified=False,
        complete_fresh_installation_in_output_accounting=True)


def resource_module(lock):
    path = ROOT / lock["resource_supervisor_path"]
    need(identity(path) == lock["resource_supervisor"],
         "entire independently reviewed shared hosted resource supervisor")
    return load(path, "fresh2711_complete_shared_hosted_resource_observer")


def fixed_inputs():
    lock = json.loads((HERE / "input-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2711.fresh-hosted-input-lock.v1"
         and lock["functions"] == 2711 and lock["source_sha256"] == SOURCE
         and lock["native_sha256"] is None and lock["native_units"] is None,
         "new native bytes must be observed from this actual cold run")
    previous_lock, previous = original.fixed_inputs()
    need(identity(ROOT / "tools/ci/common2699_full_gates_v1/input-lock.json")
         == lock["original2699_input_lock"], "entire original three-build fixed input lock")
    need(identity(ROOT / "tools/ci/common2699_full_gates_v1/run.py")
         == lock["original2699_coordinator"], "entire actually successful original coordinator")
    for name, pin in lock["frozen_2711_files"].items():
        need(identity(ROOT / name) == pin, "every complete frozen2711 source and original gate: " + name)
    need(len(lock["frozen_2711_files"]) == 27, "all27 already published production/reference/gate files")
    for name, pin in lock["additional_original_imports"].items():
        need(identity(ROOT / name) == pin, "every complete original imported clone/transport module: " + name)
    need(identity(ROOT / lock["resource_supervisor_path"]) == lock["resource_supervisor"],
         "complete fixed resource supervisor source")
    probe, full = gate_modules()
    unobserved = GATES / "execution-lock.json"
    original_gate_paths = set(probe.source_paths() + full.source_paths() + [
        GATES / "probe_replay.py", GATES / "replay.py", GATES / "read_reference.py",
        ROOT / "tests/rankn_views/controls_replay.py", ROOT / "tests/rankn_views/owner_cas.py"])
    paths = {ROOT / name for name in previous} | {ROOT / name for name in lock["frozen_2711_files"]}
    paths.update(ROOT / name for name in lock["additional_original_imports"])
    paths.update(path for path in original_gate_paths if path != unobserved)
    paths.update(HERE / name for name in lock["coordinator_files"])
    paths.add(WORKFLOW)
    paths.add(ROOT / lock["resource_supervisor_path"])
    need(unobserved not in paths and all(path.is_relative_to(ROOT) for path in paths),
         "observed native identity is the sole later generated producer, never a guessed input")
    before = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    need(len(original_gate_paths - {unobserved}) >= 180,
         "all original complete clone, reference, installation and pure-reader producers are captured")
    return lock, before


def make_plan(output, lock, before):
    old_lock, old_before = original.fixed_inputs()
    prerequisite = prefix.make_plan(output, old_lock, old_before)
    stages = [dict(row, argv=list(row["argv"])) for row in prerequisite["stages"]]
    need([row["name"] for row in stages] == list(prefix.NAMES), "all9 exact original prerequisites")
    flags = [sys.executable, "-I", "-S", "-B"]
    compiler = output / "parent2662/native/toolchain/stack-module-compiler"
    linker = output / "parent2662/native/toolchain/stack-linker-session"
    build = output / "common2711-build"
    wheel = output / "torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"
    oracle = output / "fresh-oracle"
    python = oracle / "bin/python"
    pip_report = output / "fresh-oracle-pip-report.json"
    reference8, reference300 = output / "fresh-reference8", output / "fresh-reference300"
    common = ["--binary", str(build / "native/heptatorch"),
        "--build-report", str(build / "native/build.json"),
        "--parent-source", str(output / "common2699-build/aggregate.hepta"),
        "--parent-build-report", str(output / "common2699-build/native/build.json"),
        "--donor-parent-source", str(output / "donor2553/aggregate.hepta"),
        "--typed-build-report", str(output / "common2678-build/native/build.json"),
        "--common-build-report", str(output / "common2671-build/native/build.json")]

    def stage(name, argv, timeout=1200):
        stages.append(dict(name=name, argv=argv, timeout_seconds=timeout))

    stage("cold-common2711", [*flags, str(ROOT / "tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py"),
        "--parent", str(output / "common2699-build/aggregate.hepta"), "--output", str(build),
        "--compiler", str(compiler), "--linker-image16", str(linker)])
    stage("observe-entire-cold2711", [*flags, str(HERE / "observe_build.py"),
        "--execution-root", str(output), "--output", str(output / "cold-observation")])
    stage("create-fresh-oracle", [sys.executable, "-I", "-B", "-m", "venv", "--copies", str(oracle)], 300)
    stage("install-official-fixed-oracle", [str(python), "-I", "-B", "-m", "pip", "--isolated",
        "install", "--disable-pip-version-check", "--no-cache-dir", "--no-compile", "--progress-bar", "off",
        "--report", str(pip_report), old_lock["official_wheel_url"], "numpy==2.3.5"], 900)
    stage("capture-fresh-reference8", [*flags, str(GATES / "probe_reference.py"),
        "--python", str(python), "--output", str(reference8)], 300)
    stage("capture-fresh-reference300", [*flags, str(GATES / "reference.py"),
        "--python", str(python), "--wheel", str(wheel), "--pip-install", str(pip_report),
        "--output", str(reference300)], 1200)
    for label, entry, replay, reference in (
        ("probe8", "probe_successor.py", "probe_replay.py", reference8),
        ("full300", "run.py", "replay.py", reference300)):
        native = output / (label + "-native")
        stage(label + "-native", [*flags, str(GATES / entry), *common,
            "--reference", str(reference), "--output", str(native)])
        stage(label + "-pure", [*flags, str(GATES / replay), *common,
            "--reference", str(reference), "--execution", str(native),
            "--output", str(output / (label + "-pure"))])
        stages[-1]["bind_actual_native_report_sha256_at_execution"] = label + "-native/report.json"
    need(len(stages) == 19, "all9 prerequisites plus cold, observation, fresh install,2 references and4 original gates")
    return dict(schema="heptatorch.common2711.fresh-hosted-plan.v1", output=str(output),
        stages=stages, source_inputs=before, source_sha256=SOURCE, functions=2711,
        native_sha256_observed_only_after_complete_cold_build=True,
        cold_build_function_populations=[2671,2678,2699,2711], original_prefix_derivation=prefix.DERIVATION,
        fresh_actual_reference_populations=[dict(cases=8,calls=40),dict(cases=300,calls=1500)],
        fresh_official_wheel_url=old_lock["official_wheel_url"], hosted_resource_profile=resource_limits(),
        complete_fresh_installation_and_pip_report_retained=True,
        unchanged_actual_reference_reused=False, native_executed_by_plan=False,
        original_native_and_pure_driver_files_modified=False,
        old_twenty_stage_execution_claimed=False, full_pytorch_rewrite_complete=False)


def bind_build(output):
    probe, unused = gate_modules()
    build = output / "common2711-build"
    return probe.binding.bind(build / "native/build.json", build / "native/heptatorch",
        output / "common2699-build/aggregate.hepta", output / "common2699-build/native/build.json",
        output / "donor2553/aggregate.hepta", output / "common2678-build/native/build.json",
        output / "common2671-build/native/build.json")


def reference_census(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_dir():
            continue
        need(path.is_file() and not path.is_symlink(), "every fresh reference member is a complete regular file")
        result[str(path.relative_to(directory))] = identity(path)
    return result


def check_results(output, bound):
    probe, full = gate_modules()
    observed = json.loads((output / "cold-observation/report.json").read_bytes())
    need(observed["status"] == "PASS_OBSERVED_COMPLETE_COLD2711_AND_ALL_THREE_BASE_BUILDS"
         and observed["complete_binding"] == bound, "entire same actual cold observation and four-build proof")
    records = {}
    for label, gate, count, native_status, pure_status, directory in (
        ("probe8", probe, 8, "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS",
         "PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY", output / "fresh-reference8"),
        ("full300", full, 300, "PASS_COMPLETE300_OVERLAP_CLONE_DIFFERENTIALS",
         "PASS_COMPLETE300_OVERLAP_RAW_REPLAY", output / "fresh-reference300")):
        rows, values, reference = gate.read_reference(directory)
        need(len(rows) == len(values) == count and reference["cases"] == count
             and reference["calls"] == count * 5 and reference["clone_calls"] == count
             and reference["backward_calls"] == count * 4 and reference["actual_Torch_executed"] is True,
             "whole newly executed fixed actual reference, including all four backwards per clone")
        need(reference["torch_version"] == "2.15.0+cpu" and reference["cpu_capability"] == "AVX2"
             and reference["threads"] == reference["interop_threads"] == 1,
             "literal fixed version and original single-thread AVX2 oracle")
        native_path, pure_path = output / (label + "-native/report.json"), output / (label + "-pure/report.json")
        native, pure = json.loads(native_path.read_bytes()), json.loads(pure_path.read_bytes())
        need(native["status"] == native_status and native["cases"] == native["clone_calls"] == count
             and native["backward_calls"] == count * 4 and native["gradient_clears"] == count
             and native["sessions"] == count * 2 and native["retained_overlap_refusals"] == count
             and len(native["results"]) == len(native["retained_controls"]) == count
             and native["binding"] == bound and native["reference_report"] == identity(directory / "report.json"),
             "every original native population, exact reference and same full cold admission")
        for key in ("retained_domain_complete_rollback_and_release",
                    "all_original_numeric_Owner_Version_layout_graph_and_rollback_predicates_unchanged",
                    "all_original_failures_still_preserved"):
            need(native[key] is True, "all original native qualification boundaries: " + key)
        need(all(row["all_owners_reclaimed"] is True for row in native["results"] + native["retained_controls"]),
             "all clone and unchanged retained-refusal owners were reclaimed")
        need(pure["status"] == pure_status and pure["cases"] == pure["clone_calls"] == count
             and pure["backward_calls"] == count * 4 and pure["sessions"] == count * 2
             and pure["retained_overlap_refusals"] == count
             and pure["native_report_sha256"] == identity(native_path)["sha256"]
             and pure["frames"] == native["frames"] and pure["owners"] == native["owner_observations"],
             "complete original independent raw replay joins every actual native frame and Owner")
        for key in ("complete_original_execute_and_all_Owner_predicates_reused",
                    "independent_complete_wire_reader_reused", "all_CAS_bytes_and_gzip_EOF_checked",
                    "all_original_native_compatibility_failures_preserved"):
            need(pure[key] is True, "every complete original raw replay predicate: " + key)
        need(pure["native_executed"] is pure["Torch_executed"] is False,
             "pure replay never substitutes native or Torch execution")
        if label == "full300":
            reader = load(ROOT / "tests/rankn_typed_classify_v1/installation_readback.py",
                          "fresh2711_whole_original_immutable_installation_reader")
            physical_installation = reader.read(directory, reference)
        else:
            physical_installation = None
        records[label] = dict(cases=count, actual_Torch_calls=count * 5,
            clone_calls=count, backward_calls=count * 4, sessions=count * 2,
            frames=native["frames"], owners=native["owner_observations"],
            logical_Owner_bytes=pure["logical_bytes"], retained_overlap_refusals=count,
            reference_report=identity(directory / "report.json"), reference_files=reference_census(directory),
            native_report=identity(native_path), pure_report=identity(pure_path),
            full_original_installation_reader=physical_installation)
    return records


def execute(output, lock, before, plan):
    output.mkdir(parents=True, exist_ok=False)
    save(output / "plan.json", plan)
    resources, limits = resource_module(lock), resource_limits()
    resource_observations = []
    initial_resources = resources.observation(output, output)
    save(output / "resource-startup.json", dict(profile=limits, observation=initial_resources))
    need(resources.violation(initial_resources, limits, startup=True) is None,
         "explicit fresh hosted8GiB disk/3GiB memory startup and full output bound")
    resource_observations.append(dict(stage="startup", observation=initial_resources))
    need(not (GATES / "execution-lock.json").exists(), "fresh checkout must not contain a prior observed native lock")
    captures = output / "coordinator-producers"
    captures.mkdir()
    for relative, expected in before.items():
        source, target = ROOT / relative, captures / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        need(identity(target) == expected and target.stat().st_mode == source.stat().st_mode,
             "all complete initial producer bytes and modes")
    save(output / "producer-manifest.json", before)
    # This is the original collectors' shared, exclusive oracle lock location.
    (ROOT / "build").mkdir(exist_ok=True)
    save(output / "oracle-lock-location.json", dict(path=str(ROOT / "build/strict-oracle.lock"),
         original_collectors_unmodified=True, shared_exclusive_lock_used_by_actual_collectors=True))
    processes, bound, reference_before = [], None, {}
    (output / "requests").mkdir()
    try:
        for planned in plan["stages"]:
            stage = dict(planned, argv=list(planned["argv"]))
            if stage["name"] == "create-fresh-oracle":
                # Standard POSIX venv otherwise creates lib64 -> lib even with --copies.
                # An explicit empty regular directory keeps the entire owned output enumerable.
                lib64 = output / "fresh-oracle/lib64"
                lib64.mkdir(parents=True, exist_ok=False)
                save(output / "fresh-oracle-preparation.json", dict(
                    precreated_regular_directory=str(lib64), symlinks_created=False,
                    original_venv_copies_option_retained=True, installed_Torch_files_modified=False))
            if stage["name"] == "probe8-native":
                bound = bind_build(output)
                save(output / "complete-build-before.json", bound)
                reference_before = {name: reference_census(output / name)
                                    for name in ("fresh-reference8", "fresh-reference300")}
                save(output / "fresh-reference-before.json", reference_before)
            if "bind_actual_native_report_sha256_at_execution" in stage:
                pin = identity(output / stage["bind_actual_native_report_sha256_at_execution"])
                stage["actual_native_report"] = pin
                stage["argv"] += ["--native-report-sha256", pin["sha256"]]
            directory = output / "processes" / stage["name"]
            save(output / "requests" / (stage["name"] + ".json"), stage)
            current_resources = resources.observation(output, output)
            resource_observations.append(dict(stage=stage["name"] + ":before", observation=current_resources))
            save(output / "resource-observations.json", resource_observations)
            need(resources.violation(current_resources, limits) is None,
                 "continuous hosted disk/memory and complete-execution bound before every stage")
            receipt = resources.execute(stage["argv"], directory, stage["timeout_seconds"],
                                        output, output, limits)
            save(directory / "request.json", stage)
            save(directory / "process.json", receipt)
            processes.append(dict(name=stage["name"], receipt=receipt))
            save(output / "completed-processes.json", processes)
            complete_process(receipt, directory)
            current_resources = resources.observation(output, output)
            resource_observations.append(dict(stage=stage["name"] + ":after", observation=current_resources))
            save(output / "resource-observations.json", resource_observations)
            stage_resources = json.loads((directory / "resource-report.json").read_bytes())
            need(receipt.get("resource_violation") is None
                 and stage_resources["actual_process_resource_violation"] is None
                 and stage_resources["final_resource_violation"] is None
                 and stage_resources["profile"] == limits
                 and resources.violation(current_resources, limits) is None,
                 "complete2s sampled original process resource proof and final stage bounds")
        need(bound is not None, "all native populations preceded by full actual four-build binding")
        populations = check_results(output, bound)
        after = bind_build(output)
        save(output / "complete-build-after.json", after)
        need(after == bound, "all source/object/stream/native/report and nested baseline proofs unchanged")
        need(reference_before == {name: reference_census(output / name) for name in reference_before},
             "every fresh reference byte unchanged through all native and pure populations")
        after_lock, current = fixed_inputs()
        need(after_lock == lock and current == before, "all fixed original and reconstructed producers unchanged")
        for relative, expected in before.items():
            need(identity(captures / relative) == expected, "every initial whole source copy unchanged")
        observed_raw = (GATES / "execution-lock.json").read_bytes()
        need(observed_raw == (output / "cold-observation/observed-execution-lock.json").read_bytes(),
             "the sole generated producer is exactly the actual observed cold identity")
        observed = json.loads(observed_raw)
        report = dict(schema="heptatorch.common2711.fresh-hosted-native-and-pure.v1", status=STATUS,
            source_sha256=SOURCE, native_sha256=observed["native_sha256"], functions=2711,
            native_units=observed["units"], portable_native_inputs=observed["portable_inputs"],
            complete_cold_builds=[2671,2678,2699,2711], all_current_objects_cold_compiled=True,
            populations=populations, processes=processes,
            complete_build_before=identity(output / "complete-build-before.json"),
            complete_build_after=identity(output / "complete-build-after.json"),
            identical_complete_build_before_and_after=True, all_inputs_unchanged=True,
            fresh_actual_Torch_executed=True, historical_reference_numerical_qualification_reused=False,
            whole_official_wheel_and_fresh12567_member_installation_read=True,
            original_native_and_pure_driver_files_modified=False,
            generated_execution_lock=identity(GATES / "execution-lock.json"),
            full_fresh_oracle_retained_in_evidence=True, hosted_resource_profile=limits,
            hosted_resource_observations=resource_observations,
            complete_stage_resource_reports={row["name"]: identity(output / "processes" / row["name"]
                / "resource-report.json") for row in processes},
            all_original35_groups_qualified=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(dict(status=STATUS, functions=2711, populations=[8,300],
                              fresh_actual_Torch_calls=[40,1500], processes=len(processes)), sort_keys=True))
    except BaseException:
        save(output / "failure.json", dict(schema="heptatorch.common2711.fresh-hosted-failure.v1",
            status="FAIL_COMPLETE_FRESH_HOSTED_ATTEMPT_PRESERVED", traceback=traceback.format_exc(),
            completed_processes=processes, input_before=before, outputs_deleted=False,
            hosted_resource_profile=limits, resource_observations=resource_observations))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(ROOT.parent)
         and not output.is_relative_to(ROOT) and output != ROOT.parent and not output.exists(),
         "fresh explicit evidence root outside all immutable repository inputs")
    lock, before = fixed_inputs()
    plan = make_plan(output, lock, before)
    if args.plan:
        print(json.dumps(plan, sort_keys=True, indent=2))
    else:
        execute(output, lock, before, plan)


if __name__ == "__main__":
    main()
