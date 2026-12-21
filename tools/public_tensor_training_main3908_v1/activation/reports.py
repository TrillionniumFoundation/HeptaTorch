#!/usr/bin/env python3
"""Reapply original unified3960 SOURCE predicates and complete input identities."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
_common_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "9619f32ad59e181390bcf312117874f7002872eb22b8bf2cbb1c94b27cf42ce6":
    raise ValueError("complete unified3960 activation common")
C = types.ModuleType("training3960_activation_common_reports")
C.__file__ = str(HERE / "common.py")
exec(compile(_common_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def add(target, row, label):
    path = row["path"]
    C.E.canonical_relative(path)
    fixed = C.pin(row, C.E.MAX_FILE_BYTES)
    C.need(path not in target or target[path] == fixed, "ONE_SOURCE_IDENTITY_" + label)
    target[path] = fixed


def hia_expected(spec):
    template = C.decode(C.source_file(spec["dependencies"]["native_template"]))
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    checker = C.module(spec["dependencies"]["hia_checker"], "training3960_complete_HIA_checker")
    checker.validate_contract(source)
    expected = {}
    for row in (spec["dependencies"]["hia_checker"],spec["dependencies"]["source_contract"],
            source["original_builder"],source["manifest"],source["complete_plan_manifest"],
            source["complete_original_state_functions"],source["complete_changed_function_model"],
            source["structure"],source["SSA"],source["typed_calls"],
            source["probe_composer"],source["probe"]):
        add(expected,row,"HIA")
    for row in source["aggregate_parts"]+source["complete_units"]+source["parent_units"]:
        add(expected,row,"HIA")
    plan_index=C.decode(C.source_file(source["complete_plan_manifest"]))
    plan_parts=plan_index["ordered_parts"]
    C.need([row["ordinal"] for row in plan_parts]==list(range(len(plan_parts))),
           "COMPLETE_ORIGINAL_PLAN_PIECE_ORDER")
    base="tools/current_runtime/main3908_unified_f64_headroom_v1/"
    for row in plan_parts:
        add(expected,dict(row,path=base+row["path"]),"HIA")
    for name,fixed in expected.items():
        C.source_file(dict(path=name,**fixed))
    return template,source,expected

def reported_root(rows, suffix):
    matches = [name[:-len(suffix) - 1] for name in rows if name.endswith("/" + suffix)]
    C.need(len(matches) == 1 and matches[0].startswith("/") and "\\" not in matches[0],
           "ONE_RECORDED_REPOSITORY_ROOT")
    return matches[0]


def fact(row, identity, *, public=False, alternate=False, name=None):
    keys = {"identity", "physical"} | ({"path"} if public else set())
    C.need(type(row) is dict and set(row) == keys and C.equal(row["identity"], C.pair(identity)),
           "COMPLETE_RECORDED_INPUT_CONTENT_IDENTITY")
    if public:
        C.need(row["path"] == name, "RECORDED_PATH_AND_KEY_AGREE")
    C.validate_physical(row["physical"], identity["bytes"], alternate=alternate)


def hia_report(raw, spec, expected):
    value = C.decode(raw)
    C.need(value.get("schema") == "heptatorch.unified3960.actual-python-source.v1"
         and value.get("status") == "PASS_COMPLETE3960_SOURCE_ONLY"
         and value.get("source") == C.SOURCE and value.get("actual_CPython_SOURCE") is True
         and value.get("actual_compiler") is False and value.get("actual_linker") is False
         and value.get("actual_native") is False and value.get("actual_Torch") is False
         and value.get("actual_qualification_inherited") is False and value.get("native_image") is None
         and value.get("actual_native_qualification") == "HOLD" and "complete_failure" not in value,
         "ORIGINAL_HIA_SOURCE_SUCCESS_WITH_NO_NATIVE_QUALIFICATION")
    rows = value["complete_inputs"]
    C.need(type(rows) is dict and set(rows) == set(expected)
         and C.equal(rows, value["complete_inputs_after"]), "ENTIRE_HIA_INPUT_POPULATION_UNCHANGED")
    for name, fixed in expected.items():
        fact(rows[name], fixed)
    C.need(value["all_calls"] == 44405 and value["external_calls"] == 31812
         and value["native_definitions"] == 3988 and value["original_functions_bound"] == 35
         and value["whole_original_Owner_bound"] is True, "EXACT_HIA_COUNTS_AND_ORIGINAL_OWNER")
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    metrics = value["complete_unit_metrics"]
    C.need(type(metrics) is list and len(metrics) == 64
         and [row["name"] for row in metrics] == [row["name"] for row in source["complete_units"]],
         "COMPLETE_ORDERED_UNIT_METRICS")
    for row, fixed in zip(metrics, source["complete_units"]):
        C.need(C.equal(row["source"], C.pair(fixed)) and all(type(row[key]) is int and row[key] >= 0
            for key in ("functions", "blocks", "instructions", "all_calls", "external_calls", "imports")),
            "COMPLETE_UNIT_METRICS_CONTENT_AND_TYPES")
    C.need(sum(row["all_calls"] for row in metrics) == 44405
         and sum(row["external_calls"] for row in metrics) == 31812
         and sum(row["functions"] for row in metrics) == 3988
         and sum(row["imports"] for row in metrics) == value["imports"],
         "ALL64_REPORTED_CENSUS_ASSOCIATIONS")
    C.need(C.equal(value["original_builder"], source["original_builder"]),
           "ENTIRE_UNCHANGED_ORIGINAL_BUILDER_PIN")
    C.need(C.equal(value["new_packing_strategy"],source["packing_strategy"])
         and len(value["complete_new_unit_inverses"])==64
         and all(row["whole_inverse"] is True for row in value["complete_new_unit_inverses"])
         and len(value["complete_ordered_provider_ABIs"])==3971
         and len(value["complete_structure_and_SSA"])==3988
         and len(value["complete_typed_calls"])==3988
         and len(value["complete_original_DFS"])==3960
         and len(set(value["complete_original_DFS"]))==3960,
         "COMPLETE_NEW_PACKING_INVERSES_ABI_SSA_TYPED_CALLS_AND_ORIGINAL_DFS")
    controls=["old-source","old-population","native-enabled","old-image",
              "relaxed-call-limit","missing-unit","duplicate-unit","swapped-pieces"]
    C.need(value["complete_contract_controls"]==[
        dict(name=name,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL") for name in controls],
        "ALL_EIGHT_ORIGINAL_HIA_CONTRACT_CONTROLS")
    return value


def prepared_expected(spec, template, source, snap):
    repository, outputs = {}, {}
    for row in (spec["dependencies"]["native_template"], spec["dependencies"]["source_contract"],
                spec["dependencies"]["hia_checker"], source["manifest"],
                dict(path="tools/current_runtime/main3908_unified_training_native_v1/portable.py",
                     **template["local_inputs"]["portable.py"]),
                template["dependencies"]["probe_composer"],
                dict(path="tools/current_runtime/main3908_unified_training_native_v1/probe.hepta",
                     **template["probe"])):
        add(repository, row, "PREPARATION")
    for row in source["aggregate_parts"] + source["complete_units"]:
        add(repository, row, "PREPARATION")
    manifest = C.decode(C.source_file(source["manifest"]))
    outputs["source-check/source-report.json"] = C.identity(snap["data"]["native/source-check/source-report.json"])
    outputs["runtime.hepta"] = C.identity(snap["data"]["native/runtime.hepta"])
    materialized_manifest = C.identity(snap["data"]["native/manifest.json"])
    C.need(C.pair(outputs["runtime.hepta"]) == C.SOURCE
         and materialized_manifest == C.pin(source["manifest"], C.E.MAX_FILE_BYTES),
         "WHOLE_MATERIALIZED_SOURCE_AND_MANIFEST")
    for entry, fixed in zip(manifest["units"], source["complete_units"]):
        C.need(entry["name"] == fixed["name"] and entry["sha256"] == fixed["sha256"],
               "ORIGINAL_MANIFEST_AND_SOURCE_MODULE_ASSOCIATION")
        name = entry["path"]
        C.E.canonical_relative(name)
        C.need(name not in outputs, "UNIQUE_MATERIALIZED_UNIT_PATH")
        actual = C.identity(snap["data"]["native/" + name])
        C.need(actual == C.pin(fixed, C.E.MAX_FILE_BYTES), "WHOLE64_MATERIALIZED_UNIT_BYTES")
        outputs[name] = actual
    return repository, outputs


def preparation_report(raw, spec, template, source, snap):
    value = C.decode(raw)
    C.need(value.get("schema") == "heptatorch.unified3960.native-source-preparation.v1"
         and value.get("status") == "PASS_COMPLETE3960_NATIVE_SOURCE_PREPARATION_ONLY"
         and value.get("source") == C.SOURCE and value.get("original_Owner_unchanged") is True
         and value.get("actual_compiler") is False and value.get("actual_linker") is False
         and value.get("actual_native") is False and value.get("actual_Torch") is False
         and value.get("native_image") is None and value.get("old_image_qualification_transferred") is False
         and C.equal(value["complete_inputs"], value["complete_inputs_after"]),
         "ENTIRE_ORIGINAL_PREPARATION_SUCCESS_SOURCE_ONLY")
    C.need(value["packing_strategy"]==template["packing_strategy"]
        and value["original_compiler_bounds_preserved"] is True,
        "EXACT_NEW_STRATEGY_AND_ORIGINAL_COMPILER_BOUNDS")
    expected_repo, expected_output = prepared_expected(spec, template, source, snap)
    rows = value["complete_inputs"]
    repo_root = reported_root(rows, spec["dependencies"]["native_template"]["path"])
    output_root = reported_root(rows, "source-check/source-report.json")
    C.need(repo_root != output_root and not repo_root.startswith(output_root + "/")
         and not output_root.startswith(repo_root + "/"), "SEPARATE_RECORDED_SOURCE_OUTPUT")
    normalized = {}
    for name, row in rows.items():
        if name.startswith(repo_root + "/"):
            relative = name[len(repo_root) + 1:]
            C.need(relative in expected_repo, "ONLY_EXPECTED_PREPARATION_SOURCE_INPUT")
            wanted = expected_repo[relative]
            C.source_file(dict(path=relative, **wanted))
            key = "repository/" + relative
        else:
            C.need(name.startswith(output_root + "/"), "ONLY_EXPECTED_PREPARATION_OUTPUT_ROOT")
            relative = name[len(output_root) + 1:]
            C.need(relative in expected_output, "ONLY_EXPECTED_PREPARATION_GENERATED_INPUT")
            wanted = expected_output[relative]
            key = "source-output/" + relative
        C.need(key not in normalized, "UNIQUE_NORMALIZED_PREPARATION_INPUT")
        fact(row, wanted, alternate=True)
        normalized[key] = C.pair(wanted)
    C.need(set(normalized) == ({"repository/" + key for key in expected_repo}
           | {"source-output/" + key for key in expected_output}),
           "COMPLETE_PREPARATION_INPUT_SET")
    for key, name in (
        ("complete_source_facts", "native/complete-source-facts.json"),
        ("complete_qualification_facts", "native/qualification/complete-source-facts.json"),
        ("complete_Owner_probe_inverse", "native/qualification/composition.json"),
        ("original_source_check", "native/source-check/source-report.json")):
        C.need(C.equal(value[key], C.pair(C.identity(snap["data"][name]))),
               "ALL_PREPARATION_OUTPUT_REPORT_IDENTITIES")
    return value, normalized


def public_projection(value, spec):
    C.need(value.get("schema") == "heptatorch.training-unified.public-source-interface.v1"
         and value.get("status") == "PASS_COMPLETE_UNIFIED3960_PUBLIC_SOURCE_INTERFACE_ONLY"
         and value.get("actual_Python_SOURCE") is True and value.get("candidate_source") == C.SOURCE
         and value.get("actual_native") is False and value.get("actual_Torch") is False
         and value.get("actual_compiler") is False and value.get("actual_Owner_started") is False
         and value.get("native_image") is None and value.get("full_Optimizer_qualified") is False
         and value.get("full_Module_qualified") is False
         and value.get("full_training_qualified") is False
         and value.get("family_process_isolation") is True
         and value.get("old_image_qualification_transferred") is False
         and "error" not in value and C.equal(value["complete_inputs"], value["complete_inputs_after"]),
         "ENTIRE_PUBLIC_SOURCE_REPORT_WITH_NO_EXECUTION_PROMOTION")
    C.need(C.equal(value["source_contract"], C.pair(spec["dependencies"]["interface_contract"])),
           "EXACT_PUBLIC_INTERFACE_CONTRACT")
    rows = value["complete_inputs"]
    prefix = reported_root(rows, spec["dependencies"]["interface_contract"]["path"])
    bound = {}
    def inputs(mapping):
        C.need(type(mapping) is dict and mapping, "COMPLETE_SOURCE_INPUT_MAPPING")
        result = {}
        for name, row in mapping.items():
            C.need(name.startswith(prefix + "/"), "SAME_RECORDED_PUBLIC_REPOSITORY")
            relative = name[len(prefix) + 1:]
            C.E.canonical_relative(relative)
            raw, unused = C.E.read_regular(C.ROOT, relative)
            wanted = C.identity(raw)
            fact(row, wanted, public=True, name=name)
            C.need(relative not in result, "UNIQUE_NORMALIZED_PUBLIC_PATH")
            result[relative] = C.pair(wanted)
            bound[relative] = C.pair(wanted)
        return result
    def project(obj):
        if type(obj) is dict:
            return {key: inputs(item) if key in ("complete_inputs", "complete_inputs_after")
                    else project(item) for key, item in obj.items()}
        if type(obj) is list:
            return [project(item) for item in obj]
        return obj
    projected = project(value)
    return projected, bound


def compare_public(prior_raw, fresh_raw, spec):
    prior, prior_inputs = public_projection(C.decode(prior_raw), spec)
    fresh, fresh_inputs = public_projection(C.decode(fresh_raw), spec)
    C.need(C.equal(prior, fresh), "ALL_PUBLIC_SOURCE_FIELDS_EXCEPT_SEPARATE_PHYSICAL_SNAPSHOTS")
    C.need(C.equal(prior_inputs, fresh_inputs), "COMPLETE_PUBLIC_SOURCE_INPUT_SET")
    return {"whole_prior_report": C.identity(prior_raw), "whole_current_report": C.identity(fresh_raw),
            "complete_source_inputs": prior_inputs, "complete_semantic_projection": C.identity(C.encode(prior)),
            "original_physical_fields_retained_in_both_whole_reports": True,
            "only_projection": "seven physical fields and absolute repository prefix; all content fields exact"}


def apply_original_native_gate(spec, ctx, snap, output, *, source_directory):
    template, source, expected = hia_expected(spec)
    report = snap["data"]["native/source-check/source-report.json"]
    hia_report(report, spec, expected)
    prepared, normalized = preparation_report(snap["data"]["native/source.json"],
                                               spec, template, source, snap)
    prior_path = C.ROOT / C.prior_report_path(ctx)
    C.need(not prior_path.exists(), "FRESH_SAME_RUN_SOURCE_REPORT_RECEIPT_PATH")
    prior_path.parent.mkdir(parents=True, exist_ok=False)
    C.E.write_new(prior_path, report)
    # This temporary descriptor invokes only the unchanged report-reader function.
    # It is never installed or returned as a native execution contract.
    candidate = dict(template, native_execution_enabled=True, actual_source_qualification={
        "schema": "heptatorch.unified3960.actual-source-qualification.v1",
        "status": "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY",
        "publication": ctx["commit"], "source_publication": ctx["commit"],
        "candidate_source": C.SOURCE, "native_qualification_granted": False,
        "complete_source_report": dict(path=C.prior_report_path(ctx), **C.identity(report)),
        "candidate_for_unchanged_SOURCE_predicates_only": True,
    })
    B = C.module(spec["dependencies"]["native_build"], "training3960_original_source_admission_only")
    original_inputs = B.C.Inputs()
    returned = B.source_admission(candidate, source_directory, original_inputs)
    C.need(returned is candidate["actual_source_qualification"]
         and C.equal(original_inputs.rows, original_inputs.recheck()), "WHOLE_UNCHANGED_BUILD_SOURCE_GATE")
    C.need(C.identity(C.source_file(spec["dependencies"]["native_template"]))
           == C.pin(spec["dependencies"]["native_template"], C.E.MAX_FILE_BYTES),
           "SOURCE_TEMPLATE_WAS_NOT_ACTIVATED")
    return {"complete_HIA_report": C.identity(report),
            "complete_preparation_report": C.identity(snap["data"]["native/source.json"]),
            "complete_HIA_source_inputs": expected,
            "complete_preparation_inputs": normalized,
            "original_build_source_admission_reapplied": True,
            "complete_original_reader_inputs": original_inputs.rows,
            "actual_compiler": False, "actual_native": False, "native_contract_installed": False}


def admit_reports(spec, ctx, snap, output):
    native = apply_original_native_gate(spec, ctx, snap, output,
                                       source_directory=snap["root"] / "native")
    P = C.module(spec["dependencies"]["public_checker"], "training3960_unchanged_public_source_check")
    args = types.SimpleNamespace(contract_sha256=spec["dependencies"]["interface_contract"]["sha256"],
                                 output=output / "public-source-recheck")
    P.check(args)
    fresh = C.E.read_regular(args.output, "source.json")[0]
    public = compare_public(snap["data"]["public/source.json"], fresh, spec)
    C.E.recheck(snap)
    return {"schema": "heptatorch.training-unified.complete-same-run-source-admission.v1",
            "status": "PASS_COMPLETE_ORIGINAL_SOURCE_REPORTS_AND_PREDICATES",
            "context": ctx, "candidate_source": C.SOURCE,
            "native_source": native, "public_source": public,
            "actual_CPython_SOURCE_reapplied": True,
            "actual_compiler": False, "actual_native": False, "actual_Torch": False,
            "native_qualification_granted": False, "image": None}
