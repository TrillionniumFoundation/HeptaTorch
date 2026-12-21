#!/usr/bin/env python3
"""Reapply exact3991 SOURCE and unchanged strict ancestor report predicates."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
_common_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "7e20c4d71f17f10ec1291854db4c805a1dd4db2cfb7c7dd680761b6c42f2f9b4":
    raise ValueError("complete unified3991 MSE activation common")
C = types.ModuleType("mse3991_activation_common_reports")
C.__file__ = str(HERE / "common.py")
exec(compile(_common_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def add(target, row, label):
    path = row["path"]
    C.E.canonical_relative(path)
    fixed = C.pin(row, C.E.MAX_FILE_BYTES)
    C.need(path not in target or target[path] == fixed, "ONE_SOURCE_IDENTITY_" + label)
    target[path] = fixed


def declared_input_sets(value, expected_counts):
    roles = ("current_source_report", "parent3963_source_report",
             "parent3960_source_report", "consumer_source_report",
             "complete_checkout_closure")
    C.need(value.get("schema") == "heptatorch.mse3991.complete-source-input-sets.v1"
           and value.get("status") == "SOURCE_ONLY_EXACT_DECLARED_RUNTIME_INPUTS"
           and value.get("actual_CPython") is False and value.get("actual_native") is False
           and value.get("actual_Torch") is False and value.get("logical_aggregate_reads") == 0
           and value.get("logical_plan_reads") == 0 and set(expected_counts) == set(roles),
           "EXACT_SOURCE_INPUT_DESCRIPTOR_WITHOUT_EXECUTION_QUALIFICATION")
    result = {}
    for role in roles:
        item, rows = value[role], value[role]["files"]
        C.need(type(rows) is list and type(item["count"]) is int
               and type(expected_counts[role]) is int
               and len(rows) == item["count"] == expected_counts[role] and rows,
               "COMPLETE_DECLARED_INPUT_COUNT_" + role)
        names = [row["path"] for row in rows]
        C.need(len(set(names)) == len(names) and names == sorted(names),
               "UNIQUE_ORDERED_SOURCE_PATHS_" + role)
        mapping = {}
        for row in rows:
            add(mapping, row, role)
        C.need(type(item["bytes"]) is int
               and item["bytes"] == sum(row["bytes"] for row in rows),
               "COMPLETE_DECLARED_INPUT_BYTE_CENSUS_" + role)
        result[role] = mapping
    current, closure = result["current_source_report"], result["complete_checkout_closure"]
    for role in ("parent3963_source_report", "parent3960_source_report"):
        parent = result[role]
        C.need(set(parent) <= set(current)
               and all(parent[path] == current[path] for path in parent),
               "ALL_PARENT_INPUTS_RETAINED_WITH_EXACT_IDENTITIES_" + role)
    C.need(set(result["parent3960_source_report"]) <= set(result["parent3963_source_report"])
           and all(result["parent3960_source_report"][path] == result["parent3963_source_report"][path]
                   for path in result["parent3960_source_report"]),
           "COMPLETE_ORDERED_SOURCE_PARENT_INPUT_RELATION")
    for role in roles[:-1]:
        C.need(set(result[role]) <= set(closure)
               and all(result[role][path] == closure[path] for path in result[role]),
               "COMPLETE_CHECKOUT_BINDING_" + role)
    return result

def hia_expected(spec):
    template = C.decode(C.source_file(spec["dependencies"]["native_template"]))
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    checker = C.module(spec["dependencies"]["hia_checker"], "mse3991_complete_HIA_checker")
    checker.validate_contract(source)
    declared = C.decode(C.source_file(spec["dependencies"]["complete_SOURCE_input_sets"]))
    sets = declared_input_sets(declared, spec["complete_SOURCE_input_counts"])
    expected = sets["current_source_report"]
    for name, fixed in expected.items():
        C.source_file(dict(path=name, **fixed))
    return template, source, expected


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
    C.need(value.get("schema") == "heptatorch.f64-mse.actual-python-source.v1"
         and value.get("status") == "PASS_COMPLETE_F64_MSE_SOURCE_ONLY"
         and value.get("source") == C.SOURCE and value.get("actual_CPython_SOURCE") is True
         and value.get("actual_compiler") is False and value.get("actual_linker") is False
         and value.get("actual_native") is False and value.get("actual_Torch") is False
         and value.get("actual_qualification_inherited") is False and value.get("native_image") is None
         and value.get("actual_native_qualification") == "HOLD" and "complete_failure" not in value,
         "ENTIRE_NEW_HIA_SOURCE_SUCCESS_WITH_NO_NATIVE_QUALIFICATION")
    rows = value["complete_inputs"]
    C.need(type(rows) is dict and set(rows) == set(expected)
         and C.equal(rows, value["complete_inputs_after"]), "ENTIRE_HIA_INPUT_POPULATION_UNCHANGED")
    for name, fixed in expected.items():
        fact(rows[name], fixed)
    C.need(type(value["all_calls"]) is int and value["all_calls"] == 44969
         and type(value["external_calls"]) is int and value["external_calls"] == 32313
         and type(value["native_definitions"]) is int and value["native_definitions"] == 4019
         and type(value["imports"]) is int and value["imports"] >= 0
         and value["original_functions_bound"] == 35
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
    C.need(sum(row["all_calls"] for row in metrics) == 44969
         and sum(row["external_calls"] for row in metrics) == 32313
         and sum(row["functions"] for row in metrics) == 4019
         and sum(row["imports"] for row in metrics) == value["imports"],
         "ALL64_REPORTED_CENSUS_ASSOCIATIONS")
    C.need(C.equal(value["original_builder"], source["original_builder"]),
           "ENTIRE_UNCHANGED_ORIGINAL_BUILDER_PIN")
    C.need(C.equal(value["new_packing_strategy"], source["packing_strategy"])
         and len(value["complete_new_unit_inverses"]) == 64
         and all(row["whole_inverse"] is True for row in value["complete_new_unit_inverses"])
         and sum(row["original"] == row["current"] for row in value["complete_new_unit_inverses"]) == 60
         and len(value["complete_ordered_provider_ABIs"]) == 4002
         and len(value["complete_structure_and_SSA"]) == 4019
         and len(value["complete_typed_calls"]) == 4019
         and sum(row["calls"] for row in value["complete_typed_calls"]) == 44969
         and len(value["complete_original_DFS"]) == 3991
         and len(set(value["complete_original_DFS"])) == 3991,
         "COMPLETE_NEW_PACKING_INVERSES_ABI_SSA_TYPED_CALLS_AND_DFS")
    controls = ["old-source","old-population","native-enabled","old-image",
                "relaxed-call-limit","missing-unit","duplicate-unit","changed-reconstruction"]
    C.need(value["complete_contract_controls"] == [
        dict(name=name,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL") for name in controls],
        "ALL_EIGHT_CURRENT_HIA_CONTRACT_CONTROLS")
    checker = C.module(spec["dependencies"]["hia_checker"], "mse3991_complete_report_predicates")
    checker.validate_complete_source_report(value, source, C.source_file)
    wrapper = value["complete_parent3963_source"]
    correction = source["reporting_successor"]
    C.need(C.equal(value["reporting_successor"], correction)
           and C.equal(correction, spec["reporting_chain"]["source_reporting_successor"])
           and wrapper["original_checker"] == source["immediate_parent_checker"]
           and wrapper["executed_checker"] == correction["parent_reporting_checker"]
           and wrapper["original_two_layer_checker_executed"] is False
           and wrapper["explicit_reporting_successor_executed"] is True
           and wrapper["original_checker_bytes_unchanged"] is True
           and wrapper["status"] == "PASS_EXPLICIT3963_REPORTING_SUCCESSOR_TWO_LAYER_SOURCE"
           and C.equal(wrapper["reporting_counter_successor"], correction["parent_reporting_proof"]),
           "EXPLICIT_CURRENT_AND_PARENT_REPORTING_PROVENANCE_WITHOUT_REWRITING_HISTORY")
    declared = C.decode(C.source_file(spec["dependencies"]["complete_SOURCE_input_sets"]))
    sets = declared_input_sets(declared, spec["complete_SOURCE_input_counts"])
    C.need(expected == sets["current_source_report"], "ONE_EXACT_CURRENT_REPORT_INPUT_SET")
    parent = value["complete_parent3963_source"]["complete_report"]
    previous_spec = C.decode(C.source_file(spec["dependencies"]["original3963_activation_contract"]))
    previous = C.module(spec["dependencies"]["original3963_reports"],
                        "mse3991_unchanged_strict3963_report_predicates")
    C.need(previous_spec["dependencies"]["source_contract"] == source["immediate_parent_contract"]
           and previous_spec["dependencies"]["hia_checker"]
               == spec["reporting_chain"]["executed_parent3963_checker"],
           "EXPLICIT_REPAIRED_PARENT_EXECUTION_AND_IMMUTABLE_PARENT_CONTRACT")
    previous.hia_report(checker.encode(parent), previous_spec, sets["parent3963_source_report"])
    C.need(all(C.equal(parent["complete_inputs"][name], rows[name])
               for name in sets["parent3963_source_report"]),
           "COMPLETE_PARENT_BYTES_AND_SEVEN_PHYSICAL_FIELDS_RETAINED_IN_CURRENT_REPORT")
    ancestor = parent["complete_parent3960_source"]["complete_report"]
    C.need(set(ancestor["complete_inputs"]) == set(sets["parent3960_source_report"])
           and all(C.equal(ancestor["complete_inputs"][name], rows[name])
                   for name in sets["parent3960_source_report"]),
           "EVERY_EARLIER_PARENT_INPUT_REMAINS_WHOLE_AND_PHYSICALLY_BOUND")
    return value

def prepared_expected(spec, template, source, snap):
    repository, outputs = {}, {}
    native_base = spec["dependencies"]["native_template"]["path"].rsplit("/", 1)[0]
    for row in (spec["dependencies"]["native_template"], spec["dependencies"]["source_contract"],
                spec["dependencies"]["hia_checker"], source["manifest"],
                source["complete_plan_manifest"], source["aggregate_reconstruction"],
                source["source_interface"], source["lineage"],
                source["immediate_parent_checker"], source["immediate_parent_contract"],
                dict(path=native_base + "/portable.py", **template["local_inputs"]["portable.py"]),
                template["dependencies"]["probe_composer"],
                dict(path=native_base + "/probe.hepta", **template["probe"])):
        add(repository, row, "PREPARATION")
    for row in spec["reporting_chain"]["additional_preparation_repository_inputs"]:
        add(repository, row, "EXPLICIT_REPAIRED_REPORTING_PREPARATION")
    plan_index = C.decode(C.source_file(source["complete_plan_manifest"]))
    plan_parts = plan_index["complete_ordered_parts"]
    C.need(plan_index["schema"] == "heptatorch.Root72.complete-evidence-parts.v1"
           and plan_index["whole"] == source["complete_plan_identity"]
           and plan_index["logical_aggregate_GET_permitted"] is False
           and len(plan_parts) == 7
           and [row["ordinal"] for row in plan_parts] == list(range(7)),
           "ALL_SEVEN_EXACT_PLAN_PIECES_WITHOUT_LOGICAL_READ")
    offset = 0
    for row in plan_parts:
        C.need(row["start"] == offset and 0 < row["bytes"] <= 675000
               and row["end_exclusive"] == offset + row["bytes"],
               "WHOLE_CONTIGUOUS_PLAN_PIECE")
        add(repository, row, "PREPARATION")
        offset += row["bytes"]
    C.need(offset == source["complete_plan_identity"]["bytes"], "COMPLETE_PLAN_EOF")
    for row in source["complete_units"]:
        add(repository, row, "PREPARATION")
    expected = {}
    declaration = spec["complete_preparation_repository_inputs"]
    C.need(type(declaration) is list
           and [row["path"] for row in declaration] == sorted({row["path"] for row in declaration}),
           "WHOLE_ORDERED_PREPARATION_SOURCE_DESCRIPTOR")
    for row in declaration:
        add(expected, row, "EXACT_DECLARED_PREPARATION")
    C.need(type(spec["complete_preparation_input_counts"]["repository"]) is int
           and len(repository) == spec["complete_preparation_input_counts"]["repository"]
           and repository == expected, "EXACT_CURRENT_PREPARATION_REPOSITORY_INPUTS")
    manifest = C.decode(C.source_file(source["manifest"]))
    outputs["source-check/source-report.json"] = C.identity(snap["data"]["native/source-check/source-report.json"])
    outputs["runtime.hepta"] = C.identity(snap["data"]["native/runtime.hepta"])
    materialized_manifest = C.identity(snap["data"]["native/manifest.json"])
    C.need(C.pair(outputs["runtime.hepta"]) == C.SOURCE
         and materialized_manifest == C.pin(source["manifest"], C.E.MAX_FILE_BYTES)
         and len(manifest["units"]) == len(source["complete_units"]) == 64,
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
    C.need(len(outputs) == spec["complete_preparation_input_counts"]["generated"] == 66,
           "EXACT_CURRENT_PREPARATION_DYNAMIC_INPUTS")
    return repository, outputs

def preparation_report(raw, spec, template, source, snap):
    value = C.decode(raw)
    C.need(value.get("schema") == "heptatorch.f64-mse.native-source-preparation.v1"
         and value.get("status") == "PASS_COMPLETE_F64_MSE_NATIVE_SOURCE_PREPARATION_ONLY"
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
    report = C.decode(snap["data"]["native/source-check/source-report.json"])
    checker = C.module(spec["dependencies"]["hia_checker"], "mse3991_complete_preparation_predicates")
    checker.validate_complete_source_report(report, source, C.source_file)
    ancestor = report["complete_parent3963_source"]
    ancestor_raw = snap["data"]["native/source-check/complete-parent3963-source/source-report.json"]
    prior3960 = ancestor["complete_report"]["complete_parent3960_source"]
    prior3960_raw = snap["data"]["native/source-check/complete-parent3963-source/complete-parent3960-source/source-report.json"]
    C.need(ancestor_raw == checker.encode(ancestor["complete_report"])
           and C.pair(C.identity(ancestor_raw)) == ancestor["complete_report_identity"]
           and prior3960_raw == checker.encode(prior3960["complete_report"])
           and C.pair(C.identity(prior3960_raw)) == prior3960["complete_report_identity"]
           and value["complete_current_source_reconstruction"] == report["complete_current_source_reconstruction"]
           and value["complete_immediate_component_inverse"] == report["complete_immediate_component_inverse"]
           and value["complete_parent3963_source_report"] == ancestor["complete_report_identity"]
           and value["all_three_source_inverse_layers_completed"] is True,
           "WHOLE_PHYSICAL_PARENT_REPORTS_AND_ALL_THREE_EXACT_INVERSE_LAYERS")
    return value, normalized

def public_traceback(raw, prefix, bound, label):
    """Only the two source-fixed boundary traceback prefixes; message tails are opaque."""
    templates = {
        "float64-restore-fails": "Traceback (most recent call last):\n  File \"<actual-per-case-default-source>\", line 202, in scenario\n  File \"<actual-per-case-default-source>\", line 179, in default_call\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\", line 146, in scalar_default\n    raise LookupError(\"explicit default restoration failure\")\nLookupError: explicit default restoration failure\n",
        "float64-both-fail": "Traceback (most recent call last):\n  File \"<actual-per-case-default-source>\", line 191, in scenario\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\", line 157, in body\n    raise B.primary\nValueError: explicit original case failure\n\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File \"<actual-per-case-default-source>\", line 202, in scenario\n  File \"<actual-per-case-default-source>\", line 179, in default_call\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\", line 146, in scalar_default\n    raise LookupError(\"explicit default restoration failure\")\nLookupError: explicit default restoration failure\n"
    }
    source_path = "tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py"
    C.need(type(raw) is str and label in templates and source_path in bound,
           "TWO_COMPLETE_SOURCE_BOUND_BOUNDARY_TRACEBACKS")
    template = templates[label]
    expected = template.replace("<source-root>", prefix)
    normalized = template.replace("<source-root>", "<repository>")
    C.need(not raw.startswith(normalized), "REPORTED_TRACEBACK_CANNOT_ALREADY_BE_PROJECTED")
    if not raw.startswith(expected):
        return raw
    return normalized + raw[len(expected):]


def public_tracebacks(value, prefix, bound):
    if "complete_boundary_controls" not in value:
        return value
    controls = value["complete_boundary_controls"]
    C.need(type(controls) is dict and type(controls.get("complete_cases")) is list,
           "COMPLETE_BOUNDARY_CONTROL_RECORDS")
    expected = {"float64-restore-fails", "float64-both-fail"}
    seen, cases = set(), []
    for original in controls["complete_cases"]:
        C.need(type(original) is dict, "COMPLETE_BOUNDARY_CONTROL_CASE")
        if original.get("label") not in expected:
            cases.append(original)
            continue
        label = original["label"]
        C.need(label not in seen, "UNIQUE_SOURCE_BOUND_BOUNDARY_EXCEPTION")
        seen.add(label)
        case = dict(original)
        policy = dict(case["complete_policy"])
        failure = dict(policy["restoration_failure"])
        failure["complete_traceback"] = public_traceback(
            failure["complete_traceback"], prefix, bound, label)
        policy["restoration_failure"] = failure
        case["complete_policy"] = policy
        cases.append(case)
    C.need(seen == expected, "BOTH_COMPLETE_SOURCE_BOUND_BOUNDARY_FAILURES")
    result = dict(value)
    result["complete_boundary_controls"] = dict(controls, complete_cases=cases)
    return result


def mse_profile_traceback(raw, prefix, bound, label):
    """Project only the three complete source-fixed profile exception prefixes."""
    templates = {"default-dtype":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 76, in collect_profiled_reference\n  File \"<exact-profile-source>\", line 71, in <lambda>\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 41, in set_default_dtype\n    raise RuntimeError(\"NON_NATIVE_RESTORE_DTYPE_FAILURE\")\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\n","threads":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 76, in collect_profiled_reference\n  File \"<exact-profile-source>\", line 73, in <lambda>\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 47, in set_num_threads\n    raise RuntimeError(\"NON_NATIVE_RESTORE_THREAD_FAILURE\")\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\n","original":"Traceback (most recent call last):\n  File \"<exact-profile-source>\", line 56, in collect_profiled_reference\n  File \"<source-root>/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\", line 68, in observe\n    raise sentinel\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\n"}
    producers = {
        "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile.py": {
            "bytes": 5701, "sha256": "67d233eee963935175cda61343f52c7c9a7c14803d616e50a244fbd8b5d6cc75"},
        "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py": {
            "bytes": 7248, "sha256": "b8d9f85ef970eed1d4f9e7cca48c9469572da223c4928c5aabb319a0664f2ac4"}}
    C.need(type(raw) is str and label in templates
           and all(bound.get(path) == pin for path, pin in producers.items()),
           "COMPLETE_EXACT_MSE_PROFILE_AND_CONTROL_PRODUCERS")
    expected = templates[label].replace("<source-root>", prefix)
    normalized = templates[label].replace("<source-root>", "<repository>")
    C.need(not raw.startswith(normalized), "MSE_PROFILE_TRACEBACK_CANNOT_ALREADY_BE_PROJECTED")
    if not raw.startswith(expected):
        return raw
    return normalized + raw[len(expected):]


def mse_profile_note_suffix(secondary):
    """Rebuild the exact original producer insertion order, independently of JSON key order."""
    C.need(type(secondary) is list and len(secondary) == 2,
           "BOTH_ORDERED_MSE_RESTORATION_SECONDARY_ERRORS")
    notes = []
    for stage, row in zip(("default-dtype", "threads"), secondary):
        C.need(type(row) is dict and set(row) == {"stage", "complete_error"}
               and row["stage"] == stage, "EXACT_MSE_RESTORATION_STAGE_ORDER")
        error = row["complete_error"]
        C.need(type(error) is dict and set(error) == {"type", "message", "complete_traceback"}
               and all(type(error[key]) is str for key in error),
               "ENTIRE_MSE_SECONDARY_ERROR_STRINGS")
        ordered = dict(stage=row["stage"], complete_error=dict(
            type=error["type"], message=error["message"],
            complete_traceback=error["complete_traceback"]))
        notes.append("reference restoration also failed: " + repr(ordered) + "\n")
    return "".join(notes)


def public_mse_profile_tracebacks(value, prefix, bound):
    if "complete_MSE_SOURCE_controls" not in value:
        return value
    controls = value["complete_MSE_SOURCE_controls"]
    C.need(type(controls) is dict, "COMPLETE_MSE_SOURCE_CONTROLS")
    profile = controls["complete_reference_profile_controls"]
    C.need(type(profile) is dict
           and profile.get("schema") == "heptatorch.f64-mse.profile-controls.v1"
           and profile.get("classification") == "NON_NATIVE_EXACT_WRAPPER_WITH_FAKE_TORCH"
           and profile.get("actual_native") is False and profile.get("actual_Torch") is False
           and profile.get("model_cases") == 14 and type(profile.get("complete_results")) is list
           and len(profile["complete_results"]) == 14, "FIXED_COMPLETE_MSE_PROFILE_MODEL_POPULATION")
    names = (
        "successful-observation-restoration-failure",
        "original-observer-throw-restores-defaults",
        "original-throw-before-two-restoration-failures")
    results = list(profile["complete_results"])
    for index, name in enumerate(names, 11):
        original = results[index]
        C.need(type(original) is dict and original.get("name") == name
               and original.get("classification") == "NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH",
               "EXACT_MSE_PROFILE_EXCEPTION_CASE_AND_POSITION")
        retained = original["complete_retained"]
        C.need(type(retained) is dict and type(retained.get("secondary")) is list,
               "COMPLETE_MSE_PROFILE_RETAINED_EXCEPTION")
        secondary = retained["secondary"]
        primary = retained["complete_primary"]
        C.need(type(primary) is dict and type(primary.get("complete_traceback")) is str,
               "COMPLETE_MSE_PROFILE_PRIMARY_TRACEBACK")
        # Validate the original note association before changing any secondary value.
        if index == 13:
            old_suffix = mse_profile_note_suffix(secondary)
            original_primary = primary["complete_traceback"]
            C.need(original_primary.endswith(old_suffix),
                   "ORIGINAL_MSE_PRIMARY_NOTES_MATCH_BOTH_COMPLETE_SECONDARIES")
            primary_body = original_primary[:-len(old_suffix)]
        elif index == 12:
            C.need(not secondary, "MSE_RESTORED_OBSERVER_FAILURE_HAS_NO_SECONDARY")
            primary_body = primary["complete_traceback"]
        else:
            mse_profile_note_suffix(secondary)
        after_retained = dict(retained)
        if index in (11, 13):
            projected_secondary = []
            for stage, row in zip(("default-dtype", "threads"), secondary):
                error = dict(row["complete_error"])
                error["complete_traceback"] = mse_profile_traceback(
                    error["complete_traceback"], prefix, bound, stage)
                projected_secondary.append(dict(row, complete_error=error))
            after_retained["secondary"] = projected_secondary
        if index in (12, 13):
            after_primary = dict(primary)
            after_primary["complete_traceback"] = mse_profile_traceback(
                primary_body, prefix, bound, "original")
            if index == 13:
                after_primary["complete_traceback"] += mse_profile_note_suffix(projected_secondary)
            after_retained["complete_primary"] = after_primary
        results[index] = dict(original, complete_retained=after_retained)
    return dict(value, complete_MSE_SOURCE_controls=dict(controls,
        complete_reference_profile_controls=dict(profile, complete_results=results)))


def public_difference(prior, fresh, path=()):
    """Name the first exact content difference without discarding either report."""
    def description(value):
        result = {"type": type(value).__name__,
                  "complete_json_identity": C.identity(C.encode(value))}
        if value is None or type(value) in (bool, int, float):
            result["value"] = value
        elif type(value) in (str, list, dict):
            result["length"] = len(value)
        return result
    if type(prior) is type(fresh) is dict:
        for key in sorted(set(prior) | set(fresh)):
            if key not in prior or key not in fresh:
                return {"path": list(path + (key,)), "kind": "missing-field",
                        "prior_present": key in prior, "current_present": key in fresh}
            difference = public_difference(prior[key], fresh[key], path + (key,))
            if difference is not None:
                return difference
        return None
    if type(prior) is type(fresh) is list:
        for index, (left, right) in enumerate(zip(prior, fresh)):
            difference = public_difference(left, right, path + (index,))
            if difference is not None:
                return difference
        if len(prior) == len(fresh):
            return None
    elif C.equal(prior, fresh):
        return None
    return {"path": list(path), "kind": "content",
            "prior": description(prior), "current": description(fresh)}


def public_projection(value, spec):
    C.need(value.get("schema") == "heptatorch.training-unified.public-source-interface.v1"
         and value.get("status") == "PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY"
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
    projected = public_tracebacks(project(value), prefix, bound)
    projected = public_mse_profile_tracebacks(projected, prefix, bound)
    return projected, bound


def compare_public(prior_raw, fresh_raw, spec):
    prior, prior_inputs = public_projection(C.decode(prior_raw), spec)
    fresh, fresh_inputs = public_projection(C.decode(fresh_raw), spec)
    if not C.equal(prior, fresh):
        detail = {"schema": "heptatorch.bound-public-source-comparison-difference.v1",
                  "difference": public_difference(prior, fresh),
                  "whole_prior_report": C.identity(prior_raw),
                  "whole_current_report": C.identity(fresh_raw)}
        try:
            C.need(False, "ALL_PUBLIC_SOURCE_FIELDS_EXCEPT_SEPARATE_PHYSICAL_SNAPSHOTS: "
                   + C.encode(detail).decode("utf-8").rstrip("\n"))
        except C.ReceiptError as error:
            error.complete_public_source_difference = detail
            raise
    C.need(C.equal(prior_inputs, fresh_inputs), "COMPLETE_PUBLIC_SOURCE_INPUT_SET")
    return {"whole_prior_report": C.identity(prior_raw), "whole_current_report": C.identity(fresh_raw),
            "complete_source_inputs": prior_inputs, "complete_semantic_projection": C.identity(C.encode(prior)),
            "original_physical_fields_retained_in_both_whole_reports": True,
            "only_projection": "seven physical fields and absolute repository prefix in two fixed boundary traceback prefixes, three fixed MSE profile traceback prefixes and two exactly associated case13 notes; all message tails and other content exact"}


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
        "schema": "heptatorch.f64-mse.actual-source-qualification.v1",
        "status": "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY",
        "publication": ctx["commit"], "source_publication": ctx["commit"],
        "candidate_source": C.SOURCE, "native_qualification_granted": False,
        "complete_source_report": dict(path=C.prior_report_path(ctx), **C.identity(report)),
        "candidate_for_unchanged_SOURCE_predicates_only": True,
    })
    B = C.module(spec["dependencies"]["native_build"], "mse3991_original_source_admission_only")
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
    P = C.module(spec["dependencies"]["public_checker"], "mse3991_unchanged_public_source_check")
    args = types.SimpleNamespace(contract_sha256=spec["dependencies"]["interface_contract"]["sha256"],
                                 output=output / "public-source-recheck")
    P.check(args)
    fresh = C.E.read_regular(args.output, "source.json", maximum_file_bytes=C.E.MAX_REPORT_BYTES)[0]
    public = compare_public(snap["data"]["public/source.json"], fresh, spec)
    C.E.recheck(snap)
    return {"schema": "heptatorch.training-unified.complete-same-run-source-admission.v1",
            "status": "PASS_COMPLETE_ORIGINAL_SOURCE_REPORTS_AND_PREDICATES",
            "context": ctx, "candidate_source": C.SOURCE,
            "native_source": native, "public_source": public,
            "actual_CPython_SOURCE_reapplied": True,
            "actual_compiler": False, "actual_native": False, "actual_Torch": False,
            "native_qualification_granted": False, "image": None}
