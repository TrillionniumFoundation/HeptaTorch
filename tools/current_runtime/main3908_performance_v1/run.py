#!/usr/bin/env python3
"""Bounded, same-host observations of the two complete original build/application pipelines."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / "tools/current_runtime/main3884_call_forwarders_native_v1"
COMMON = dict(bytes=6306, sha256="39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8")
raw = (NATIVE / "common.py").read_bytes()
if dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != COMMON:
    raise ValueError("entire unchanged native common")
C = types.ModuleType("main3908_performance_original_common")
C.__file__ = str(NATIVE / "common.py")
exec(compile(raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need((NATIVE / "common.py").read_bytes() == raw, "whole common unchanged during import")
NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")
COUNT_KEYS = ("cases", "cycles", "snapshots", "fields", "frames")
CONTEXT_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
                "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")


def context():
    import os
    values = {key: os.environ[key] for key in CONTEXT_KEYS if key in os.environ}
    C.need(set(values) == set(CONTEXT_KEYS)
           and values["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch",
           "complete real official context; no synthetic environment injection")
    return values


def original_report(inputs, root, relative):
    path = C.relative(root, relative)
    C.need(path.stat().st_size <= 64 * 1024 * 1024,
           "explicit performance metadata read bound, without changing an original producer")
    raw = inputs.read(path)
    return C.decode(raw), C.identity(raw)


def activation(inputs, contract):
    C.need(contract["execution_enabled"] is True,
           "performance remains disabled until complete actual3908 behavior qualification")
    row = contract["required_current_behavior_qualification"]
    C.need(type(row) is dict and row["publication"] and len(row["publication"]) == 40,
           "actual independently published current behavior receipt")
    raw = inputs.read(C.relative(ROOT, row["path"]), row["identity"])
    q = C.decode(raw)
    C.need(q["schema"] == "heptatorch.main3908.original48.actual-performance-prerequisite.v1"
           and q["status"] == "PASS_COMPLETE_ORIGINAL48_ACTUAL_RECEIPT"
           and q["source"] == contract["variants"]["main3908"]["source"]
           and q["Owner_source"] == contract["Owner_source"]
           and q["complete_original_report_bytes_received"] is True
           and q["all_original_numeric_and_resource_predicates_passed"] is True
           and q["official_success_alone_used"] is False
           and q["expected_populations"] == contract["expected_populations"]
           and q["runtime_image"] == row["runtime_image"],
           "complete received original behavior prerequisite; never infer it from a run summary")
    C.need(set(q["whole_qualification_inputs"]) == {"original_application_report", "host_input",
                                                  "host_program", "host_result"},
           "complete original report and independently replayed host evidence")
    for role, item in q["whole_qualification_inputs"].items():
        body = inputs.read(C.relative(ROOT, item["path"]), item["identity"])
        if role == "original_application_report":
            actual = C.decode(body)
            C.need(actual["status"] == contract["variants"]["main3908"]["application_status"]
                   and actual["source"] == contract["variants"]["main3908"]["source"]
                   and actual["all_inputs_unchanged"] is True
                   and actual["actual_total_native_case_processes"] == 96
                   and actual["actual_cycles"] == 768
                   and actual["actual_snapshots"] == 18880
                   and actual["actual_public_fields"] == 226560
                   and actual["actual_frames"] == 75968,
                   "whole original current application report and all complete counts")
    return C.identity(raw)


def bind_variants(inputs, contract, base, upstream, historical):
    C.need(base == ROOT / ".toolchain/object-stream-baseline"
           and upstream == ROOT / ".toolchain/hepta"
           and historical == ROOT / ".toolchain/step3884-historical-reference"
           and all(path.resolve(strict=True) == path for path in (base, upstream, historical)),
           "the three exact original complete source checkouts")
    variants = {}
    for name in ("main3884", "main3908"):
        fixed = contract["variants"][name]
        native_root = C.relative(ROOT, fixed["native_namespace"])
        app_root = C.relative(ROOT, fixed["application_namespace"])
        native_raw = inputs.read(native_root / "contract.json", fixed["native_contract"])
        app_raw = inputs.read(app_root / "contract.json", fixed["application_contract"])
        native, app = C.decode(native_raw), C.decode(app_raw)
        C.need(native["candidate"] == app["source"] == fixed["source"]
               and native["compiler"] == contract["compiler"]
               and native["linker"] == contract["linker"]
               and native["Owner_source"] == app["Owner_source"] == contract["Owner_source"]
               and native["limits"] == contract["native_limits"]
               and native["source_partition_limits"] == contract["source_partition_limits"]
               and app["original_resource_limits"] == contract["application_resource_limits"]
               and app["combined_expected_populations"]["both_images"] == contract["expected_populations"],
               "complete fixed source, tools, Owner, original budgets and original48 cases " + name)
        C.need(app["native_producer"]["contract"] == fixed["native_contract"]
               and native["baseline_commit"] == contract["baseline_commit"]
               and native["upstream_commit"] == contract["upstream_commit"],
               "all original source and toolchain lineages " + name)
        for path, pin in native["local_inputs"].items():
            inputs.read(C.relative(native_root, path), pin)
        for path, pin in app["local_inputs"].items():
            inputs.read(C.relative(app_root, path), pin)
        R = inputs.module(native_root / "run.py", "performance_original_run_" + name,
                          native["local_inputs"]["run.py"])
        A = inputs.module(app_root / "controller.py", "performance_original_application_" + name,
                          app["local_inputs"]["controller.py"])
        C.need(R.NORMAL == NORMAL and R.workflow_context() == context(),
               "the complete original phases and unchanged official context " + name)
        variants[name] = dict(fixed=fixed, native=native, app=app, run=R, application=A,
                              native_root=native_root, app_root=app_root)
    left, right = variants["main3884"], variants["main3908"]
    for path in ("original16/cases.json", "f32step16/cases.json", "f64step16/cases.json"):
        C.need(inputs.read(left["app_root"] / path) == inputs.read(right["app_root"] / path),
               "every complete original case byte shared by both variants: " + path)
    C.need(left["native"]["original_global_source_prediction"] ==
           dict(threshold=32768, predicate="external_calls < 32768", external_calls=40265, accepted=False)
           and right["native"]["original_global_source_prediction"] ==
           dict(threshold=32768, predicate="external_calls < 32768", external_calls=32732, accepted=True),
           "original baseline strict-gate refusal preserved separately from candidate acceptance")
    return variants


def full_tools(inputs, variant_root, contract):
    compiler = variant_root / "streamed-linker/toolchain/hepta-stack-budget/native/stack-module-compiler"
    linkers = {side: variant_root / "streamed-linker" / ("cold-" + side)
                     / "generator-session-linker-object-stream" for side in ("a", "b")}
    facts = {}
    for key, path, pin in [("compiler", compiler, contract["compiler"])] + [
            ("linker-" + side, path, contract["linker"]) for side, path in linkers.items()]:
        raw = inputs.read(path, pin)
        facts[key] = dict(path=str(path), identity=C.identity(raw), physical=inputs.facts[str(path)])
    return facts


def verify_cold(inputs, name, variant, root, required_image):
    cold, pin = original_report(inputs, root, "cold/result.json")
    units = variant["native"]["units"]
    C.need(cold["status"] == variant["run"].EXPECTED["cold"][1]
           and cold["source"] == variant["fixed"]["source"]
           and cold["functions"] == variant["native"]["functions"]
           and cold["units_per_cold"] == units
           and cold["independently_produced_objects"] == 2 * units
           and cold["application_compiler_linker_children"] == 2 * (units + 1)
           and cold["separately_recorded_fresh_linker_children"] == 8
           and cold["all_fixed_inputs_unchanged"] is True
           and len(cold["complete_compared_files"]) == 4 + 2 * units,
           "entire original accepted double-cold result and actual process/product population")
    C.need(cold["original_global_source_prediction_accepted"] ==
           variant["native"]["original_global_source_prediction"]["accepted"]
           and cold["predicted_external_source_calls"] ==
           variant["native"]["original_global_source_prediction"]["external_calls"],
           "each original source prediction is preserved; no baseline refusal reclassification")
    if name == "main3908":
        C.need(cold["actual_ELF_relocation_rows_independently_counted_here"] is True
               and cold["actual_ELF_relocation_rows_per_cold"] == 32732
               and cold["unchanged_strict_global_relocation_limit"] == 32768
               and cold["native"] == required_image,
               "actual current strict ELF/stack gate and independently qualified image")
    images, builds, processes = {}, {}, {}
    for side in ("a", "b"):
        path = root / "cold" / side / "native"
        raw = inputs.read(path / "heptatorch", cold["native"])
        build, build_pin = original_report(inputs, path, "build.json")
        C.need(build_pin == cold["original_build_reports"][side]
               and build["native_bytes"] == len(raw)
               and build["native_sha256"] == C.identity(raw)["sha256"]
               and len(build["units"]) == units
               and len(build["processes"]) == units + 1
               and build["limits"] == variant["native"]["limits"],
               "all complete original per-image build reports and actual unchanged limits")
        images[side] = dict(path=str(path / "heptatorch"), identity=C.identity(raw),
                            physical=inputs.facts[str(path / "heptatorch")])
        builds[side] = build_pin
        processes[side] = build["processes"]
    C.need(inputs.raw[images["a"]["path"]] == inputs.raw[images["b"]["path"]]
           and (images["a"]["physical"]["stat"]["st_dev"], images["a"]["physical"]["stat"]["st_ino"])
           != (images["b"]["physical"]["stat"]["st_dev"], images["b"]["physical"]["stat"]["st_ino"]),
           "whole identical current double-cold executable bytes and distinct actual files")
    return dict(complete_cold_report=pin, native=cold["native"], images=images,
                complete_build_reports=builds,
                complete_original_native_process_rows=processes,
                complete_original_partition_native_supervisor_rows=cold["supervised_processes"],
                original_global_source_prediction=variant["native"]["original_global_source_prediction"],
                original_acceptance_predicates_executed=True,
                individual_native_process_rows_have_CPU_measurements=False)


def run_application(variant, root, base, upstream, historical):
    previous = sys.argv
    try:
        sys.argv = [str(variant["app_root"] / "controller.py"),
            "--producer-root", str(ROOT), "--gate-root", str(root),
            "--base", str(base), "--upstream", str(upstream),
            "--historical-root", str(historical),
            "--output", str(root / "applications/step16x2"),
            "--contract-sha256", variant["fixed"]["application_contract"]["sha256"]]
        return variant["application"].main()
    finally:
        sys.argv = previous


def verify_application(inputs, variant, root, code, cold, contract):
    actual, pin = original_report(inputs, root, "applications/step16x2/report.json")
    expected = contract["expected_populations"]
    values = (actual.get("actual_total_native_case_processes"), actual.get("actual_cycles"),
              actual.get("actual_snapshots"), actual.get("actual_public_fields"),
              actual.get("actual_frames"))
    C.need(code == 0 and actual["status"] == variant["fixed"]["application_status"]
           and actual["source"] == variant["fixed"]["source"]
           and actual["contract"] == variant["fixed"]["application_contract"]
           and actual["all_inputs_unchanged"] is True
           and actual["historical_reference_reexecuted"] is False
           and actual["Torch_executed"] is False
           and actual["old_image_qualification_inherited"] is False
           and values == tuple(expected[key] for key in COUNT_KEYS),
           "every original48 case, exact public field, negative boundary and resource predicate")
    C.need(set(actual["images"]) == {"a", "b"}
           and all(actual["images"][side]["identity"] == cold["native"] for side in ("a", "b")),
           "actual application used the two complete executables just built in this workspace")
    return dict(complete_application_report=pin, expected_counts=expected,
                actual_counts=dict(zip(COUNT_KEYS, values)), images=actual["images"],
                complete_original_report_path=str(root / "applications/step16x2/report.json"),
                all_original_comparison_and_resource_predicates_executed=True,
                complete_original_application_phase_rows=actual["phases"],
                complete_original_profile_receipts=actual["profiles"],
                complete_original_adam16_extension=actual["original_adam16"],
                individual_original_phase_CPU_inferred=False,
                current_reference_reexecuted=False, archived_reference_reused=True)


def observe(metrics, variant, phase, root, action, verify):
    row = dict(schema="heptatorch.main3908.actual-performance-observation.v1",
               variant=variant, phase=phase, accepted=False,
               action_returned=False, raw_before=None, raw_after=None, delta=None,
               host_before=None, host_after=None, verification=None,
               complete_failure=None, measurement_failure=None, verification_failure=None)
    path = root / "observations" / (phase + "-" + variant + ".json")
    value = None
    try:
        row["host_before"] = metrics.host()
        C.save(path, row)
        row["raw_before"] = metrics.snapshot()
        try:
            value = action()
            row["action_returned"] = True
        except BaseException:
            row["complete_failure"] = traceback.format_exc()
        finally:
            try:
                row["raw_after"] = metrics.snapshot()
                row["host_after"] = metrics.host()
                metrics.same_machine(row["host_before"], row["host_after"])
                row["delta"] = metrics.delta(row["raw_before"], row["raw_after"])
            except BaseException:
                row["measurement_failure"] = traceback.format_exc()
            C.save(path, row)
        if row["action_returned"] and row["measurement_failure"] is None:
            try:
                row["verification"] = verify(value)
                row["accepted"] = True
            except BaseException:
                row["verification_failure"] = traceback.format_exc()
    except BaseException:
        row["measurement_failure"] = traceback.format_exc()
    finally:
        C.save(path, row)
    return row


def execute(args):
    C.environment()
    root = args.output.absolute()
    base, upstream, historical = (getattr(args, key).absolute()
                                  for key in ("base", "upstream", "historical_root"))
    C.need(not root.exists() and root.parent.resolve(strict=True) == root.parent
           and not root.is_relative_to(ROOT) and not ROOT.is_relative_to(root),
           "fresh canonical performance output separate from every source checkout")
    root.mkdir()
    (root / "observations").mkdir()
    report = dict(schema="heptatorch.main3908.same-host-original48-performance.v1",
        status="FAIL_OR_INCOMPLETE", context=context(),
        source_only_preparation_is_not_performance=True,
        phases=[], observations=[], comparisons={}, complete_failure=None,
        cleanup_failures=[], original_failure_conclusions_changed=False,
        old_global_source_refusal_reclassified=False, Torch_executed=False,
        current_reference_reexecuted=False, samples_per_variant=1, warmup_runs=0,
        build_order=["main3884", "main3908"], application_order=["main3908", "main3884"],
        isolated_HIA_call_cost_measured=False, statistical_significance_assessed=False,
        faster_conclusion=False, qualification="HOLD")
    inputs, variants, successful_preparation, cold = C.Inputs(), {}, set(), {}
    code = 1
    try:
        contract_raw = inputs.read(HERE / "contract.json")
        C.need(C.identity(contract_raw)["sha256"] == args.contract_sha256,
               "complete externally pinned performance contract")
        contract = C.decode(contract_raw)
        C.need(contract["schema"] == "heptatorch.main3908.same-host-performance-contract.v1"
               and contract["sampling"] == dict(
                   samples_per_variant=1, warmup_runs=0,
                   build_order=["main3884", "main3908"],
                   application_order=["main3908", "main3884"])
               and contract["original_components_modified"] is False,
               "one explicit bounded sampling plan and unchanged original pipelines")
        for path, pin in contract["local_inputs"].items():
            inputs.read(C.relative(HERE, path), pin)
        for path, pin in contract["repository_inputs"].items():
            inputs.read(C.relative(ROOT, path), pin)
        metrics = inputs.module(HERE / "metrics.py", "main3908_performance_metrics",
                                contract["local_inputs"]["metrics.py"])
        report["contract"] = C.identity(contract_raw)
        report["activation"] = activation(inputs, contract)
        workflow_path = C.relative(ROOT, contract["workflow_path"])
        workflow_raw = inputs.read(workflow_path)
        report["actual_performance_workflow"] = dict(
            path=str(workflow_path), identity=C.identity(workflow_raw),
            physical=inputs.facts[str(workflow_path)], context=context())
        variants = bind_variants(inputs, contract, base, upstream, historical)
        report["complete_original_component_workflows"] = {}
        for name, variant in variants.items():
            path = C.relative(ROOT, variant["native"]["workflow_path"])
            data = inputs.read(path)
            report["complete_original_component_workflows"][name] = dict(
                path=str(path), identity=C.identity(data), physical=inputs.facts[str(path)],
                interpretation="Pinned original component source; this is not the executing workflow.")
        interpreter = Path(sys.executable).resolve(strict=True)
        interpreter_raw = inputs.read(interpreter)
        report["complete_actual_observer_interpreter"] = dict(path=str(interpreter),
            identity=C.identity(interpreter_raw), physical=inputs.facts[str(interpreter)])
        report["initial_host"] = metrics.host()
        C.save(root / "run.json", report)
        # Source admission and toolchain preparation are original complete stages, outside timed cold samples.
        for name in report["build_order"]:
            variant = variants[name]
            target = root / name
            try:
                for phase in NORMAL[:-1]:
                    row = dict(variant=name, phase=phase, status="STARTED")
                    report["phases"].append(row)
                    C.save(root / "run.json", report)
                    value = variant["run"].execute(phase, target, base, upstream, variant["native"])
                    C.need(value["status"] == "PASS", "complete original prerequisite phase")
                    row.update(status="PASS", complete_original_phase=value)
                    C.save(root / "run.json", report)
                variant["complete_actual_tools"] = full_tools(inputs, target, contract)
                successful_preparation.add(name)
            except BaseException:
                report["phases"].append(dict(variant=name, phase="preparation-failure",
                    status="FAIL", complete_failure=traceback.format_exc()))
                C.save(root / "run.json", report)
        if successful_preparation == {"main3884", "main3908"}:
            # Both toolchains were independently built. Compare the actual entire tools, not filenames.
            for key in ("compiler", "linker-a", "linker-b"):
                left = variants["main3884"]["complete_actual_tools"][key]["path"]
                right = variants["main3908"]["complete_actual_tools"][key]["path"]
                C.need(inputs.raw[left] == inputs.raw[right],
                       "same entire actual fixed tool for both source variants: " + key)
            report["complete_actual_tools"] = {
                name: variant["complete_actual_tools"] for name, variant in variants.items()}
        else:
            C.need(False, "both complete original toolchain preparations must pass before timing")
        for name in report["build_order"]:
            variant, target = variants[name], root / name
            row = observe(metrics, name, "double-cold", root,
                lambda: variant["run"].execute("cold", target, base, upstream, variant["native"]),
                lambda result: verify_cold(inputs, name, variant, target,
                    contract["required_current_behavior_qualification"]["runtime_image"]))
            report["observations"].append(row)
            if row["accepted"]:
                cold[name] = row["verification"]
            C.save(root / "run.json", report)
        for name in report["application_order"]:
            if name not in cold:
                report["phases"].append(dict(variant=name, phase="original48-application",
                    status="NOT_ATTEMPTED_NO_ACCEPTED_COLD_BUILD"))
                continue
            variant, target = variants[name], root / name
            row = observe(metrics, name, "original48-application", root,
                lambda: run_application(variant, target, base, upstream, historical),
                lambda result: verify_application(inputs, variant, target, result, cold[name], contract))
            report["observations"].append(row)
            C.save(root / "run.json", report)
        C.need(len(report["observations"]) == 4
               and all(row["accepted"] for row in report["observations"]),
               "both entire original double-cold and original48 pipelines completed successfully")
        for phase in ("double-cold", "original48-application"):
            pair = {row["variant"]: row for row in report["observations"] if row["phase"] == phase}
            report["comparisons"][phase] = metrics.describe_pair(pair["main3884"], pair["main3908"])
        report["all_timed_original_pipelines_passed"] = True
    except BaseException:
        report["complete_failure"] = traceback.format_exc()
    finally:
        # Preserve each original final custody phase even after an application failure.
        for name, variant in variants.items():
            target = root / name
            if not (target / "run.json").is_file():
                continue
            try:
                value = variant["run"].execute("custody", target, base, upstream, variant["native"])
                C.need(value["status"] == "PASS", "complete original final custody")
                report["phases"].append(dict(variant=name, phase="custody", status="PASS",
                                             complete_original_phase=value))
            except BaseException:
                report["cleanup_failures"].append(dict(variant=name, complete_failure=traceback.format_exc()))
        try:
            report["complete_unchanged_bound_inputs"] = inputs.finish()
            report["all_bound_inputs_physically_unchanged"] = True
        except BaseException:
            report["cleanup_failures"].append(dict(phase="whole-input-readback",
                                                   complete_failure=traceback.format_exc()))
        if (report.get("all_timed_original_pipelines_passed") is True
                and report["complete_failure"] is None and not report["cleanup_failures"]):
            report.update(status="PASS_COMPLETE_ORIGINAL_PIPELINES_WITH_ACTUAL_TIMING_OBSERVATIONS",
                          qualification="BOUNDED_SAME_HOST_OBSERVATIONS_ONLY")
            code = 0
        C.save(root / "run.json", report)
        print(C.canonical({key: report[key] for key in
              ("status", "qualification", "samples_per_variant", "warmup_runs",
               "faster_conclusion", "complete_failure", "cleanup_failures")}), flush=True)
    return code


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for key in ("base", "upstream", "historical-root", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    return execute(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
