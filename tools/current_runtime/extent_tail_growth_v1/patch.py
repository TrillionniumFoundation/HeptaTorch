#!/usr/bin/env python3
"""Exact source candidate for reusing the pool's contiguous trailing free extent.

This module changes one complete HIA function. It is not a whole-application
admission or a numerical qualification. A receiving composer must separately
reconstruct and admit its entire parent, and rerun the original resource gates.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER_SHA256 = "d117b0b41da82d38bd7c2547a44d98df915ea37105f0e2a810de3e5898c8f0a5"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)
ORIGINAL_FAILURE = dict(
    run_id=49625264754, job_id=152831186180, artifact_id=16921158251,
    source_sha256="23a929fe13bc1f0de3e8e432bc3002e256d818a3cb8ef8321eaf99d28c20fef7",
    native_sha256="d6ddf3ec1a1a696e02ca043a187f9b8ce3d7237fa2a0db825301e511e51dbc14",
    original_address_limit_bytes=20 << 20)


def need(ok, reason):
    if not ok:
        raise ValueError("extent-tail growth source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary whole source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields),
         "stable whole source input: " + str(path))
    return raw


def functions(raw, complete=True):
    found = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in found}
    need(len(result) == len(found), "unique complete defined function names")
    if complete:
        need(len(result) == len(re.findall(rb"^fn ", raw, re.M)),
             "every receiving function is a complete definition")
    return result


def source_check():
    inputs = {}
    def capture(relative):
        path = ROOT / relative
        raw = read(path)
        need(inputs.setdefault(relative, identity(raw)) == identity(raw),
             "unchanged repeated whole input")
        return raw
    relative_root = HERE.relative_to(ROOT).as_posix()
    ledger_raw = capture(relative_root + "/body-edit.json")
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA256, "complete fixed edit ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.extent-tail-growth.body-edit.v1"
         and ledger["changed_function"] == "storage_capacity"
         and ledger["functions_added"] == 0 and len(ledger["edits"]) == 1,
         "one explicit source-block substitution in one existing function")
    baseline = {}
    for relative, expected in ledger["whole_baseline_units"].items():
        raw = capture(relative)
        need(identity(raw) == expected, "entire fixed baseline unit: " + relative)
        baseline[relative] = functions(raw, complete=False)
    policies = dict(ledger["preserved_source_roots"])
    policies["storage_capacity"] = ledger["original"]
    bodies = {}
    for name, expected in policies.items():
        body = baseline[expected["source"]][name]
        need(identity(body) == {key: expected[key] for key in ("bytes", "sha256")},
             "entire original policy function: " + name)
        bodies[name] = body
    original = bodies["storage_capacity"]
    replacement = capture(relative_root + "/storage_capacity.hepta")
    need(identity(replacement) == ledger["replacement"]
         and list(functions(replacement)) == ["storage_capacity"],
         "one complete fixed replacement function")
    derived = original
    for edit in ledger["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(type(count) is int and count > 0 and before != after
             and derived.count(before) == count and after not in derived,
             "exact positive-count original source edit")
        derived = derived.replace(before, after)
    need(derived == replacement, "replacement equals the complete literal derivation")
    recovered = replacement
    for edit in reversed(ledger["edits"]):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(recovered.count(after) == count, "exact reverse edit census")
        recovered = recovered.replace(after, before)
    need(recovered == original, "every byte of the original function recovered")
    capture(relative_root + "/patch.py")
    for relative, expected in inputs.items():
        need(identity(read(ROOT / relative)) == expected, "all complete source inputs unchanged")
    proof = dict(
        schema="heptatorch.extent-tail-growth.static.v1",
        status="PASS_COMPLETE_EXTENT_TAIL_SOURCE_INVERSE",
        changed_function="storage_capacity", functions_added=0,
        original=identity(original), replacement=identity(replacement),
        complete_function_inverse=True, literal_source_edits=1,
        preserved_policy_functions={name: identity(body) for name, body in bodies.items()
                                    if name != "storage_capacity"},
        complete_inputs=inputs, native_executed=False,
        exact_failed_image_checked=False, original20MiB_resource_gate_passed=False,
        whole_pytorch_contract_qualified=False)
    return original, replacement, bodies, proof


def apply(parent, expected_functions, expected_parent_sha256):
    """Transform an explicitly identified full source; admit the parent separately."""
    need(type(parent) is bytes and type(expected_functions) is int
         and expected_functions > 0, "complete source bytes and explicit function count")
    need(isinstance(expected_parent_sha256, str)
         and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256) is not None
         and identity(parent)["sha256"] == expected_parent_sha256,
         "one explicitly supplied complete receiving-source identity")
    original, replacement, policies, static = source_check()
    before = functions(parent)
    need(len(before) == expected_functions, "entire explicit receiving function census")
    for name, policy in policies.items():
        need(before.get(name) == policy, "whole current allocator/layout policy: " + name)
    need(parent.count(original) == 1, "one entire original storage_capacity definition")
    candidate = parent.replace(original, replacement, 1)
    after = functions(candidate)
    need(list(after) == list(before) and len(after) == expected_functions,
         "complete function names, order and population preserved")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["storage_capacity"], "only the declared capacity-planning function changed")
    need(after["storage_capacity"] == replacement and candidate.count(replacement) == 1
         and candidate.replace(replacement, original, 1) == parent,
         "complete receiving source byte inverse, including header and every other body")
    proof = dict(
        schema="heptatorch.extent-tail-growth.source.v1",
        status="PASS_COMPLETE_EXTENT_TAIL_GROWTH_SOURCE_INVERSE",
        parent=identity(parent), source=identity(candidate),
        functions=expected_functions, added_functions=[],
        changed_functions=changed, unchanged_functions=expected_functions - 1,
        complete_receiving_source_inverse=True,
        all_other_complete_function_bodies_unchanged=True,
        before=identity(original), after=identity(replacement), source_proof=static,
        source_algorithm="grow only the aligned deficit after a validated contiguous trailing free extent",
        canonical_free_extent_base="128 + slots * 512",
        maximum_pool_bytes=1 << 30, preserved_extent_alignment_bytes=16,
        no_noncontiguous_free_holes_counted=True,
        slot_growth_rules_unchanged=True,
        allocator_deallocator_and_Owner_transaction_bodies_changed=False,
        original_failure=ORIGINAL_FAILURE,
        parent_whole_application_admitted_by_this_module=False,
        historical_numerical_qualification_transferred=False,
        native_executed=False, original20MiB_resource_gate_passed=False,
        whole_pytorch_contract_qualified=False)
    return candidate, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--functions", type=int)
    parser.add_argument("--parent-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.parent is None:
        need(args.functions is None and args.parent_sha256 is None and args.output is None,
             "source-only check takes no application/output arguments")
        _, _, _, proof = source_check()
    else:
        need(args.functions is not None and args.parent_sha256 is not None,
             "explicit complete receiving count and SHA required")
        original = read(args.parent)
        candidate, proof = apply(original, args.functions, args.parent_sha256)
        need(read(args.parent) == original, "complete receiving input unchanged")
        if args.output is not None:
            args.output.mkdir(parents=True, exist_ok=False)
            (args.output / "aggregate.hepta").write_bytes(candidate)
            (args.output / "source-admission.json").write_text(
                json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(proof, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
