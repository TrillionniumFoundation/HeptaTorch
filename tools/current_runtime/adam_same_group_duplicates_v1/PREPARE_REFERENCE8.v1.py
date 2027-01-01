#!/usr/bin/env python3
"""Freeze a new legal same-group duplicate Adam/AdamW reference population."""
from pathlib import Path
import ast
import copy
import hashlib
import json

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
OLD = BASE / "root-f64-adam-rank64-v1"

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def put(path, raw):
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw
    return pin(raw)

def change(raw, edits):
    text = raw.decode()
    for before, after, count in edits:
        assert text.count(before) == count and after not in text, (before, text.count(before))
        text = text.replace(before, after)
    reverse = text
    for before, after, count in reversed(edits):
        assert reverse.count(after) == count
        reverse = reverse.replace(after, before)
    assert reverse.encode() == raw
    ast.parse(text)
    return text.encode()

def main():
    old32 = (OLD / "ORIGINAL_F32_ADAM28_PLAN.json").read_bytes()
    old64 = (OLD / "PREDECLARED_F64_RANK64_20.json").read_bytes()
    assert pin(old32)["sha256"] == "5d897b8749c615a52cc095d355aad648f004aa19a02363b4632782665fd5f96e"
    assert pin(old64)["sha256"] == "4f001b10387c0de22473d329ffdf5764aa964e09e17ce8681db14de2c7c867b4"
    f32, f64 = json.loads(old32), json.loads(old64)
    cases = []
    selections = [(0, 2, 2), (4, 0, 2), (0, 9, 3), (4, 5, 3), (0, 22, 2), (4, 14, 2), (0, 27, 3), (4, 19, 3)]
    for dtype, parent_index, occurrences in selections:
        case = copy.deepcopy((f32 if dtype == 0 else f64)["cases"][parent_index])
        assert case["dtype"] == dtype
        case.update(case=len(cases), label="duplicate-" + str(occurrences) + "-" + ("F32-" if dtype == 0 else "") + case["label"], occurrences=occurrences, parent_case_index=parent_index)
        cases.append(case)
    plan = {"schema": "heptatorch.adam-same-group-duplicates.fixed8.v1", "cases": cases, "F32_controls": 4, "F64_cases": 4, "stage_order": f64["stage_order"], "ordinary_valid_Tensor_API_only": True, "damaged_Owner_or_malformed_wire": False, "independent_of_observed_candidate_outputs": True, "original_numerical_inputs_and_options_unchanged": True, "only_new_lifecycle_axis": "Two or three occurrences of the same Tensor in one optimizer group, including repeated updates, zero_grad and checkpoint restoration.", "source_plans": {"F32": pin(old32), "F64": pin(old64)}, "fixed_original_limits": f64["fixed_original_limits"]}
    plan_raw = enc(plan)
    plan_pin = put(ROOT / "PREDECLARED_ADAM_DUPLICATE8.json", plan_raw)
    put(ROOT / "ORIGINAL_F32_PLAN.json", old32)
    put(ROOT / "ORIGINAL_F64_PLAN.json", old64)
    before = (OLD / "REFERENCE_F64_RANK64_20.v1.py").read_bytes()
    assert pin(before)["sha256"] == "0dba61bb3816f4a4b7d2bab5721ab40f8eba136d9c800d1dcaa1e825e8d84d14"
    construct = ('    constructor_warnings=[]\n'
                 '    def make_optimizer():\n'
                 '     with warnings.catch_warnings(record=True)as caught:\n'
                 '      warnings.simplefilter("always")\n'
                 '      value=cls([p]*case["occurrences"],**cfg)\n'
                 '     constructor_warnings.extend(dict(category=x.category.__name__,message=str(x.message))for x in caught)\n'
                 '     return value\n'
                 '    opt=make_optimizer();old_states=None\n')
    edits = [
        ('import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback\n', 'import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback,warnings\n', 1),
        ('PLAN_SHA="4f001b10387c0de22473d329ffdf5764aa964e09e17ce8681db14de2c7c867b4"', 'PLAN_SHA="' + plan_pin["sha256"] + '"', 1),
        ('heptatorch.adam-f64-rank64.actual-fixed-torch20.v1', 'heptatorch.adam-duplicates.actual-fixed-torch8.v1', 1),
        ('len(plan["cases"])==20 and [x["case"]for x in plan["cases"]]==list(range(20))and plan["F64_cases"]==20 and plan["F32_controls"]==0,"complete predeclared20"', 'len(plan["cases"])==8 and [x["case"]for x in plan["cases"]]==list(range(8))and plan["F64_cases"]==4 and plan["F32_controls"]==4 and all(x["occurrences"]in(2,3)for x in plan["cases"]),"complete predeclared8 duplicates"', 1),
        ('    opt=cls([p],**cfg);old_states=None\n', construct, 1),
        ('parameter_group_count=len(optimizer.param_groups),parameter_is_group_parameter=', 'parameter_group_count=len(optimizer.param_groups),parameter_occurrences=len(optimizer.param_groups[0]["params"]),all_group_parameters_are_parameter=all(x is p for x in optimizer.param_groups[0]["params"]),parameter_is_group_parameter=', 1),
        ('set(saved["state"])=={0},"complete single-param checkpoint keys"', 'set(saved["state"])=={case["occurrences"]-1},"complete repeated-param checkpoint keys"', 1),
        ('saved["state"][0][n]is t', 'saved["state"][case["occurrences"]-1][n]is t', 1),
        ('    restored=cls([p],**cfg);restored.load_state_dict(saved);', '    restored=make_optimizer();restored.load_state_dict(saved);', 1),
        ('    item["status"]="PASS_ACTUAL_FIXED_TORCH_ORDINARY_ADAM_LIFECYCLE_ONLY"', '    item["constructor_warnings"]=constructor_warnings\n    need(len(constructor_warnings)==2 and all(x["category"]=="UserWarning"and "duplicate parameters"in x["message"]for x in constructor_warnings),"both real duplicate warnings")\n    item["status"]="PASS_ACTUAL_FIXED_TORCH_DUPLICATE_ADAM_LIFECYCLE_ONLY"', 1),
        ('"all20 ordinary lifecycles"', '"all8 repeated-parameter lifecycles"', 1),
        ('PASS_ACTUAL_FIXED_TORCH_ALL20_ADAM_F64_RANK64_LIFECYCLES_ONLY', 'PASS_ACTUAL_FIXED_TORCH_ALL8_ADAM_DUPLICATE_LIFECYCLES_ONLY', 1),
    ]
    worker = change(before, edits)
    worker_pin = put(ROOT / "REFERENCE_ADAM_DUPLICATE8.v1.py", worker)
    old_outer = (OLD / "RUN_REFERENCE20_ONCE.v1.py").read_bytes()
    outer_edits = [
        ('heptatorch.adam-f64-rank64.reference-request.v1', 'heptatorch.adam-duplicate8.reference-request.v1', 1),
        ('dict(cases=20,stages=180)', 'dict(cases=8,stages=72)', 1),
        ('r.get("completed_cases")==r.get("passed_cases")==20 and r.get("completed_stages")==180', 'r.get("completed_cases")==r.get("passed_cases")==8 and r.get("completed_stages")==72', 1),
    ]
    outer = change(old_outer, outer_edits)
    outer_pin = put(ROOT / "RUN_REFERENCE8_ONCE.v1.py", outer)
    helper = (OLD / "PROC_EXIT_PIPE_SUPERVISOR.v2.py").read_bytes()
    assert pin(helper)["sha256"] == "803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739"
    helper_pin = put(ROOT / "PROC_EXIT_PIPE_SUPERVISOR.v2.py", helper)
    old_request = (OLD / "REFERENCE20_REQUEST.v1.json").read_bytes()
    request = json.loads(old_request)
    request.update(schema="heptatorch.adam-duplicate8.reference-request.v1", cohort={"cases": 8, "stages": 72}, expected_worker_status="PASS_ACTUAL_FIXED_TORCH_ALL8_ADAM_DUPLICATE_LIFECYCLES_ONLY", worker={"path": str(ROOT / "REFERENCE_ADAM_DUPLICATE8.v1.py"), "content": worker_pin}, worker_report_path=str(ROOT / "actual-reference8-v1/result/REPORT.json"))
    request["arguments"][5] = str(ROOT / "PREDECLARED_ADAM_DUPLICATE8.json")
    request["arguments"][7] = str(ROOT / "actual-reference8-v1/result")
    controls = [("REFERENCE_ADAM_DUPLICATE8.v1.py", worker_pin), ("RUN_REFERENCE8_ONCE.v1.py", outer_pin), ("PROC_EXIT_PIPE_SUPERVISOR.v2.py", helper_pin), ("PREDECLARED_ADAM_DUPLICATE8.json", plan_pin)]
    request["control_inputs"] = [{"path": str(ROOT / name), "content": identity} for name, identity in controls]
    request_pin = put(ROOT / "REFERENCE8_REQUEST.v1.json", enc(request))
    relation = {"schema": "heptatorch.adam-duplicates.reference8-complete-control-inverse.v1", "worker": {"before_complete_utf8": before.decode(), "after_complete_utf8": worker.decode(), "edits": [{"before": a, "after": z, "count": n} for a, z, n in edits]}, "outer": {"before_complete_utf8": old_outer.decode(), "after_complete_utf8": outer.decode(), "edits": [{"before": a, "after": z, "count": n} for a, z, n in outer_edits]}, "request_before_complete_utf8": old_request.decode(), "request_after_complete_utf8": enc(request).decode(), "whole_forward_and_reverse": True, "original_supervisor_unchanged": helper_pin, "reference_executed": False, "original_numerical_algorithms_snapshot_logic_and_resource_limits_unchanged": True, "new_population": {"cases": 8, "stages": 72, "F32": 4, "F64": 4, "same_group_occurrences": [2, 3]}}
    put(ROOT / "COMPLETE_REFERENCE8_CONTROL_RELATION.json", enc(relation))
    print(json.dumps({"plan": plan_pin, "worker": worker_pin, "outer": outer_pin, "request": request_pin, "reference_executed": False}), flush=True)

if __name__ == "__main__":
    main()
