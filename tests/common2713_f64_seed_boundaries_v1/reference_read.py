"""Whole fresh complete-v3 actual24 capture, actual metadata and all original custody."""
import ast
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_PACKAGE = ROOT / "tests/common2712_f64_seed_reference_v3"
ORIGINAL = ROOT / "tests/unified_retained_unary_coexistence_v1/support.py"
ORIGINAL_SHA = "aa3aa708540ed69fc7ceeab3e4331995b3e48e87eae879b39d962ae724aefca8"
WARNING_BYTES = 516
WARNING_SHA = "6c72f318728a935e207dc6b72f92b472dbbefc964ee2666734346c75053e11ba"


def checked_value(value, need):
    if value is None:
        return None
    need(set(value) == {"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},
         "all complete actual value and nonmutating-helper observation fields")
    need(value["raw_version_before_snapshot"] == value["raw_version_after_snapshot"]
         == value["snapshot"]["version"] == value["identity"]["version"],
         "all actual raw Version probes agree with complete snapshot")
    s,i=value["snapshot"],value["identity"]
    need(set(s)=={"dtype","width","shape","strides","offset","numel","storage_bytes",
                  "physical_hex","logical_hex","version","is_view"}
         and set(i)=={"tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr",
                      "version","requires_grad","is_leaf","is_view","grad_fn","device",
                      "layout","is_conj","is_neg","retains_grad"},
         "every original snapshot and identity field plus the actual retains_grad property")
    need(s["dtype"]=="torch.float64" and s["width"]==8 and not s["is_view"]
         and i["device"]=="cpu" and i["layout"]=="torch.strided"
         and not i["is_view"] and not i["is_conj"] and not i["is_neg"]
         and all(type(i[k]) is bool for k in ("requires_grad","is_leaf","is_view",
                                              "is_conj","is_neg","retains_grad"))
         and type(i["version"]) is int and i["version"]>=0
         and all(type(i[k]) is int and i[k]>=0 for k in
                 ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"))
         and i["tensor_impl"]>0 and i["storage_impl"]>0,
         "complete actual inline F64 identity and flags")
    shape,strides=s["shape"],s["strides"]
    need(0<=len(shape)<=4 and len(shape)==len(strides)
         and all(type(x) is int and x>=0 for x in shape+strides+[s["offset"]]),
         "complete actual nonnegative inline geometry")
    count=1
    for size in shape:count*=size
    raw=bytes.fromhex(s["physical_hex"]);logical=bytearray()
    need(len(raw)==s["storage_bytes"] and len(raw)%8==0 and count==s["numel"],
         "complete actual physical storage and logical extent")
    for index in range(count):
        remainder,address=index,s["offset"]*8
        for axis in range(len(shape)-1,-1,-1):
            address+=(remainder%shape[axis])*strides[axis]*8
            remainder//=shape[axis]
        need(0<=address<=len(raw)-8,"every full actual logical element inside storage")
        logical.extend(raw[address:address+8])
    need(logical.hex()==s["logical_hex"],"every physical/logical byte checked without gradient arithmetic")
    return dict(snapshot=s,identity=i)


def validate_case(sample, actual, cases, need):
    need(actual["id"] == sample["id"] and actual["input_sha256"] == cases.digest(sample)
         and actual["actual_Torch_executed"] is True and actual["native_executed"] is False
         and actual["expected_gradient_values_or_versions_calculated_by_host"] is False
         and actual["calls"] == len(actual["results"]) == 4
         and [row["action"] for row in actual["results"]] == sample["actions"],
         "every one of the complete24 actual branch observations and all96 events")
    need(actual["held_seeds_before"] == actual["held_seeds_after"],
         "all complete actual externally held seeds unchanged")
    for name in ("leaf","target"):
        checked_value(actual["initial"][name],need)
    for value in actual["held_seeds_before"] + actual["held_seeds_after"] + actual["temporary_seeds"]:
        checked_value(value,need)
    for row in actual["results"]:
        need(row["status"] == "success" and set(row) == {"action","status","before","after"},
             "whole actual ordered backward or clear event")
        for side in ("before","after"):
            state=row[side]
            need(set(state) == {"leaf","target","leaf_gradient","target_gradient"}
                 and state["leaf"] == actual["initial"]["leaf"]
                 and state["target"] == actual["initial"]["target"],
                 "all complete actual source states unchanged")
            for value in state.values():checked_value(value,need)
            if sample["target"] == "direct":
                need(state["leaf"] == state["target"] and state["leaf_gradient"] == state["target_gradient"],
                     "actual direct target/leaf and gradient identity equality")
    need(len(actual["held_seeds_before"]) == (3 if sample["seed"] == "held-explicit" else 0)
         and len(actual["temporary_seeds"]) == (3 if sample["seed"] == "temporary-explicit" else 0),
         "all actual seed-lifetime branches with no omitted seed observations")
    validate_complete_metadata(sample,actual,need)


def validate_complete_metadata(sample, actual, need):
    need(set(actual)=={"id","input_sha256","initial","held_seeds_before","held_seeds_after",
        "temporary_seeds","results","calls","actual_Torch_executed","native_executed",
        "expected_gradient_values_or_versions_calculated_by_host",
        "native_support_or_new_numerical_qualification_claimed","captured_warnings",
        "reference_profile","every_warning_record_preserved"},
        "whole complete-v3 actual row including every warning")
    need(actual["reference_profile"]=="actual24-complete-retention-and-warning-records.v3"
         and actual["every_warning_record_preserved"] is True
         and actual["native_support_or_new_numerical_qualification_claimed"] is False,
         "explicit metadata-complete profile with no native transfer")
    leaf=checked_value(actual["initial"]["leaf"],need)
    target=checked_value(actual["initial"]["target"],need)
    i=leaf["identity"]
    need(i["requires_grad"] and i["is_leaf"] and i["grad_fn"] is None and not i["retains_grad"],
         "actual differentiable direct source retains no nonleaf gradient")
    recipe=sample["recipe"]
    need(leaf["snapshot"]["shape"]==recipe["shape"]
         and leaf["snapshot"]["strides"]==recipe["strides"]
         and leaf["snapshot"]["offset"]==recipe["offset"]
         and leaf["snapshot"]["physical_hex"]==recipe["physical_hex"]
         and leaf["snapshot"]["version"]==0,"entire unchanged literal source recipe")
    if sample["target"]=="direct":
        need(actual["initial"]["leaf"]==actual["initial"]["target"],"same actual direct target")
    else:
        need(target["identity"]["requires_grad"] and not target["identity"]["is_leaf"]
             and target["identity"]["retains_grad"]
             and target["identity"]["grad_fn"]=={"neg":"NegBackward0","clone":"CloneBackward0"}[sample["target"]],
             "all actual nonleaf fields remain explicit, never projected into direct native state")
    for value in actual["held_seeds_before"]+actual["held_seeds_after"]+actual["temporary_seeds"]:
        seed=checked_value(value,need)
        need(not seed["identity"]["requires_grad"] and seed["identity"]["is_leaf"]
             and seed["identity"]["grad_fn"] is None and not seed["identity"]["retains_grad"]
             and seed["snapshot"]["shape"]==target["snapshot"]["shape"],"each complete actual noAD seed")
    results=actual["results"]
    need(results[1]["before"]==results[0]["after"]
         and results[2]["before"]==results[1]["after"]
         and results[3]["before"]==results[2]["after"],"every consecutive complete actual state")
    need(results[0]["before"]["leaf_gradient"] is None and results[0]["before"]["target_gradient"] is None
         and results[2]["after"]["leaf_gradient"] is None and results[2]["after"]["target_gradient"] is None,
         "whole initial and cleared gradient state")
    for number in (0,1,3):
        row=results[number]
        need(row["after"]["leaf_gradient"] is not None and row["after"]["target_gradient"] is not None,
             "both actual gradients after every backward")
    for row in results:
        for side in ("before","after"):
            for field in ("leaf_gradient","target_gradient"):
                value=row[side][field]
                if value is None:continue
                gradient=checked_value(value,need);i=gradient["identity"]
                need(not i["requires_grad"] and i["is_leaf"] and not i["retains_grad"]
                     and i["grad_fn"] is None and gradient["snapshot"]["shape"]==leaf["snapshot"]["shape"],
                     "every complete actual noAD gradient")
    first,second,third=[results[i]["after"]["leaf_gradient"]["identity"] for i in (0,1,3)]
    need(all(first[k]==second[k] for k in ("tensor_impl","storage_impl"))
         and all(second[k]!=third[k] for k in ("tensor_impl","storage_impl")),
         "actual accumulation preserves its gradient and clear replaces a still-held object")
    warnings=actual["captured_warnings"]
    need(isinstance(warnings,list),"complete captured warning list")
    for row in warnings:
        need(set(row)=={"category","category_module","message","filename","lineno"}
             and row["category"]=="UserWarning" and row["category_module"]=="builtins"
             and row["filename"].endswith("/torch/autograd/graph.py") and row["lineno"]==1113,
             "complete warning category and actual original callsite")
        grad=results[0]["after"]["leaf_gradient"]["snapshot"];param=leaf["snapshot"]
        message=("grad and param do not obey the gradient layout contract. This is not an error, but may impair performance.\n"
                 "grad.sizes() = "+str(grad["shape"])+", strides() = "+str(grad["strides"])+"\n"
                 "param.sizes() = "+str(param["shape"])+", strides() = "+str(param["strides"])+
                 " (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/functions/accumulate_grad.h:252.)")
        need(sample["id"]=="singleton-zero-stride/direct/held-explicit" and row["message"]==message,
             "full original layout warning is retained and matched to actual geometry")


def read_reference(directory, binding):
    need,sha=binding.need,binding.sha
    raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,"whole original reference/process reader")
    cases=binding.load(REFERENCE_PACKAGE/"cases.py","f64_boundary_actual_fixed_cases")
    pin=binding.load(ROOT/"tests/rankn_float_unary_v1/reference_identity.py","f64_boundary_fixed_loaded_members")
    source=raw.decode();lines=source.splitlines(keepends=True)
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="read_reference")
    original="".join(lines[node.lineno-1:node.end_lineno]);start=original.index("    for sample, actual in zip(rows, observed):\n")
    end=original.index("    need(initial == ",start)
    old_loop=original[start:end]
    edits=[
        ('heptatorch.common2671.retained-coexistence.reference.v1','heptatorch.f64-seed-version-complete-boundary.reference.v3',1),
        ('and report["cases"] == fixed["cases"] == len(rows) == 8',
         'and report["cases"] == fixed["cases"] == len(rows) == 24',1),
        ('and report["calls"] == report["success_calls"] == fixed["calls"] == 40',
         'and report["calls"] == report["success_calls"] == fixed["calls"] == 96',1),
        # The complete-v3 collector records warnings; keep original strict empty stderr.
        ('len({row["id"] for row in observed}) == 8','len({row["id"] for row in observed}) == 24',1),
        (old_loop,'    for sample, actual in zip(rows, observed):\n        validate_case(sample, actual, cases, need)\n',1),
        ('actual_cases=8, actual_logical_not_calls=40,\n                                actual_backward_calls=16, actual_retention_calls=32,',
         'actual_cases=24, actual_branch_events=96,\n                                actual_backward_calls=72,',1),
    ]
    derived=original
    for before,after,count in edits:
        need(derived.count(before)==count and after not in derived,"complete explicit reference-profile adapter site")
        derived=derived.replace(before,after)
    inverse=derived
    for before,after,count in reversed(edits):
        need(inverse.count(after)==count,"complete reference-profile inverse cardinality")
        inverse=inverse.replace(after,before)
    need(inverse==original and ORIGINAL.read_bytes()==raw,"entire original reader byte inverse")
    def identity(path):
        record=binding.identity(path)
        return {key:record[key] for key in ("bytes","sha256")}
    scope=dict(Path=Path,json=json,gzip=gzip,HERE=REFERENCE_PACKAGE,ROOT=ROOT,identity=identity,
        cases=cases,pin=pin,need=need,sha=sha,WARNING_BYTES=WARNING_BYTES,WARNING_SHA=WARNING_SHA,
        validate_case=validate_case)
    exec(compile(derived,str(HERE/"derived-reference-reader.py"),"exec",dont_inherit=True,optimize=0),scope)
    rows,observed,proof=scope["read_reference"](directory)
    warning_rows=[dict(case=sample["id"],warning=warning)
                  for sample,actual in zip(rows,observed) for warning in actual["captured_warnings"]]
    need(len(warning_rows)==1 and warning_rows[0]["case"]=="singleton-zero-stride/direct/held-explicit",
         "complete fresh actual24 single original layout-warning census")
    proof.update(explicit_reference_profile="actual24-complete-retention-and-warning-records.v3",
        complete_original_function_inverse=True,whole_original_function_sha256=sha(original.encode()),
        effective_function_sha256=sha(derived.encode()),
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        every_warning_record=warning_rows, actual_retains_grad_required=True,
        original_historical_strict_warning_failure_reclassified=False,
        original_empty_stderr_process_predicate_preserved=True,
        all24_rows_and96_events_read=True, native_or_whole_F64_qualification_transferred=False)
    return rows,observed,proof
