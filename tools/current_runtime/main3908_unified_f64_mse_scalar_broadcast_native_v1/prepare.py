#!/usr/bin/env python3
"""Materialize only the exact published4005 source and original Owner/probe."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8bf5c465f79e37dbd39cf3a7908e12d696e727f304b6c54fc03c22f0302cbec2":
    raise ValueError("complete own4005 common source")
C = types.ModuleType("unified4005_preparation_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def prepare(spec, output, inputs):
    source_pin = spec["source_contract"]
    source = C.decode(inputs.bind(C.relative(C.ROOT, source_pin["path"]), source_pin))
    C.need(source["source"] == spec["candidate_source"]
           and source["complete_counts"]["core_functions"] == 4005
           and source["complete_counts"]["all_calls"] == 45141
           and source["complete_counts"]["external_calls"] == 32455
           and source["native_execution_enabled"] is False and source["native_image"] is None
           and source["packing_strategy"] == spec["packing_strategy"]
           and spec["packing_limits"] == {"functions":256,"blocks":2560,"instructions":8192},
           "complete immutable own4005 SOURCE descriptor, no prior image")
    checker_pin = spec["source_checker"]
    checker = inputs.module(C.relative(C.ROOT, checker_pin["path"]), checker_pin,
                            "unified4005_original_complete_source_checker")
    checked = output / "source-check"
    checked.mkdir()
    checker.run(checked)
    report_raw = inputs.bind(checked / "source-report.json")
    report = C.decode(report_raw)
    C.need(report["schema"] == "heptatorch.mse4005.scalar-broadcast-actual-python-source.v1"
           and report["status"] == "PASS_COMPLETE_MSE_SCALAR_BROADCAST_SOURCE_ONLY"
           and report["source"] == spec["candidate_source"]
           and report["actual_CPython_SOURCE"] is True
           and report["actual_compiler"] is False and report["actual_native"] is False,
           "original complete4005 source checker executed in this preparation")
    source_bind = lambda pin: inputs.bind(C.relative(C.ROOT,pin["path"]),pin)
    checker.validate_complete_source_report(report,source,source_bind)
    manifest_raw = inputs.bind(C.relative(C.ROOT, source["manifest"]["path"]), source["manifest"])
    manifest = C.decode(manifest_raw)
    C.need(C.identity(manifest_raw) == {k:spec["candidate_manifest"][k] for k in ("bytes","sha256")},
           "one new manifest without old object/image pins")
    plan_manifest = C.decode(source_bind(source["complete_plan_manifest"]))
    plan_raw = checker.read_saved_parts(plan_manifest,source["complete_plan_identity"],7,
        "tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/complete-plan.json",source_bind)
    plan = C.decode(plan_raw)
    B = inputs.module(HERE / "portable.py", spec["local_inputs"]["portable.py"],
                      "unified4005_original_portable")
    aggregate, reconstruction = checker.reconstruct_current_aggregate(source,plan,B,source_bind)
    C.need(C.identity(aggregate) == spec["candidate_source"]
           and reconstruction == report["complete_current_source_reconstruction"],
           "whole current source reconstructed by the same strict64-unit reader")
    C.write_bytes(output / "runtime.hepta", aggregate)
    C.write_bytes(output / "manifest.json", manifest_raw)
    fixed = {row["name"]:row for row in source["complete_units"]}
    C.need(len(fixed) == 64 and [row["name"] for row in manifest["units"]]
           == [row["name"] for row in source["complete_units"]], "exact source and module order")
    for row in manifest["units"]:
        pin = fixed[row["name"]]
        raw = inputs.bind(C.relative(C.ROOT, pin["path"]), pin)
        C.need(C.identity(raw)["sha256"] == row["sha256"], "manifest/whole-unit identity")
        C.write_bytes(C.relative(output, row["path"]), raw)
    runtime, units, summary = B.check_sources(manifest, output, inputs.bind)
    C.need(C.identity(runtime) == spec["candidate_source"]
           and summary["functions"] == 4005 and summary["units_planned"] == 64
           and summary["global_exports"] == 4016
           and summary["complete_core_bodies_matched"] == 4005,
           "unchanged original whole-runtime builder gate after materialization")
    probe_pin = spec["dependencies"]["probe_composer"]
    Q = inputs.module(C.relative(C.ROOT, probe_pin["path"]), probe_pin,
                      "unified4005_original_probe_composer")
    records = [dict(name=entry["name"], path=entry["path"], raw=raw, parsed=parsed)
               for entry,raw,parsed in units]
    facts = Q.check_global(B, records, C, spec["packing_limits"], 32768)
    C.need(facts["source_call_prediction"]["all_calls"] == 45141
           and facts["source_call_prediction"]["external_calls"] == 32455
           and facts["total_native_defined_functions"] == 4033,
           "all64 original ABI/provider/ordered imports/DAG and unchanged cap")
    C.need(units[-1][0]["name"] == "owners", "original complete Owner is last")
    probe = inputs.bind(HERE / "probe.hepta", spec["probe"])
    joint, parsed, ledger = Q.compose_sources(B, units[-1][1], probe, C)
    Q.check_inverse(joint, ledger, C)
    C.need(C.identity(joint) == spec["owners_probe"], "whole unchanged Owner/probe composition")
    variant = records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                                   raw=joint, parsed=parsed)]
    probe_facts = Q.check_global(B, variant, C, spec["packing_limits"], 32768)
    C.need(probe_facts["source_call_prediction"]["all_calls"] == 45149
           and probe_facts["source_call_prediction"]["external_calls"] == 32462,
           "separate qualification64 graph and strict external cap")
    C.write_bytes(output / "qualification/owners_probe.hepta", joint)
    C.write(output / "complete-source-facts.json", facts)
    C.write(output / "qualification/complete-source-facts.json", probe_facts)
    C.write(output / "qualification/composition.json", ledger)
    result = dict(schema="heptatorch.mse4005.scalar-broadcast-native-source-preparation.v1",
        status="PASS_COMPLETE_MSE_SCALAR_BROADCAST_NATIVE_SOURCE_PREPARATION_ONLY",
        source=spec["candidate_source"], original_source_check=C.identity(report_raw),
        complete_current_source_reconstruction=reconstruction,
        complete_immediate_component_inverse=report["complete_immediate_component_inverse"],
        complete_parent3997_loan_source_report=report["complete_parent3997_loan_source"]["complete_report_identity"],
        all_six_source_inverse_layers_completed=True,
        packing_strategy=source["packing_strategy"], original_compiler_bounds_preserved=True,
        complete_original_source_summary=summary,
        source_calls=facts["source_call_prediction"],
        qualification_calls=probe_facts["source_call_prediction"],
        complete_source_facts=C.identity(C.encode(facts)),
        complete_qualification_facts=C.identity(C.encode(probe_facts)),
        complete_Owner_probe_inverse=C.identity(C.encode(ledger)),
        original_Owner_unchanged=True, actual_compiler=False, actual_linker=False,
        actual_native=False, actual_Torch=False, native_image=None,
        old_image_qualification_transferred=False, complete_inputs=inputs.rows,
        complete_inputs_after=inputs.recheck())
    C.write(output / "source.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh complete source preparation")
    output.mkdir(parents=True)
    try:
        result = prepare(spec, output, inputs)
    except BaseException:
        C.write(output / "preparation-failure.json", dict(status="FAIL_COMPLETE_PREPARATION",
                complete_traceback=traceback.format_exc(), complete_inputs=inputs.rows,
                actual_native=False, qualification_granted=False))
        raise
    print(json.dumps(dict(status=result["status"], source=result["source"],
                          actual_native=False), sort_keys=True))


if __name__ == "__main__":
    main()
