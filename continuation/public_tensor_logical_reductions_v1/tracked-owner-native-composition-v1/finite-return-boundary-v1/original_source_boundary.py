#!/usr/bin/env python3
"""Preserve the original finite SOURCE serializer's twenty exact tuple fields.

This is an explicit report boundary. The original SOURCE program, real method
calls, plans, report bytes, flags, Owner guards and native defaults are unchanged.
"""
import copy
import json
import math

PARSER_INPUT = json.loads("{\"path\":\"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/public-parser-inputs.json\",\"blob_sha\":\"23ed5d2353b80f80351b9ffed846397bbdd5a1a3\",\"bytes\":40262,\"sha256\":\"2e933610aa5da1ed90d6b5a35e4cbf31cc89b87081c1ce9e90d7be2c87ad12c0\"}")
FORWARDING_NAMES = (
    "actual-source-forwarding-any-tensor",
    "actual-source-forwarding-any-functional",
    "actual-source-forwarding-all-tensor",
    "actual-source-forwarding-all-functional",
)
TUPLE_ORDINALS = (1, 11, 13, 15, 16)


def need(value, message):
    if not value:
        raise ValueError(message)


def same_value(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same_value(left[key], right[key]) for key in left)
    if type(left) in (list, tuple):
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    return left == right


def declared_tuple_fields(original_input, returned, parser):
    need(type(original_input) is dict and type(returned) is dict and type(parser) is dict
         and parser["schema"] == "heptatorch.public-logical.explicit-parser-inputs.v1"
         and type(parser["rows"]) is list and len(parser["rows"]) == 18
         and tuple(index for index, row in enumerate(parser["rows"]) if row["kind"] == "tuple") == TUPLE_ORDINALS
         and original_input["control_count"] == 55
         and [row["name"] for row in returned["controls"]] == original_input["control_names"]
         and len(returned["controls"]) == 55,
         "the complete original55 declaration and all eighteen fixed parser recipes")
    expected = {}
    for name in FORWARDING_NAMES:
        matches = [index for index, row in enumerate(returned["controls"]) if row["name"] == name]
        need(len(matches) == 1, "one exact original forwarding control")
        index = matches[0]
        need(index == 13 + FORWARDING_NAMES.index(name), "the original complete forwarding order")
        detail = returned["controls"][index]["detail"]
        records = detail["records"]
        need(detail["actual_complete_method_called"] is True
             and detail["controlled_recorders_only"] is True
             and detail["Tensor_constructed"] is detail["Runtime_constructed"] is detail["native_execution"] is False
             and type(records) is list and len(records) == 18,
             "whole actual original method-forwarding SOURCE details")
        form = "tensor" if name.endswith("-tensor") else "functional"
        for ordinal, (record, recipe) in enumerate(zip(records, parser["rows"])):
            need(record["recipe_key"] == "public_parser:" + str(ordinal)
                 and record["call_form"] == form
                 and record["keepdim_type"] == type(recipe["keepdim"]).__name__
                 and same_value(record["keepdim"], recipe["keepdim"]),
                 "every original exact parser call and literal keepdim type/value")
            if ordinal in TUPLE_ORDINALS:
                need(type(recipe["value"]) is list and record["dim_type"] == "tuple"
                     and type(record["dim_value"]) is tuple
                     and same_value(record["dim_value"], tuple(recipe["value"])),
                     "only the original actual tuple argument values at their declared paths")
                expected[("controls", index, "detail", "records", ordinal, "dim_value")] = tuple(recipe["value"])
            else:
                kind = recipe["kind"]
                wanted_type = {"none": type(None), "list": list, "scalar": type(recipe["value"])}[kind]
                need(type(record["dim_value"]) is wanted_type
                     and record["dim_type"] == wanted_type.__name__
                     and same_value(record["dim_value"], recipe["value"]),
                     "every original non-tuple parser type and value is unchanged")
    need(len(expected) == 20, "all and only twenty original report tuple paths")
    return expected


def normalize_return(returned, expected):
    active, converted = set(), []
    def visit(value, path):
        kind = type(value)
        if kind in (type(None), bool, int, str):
            return value
        if kind is float:
            need(math.isfinite(value), "no non-finite original report number")
            return value
        need(kind in (dict, list, tuple), "only exact builtin original JSON report values")
        need(id(value) not in active, "no cycle in the complete original report")
        active.add(id(value))
        try:
            if kind is dict:
                need(all(type(key) is str for key in value), "only literal string keys in the complete original report")
                return {key: visit(item, path + (key,)) for key, item in value.items()}
            if kind is tuple:
                need(path in expected and same_value(value, expected[path]),
                     "no tuple outside the exact twenty original forwarding fields")
                converted.append(dict(path=list(path), original_type="tuple", stored_type="list",
                                      original_items=list(value)))
            return [visit(item, path + (index,)) for index, item in enumerate(value)]
        finally:
            active.remove(id(value))
    normalized = visit(returned, ())
    need([tuple(row["path"]) for row in converted] == list(expected),
         "every original tuple field converted once in complete report order")
    return normalized, converted


def accept_original_return(base, original_input, returned, saved_raw, parser):
    """Use the original complete writer, then consume the exact stored JSON."""
    before = copy.deepcopy(returned)
    expected = declared_tuple_fields(original_input, returned, parser)
    normalized, converted = normalize_return(returned, expected)
    need(type(saved_raw) is bytes and base.encode(returned) == saved_raw
         and base.encode(normalized) == saved_raw,
         "whole original actual return and explicit boundary reproduce saved bytes exactly")
    stored = base.decode(saved_raw)
    need(same_value(stored, normalized) and base.encode(stored) == saved_raw
         and same_value(returned, before),
         "original complete strict saved JSON and every returned Python value remain unchanged")
    return normalized, dict(
        schema="heptatorch.original-finite-SOURCE.explicit-report-boundary.v1",
        status="PASS_COMPLETE_ORIGINAL_RETURN_AND_SAVED_JSON_BOUNDARY_ONLY",
        tuple_fields=converted, tuple_field_count=20,
        complete_original_serialized_bytes=len(saved_raw),
        complete_original_report_bytes_unchanged=True,
        original_returned_python_values_unchanged=True,
        original_report_dim_type_labels_unchanged=True,
        only_declared_twenty_tuple_paths_converted=True,
        illegal_types_nonfinite_cycles_and_extra_tuple_paths_refused=True,
        original55_SOURCE_controls_unchanged=True,
        native_execution=False, Torch_execution=False,
        native_qualification_granted=False, numerical_qualification_granted=False,
    )


def source_boundary_controls(base, original_input, returned, saved_raw, parser):
    """Exercise this exact boundary with the actual original55 return and bytes."""
    controls = []
    normalized, proof = accept_original_return(base, original_input, returned, saved_raw, parser)
    controls.append(dict(name="original55-complete-return-bytes-and-twenty-tuple-paths",
        status="PASS", native_execution=False, detail=proof))
    need(not same_value(base.decode(saved_raw), returned),
         "the actual original return differs from stored JSON only at the explicit tuple boundary")
    controls.append(dict(name="original55-legacy-direct-object-comparison-would-reject",
        status="PASS", native_execution=False,
        detail=dict(actual_original_return_used=True, actual_original_saved_bytes_used=True,
                    declared_tuple_fields=20, old_object_comparison_false=True)))
    snapshots = copy.deepcopy(returned)
    def refusal(name, action, expected):
        try:
            action()
        except ValueError as error:
            need(str(error) == expected, "the exact original-report-boundary rejection")
            controls.append(dict(name=name, status="PASS", native_execution=False,
                detail=dict(expected_refusal=True, exception_type="ValueError", complete_message=str(error),
                            actual_original_return_used=True, original_source_or_report_modified=False)))
        else:
            raise ValueError("changed original report boundary accepted")
    changed = copy.deepcopy(returned)
    changed["unexpected_tuple"] = (1,)
    refusal("original55-boundary-rejects-extra-tuple-path",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "no tuple outside the exact twenty original forwarding fields")
    changed = copy.deepcopy(returned)
    changed["controls"][13]["detail"]["records"][1]["dim_value"] = []
    refusal("original55-boundary-rejects-missing-original-tuple-type",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "only the original actual tuple argument values at their declared paths")
    changed = copy.deepcopy(returned)
    changed["controls"][13]["detail"]["records"][11]["dim_value"] = (1, 0)
    refusal("original55-boundary-rejects-bool-to-int-tuple-element",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "only the original actual tuple argument values at their declared paths")
    changed = copy.deepcopy(normalized)
    changed["controls"][13]["detail"]["records"][1]["dim_value"] = [0]
    wrong_raw = base.encode(changed)
    refusal("original55-boundary-rejects-changed-complete-saved-bytes",
        lambda: accept_original_return(base, original_input, returned, wrong_raw, parser),
        "whole original actual return and explicit boundary reproduce saved bytes exactly")
    changed = copy.deepcopy(returned)
    changed["invalid_nonstring_keys"] = {1: "explicit SOURCE fixture"}
    refusal("original55-boundary-rejects-nonstring-key",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "only literal string keys in the complete original report")
    changed = copy.deepcopy(returned)
    changed["invalid_value"] = {1}
    refusal("original55-boundary-rejects-non-JSON-type",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "only exact builtin original JSON report values")
    changed = copy.deepcopy(returned)
    changed["invalid_value"] = float("inf")
    refusal("original55-boundary-rejects-nonfinite",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "no non-finite original report number")
    changed = copy.deepcopy(returned)
    cycle = []
    cycle.append(cycle)
    changed["invalid_cycle"] = cycle
    refusal("original55-boundary-rejects-cycle",
        lambda: accept_original_return(base, original_input, changed, saved_raw, parser),
        "no cycle in the complete original report")
    need(len(controls) == 10 and same_value(returned, snapshots)
         and base.encode(returned) == saved_raw and base.encode(normalized) == saved_raw,
         "all ten actual report-boundary controls preserve the original return and complete bytes")
    return normalized, proof, controls

