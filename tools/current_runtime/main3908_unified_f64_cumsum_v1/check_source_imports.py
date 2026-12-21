#!/usr/bin/env python3
"""Complete SOURCE-only gate for the unified3963 training image.

The new whole-function strategy is distinct from the immutable old65/1000/3600
heuristic. All original compiler, object, call and stack bounds remain in force.
No compiler, native image or Torch process is started here.
"""
import argparse
import ast
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[3]
CONTRACT = {"bytes":80462,"sha256":"39ffaf1d03785f8d323964b63b7367257a0724739d223c7eb45a9e6d91e56406"}
SOURCE = {"bytes":13100707,"sha256":"7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008"}
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
REPORTING_PARENT_CHECKER = {"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py","blob_sha":"2c35bd043b9f19a6d884058a74c51c362f2a4f73","bytes":28047,"sha256":"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad"}
REPORTING_PARENT_PROOF = {"schema":"heptatorch.unified-source.explicit-imports-counter-successor.v1","historical_checker":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py","blob_sha":"373da9d6ade9ea0d2fc603fa941a056e04b5422f","bytes":28029,"sha256":"78e616ca0c9b04d90286ae9a1abf21bdb48e53d5925f5c6fed078563b7e5e5d8"},"executed_checker":{"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source_imports.py","blob_sha":"2c35bd043b9f19a6d884058a74c51c362f2a4f73","bytes":28047,"sha256":"08f0701f6972172913bebb99e46d45a4390a8df4c8e9505a1bfec2cb1b17b3ad"},"exact_total_counter_edits":3,"all_other_checker_bytes_unchanged":True,"historical_checker_path_preserved":True,"old_actual_report_rewritten":False}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON source key")
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda word: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def relative(name):
    need(type(name) is str and name and "\\" not in name, "canonical source path")
    part = PurePosixPath(name)
    need(not part.is_absolute() and str(part) == name and ".." not in part.parts,
         "canonical relative source path")
    path = ROOT
    for piece in part.parts:
        path /= piece
        need(not path.is_symlink(), "every source path component is nonsymlink")
    return path


def validate_contract(C):
    need(C["schema"] == "heptatorch.unified-f64-cumsum3963.source-contract.v1"
         and C["profile"] == "main3908-unified-f64-cumsum-v1"
         and C["status"] == "SOURCE_ONLY_NO_IMAGE"
         and C["native_execution_enabled"] is False and C["native_image"] is None
         and C["source"] == SOURCE, "one own3963 source profile; no old image admission")
    need(C["complete_counts"] == {"core_functions":3963,"native_definitions":3991,"global_exports":3974,"all_calls":44529,"external_calls":31933,"objects":64,"changed_units":4,"whole_unchanged_units":60}, "entire composed source population")
    need(C["qualification_only_counts"] == {"core_functions":3963,"native_definitions":3992,"global_exports":3975,"all_calls":44537,"external_calls":31940,"objects":64}, "separate Owner/probe population")
    need(C["limits"] == {"strict_external_calls":32768,"source_bytes":1048576,"object_bytes":1048576,"compiler_functions":256,"compiler_signatures":256,"compiler_blocks":2560,"compiler_blocks_per_function":256,"compiler_instructions":8192,"parameters":16,"results":3,"objects":64,"request_bytes":1048576,"response_bytes":1048576,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}, "all original compiler and runtime hard bounds")
    need(C["packing_strategy"] == {"name":"preserve3960-whole-function-placement-add-three-local-cumsum-helpers-v1","unit_definition_order":"complete original unit definition order followed by explicitly assigned new helpers in component order","unit_export_order":"complete original export order followed by the same new helper order","unit_import_order":"sorted unique complete callees outside the local definition set","function_DFS":"original aggregate-root order and sorted unique callee names","legacy_heuristic":{"functions":65,"blocks":1000,"instructions":3600,"applies_to_this_strategy":False,"legacy_profiles_unchanged":True},"hard_limits":{"functions":256,"signatures":256,"blocks":2560,"instructions":8192,"blocks_per_function":256,"source_bytes":1048576,"object_bytes":1048576,"objects":64,"strict_external_calls":32768},"body_bytes_changed_by_placement":0,"all_original_exported_symbols_preserved":True,"old_function_moves":0,"new_helper_placements":{"cumsumad_f64_v1_make":"main_callforward_3908_v1_51","cumsumad_f64_v1_check":"main_callforward_3908_v1_49","cumsumad_f64_v1_pullback":"main_callforward_3908_v1_53"}},
         "one exact unchanged-placement strategy and all original hard bounds")
    need(C["immediate_parent_contract"] == {"blob_sha":"c7552dd165e022f0b5d9fcfef23d958d6ce2da4a","bytes":56858,"sha256":"909c6c3b001b9fb4a666983d3a43117f372bb994ef85752d49811e403dcda777","path":"tools/current_runtime/main3908_unified_f64_headroom_v1/contract.json"}
         and C["immediate_parent_checker"] == {"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/check_source.py","blob_sha":"373da9d6ade9ea0d2fc603fa941a056e04b5422f","bytes":28029,"sha256":"78e616ca0c9b04d90286ae9a1abf21bdb48e53d5925f5c6fed078563b7e5e5d8"}
         and C["ancestor_model"] == {"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/complete-semantic-model.json","blob_sha":"1dafe7828a648455eb5214f74f4fa3afe896c9e2","bytes":623248,"sha256":"417804a0fb8678dad2970e463fba01725881f5599927b699e7006c5f2ebdbb9e"}
         and C["ancestor_plan_manifest"] == {"path":"tools/current_runtime/main3908_unified_f64_headroom_v1/complete-plan-parts.json","blob_sha":"65516bdcf0287bb78166e22ddbfd92850da2ea7b","bytes":1887,"sha256":"9ec8b2292bb482a73f6634db1e4928870090a9f176b1846f50830da55382265e"}
         and C["tracked_cumsum_component"] == {"path":"tools/current_runtime/main3963_cumsum_binary_chain_component_v1/complete-component.json","blob_sha":"54d860b1371e662c379909eb312ec9179042e68c","bytes":272506,"sha256":"c5c9f0ed896a5df72783ce9990957101e5c7bb7fd302852ea908464ba33d578f"}
         and C["source_interface"] == {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/source-interface.json","blob_sha":"5a62d9bab5d17877df55856d06c216752b14e7bb","bytes":77537,"sha256":"a75082f3e5ba35c6467e768f4dfc99482c2bb5d00a22ec254ef6bf93b87d1229"},
         "exact two-layer ancestor and corrected nine-body component identities")
    units = C["complete_units"]
    need(len(units) == 64 and len({p["name"] for p in units}) == 64
         and len({p["path"] for p in units}) == 64
         and C["aggregate_storage_mode"] == "complete64-unit-exact-body-reconstruction-v1"
         and "aggregate_parts" not in C and "aggregate_storage_manifest" not in C
         and C["aggregate_reconstruction"] == {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/aggregate-reconstruction.json","blob_sha":"263b638d58e6355601541600ca39969a9a9491cb","bytes":23998,"sha256":"add50206956b90ce00ee2ff8400bbabddb1e3e6eba8ca79393907a519ca6379f"}
         and C["source_roster"] == {"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/complete-source-roster.json","blob_sha":"d191d579147e290faebab3d8df7df378339fc7af","bytes":26870,"sha256":"8f56f3d460174fd3d77979b8e3f02bdfb567ec0f9d98710aa2c1fec904ce545a"}
         and C["complete_source_identity"] == {"blob_sha":"ee383a01ad5f69d47df090f5bc39b551de6aefba","bytes":13100707,"sha256":"7729af053de2f949baa366ad06850ef50208f27b7327e7d95d3f674c2413a008"},
         "one exact64-unit source representation with no optional parts path")


def full_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                     + b"\0" + raw).hexdigest(), **identity(raw))


def check_body_identity(raw, pin, label):
    got = full_identity(raw)
    need(all(got[key] == pin[key] for key in pin if key in got),
         "complete function bytes and Git identity: " + label)


def validate_parent_source_report(value, parent_source):
    need(value["schema"] == "heptatorch.unified3960.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE3960_SOURCE_ONLY"
         and value["source"] == parent_source
         and value["actual_CPython_SOURCE"] is True
         and value["actual_compiler"] is False and value["actual_linker"] is False
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["native_image"] is None and value["actual_qualification_inherited"] is False
         and value["all_calls"] == 44405 and value["external_calls"] == 31812
         and value["native_definitions"] == 3988 and value["original_functions_bound"] == 35
         and value["whole_original_Owner_bound"] is True
         and len(value["complete_new_unit_inverses"]) == 64
         and all(row["whole_inverse"] is True for row in value["complete_new_unit_inverses"])
         and len(value["complete_ordered_provider_ABIs"]) == 3971
         and len(value["complete_structure_and_SSA"]) == 3988
         and len(value["complete_typed_calls"]) == 3988
         and sum(row["calls"] for row in value["complete_typed_calls"]) == 44405
         and len(value["complete_original_DFS"]) == 3960
         and len(value["changed_original_functions"]) == 25
         and len(value["new_native_functions"]) == 20
         and value["complete_inputs_after"] == value["complete_inputs"]
         and value["actual_native_qualification"] == "HOLD",
         "complete original3960 SOURCE execution includes its entire3940 inverse")
    names = ["old-source","old-population","native-enabled","old-image",
             "relaxed-call-limit","missing-unit","duplicate-unit","swapped-pieces"]
    need(value["complete_contract_controls"] == [
        dict(name=name,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL")
        for name in names], "all eight original ancestor source controls retained")


def component_inverse(C, component, current, prior, original_order, parent_raw, plan, prior_placements):
    replacements = ["u1524_rankn_i64_cumsum_tensor","f64ad_node_valid",
        "f64ad_chain_check","f64ad_backward","typedclone2711_previous_tensor_row_release",
        "cumsumad_f32_v1_back"]
    additions = ["cumsumad_f64_v1_make","cumsumad_f64_v1_check","cumsumad_f64_v1_pullback"]
    need(component["schema"] == "heptatorch.unified3960.tracked-f64-cumsum.function-component.v3"
         and component["status"] == "SOURCE_ONLY_UNPLACED_FUNCTION_COMPONENT"
         and component["source_only"] is True and component["native_executed"] is False
         and component["CPython_executed"] is False and component["Torch_executed"] is False
         and component["edit_count"] == 48
         and [row["name"] for row in component["replacements"]] == replacements
         and [row["name"] for row in component["additions"]] == additions,
         "one complete original nine-body48-edit SOURCE component")
    rows, edits = [], 0
    def exact_edits(start, finish, sequence, name):
        nonlocal edits
        raw = start
        for edit in sequence:
            check_body_identity(raw,edit["complete_before"],name + "/edit-before")
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            at = edit["offset"]
            need(type(at) is int and 0 <= at <= len(raw)
                 and raw[at:at+len(before)] == before,
                 "complete component literal forward: " + name)
            raw = raw[:at] + after + raw[at+len(before):]
            check_body_identity(raw,edit["complete_after"],name + "/edit-after")
            edits += 1
        need(raw == finish, "whole component forward result: " + name)
        for edit in reversed(sequence):
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            at = edit["offset"]
            need(raw[at:at+len(after)] == after, "exact component inverse location: " + name)
            raw = raw[:at] + before + raw[at+len(after):]
            check_body_identity(raw,edit["complete_before"],name + "/inverse-before")
        need(raw == start, "whole component reverse result: " + name)
    before_by_name = {}
    for row in component["replacements"]:
        name = row["name"]
        before, after = row["complete_before"].encode("ascii"), row["complete_after"].encode("ascii")
        need(before == prior[name] and after == current["definitions"][name],
             "entire actual replaced function before and after: " + name)
        check_body_identity(before,row["before_identity"],name + "/old")
        check_body_identity(after,row["after_identity"],name + "/new")
        exact_edits(before,after,row["edits"],name)
        before_by_name[name] = before
        rows.append(dict(name=name,before=full_identity(before),after=full_identity(after),
                         ABI=row["ABI"],exact_edits=len(row["edits"]),whole_inverse=True))
    for row in component["additions"]:
        name = row["name"]
        after = row["complete_body"].encode("ascii")
        need(name not in prior and current["definitions"][name] == after,
             "only exact new whole function: " + name)
        check_body_identity(after,row["identity"],name)
        start = (prior[row["derived_from"]] if row["derived_from"] is not None
                 else component["new_F64_pullback_initial_body"].encode("ascii"))
        exact_edits(start,after,row["edits"],name)
        rows.append(dict(name=name,before=None,after=full_identity(after),
                         ABI=row["ABI"],exact_edits=len(row["edits"]),whole_inverse=True))
    for row in rows:
        sig = current["signatures"][row["name"]]
        actual_ABI = dict(parameters=[v.decode("ascii") for v in sig[0]],
                          results=[v.decode("ascii") for v in sig[1]],
                          effects=[v.decode("ascii") for v in sig[2]])
        need(actual_ABI == row["ABI"], "complete current typed component ABI: " + row["name"])
    need(edits == 48, "all48 component literal forward and reverse edits")
    for name in component["unchanged_F32_helpers"]:
        need(current["definitions"][name] == prior[name],
             "complete existing F32 and partial helper unchanged: " + name)
    need(component["F32_backward_behavior_changed_only_for_axis_extent_one"] is True
         and component["inherited_alias_validators_unchanged"] is True,
         "F32 singleton correction and unchanged alias-validator scope")
    restored = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    restored += b"".join(before_by_name.get(name,current["definitions"][name])
                          for name in original_order)
    need(restored == parent_raw and identity(restored) == C["parent_source"],
         "entire current inverse equals complete3960 parent, including every unchanged byte")
    need(len(original_order) == 3960 and len(current["definitions"]) == 3963
         and set(current["definitions"]) - set(prior) == set(additions)
         and {name for name in prior if prior[name] != current["definitions"][name]}
             == set(replacements), "3954 unchanged original bodies, six replacements, three additions")
    for name in original_order:
        need(plan["placements"][name] == prior_placements[name],
             "every original function retains its exact unit")
    return dict(component=C["tracked_cumsum_component"],complete_functions=rows,
        exact_edits=48,unchanged_original_functions=3954,replaced_original_functions=6,
        new_functions=3,old_function_moves=0,parent_source=identity(restored),
        F32_singleton_behavior_corrected=True,whole_inverse=True,
        actual_native=False,actual_Torch=False)


def execute_original_parent_source(C, parent_raw, output, bind, source_module):
    parent = decode(bind(C["immediate_parent_contract"]))
    need(parent["source"] == C["parent_source"]
         and parent["schema"] == "heptatorch.unified-training3960.source-contract.v1"
         and parent["complete_units"] == C["parent_units"]
         and parent["complete_changed_function_model"] == C["ancestor_model"]
         and parent["complete_plan_manifest"] == C["ancestor_plan_manifest"]
         and identity(parent_raw) == parent["source"],
         "the exact reconstructed3960 parent retains the published3940 lineage")
    historical_raw = bind(C["immediate_parent_checker"])
    reporting_raw = bind(REPORTING_PARENT_CHECKER)
    restored = historical_raw
    for before, after in (
        (b"all_calls = external_calls = imports = definitions = 0",
         b"all_calls = external_calls = total_imports = definitions = 0"),
        (b"            imports += len(parsed[\"imports\"])",
         b"            total_imports += len(parsed[\"imports\"])"),
        (b"imports=imports,native_definitions=definitions",
         b"imports=total_imports,native_definitions=definitions"),
    ):
        need(restored.count(before) == 1, "one exact original parent reporting statement")
        restored = restored.replace(before, after, 1)
    need(restored == reporting_raw
         and REPORTING_PARENT_PROOF["historical_checker"] == C["immediate_parent_checker"],
         "complete parent checker inverse; only three counter references changed")
    original = source_module(REPORTING_PARENT_CHECKER,"unified3963_reporting_corrected_parent3960_checker")
    original.validate_contract(parent)
    directory = output / "complete-parent3960-source"
    directory.mkdir(parents=True,exist_ok=False)
    original.run(directory)
    path = directory / "source-report.json"
    before = path.lstat()
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(stat.S_ISREG(opened.st_mode) and not path.is_symlink()
             and all(getattr(before,k) == getattr(opened,k) for k in FIELDS),
             "whole original parent SOURCE report descriptor")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k)
         == getattr(final,k) for k in FIELDS), "entire original parent report stable through EOF")
    report = decode(raw)
    validate_parent_source_report(report,parent["source"])
    for name,row in report["complete_inputs"].items():
        actual = bind(dict(path=name,**row["identity"]))
        need(identity(actual) == row["identity"], "whole ancestor input propagated into current custody")
        info = relative(name).lstat()
        need({k:getattr(info,k) for k in FIELDS} == row["physical"],
             "every original ancestor seven-field input identity retained")
    return dict(complete_report=report,complete_report_identity=identity(raw),
        relative_output="complete-parent3960-source/source-report.json",
        complete_original_checker=C["immediate_parent_checker"],
        reporting_counter_successor=REPORTING_PARENT_PROOF,
        parent_source=parent["source"],ancestor3940_source=parent["parent_source"],
        parent_inverse_completed_before_ancestor=True,ancestor_complete_SOURCE_executed=True)


def validate_two_layer_source_report(value, C):
    need(value["schema"] == "heptatorch.unified3963.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE3963_SOURCE_ONLY"
         and value["source"] == C["source"]
         and value["source_interface"] == C["source_interface"],
         "one actual corrected3963 SOURCE report and immutable interface")
    proof = value["complete_immediate_component_inverse"]
    names = ["u1524_rankn_i64_cumsum_tensor","f64ad_node_valid",
             "f64ad_chain_check","f64ad_backward","typedclone2711_previous_tensor_row_release",
             "cumsumad_f32_v1_back","cumsumad_f64_v1_make",
             "cumsumad_f64_v1_check","cumsumad_f64_v1_pullback"]
    need(proof["component"] == C["tracked_cumsum_component"]
         and [row["name"] for row in proof["complete_functions"]] == names
         and all(row["whole_inverse"] is True for row in proof["complete_functions"])
         and sum(row["exact_edits"] for row in proof["complete_functions"]) == 48
         and proof["exact_edits"] == 48 and proof["unchanged_original_functions"] == 3954
         and proof["replaced_original_functions"] == 6 and proof["new_functions"] == 3
         and proof["old_function_moves"] == 0 and proof["parent_source"] == C["parent_source"]
         and proof["F32_singleton_behavior_corrected"] is True and proof["whole_inverse"] is True
         and proof["actual_native"] is False and proof["actual_Torch"] is False,
         "all nine exact bodies and48 complete literal reversals are present")
    reconstruction = value["complete_current_source_reconstruction"]
    need(reconstruction["storage_mode"] == C["aggregate_storage_mode"]
         and reconstruction["reconstruction"] == C["aggregate_reconstruction"]
         and reconstruction["source"] == C["complete_source_identity"]
         and len(reconstruction["complete_physical_units"]) == 64
         and len(reconstruction["complete_definition_order"]) == 3963
         and len(set(reconstruction["complete_definition_order"])) == 3963
         and reconstruction["functions"] == 3963
         and reconstruction["logical_aggregate_GET"] is False
         and reconstruction["any_stream_decoder_called"] is False,
         "complete exact current unit-source representation in the actual report")
    ancestor = value["complete_parent3960_source"]
    validate_parent_source_report(ancestor["complete_report"], C["parent_source"])
    need(ancestor.get("reporting_counter_successor") == REPORTING_PARENT_PROOF
         and REPORTING_PARENT_PROOF["historical_checker"] == C["immediate_parent_checker"]
         and REPORTING_PARENT_PROOF["executed_checker"] == REPORTING_PARENT_CHECKER,
         "actual parent reporting successor and complete historical source stay distinct")
    for current in (value, ancestor["complete_report"]):
        need(type(current["imports"]) is int
             and current["imports"] == sum(row["imports"] for row in current["complete_unit_metrics"]),
             "both actual reporting totals equal their complete64 integer census")
    need(ancestor["complete_original_checker"] == C["immediate_parent_checker"]
         and ancestor["parent_source"] == C["parent_source"]
         and ancestor["ancestor3940_source"] == {
             "bytes":12949240,"sha256":"57c6f82f5d37173390b78842afaad9b675126d27440973e196266aa21a9b2e35"}
         and ancestor["relative_output"] == "complete-parent3960-source/source-report.json"
         and ancestor["parent_inverse_completed_before_ancestor"] is True
         and ancestor["ancestor_complete_SOURCE_executed"] is True
         and identity(encode(ancestor["complete_report"])) == ancestor["complete_report_identity"],
         "complete original3960 report retains the whole3940 inverse and its exact report bytes")
    need(value["actual_CPython_SOURCE"] is True
         and value["actual_compiler"] is False and value["actual_linker"] is False
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["native_image"] is None and value["actual_qualification_inherited"] is False
         and value["actual_native_qualification"] == "HOLD"
         and value["complete_inputs_after"] == value["complete_inputs"],
         "SOURCE-only execution cannot inherit any native or numerical qualification")


def source_file_pin(pin):
    return {k:pin[k] for k in ("path","blob_sha","bytes","sha256") if k in pin}


def reconstruct_current_aggregate(C, plan, builder, bind):
    need(C["aggregate_storage_mode"] == "complete64-unit-exact-body-reconstruction-v1"
         and "aggregate_parts" not in C
         and len(C["complete_units"]) == 64,
         "one strict current3963 unit-reconstruction mode; no part fallback")
    descriptor = decode(bind(C["aggregate_reconstruction"]))
    need(descriptor == C["complete_aggregate_reconstruction_descriptor"]
         and descriptor["schema"] == "heptatorch.unified3963.strict-unit-source-reconstruction.v1"
         and descriptor["storage"] == "exact-core-bodies-from-complete64-units"
         and descriptor["fixed_header"] == "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
         and descriptor["source"] == C["complete_source_identity"]
         and source_file_pin(descriptor["plan_manifest"]) == C["complete_plan_manifest"]
         and source_file_pin(descriptor["plan"]) == C["complete_plan_identity"]
         and source_file_pin(descriptor["source_roster"]) == C["source_roster"]
         and [dict(name=p["name"],**source_file_pin(p)) for p in descriptor["complete_units"]]
             == C["complete_units"]
         and descriptor["core_function_order_field"] == "whole_current_aggregate_definition_order"
         and descriptor["excluded_support_units"] == ["rng03","owners"]
         and descriptor["core_functions"] == 3963 and descriptor["native_definitions"] == 3991
         and descriptor["logical_GET"] is False and descriptor["logical_CREATE"] is False
         and descriptor["aggregate_parts_allowed"] is False,
         "entire exact immutable reconstruction descriptor and strict current storage mode")
    order = plan["whole_current_aggregate_definition_order"]
    need(len(order) == 3963 and len(set(order)) == 3963
         and plan["source"] == SOURCE
         and len({p["name"] for p in C["complete_units"]}) == 64
         and len({p["path"] for p in C["complete_units"]}) == 64,
         "complete exact3963 plan order and unique64 physical units")
    bodies, rows = {}, []
    for pin in C["complete_units"]:
        raw = bind(pin)
        parsed = builder.parse_source(raw, unit=True)
        rows.append(dict(name=pin["name"],source=full_identity(raw),
                         complete_definitions=list(parsed["definitions"])))
        if pin["name"] in builder.SUPPORT:
            need(builder.sha(raw) == builder.SUPPORT[pin["name"]],
                 "every original support whole source remains exact")
            continue
        for name, body in parsed["definitions"].items():
            need(name not in bodies, "one complete provider of each aggregate function")
            bodies[name] = body
    need(set(order) == set(bodies), "all and only3963 whole definitions in the plan")
    aggregate = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    aggregate += b"".join(bodies[name] for name in order)
    need(full_identity(aggregate) == C["complete_source_identity"]
         and identity(aggregate) == SOURCE,
         "complete reconstructed13100707-byte source EOF, SHA256 and Git identity")
    return aggregate, dict(storage_mode=C["aggregate_storage_mode"],
        reconstruction=C["aggregate_reconstruction"],source=full_identity(aggregate),
        complete_physical_units=rows,functions=len(order),
        complete_definition_order=order,logical_aggregate_GET=False,
        any_stream_decoder_called=False)



def read_saved_parts(manifest, expected, count, logical_path, bind):
    need(manifest["schema"] == "heptatorch.Root72.complete-evidence-parts.v1"
         and manifest["logical_path"] == logical_path
         and manifest["whole"] == {k:expected[k] for k in ("blob_sha","bytes","sha256")}
         and manifest["encoding"] == "UTF-8"
         and manifest["physical_part_max_bytes"] == 675000
         and manifest["logical_aggregate_blob_created"] is False
         and manifest["logical_aggregate_GET_permitted"] is False
         and manifest["complete_original_bytes_verified"] is True,
         "complete immutable physical-parts descriptor; no logical object read")
    parts = manifest["complete_ordered_parts"]
    need(len(parts) == count and len({p["path"] for p in parts}) == count,
         "every complete source/plan physical piece exactly once")
    chunks, offset = [], 0
    for ordinal,pin in enumerate(parts):
        raw = bind(pin)
        need(pin["ordinal"] == ordinal and pin["start"] == offset
             and 0 < len(raw) <= 675000 and pin["end_exclusive"] == offset + len(raw)
             and pin["bytes"] == len(raw)
             and raw.decode("utf-8").encode("utf-8") == raw,
             "whole physical piece identity, continuous bytes and exact UTF-8")
        chunks.append(raw)
        offset += len(raw)
    joined = b"".join(chunks)
    need(offset == expected["bytes"] and full_identity(joined) == manifest["whole"],
         "entire logical source/plan EOF, SHA256 and Git identity from physical parts")
    return joined


def run(output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__, "actual isolated CPython3.12 SOURCE only")
    facts, originals = {}, {}
    report = dict(schema="heptatorch.unified3963.actual-python-source.v1",
        status="FAIL_SOURCE", actual_CPython_SOURCE=True, actual_compiler=False,
        actual_linker=False, actual_native=False, actual_Torch=False, native_image=None,
        actual_qualification_inherited=False, complete_inputs=facts)
    def bind(pin):
        path = relative(pin["path"])
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
             "canonical regular complete input")
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            need(all(getattr(opened,k) == getattr(before,k) for k in FIELDS),
                 "opened source descriptor agrees")
            raw = stream.read()
            after = os.fstat(stream.fileno())
        final = path.lstat()
        need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k)
             == getattr(final,k) for k in FIELDS), "whole stable source bytes")
        got = identity(raw)
        need(got == {k:pin[k] for k in ("bytes","sha256")}, "fixed whole source identity")
        if "blob_sha" in pin:
            git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            need(git == pin["blob_sha"], "complete established Git blob identity")
        row = dict(identity=got,physical={k:getattr(final,k) for k in FIELDS})
        name = str(path.relative_to(ROOT))
        need(name not in facts or facts[name] == row, "repeated source read has full identity")
        facts[name] = row
        originals[name] = pin
        return raw
    try:
        own = Path(__file__).resolve().relative_to(ROOT).as_posix()
        self_raw = relative(own).read_bytes()
        bind(dict(path=own,**identity(self_raw)))
        C = decode(bind(dict(path="tools/current_runtime/main3908_unified_f64_cumsum_v1/contract.json",
                             **CONTRACT)))
        validate_contract(C)
        builder_raw = bind(C["original_builder"])
        tree = ast.parse(builder_raw, filename=C["original_builder"]["path"])
        builder = types.ModuleType("unified3963_unchanged_source_builder")
        builder.__file__ = str(relative(C["original_builder"]["path"]))
        exec(compile(tree,builder.__file__,"exec",dont_inherit=True,optimize=0),builder.__dict__)
        manifest_raw = bind(C["manifest"])
        manifest = decode(manifest_raw)
        need(manifest["name"] == C["profile"] and "expected_native_sha256" not in manifest
             and all("expected_object_sha256" not in p for p in manifest["units"]),
             "no prior native or object identities inherited")
        source_interface = decode(bind(C["source_interface"]))
        need(source_interface["schema"] == "heptatorch.unified3963.complete-source-interface.v2"
             and source_interface["source"] == C["complete_source_identity"]
             and source_file_pin(source_interface["model"]) == C["complete_changed_function_model"]
             and source_file_pin(source_interface["manifest"]) == C["manifest"]
             and source_file_pin(source_interface["aggregate_reconstruction"]) == C["aggregate_reconstruction"]
             and source_file_pin(source_interface["complete_plan_storage_manifest"]) == C["complete_plan_manifest"]
             and source_file_pin(source_interface["complete_plan_identity"]) == C["complete_plan_identity"]
             and "aggregate_parts" not in source_interface
             and "aggregate_storage_manifest" not in source_interface
             and source_interface["native_execution_enabled"] is False
             and source_interface["native_image"] is None
             and source_interface["actual_CPython"] is False
             and source_interface["actual_native_compiler"] is False
             and source_interface["actual_native"] is False and source_interface["actual_Torch"] is False,
             "one exact v2 unit-reconstruction source interface without qualification transfer")
        pm = decode(bind(C["complete_plan_manifest"]))
        plan_raw = read_saved_parts(pm,C["complete_plan_identity"],7,
            "tools/current_runtime/main3908_unified_f64_cumsum_v1/complete-plan.json",bind)
        plan = decode(plan_raw)
        aggregate, reconstruction = reconstruct_current_aggregate(C,plan,builder,bind)
        report["complete_current_source_reconstruction"] = reconstruction
        source_root = relative("tools/current_runtime/main3908_unified_f64_cumsum_v1")
        by_path = {str(relative(p["path"])):p for p in C["complete_units"]}
        def virtual_bind(path, wanted):
            if path == source_root / "runtime.hepta":
                need(wanted == SOURCE["sha256"], "complete aggregate virtual source identity")
                return aggregate
            pin = by_path[str(path)]
            need(pin["sha256"] == wanted, "original manifest and whole unit pin agree")
            return bind(pin)
        runtime, units, summary = builder.check_sources(manifest,source_root,virtual_bind)
        need(identity(runtime) == SOURCE and summary["functions"] == 3963
             and summary["units_planned"] == 64 and summary["global_exports"] == 3974
             and summary["complete_core_bodies_matched"] == 3963,
             "unchanged original full-body/ABI/provider/DAG source gate")
        all_calls = external_calls = total_imports = definitions = 0
        complete = []
        for entry, raw, parsed in units:
            all_targets = [target.decode("ascii") for body in parsed["definitions"].values()
                           for target in builder.CALL.findall(body)]
            external = sum(target in parsed["imports"] for target in all_targets)
            all_calls += len(all_targets)
            external_calls += external
            total_imports += len(parsed["imports"])
            definitions += parsed["functions"]
            need(0 < parsed["functions"] <= 256 and len(parsed["signatures"]) <= 256
                 and parsed["blocks"] <= 2560 and parsed["instructions"] <= 8192
                 and len(raw) <= 1048576
                 and all(0 < body.count(b"\nblock ") <= 256
                         for body in parsed["definitions"].values()),
                 "actual complete unit and per-function compiler hard bounds")
            complete.append(dict(name=entry["name"],source=identity(raw),
                functions=parsed["functions"],blocks=parsed["blocks"],
                instructions=parsed["instructions"],all_calls=len(all_targets),
                external_calls=external,imports=len(parsed["imports"])))
        need(all_calls == 44529 and external_calls == 31933 < 32768
             and definitions == 3991, "exact full graph census and original strict external cap")
        need(full_identity(plan_raw) == {k:C["complete_plan_identity"][k] for k in ("blob_sha","bytes","sha256")},
             "the entire earlier-read exact plan remains bound")
        need(plan["source"] == SOURCE and plan["complete_function_count"] == 3963
             and plan["total_call_sites"] == all_calls
             and plan["predicted_external_call_sites"] == external_calls
             and plan["module_dependencies"] == summary["module_dependencies"]
             and plan["global_exports"] == 3974 and plan["total_native_defined_functions"] == 3991
             and plan["unit_roster"] and len(plan["unit_roster"]) == 64,
             "entire current plan source and graph interface")
        original_functions = decode(bind(C["complete_original_state_functions"]))
        for name,row in original_functions["functions"].items():
            matches = [parsed for entry,raw,parsed in units if name in parsed["definitions"]]
            need(len(matches) == 1 and matches[0]["definitions"][name] == row["body"].encode()
                 and identity(matches[0]["definitions"][name]) == row["identity"],
                 "complete original state address/retention validator body")
        # Reconstruct every original body and the original aggregate order.
        prior_definitions, prior_signatures, prior_units, prior_placements = {}, {}, {}, {}
        for old_pin in C["parent_units"]:
            old_raw = bind(old_pin)
            old = builder.parse_source(old_raw, unit=True)
            prior_units[old_pin["name"]] = (old_raw, old)
            if old_pin["name"] in builder.SUPPORT:
                continue
            for name, body in old["definitions"].items():
                need(name not in prior_definitions, "unique complete parent definition")
                prior_definitions[name] = body
                prior_signatures[name] = old["signatures"][name]
                prior_placements[name] = old_pin["name"]
        current = builder.parse_source(aggregate)
        original_order = plan["whole_original_aggregate_definition_order"]
        parent_raw = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
        parent_raw += b"".join(prior_definitions[name] for name in original_order)
        need(len(prior_definitions) == len(original_order) == 3960
             and len(set(original_order)) == 3960
             and identity(parent_raw) == C["parent_source"], "entire immediate3960 inverse before complete3940 ancestor execution")
        model = decode(bind(C["complete_changed_function_model"]))
        need(model["source"] == SOURCE and model["parent_source"] == C["parent_source"]
             and len(model["changed_original"]) == 6 and len(model["new_functions"]) == 3,
             "exact complete change population")
        for name, body in prior_definitions.items():
            need(current["signatures"][name] == prior_signatures[name],
                 "every original typed ABI preserved")
            need((current["definitions"][name] != body) == (name in model["changed_original"]),
                 "every unchanged body and exact changed set")
        need(set(current["definitions"]) - set(prior_definitions) == set(model["new_functions"]),
             "only three declared new native functions")
        for name, row in model["functions"].items():
            need(current["definitions"][name] == row["body"].encode("ascii")
                 and identity(current["definitions"][name]) == row["identity"],
                 "whole changed/new implementation bound")
        for name in ("linear", "linear_f64_previous_linear",
                     "rng_uniform_tensor", "linear_f64_previous_rng_uniform_tensor"):
            need(current["definitions"][name] == prior_definitions[name],
                 "whole existing F32/F64 public route and alias preserved")
        alias = "f64leafviewad_previous_node_valid_v1"
        need(current["definitions"][alias] == prior_definitions[alias],
             "complete inherited3940 alias remains byte-identical to3960")
        for name in model["changed_original"]:
            row = model["functions"][name]
            old = row["complete_before"].encode("ascii")
            e = row["complete_literal_edit"]
            need(old == prior_definitions[name] and identity(old) == row["before_identity"]
                 and e["offset"] == len(e["prefix"])
                 and (e["prefix"] + e["before"] + e["suffix"]).encode("ascii") == old
                 and (e["prefix"] + e["after"] + e["suffix"]).encode("ascii")
                     == current["definitions"][name],
                 "whole changed function, exact literal forward and inverse")
        def source_module(pin, label):
            source_raw = bind(pin)
            module = types.ModuleType(label)
            module.__file__ = str(relative(pin["path"]))
            exec(compile(source_raw, module.__file__, "exec",
                         dont_inherit=True, optimize=0), module.__dict__)
            return module
        structural = source_module(C["structure"], "unified3963_original_structure")
        slots = source_module(C["SSA"], "unified3963_original_SSA")
        typed_calls = source_module(C["typed_calls"], "unified3963_original_typed_calls")
        modules = {"aggregate": current}
        for entry, raw, parsed in units:
            if entry["name"] in builder.SUPPORT:
                modules[entry["name"]] = parsed
        structure_rows = []
        for scope, parsed in modules.items():
            for name, body in parsed["definitions"].items():
                structural.check_function(name, body)
                highest = slots.highest_slot(body)
                need(highest <= 2047, "original per-function highest SSA slot")
                structure_rows.append(dict(scope=scope, function=name,
                    body=identity(body), highest_ssa_slot=highest))
        call_rows = typed_calls.scoped_calls(modules)
        need(len(structure_rows) == len(call_rows) == 3991
             and sum(row["calls"] for row in call_rows) == 44529,
             "complete new aggregate/support SSA and typed-call population")
        external = set(modules["rng03"]["exports"])
        ordered, done, active = [], set(), set()
        def visit(name):
            if name in external:
                return
            need(name in current["definitions"] and name not in active,
                 "missing or cyclic function in original DFS")
            if name in done:
                return
            active.add(name)
            for called in sorted(set(builder.CALL.findall(current["definitions"][name]))):
                visit(called.decode("ascii"))
            active.remove(name)
            done.add(name)
            ordered.append(name)
        for name in current["definitions"]:
            visit(name)
        need(ordered == plan["whole_current_topological_function_order"],
             "original sorted-callee deterministic DFS")
        need(plan["strategy"] == C["packing_strategy"]
             and plan["whole_current_aggregate_definition_order"] == list(current["definitions"])
             and [row["name"] for row in plan["unit_roster"]]
                 == [entry["name"] for entry,raw,parsed in units],
             "complete new strategy and original aggregate-root order")
        all_headers = {name: body.splitlines(keepends=True)[0]
                       for name,body in current["definitions"].items()}
        for entry,raw,parsed in units:
            if entry["name"] in builder.SUPPORT:
                for name in parsed["exports"]:
                    need(name not in all_headers, "unique support export")
                    all_headers[name] = parsed["definitions"][name].splitlines(keepends=True)[0]
        whole_inverse_rows = []
        for fixed,(entry,raw,parsed) in zip(plan["unit_roster"],units):
            old_raw,old = prior_units[entry["name"]]
            need(fixed["source"] == identity(raw)
                 and fixed["functions"] == parsed["functions"]
                 and fixed["signatures"] == len(parsed["signatures"])
                 and fixed["blocks"] == parsed["blocks"]
                 and fixed["instructions"] == parsed["instructions"]
                 and fixed["exports"] == parsed["exports"]
                 and fixed["path"] == entry["path"]
                 and fixed["complete_import_order"] == list(parsed["imports"])
                 and fixed["imports"] == {n:[[t.decode("ascii") for t in p] for p in sig]
                                           for n,sig in parsed["imports"].items()}
                 and fixed["maximum_function_blocks"] == max(
                     b.count(b"\nblock ") for b in parsed["definitions"].values())
                 and fixed["all_calls"] == sum(len(builder.CALL.findall(b))
                     for b in parsed["definitions"].values())
                 and fixed["external_calls"] == sum(t.decode("ascii") in parsed["imports"]
                     for b in parsed["definitions"].values() for t in builder.CALL.findall(b))
                 and fixed["complete_defined_function_order"] == list(parsed["definitions"]),
                 "every physical unit agrees with its complete saved plan")
            if entry["name"] in builder.SUPPORT:
                need(raw == old_raw, "complete original support including private functions")
            else:
                members = set(parsed["definitions"])
                inherited = set(old["definitions"])
                names = [n for n in old["definitions"] if n in members]
                names += [n for n in current["definitions"] if n in members and n not in inherited]
                exports = [n for n in old["exports"] if n in members]
                exports += [n for n in current["definitions"] if n in members and n not in inherited]
                imports = sorted({t.decode("ascii") for body in parsed["definitions"].values()
                                  for t in builder.CALL.findall(body)} - members)
                need(names == list(parsed["definitions"]) and exports == parsed["exports"]
                     and imports == list(parsed["imports"])
                     and all(plan["placements"][n] == entry["name"] for n in names),
                     "deterministic complete incoming/export/import placement order")
                declaration = lambda n: re.sub(rb" entry\([^)]*\)\n$", b" external()\n", all_headers[n])
                reconstructed = old_raw[:old_raw.index(b"\n")+1]
                reconstructed += b"exports(" + ",".join(exports).encode("ascii") + b")\n"
                reconstructed += b"".join(declaration(n) for n in imports)
                reconstructed += b"".join(current["definitions"][n] for n in names)
                need(reconstructed == raw, "whole new unit exactly regenerated from complete functions")
                old_first = next(iter(old["definitions"].values()))
                need(old_raw.count(old_first) == 1, "one whole first original body")
                restored = old_raw[:old_raw.index(old_first)]
                restored += b"".join(model["functions"][n]["complete_before"].encode("ascii")
                                    if n in model["changed_original"] else current["definitions"][n]
                                    for n in old["definitions"])
                need(restored == old_raw, "whole original unit inverse including every import and export")
            whole_inverse_rows.append(dict(name=entry["name"], original=identity(old_raw),
                                           current=identity(raw), whole_inverse=True))
        need(sum(row["original"] == row["current"] for row in whole_inverse_rows) == 60,
             "sixty physical units unchanged, only four immediate units changed")
        component = decode(bind(C["tracked_cumsum_component"]))
        report["complete_immediate_component_inverse"] = component_inverse(
            C,component,current,prior_definitions,original_order,parent_raw,plan,prior_placements)
        report["complete_parent3960_source"] = execute_original_parent_source(
            C,parent_raw,output,bind,source_module)
        report["source_interface"] = C["source_interface"]
        Q = source_module(C["probe_composer"], "unified3963_original_probe_composer")
        adapter = types.SimpleNamespace(need=need, identity=identity)
        packing = dict(functions=256,blocks=2560,instructions=8192)
        records = [dict(name=e["name"],path=e["path"],raw=r,parsed=p) for e,r,p in units]
        actual_graph = Q.check_global(builder,records,adapter,packing,32768)
        need(actual_graph["source_call_prediction"] == dict(all_calls=44529,external_calls=31933,
             strict_limit=32768,actual_ELF_rows_received=False),
             "actual whole64 source graph, ordered providers and strict external bound")
        provider_map = {n:dict(unit=r["unit"],ordinal=r["ordinal"],
            ABI=dict(parameters=r["ABI"][0],results=r["ABI"][1],effects=r["ABI"][2]))
            for n,r in actual_graph["complete_provider_ABIs"].items()}
        need(provider_map == plan["complete_provider_ABIs"]
             and plan["fixed_core_unit_order"] == [e["name"] for e,r,p in units
                                                  if e["name"] not in builder.SUPPORT],
             "every complete provider ABI, external entry and fixed unit order")
        probe_raw = bind(C["probe"])
        owners = next(raw for entry,raw,parsed in units if entry["name"] == "owners")
        joint,joint_parsed,joint_inverse = Q.compose_sources(builder,owners,probe_raw,adapter)
        Q.check_inverse(joint,joint_inverse,adapter)
        need(identity(joint) == C["owners_probe"], "whole original Owner/probe identity")
        variant = records[:-1] + [dict(name="owners_probe",path="qualification/owners_probe.hepta",
                                      raw=joint,parsed=joint_parsed)]
        joint_graph = Q.check_global(builder,variant,adapter,packing,32768)
        need(joint_graph["source_call_prediction"] == dict(all_calls=44537,external_calls=31940,
             strict_limit=32768,actual_ELF_rows_received=False)
             and plan["qualification_graph"] == dict(all_calls=44537,external_calls=31940,strict_limit=32768),
             "separate actual full64 probe source graph and original strict bound")
        report["complete_new_unit_inverses"] = whole_inverse_rows
        report["complete_ordered_provider_ABIs"] = actual_graph["complete_provider_ABIs"]
        report["complete_probe_source_graph"] = joint_graph
        report["complete_probe_source_inverse"] = joint_inverse
        report["new_packing_strategy"] = C["packing_strategy"]
        report["complete_structure_and_SSA"] = structure_rows
        report["complete_typed_calls"] = call_rows
        report["complete_original_DFS"] = ordered
        report["changed_original_functions"] = model["changed_original"]
        report["new_native_functions"] = model["new_functions"]
        owners = next(raw for entry,raw,parsed in units if entry["name"] == "owners")
        need(builder.sha(owners) == builder.SUPPORT["owners"], "whole original Owner unchanged")
        controls = []
        for label, modify in (
            ("old-source",lambda c:c["source"].update(bytes=12856311)),
            ("old-population",lambda c:c["complete_counts"].update(core_functions=3919)),
            ("native-enabled",lambda c:c.update(native_execution_enabled=True)),
            ("old-image",lambda c:c.update(native_image={"bytes":1,"sha256":"0"*64})),
            ("relaxed-call-limit",lambda c:c["limits"].update(strict_external_calls=32769)),
            ("missing-unit",lambda c:c["complete_units"].pop()),
            ("duplicate-unit",lambda c:c["complete_units"].__setitem__(1,c["complete_units"][0])),
            ("changed-reconstruction",lambda c:c["aggregate_reconstruction"].update(sha256="0"*64)),
        ):
            mutated = decode(encode(C))
            modify(mutated)
            try:
                validate_contract(mutated)
            except ValueError:
                controls.append(dict(name=label,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL"))
            else:
                raise ValueError("source descriptor control accepted " + label)
        report.update(status="PASS_COMPLETE3963_SOURCE_ONLY",source=SOURCE,
            original_builder=C["original_builder"],complete_original_source_summary=summary,
            complete_unit_metrics=complete,all_calls=all_calls,external_calls=external_calls,
            imports=total_imports,native_definitions=definitions,original_functions_bound=len(original_functions["functions"]),
            complete_contract_controls=controls,whole_original_Owner_bound=True)
        before = dict(facts)
        for name,pin in list(originals.items()):
            bind(pin)
        need(facts == before, "all complete source bytes and seven physical fields unchanged")
        report["complete_inputs_after"] = dict(facts)
        report["actual_native_qualification"] = "HOLD"
        validate_two_layer_source_report(report,C)
    except BaseException as error:
        report["complete_failure"] = dict(type=type(error).__name__,message=str(error),
                                         traceback=traceback.format_exc())
        raise
    finally:
        raw = encode(report)
        with (output / "source-report.json").open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need((output / "source-report.json").read_bytes() == raw, "complete source report readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    run(args.output.resolve(strict=True))


if __name__ == "__main__":
    main()
