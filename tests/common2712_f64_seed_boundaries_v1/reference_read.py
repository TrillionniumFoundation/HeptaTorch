"""Entire historical24 capture under an explicit exact-warning diagnostic profile."""
import ast
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_PACKAGE = ROOT / "tests/common2711_f64_seed_version_probe_v1"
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
    return dict(snapshot=value["snapshot"],identity=value["identity"])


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


def read_reference(directory, strict_supervisor, binding):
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
        ('heptatorch.common2671.retained-coexistence.reference.v1','heptatorch.f64-seed-version-boundary.reference.v1',1),
        ('and report["cases"] == fixed["cases"] == len(rows) == 8',
         'and report["cases"] == fixed["cases"] == len(rows) == 24',1),
        ('and report["calls"] == report["success_calls"] == fixed["calls"] == 40',
         'and report["calls"] == report["success_calls"] == fixed["calls"] == 96',1),
        ('and process["stderr_bytes"] == 0 and process["collector_sha256"]',
         'and process["stderr_bytes"] == WARNING_BYTES and process["stderr_sha256"] == WARNING_SHA\n'
         '         and process["collector_sha256"]',1),
        ('whole original actual reference process terminated with two EOFs and empty stderr',
         'actual reference process has two EOFs and only the fully pinned original layout warning',1),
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
    strict_raw=Path(strict_supervisor).read_bytes();strict=json.loads(strict_raw)
    need(strict["exit_code"]==1 and strict["status"]=="FAIL_PROCESS_AND_ALL_ORIGINAL_OUTPUTS_RETAINED"
         and strict["resource_violation"] is None and strict["stdout_EOF"] is strict["stderr_EOF"] is True,
         "original strict-empty-stderr supervisor failure is retained without reclassification")
    proof.update(explicit_reference_profile="actual24-with-exact-preserved-layout-warning.v1",
        original_strict_supervisor_status=strict["status"],original_strict_supervisor=identity(strict_supervisor),
        complete_original_function_inverse=True,whole_original_function_sha256=sha(original.encode()),
        effective_function_sha256=sha(derived.encode()),
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        original_strict_reference_profile_PASS_claimed=False,all24_rows_and96_events_read=True,
        native_or_whole_F64_qualification_transferred=False)
    need(Path(strict_supervisor).read_bytes()==strict_raw,"entire original strict failure unchanged")
    return rows,observed,proof
