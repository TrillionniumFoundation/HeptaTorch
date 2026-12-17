#!/usr/bin/env python3
"""Execute actual original R3 F32 wrapper proof and semantic refusal controls."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError("R3 allocation source controls: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def functions(raw):
    bodies = re.findall(rb"(?ms)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw)
    complete = re.findall(rb"(?ms)^fn [A-Za-z_][A-Za-z0-9_]*\([^\n]*\n.*?^end\n", raw)
    need(len(bodies) == len(set(bodies)) == len(complete), "complete unique function population")
    return {name.decode(): body for name, body in zip(bodies, complete)}


def census(paths):
    rows = {}
    for path in paths:
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, n) == getattr(after, n) for n in fields), "stable entire input")
        rows[str(path)] = dict(bytes=len(raw), sha256=sha(raw),
                              physical={n: getattr(after, n) for n in fields})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--actual", required=True, type=Path)
    parser.add_argument("--canonical", required=True, type=Path)
    parser.add_argument("--budget", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "all assertions and isolated original source reader")
    module = load(HERE / "resource_allocation_domain.py", "actual_R3_allocation_control_subject")
    paths = [Path(__file__).resolve(), args.actual, args.canonical, args.budget] + module.source_paths()
    before = census(paths)
    actual_raw, canonical_raw, budget_raw = [p.read_bytes() for p in (args.actual, args.canonical, args.budget)]
    need(sha(actual_raw) == "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
         and sha(canonical_raw) == "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
         and sha(budget_raw) == "367850ae1abec083e2430592bb1c1615cf98575eaf2da5079b4f071a836fed34",
         "whole actual source, entire canonical ancestor, unchanged original OOM budget")
    actual, canonical, budget = functions(actual_raw), functions(canonical_raw), json.loads(budget_raw)
    need(len(actual) == 2831 and len(canonical) == 800, "complete source populations")
    positive = module.typed_descriptor(actual, canonical, budget["source_sha256"]["typed_descriptor"])
    changes = [
        ("new_F64_guard_must_exclude_F32", "typed_descriptor", b'  v1:u64 = const() {"value":4}\n',
         b'  v1:u64 = const() {"value":0}\n'),
        ("unchanged_all_six_arguments", "typed_descriptor",
         b'call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype)',
         b'call(legacy_s,legacy_shape,legacy_rank,legacy_requires,legacy_own,legacy_dtype)'),
        ("unchanged_full_original_return", "typed_descriptor", b'  ret(v17)\n',
         b'  changed_result:u64 = const() {"value":0}\n  ret(changed_result)\n'),
        ("no_extra_allocation", "typed_descriptor", b'  ret(v17)\n',
         b'  extra:u64 = call(legacy_s,legacy_rank) {"function":"alloc"}\n  ret(v17)\n'),
        ("no_extra_state_write", "typed_descriptor", b'  ret(v17)\n',
         b'  extra:u64 = call(legacy_s,legacy_rank,legacy_dtype) {"function":"putw"}\n  ret(v17)\n'),
        ("retained_I64_rejection_must_exclude_F32", "f64ad_previous_typed_descriptor",
         b'  v6:u64 = const() {"value":3}\n', b'  v6:u64 = const() {"value":0}\n'),
        ("terminal_allocator_identity", "f64ad_previous_typed_descriptor",
         b'{"function":"scalar_previous_typed_descriptor"}', b'{"function":"descriptor"}'),
    ]
    negatives = []
    for label, name, old, new in changes:
        need(actual[name].count(old) == 1, "one semantic negative-control mutation")
        changed = dict(actual)
        changed[name] = actual[name].replace(old, new, 1)
        try:
            module.complete_typed_paths(changed, module.partition_reader())
        except (ValueError, KeyError) as error:
            negatives.append(dict(name=label, rejected=True, whole_pin_check_bypassed=True,
                                  function=name, mutated_sha256=sha(changed[name]), error=str(error)))
        else:
            raise ValueError("semantic negative control was accepted: " + label)
    altered = dict(actual)
    altered["scalar_previous_typed_descriptor"] += b"\n"
    try:
        module.typed_descriptor(altered, canonical, budget["source_sha256"]["typed_descriptor"])
    except ValueError as error:
        negatives.append(dict(name="complete_original_allocator_body", rejected=True,
                              whole_pin_check_bypassed=False, error=str(error)))
    else:
        raise ValueError("whole original allocator mutation was accepted")
    after = census(paths)
    need(before == after and len(negatives) == 8, "all original bytes and identities unchanged")
    report = dict(schema="heptatorch.actual2831.R3-typed-allocation-controls.v1",
        status="PASS_COMPLETE_F32_ALLOCATION_SOURCE_AND_EIGHT_REFUSAL_CONTROLS",
        actual_positive_proof=positive, negative_controls=negatives,
        negative_controls_rejected=8, direct_semantic_controls=7,
        complete_unsigned_domain_leaves=positive["complete_actual_paths"]["leaf_count"],
        all_input_bytes_and_physical_identities_unchanged=True, inputs_before=before, inputs_after=after,
        original_budget_bytes_unchanged=True, actual_resource_recipes_executed=False,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k:report[k] for k in
         ("status", "negative_controls_rejected", "direct_semantic_controls", "complete_unsigned_domain_leaves")}))


if __name__ == "__main__":
    main()
