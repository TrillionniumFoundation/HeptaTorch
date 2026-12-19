#!/usr/bin/env python3
"""Replay the exact actual capacity partition without running its producer main."""
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import sys
import types

WRAPPER = {"bytes": 9154, "sha256": "a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563"}
ORIGINAL = {"bytes": 7800, "sha256": "b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9"}
CHECKER = {"bytes": 18770, "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"}
INVERSE = {"bytes": 5284, "sha256": "0957f19d1dedeb5af0e684f53021a6cc18a9d49e04ce2f196b89777cb8cb240a"}

def need(value, message):
    if not value:
        raise ValueError("original35 complete capacity replay: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load_bytes(path, tag, raw):
    module = types.ModuleType(tag)
    module.__file__ = str(path)
    sys.modules[tag] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def canonical_report(report):
    """Compare every original value in its complete persisted JSON representation."""
    def check(value):
        if type(value) is dict:
            need(all(type(k) is str for k in value), "all capacity report keys are strings")
            for item in value.values():
                check(item)
        elif type(value) in (tuple, list):
            for item in value:
                check(item)
        else:
            need(type(value) in (str, int, bool, type(None)),
                 "only exact original JSON capacity value types")
    check(report)
    need(type(report) is dict, "complete capacity report object")
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    projected = json.loads(raw)
    need((json.dumps(projected, sort_keys=True, indent=2, allow_nan=False) + "\n").encode() == raw,
         "complete lossless canonical JSON report roundtrip")
    return projected

def replay(runtime, rng, owners, prefix, dense, bind):
    need(__debug__ and not sys.flags.optimize, "original assertions enabled")
    wrapper_path = Path(dense["capacity_wrapper"])
    inverse_path = Path(dense["capacity_inverse"])
    wrapper_raw = bind(wrapper_path, WRAPPER["sha256"])
    inverse_raw = bind(inverse_path, INVERSE["sha256"])
    need(pin(wrapper_raw) == WRAPPER and pin(inverse_raw) == INVERSE,
         "entire actual wrapper and its recorded whole inverse")
    budget_before = bind(Path(dense["capacity_before"]), "2e98c8ad87f5280a0a3baf21a3775e169d824f5be4c7adbdf36a8c64aa314267")
    budget_raw = bind(Path(dense["capacity_budget"]), "ebe9c246cec1c71616b56016bbcc073280b783e256b9a8462b000b9f761c21eb")
    need(len(budget_before) == 8991 and len(budget_raw) == 1325, "complete original conservative-budget inputs")
    budget = json.loads(budget_raw)
    need(budget["before"] == pin(budget_before) and budget["after"] == pin(wrapper_raw)
         and budget["full_inverse"] is True and budget["original_hard_limits_unchanged"] is True
         and len(budget["edits"]) == 2, "entire original conservative-budget derivation")
    value = budget_before
    for edit in budget["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(value.count(old) == 1, "whole budget forward context")
        value = value.replace(old, new)
    need(value == wrapper_raw, "entire actual9154 capacity source")
    for edit in reversed(budget["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(value.count(new) == 1, "whole budget inverse context")
        value = value.replace(new, old)
    need(value == budget_before, "every original8991 capacity producer byte recovered")
    wrapper = load_bytes(wrapper_path, "original35_actual_capacity_wrapper", wrapper_raw)
    original_path = Path(wrapper.ORIGINAL)
    need(original_path == Path(dense["capacity_original"]),
         "the actual producer's original partition context")
    original = bind(original_path, ORIGINAL["sha256"])
    checker_path = original_path.parent / "build_portable.py"
    checker_raw = bind(checker_path, CHECKER["sha256"])
    need(pin(original) == ORIGINAL and pin(checker_raw) == CHECKER and
         wrapper.ORIGINAL_SHA == ORIGINAL["sha256"] and
         wrapper.BUILD_SHA == CHECKER["sha256"] and wrapper.PATCH_CAPACITY == 32768,
         "whole original source checker and unchanged global limit")
    derived, inverse = wrapper.derive(original)
    need(json.loads(inverse_raw) == inverse and
         inverse["complete_original_file_inverse"] is True and
         inverse["original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved"] is True and
         inverse["all_original_limits_preserved"] is True and
         inverse["linker_patch_capacity_unchanged"] == 32768,
         "complete original partition source inverse and every original limit")

    original_spec = importlib.util.spec_from_file_location
    class BoundChecker(importlib.machinery.SourceFileLoader):
        def get_code(self, fullname):
            path = Path(self.path)
            need(path == checker_path, "only the actual complete checker import")
            raw = bind(path, CHECKER["sha256"])
            need(raw == checker_raw, "full checker unchanged during import")
            return compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    def checked_spec(name, location=None, *args, **kwargs):
        need(location is not None and Path(location) == checker_path and
             "loader" not in kwargs, "one explicit original source import")
        return original_spec(name, location, *args,
                             loader=BoundChecker(name, str(location)), **kwargs)
    try:
        importlib.util.spec_from_file_location = checked_spec
        basis = load_bytes(original_path, "original35_actual_original7800", original)
        module = types.ModuleType("original35_complete_derived_capacity")
        module.__file__ = str(original_path)
        module.__dict__.update(
            _CAPACITY_PACK=wrapper.pack, _ORIGINAL_PARTITION=basis.partition,
            _CAPACITY_REPORT={}, _CAPACITY_DERIVATION=inverse,
            _CAPACITY_INPUTS={wrapper_path: wrapper_raw, inverse_path: inverse_raw})
        exec(compile(derived, str(original_path) + ":complete-original35-replay",
                     "exec", dont_inherit=True, optimize=0), module.__dict__)
        planned = module.partition(runtime, rng, owners, prefix)
    finally:
        importlib.util.spec_from_file_location = original_spec
    report = canonical_report(module._CAPACITY_REPORT)
    actual_raw = bind(Path(dense["actual_partition_report"]))
    actual = json.loads(actual_raw)
    need(actual["partition_capacity"] == report,
         "the complete deterministic actual capacity report is independently reproduced")
    need(report["source"] == pin(runtime) and report["functions"] == 3632 and
         report["conservative_instruction_ceiling"] == 7000 and
         report["global_patch_capacity"] == 32768 and
         report["external_call_sites"] <= report["global_patch_capacity"] and
         report["units"] == len(planned) == actual["units_planned"] and
         actual["source_sha256"] == pin(runtime)["sha256"],
         "actual complete source, partition, and capacity denominators")
    for key in ("all_original_unit_limits_preserved", "whole_aggregate_bytes_unchanged",
                "all_complete_function_bodies_unchanged", "original_topological_order_unchanged",
                "unchanged_support_sources", "complete_original_partition_source_inverse"):
        need(report[key] is True, "original complete gate " + key)
    need(report["compiler_executed"] is False and report["linker_executed"] is False and
         report["native_executed"] is False and
         report["numerical_qualification_granted"] is False,
         "source-only partition replay")
    for path, raw in ((wrapper_path, wrapper_raw), (inverse_path, inverse_raw),
                      (original_path, original), (checker_path, checker_raw)):
        need(bind(path, pin(raw)["sha256"]) == raw, "all complete partition inputs unchanged")
    return planned, dict(
        schema="heptatorch.original35.complete-retained800-capacity-replay.v1",
        status="PASS_COMPLETE_ACTUAL_CAPACITY_REPORT_SOURCE_REPLAY_ONLY",
        wrapper=WRAPPER, original_partition=ORIGINAL, original_checker=CHECKER,
        complete_original_derivation=inverse, complete_actual_capacity_report=report,
        actual_partition_report=pin(actual_raw), units=len(planned),
        compiler_linker_native_or_Torch_executed=False,
        numerical_qualification_transferred=False)
