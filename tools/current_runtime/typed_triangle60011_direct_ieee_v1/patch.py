#!/usr/bin/env python3
"""Preserve real incoming geometry during bound direct raw16 gradient accumulation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = CURRENT.parents[1]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_FUNCTIONS = 2461
FUNCTIONS = 2462
ACQUIRE_FUNCTIONS = 2440
ACQUIRE_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
CHANGED = ("tdl60011_prepare_direct", "tt60011_backward")
ADDED = ("tdl60011_layout_accumulation_pass",)
PARENT_PATCH = "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py"
PARENT_PATCH_PIN = dict(bytes=38249, sha256="0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853")
FRAGMENTS = {
    "kernels.hepta": dict(bytes=4262, sha256="4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"),
    "changes.hepta": dict(bytes=10847, sha256="7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"),
    "source-edits.json": dict(bytes=12570, sha256="1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"),
}

def need(ok, reason):
    if not ok:
        raise ValueError("typed direct-leaf IEEE source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "every source byte and identity remains stable during read")
    return raw


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[k] == v for k, v in expected.items()),
             "fixed complete source: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "one identity per complete input")
        return raw
    return inputs, capture


def load(path, label, capture):
    path = Path(path).resolve(strict=True)
    raw = capture(path)
    spec = importlib.util.spec_from_file_location(label, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(read(path) == raw, "complete imported producer unchanged")
    return result


def replace(raw, before, after, count=1):
    need(type(before) is bytes and type(after) is bytes and before and after
         and before != after and type(count) is int and count > 0
         and raw.count(before) == count, "exact complete literal replacement census")
    return raw.replace(before, after)


def edited(raw, edits, inverse=False):
    for item in reversed(edits) if inverse else edits:
        need(set(item) == {"before", "after", "count"}, "explicit complete inverse item")
        before, after = item["before"].encode(), item["after"].encode()
        raw = replace(raw, after if inverse else before, before if inverse else after, item["count"])
    return raw


def rename(raw, old, new):
    return replace(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


def prepare():
    inputs, capture = capturing()
    capture(ROOT / PARENT_PATCH, PARENT_PATCH_PIN)
    previous = load(ROOT / PARENT_PATCH, "tdl_ieee_complete_original2461_patch", capture)
    old = previous.prepare()
    old_inputs, _, parser, ssa, audit, old_changed, old_added, old_originals, old_ledger, _, _, old_framing = old
    for path, fact in old_inputs.items():
        capture(path, fact)
    need(previous.FUNCTIONS == PARENT_FUNCTIONS and previous.PARENT_FUNCTIONS == ACQUIRE_FUNCTIONS
         and previous.PARENT_SHA == ACQUIRE_SHA and previous.HEADER == HEADER,
         "entire original2461 layer retains the exact whole acquire2440 restoration anchor")
    fragments = {name:capture(HERE / name, pin) for name,pin in FRAGMENTS.items()}
    need({path.name for path in HERE.glob("*.hepta")} == {"kernels.hepta", "changes.hepta"},
         "all and only two physical native files")
    changed = parser.functions(fragments["changes.hepta"])
    added = parser.functions(fragments["kernels.hepta"])
    need(tuple(changed) == CHANGED and tuple(added) == ADDED
         and b"".join(changed.values()) == fragments["changes.hepta"]
         and b"".join(added.values()) == fragments["kernels.hepta"],
         "two complete changed functions and one complete added mapped pass with no omitted bytes")
    ledger = json.loads(fragments["source-edits.json"])
    need(ledger["schema"] == "heptatorch.typed-triangle60011-direct-ieee.source-edits.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["functions"] == FUNCTIONS
         and ledger["required_frozen_parent_patch"] == dict(path=PARENT_PATCH, **PARENT_PATCH_PIN)
         and ledger["parent_restoration_anchor"] == dict(functions=ACQUIRE_FUNCTIONS, sha256=ACQUIRE_SHA)
         and ledger["changed_functions"] == list(CHANGED) and ledger["added_functions"] == list(ADDED)
         and ledger["native_sources"] == {name:FRAGMENTS[name] for name in ("kernels.hepta", "changes.hepta")},
         "entire fixed inverse ledger and explicit parent/native populations")
    raw_sources = {path:capture(ROOT / path, pin)
                   for path,pin in ledger["complete_frozen_source_files"].items()}
    need(len(raw_sources) == 13 and raw_sources[PARENT_PATCH] == read(ROOT / PARENT_PATCH),
         "all13 original complete source files retained")
    frozen = {}
    for name, fact in ledger["complete_original_function_bodies"].items():
        source = raw_sources[fact["path"]]
        body = parser.functions(source)[name]
        need(identity(body) == {key:fact[key] for key in ("bytes", "sha256")},
             "complete fixed actual dependency body: " + name)
        frozen[name] = body
    need(len(frozen) == 12 and frozen["tdl60011_prepare_direct"] == old_added["tdl60011_prepare_direct"]
         and frozen["tt60011_backward"] == old_changed["tt60011_backward"]
         and frozen["tdl60011_copy_dense"] == old_added["tdl60011_copy_dense"],
         "all original2461 prepare/copy/backward definitions are from the complete frozen donor")
    need([row["name"] for row in ledger["complete_function_inverses"]] == list(CHANGED),
         "one complete ordered inverse for each changed parent function")
    inverses = {}
    for row in ledger["complete_function_inverses"]:
        name = row["name"]
        before, after = frozen[name], changed[name]
        need(row["whole_inverse"] and identity(before) == row["before"] and identity(after) == row["after"]
             and edited(before, row["edits"]) == after and edited(after, row["edits"], True) == before
             and parser.abi(before) == parser.abi(after),
             "complete native body and ABI inverse: " + name)
        inverses[name] = dict(before=identity(before), after=identity(after),
                              edits=len(row["edits"]), whole_inverse=True)
    row = ledger["complete_inherited_pass_inverse"]
    before, after = frozen["tb_ieee_accumulation_pass"], added["tdl60011_layout_accumulation_pass"]
    need(row["original"] == "tb_ieee_accumulation_pass"
         and row["destination"] == "tdl60011_layout_accumulation_pass"
         and row["whole_inverse"] and len(row["edits"]) == 6
         and identity(before) == row["before"] and identity(after) == row["after"]
         and edited(before, row["edits"]) == after and edited(after, row["edits"], True) == before
         and parser.abi(before) == parser.abi(after),
         "one complete original IEEE pass remains intact and the entire mapped clone recovers it")
    regions = []
    backward = frozen["tt60011_backward"]
    boundaries = (
        ("complete_original_first_binding_and_reference_policy",
         backward.index(b"block first(lg0"), backward.index(b"block accumulate(")),
        ("complete_original_version_capacity_check",
         backward.index(b"block ok106("), backward.index(b"block ok113(")),
        ("complete_original_single_bump_cleanup_and_error_tail",
         backward.index(b"block ok120("), len(backward)),
    )
    for name, begin, end in boundaries:
        raw = backward[begin:end]
        need(changed["tt60011_backward"].count(raw) == 1,
             "whole inherited first bind, Version check, single bump, cleanup or refusal policy: " + name)
        regions.append(dict(name=name, **identity(raw)))
    need(regions == ledger["unchanged_backward_regions"],
         "all three complete original lifecycle regions remain byte identical")
    need(ledger["contract"] == dict(
        first_gradient_allocation_copy_layout_and_Version_unchanged=True,
        original_two_pass_check_then_can_bump_then_write_then_single_bump=True,
        existing_bound_incoming_preserves_actual_canonical_geometry=True,
        mapped_load_and_store_use_each_actual_descriptor_geometry=True,
        inner_extent_and_priority_use_pre_copy_operand_geometry=True,
        same_layout_calls_original_complete_accumulation_pass=True,
        original_IEEE_value_priority_and_scalar_vector_encoding_unchanged=True,
        no_global_or_public_domain_changed=True,
        no_Version_reset_or_synthetic_Tensor=True,
        no_resource_limit_changed=True,
        no_additional_external_functions=True),
        "bounded arithmetic geometry correction without any domain, ownership or resource-limit migration")
    for name, body in {**changed, **added}.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16
             and all(not sig or len(sig.split(b",")) <= 16
                     for sig in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)),
             "all native function and block argument bounds")
    capture(HERE / "patch.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all frozen/current complete inputs remain unchanged")
    return inputs, capture, previous, parser, ssa, audit, changed, added, frozen, ledger, inverses, old_ledger, old_framing


def check_sources():
    inputs, capture, previous, parser, ssa, audit, changed, added, frozen, ledger, inverses, old_ledger, old_framing = prepare()
    return dict(schema="heptatorch.typed-triangle60011-direct-ieee.source-preflight.v1",
        status="PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        changed_functions=list(CHANGED), added_functions=list(ADDED),
        complete_function_inverses=inverses,
        complete_original_pass_inverse=ledger["complete_inherited_pass_inverse"],
        complete_original_backward_regions=ledger["unchanged_backward_regions"],
        complete_original2461_source_framing=old_framing,
        complete_original2461_function_inverses=old_ledger["complete_function_inverses"],
        complete_frozen_dependencies={name:identity(body) for name,body in frozen.items()},
        complete_inputs=inputs, contract=ledger["contract"],
        whole_parent_and_call_audit_executed=False, source_only=True,
        native_built=False, native_executed=False, runtime_qualified=False)


def apply(parent, whole_parent_identity):
    """Restore the exact2440 anchor and rederive whole2461 before changing any native bytes."""
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int and whole_parent_identity["bytes"] > 0
         and identity(parent) == whole_parent_identity,
         "the actual complete parent bytes and identity are required")
    inputs, capture, previous, parser, ssa, audit, changed, added, frozen, ledger, inverses, old_ledger, old_framing = prepare()
    before = parser.functions(parent)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent
         and list(before)[-len(previous.ADDED):] == list(previous.ADDED)
         and all(before[name] == body for name,body in frozen.items())
         and not set(ADDED).intersection(before),
         "entire actual ordered2461 parent, all fixed dependency bodies and exact appended layout functions")
    acquire = dict(before)
    for row in old_ledger["complete_function_inverses"]:
        acquire[row["name"]] = previous.edited(acquire[row["name"]], row["edits"], True)
    for name in previous.ADDED:
        del acquire[name]
    acquire_raw = HEADER + b"".join(acquire.values())
    need(len(acquire) == ACQUIRE_FUNCTIONS and identity(acquire_raw)["sha256"] == ACQUIRE_SHA,
         "complete original2461 inverse recovers the exact actual2440 source, not merely a function count")
    repeated, parent_proof = previous.apply(acquire_raw, identity(acquire_raw))
    need(repeated == parent and parent_proof["source"] == whole_parent_identity
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["parent_functions"] == ACQUIRE_FUNCTIONS
         and parent_proof["complete_parent_inverse"]
         and parent_proof["complete_parent_inverse_identity"] == identity(acquire_raw)
         and parent_proof["complete_frozen_HIA_source_framing"] == old_framing,
         "complete original2461 source is reconstructed with its whole original inverse and fixed source framing")
    for path, fact in parent_proof["complete_inputs"].items():
        capture(path, fact)
    after = {name:changed.get(name, body) for name,body in before.items()}
    after.update(added)
    candidate = HEADER + b"".join(after.values())
    need(len(after) == FUNCTIONS and parser.functions(candidate) == after
         and list(after) == list(before) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(after[name] == before[name] for name in before if name not in CHANGED),
         "all2459 unchanged whole native functions and exactly two changes plus one mapped pass")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        restored[row["name"]] = edited(restored[row["name"]], row["edits"], True)
        need(restored[row["name"]] == before[row["name"]], "whole actual replacement restores its parent")
    for name in ADDED:
        del restored[name]
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent and identity(inverse) == whole_parent_identity,
         "all complete original2461 source bytes and original function order recovered")
    clone = ledger["complete_inherited_pass_inverse"]
    need(edited(after[clone["destination"]], clone["edits"], True) == before[clone["original"]]
         and after[clone["original"]] == before[clone["original"]],
         "complete original IEEE pass remains unchanged and is exactly recovered from the mapped pass")
    need(parser.external(before) == parser.external(after), "no new runtime/host arithmetic external dependency")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "entire current native function ABI bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    calls = audit.audit(after, audit.functions(rng))
    owners = previous.owner_support(before, after,
        capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta"), parser)
    need(owners == parent_proof["complete_Owner_support"],
         "all original Owner10 bodies,19 aggregate import bodies and entire transaction unit unchanged")
    dependencies = {name:dict(before=identity(before[name]), after=identity(after[name]),
        same_body=before[name] == after[name],
        same_ABI=parser.abi(before[name]) == parser.abi(after[name]))
        for name in sorted({callee for function in CHANGED + ADDED
                            for callee in parser.direct(after[function]) if callee in before})}
    need(not any(set(parser.direct(body)) & {"ua_family", "tosgd_family"} for body in after.values())
         and not any(re.search(rb'const\(\) \{"value":4088\}', body) for body in after.values()),
         "whole per-node source retains no session-family selector")
    capture(HERE / "patch.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all original and current whole native inputs remain unchanged")
    return candidate, dict(
        schema="heptatorch.typed-triangle60011-direct-ieee.source.v1",
        status="PASS_COMPLETE2462_DIRECT_IEEE_PARENT_AND_FUNCTION_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        parent=whole_parent_identity, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        complete_original2461_reconstructed=True,
        complete_original2461_admission=parent_proof,
        complete_actual2440_restoration_anchor=identity(acquire_raw),
        complete_parent_generation_is_receiving_constructor_responsibility=True,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        complete_function_inverses=inverses,
        complete_original_pass_inverse=clone,
        complete_original_backward_regions=ledger["unchanged_backward_regions"],
        complete_original2461_source_framing=old_framing,
        complete_frozen_dependencies={name:identity(body) for name,body in frozen.items()},
        complete_direct_dependencies=dependencies,
        complete_Owner_support=owners, complete_native_call_audit=calls,
        complete_inputs=inputs, native_contract=ledger["contract"],
        required_same_image_tests=dict(
            all_original_contiguous_typed3104_graphs_and24832_backwards=True,
            exact104_direct_only_graphs_and832_backwards_with_full_raw16_IEEE=True,
            complete_noncontiguous_first_layout_and_all_Versions=True,
            unchanged_public_noncontiguous_view_refusals=True,
            original_old_gradient_after_clear_rebind_and_root_release=True,
            all_physical_Storage_Version_Owner_reads_and_late_transaction_rollbacks=True,
            original_resource12_sessions_at20MiB_and128MiB=True),
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_numerical_or_resource_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true", required=True)
    parser.parse_args()
    proof = check_sources()
    print(json.dumps({key:proof[key] for key in
        ("status", "functions", "parent_functions", "changed_functions",
         "added_functions", "source_only", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
