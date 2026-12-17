"""Prove the two changed resource lookups over an explicitly checked offset domain.

The caller must check every complete live Tensor/Saved row in each state admitted
to the resource audit. The original Owner predicates alone do not impose this
offset bound. This proof changes no HIA implementation or numerical expectation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types

OFFSET_MAX = 1 << 30
U64_MAX = (1 << 64) - 1
NAMES = ("so_saved_live", "so_tensor_live")
READERS = ("so_slot_lookup", "so_storage_live", "so_version_live", "so_uget", "getw", "dptr")
GUARD_SHA = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
PARTITION_SHA = 'd0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b'
PINS = {'so_saved_live': {'actual': 'e342df09e860491da117568a4a51b0d0f8f02155360e55830d776cfe0b33cd6e', 'canonical': '0e0ee7cd8b5bd76419d657935624e3be03ea8ea6c33395a13dffdc74c3deb9e7'}, 'so_tensor_live': {'actual': '870008810c809a4039bca043f8f07e407109722daaedadd165caf808125ca83b', 'canonical': 'bfb8262435c5f4be26792532c5b251344bb0a44da6be9eefa9fffa53f0d53ede'}, 'so_slot_lookup': {'actual': 'c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4', 'canonical': 'c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4'}, 'so_storage_live': {'actual': '7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7', 'canonical': '7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7'}, 'so_version_live': {'actual': 'ede6776f7f1bb7ae73a2b201133f348cdf6ea4bb1ee18a8a43a2fb38a84603ce', 'canonical': 'ede6776f7f1bb7ae73a2b201133f348cdf6ea4bb1ee18a8a43a2fb38a84603ce'}, 'so_uget': {'actual': '41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf', 'canonical': '41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf'}, 'getw': {'actual': 'ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a', 'canonical': 'ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a'}, 'dptr': {'actual': '627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038', 'canonical': '627f829d54a0c64dd485990989efbcb37d34f56b23d6e6e819dd110f9c12f038'}}


def need(ok, message):
    if not ok:
        raise ValueError("complete resource lookup domain: " + message)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def functions(value):
    if isinstance(value, dict):
        need(all(type(k) is str and type(v) is bytes for k, v in value.items()),
             "explicit whole byte bodies")
        return dict(value)
    need(type(value) is bytes, "whole aggregate bytes or complete body map")
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*entry\([^\n]*\n[\s\S]*?^end\n", value, re.M))
    names = [m[1].decode("ascii") for m in matches]
    need(len(names) == len(set(names)), "unique complete function inventory")
    return {name: match[0] for name, match in zip(names, matches)}


def block_bytes(body):
    starts = list(re.finditer(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n", body, re.M))
    need(starts and body.endswith(b"end\n"), "complete physical function blocks")
    result = {}
    for i, match in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(body) - 4
        name = match[1].decode("ascii")
        need(name not in result, "unique physical block names")
        result[name] = body[match.start():end]
    return result


def inverses(actual, canonical):
    result = {}
    rules = {
        "so_saved_live": ({"b6"}, set()),
        "so_tensor_live": ({"encoded_empty", "ordinary_byte_guard"},
                           {"encoded_f64", "encoded_f32_valid", "large_f32_offset"}),
    }
    for name, (changed, added) in rules.items():
        new, old = actual[name], canonical[name]
        nb, ob = block_bytes(new), block_bytes(old)
        need(set(nb) == set(ob) | added and changed <= set(ob), name + " complete block inventory")
        need({key for key in ob if nb[key] != ob[key]} == changed,
             name + " exactly the declared complete blocks changed")
        back = new
        changes = []
        for key in nb:
            if key in added:
                before, after = nb[key], b""
            elif key in changed:
                before, after = nb[key], ob[key]
            else:
                continue
            need(back.count(before) == 1, "one entire inverse block")
            back = back.replace(before, after, 1)
            changes.append(dict(block=key, added=key in added,
                                actual_sha256=sha(before), canonical_sha256=sha(after)))
        need(back == old, name + " entire function inverse including header and all untouched branches")
        result[name] = dict(actual_bytes=len(new), actual_sha256=sha(new),
                            canonical_bytes=len(old), canonical_sha256=sha(old),
                            entire_function_inverse_exact=True, changes=changes,
                            unchanged_blocks={key: sha(ob[key]) for key in ob if key not in changed})
    for name in READERS:
        need(name in actual and name in canonical and actual[name] == canonical[name],
             name + " complete common primitive/prefix callee remains identical")
    return result


def cut_continuation(body):
    blocks = block_bytes(body)
    old = blocks["b8"]
    header = old.splitlines(keepends=True)[0]
    params = re.fullmatch(rb"block b8\(([^\n]*)\)\n", header)[1]
    arguments = b",".join(x.split(b":")[0] for x in params.split(b","))
    need(len(arguments.split(b",")) == 5, "complete old continuation has five original arguments")
    new = header + b"  resource_proof_reply:u64 = call(" + arguments + b') {"function":"resource_lookup_original_continuation"}\n  ret(resource_proof_reply)\n'
    need(body.count(old) == 1, "one exact complete old continuation")
    proof_body = body.replace(old, new, 1)
    need(proof_body.replace(new, old, 1) == body, "entire proof cutpoint reverses to the unchanged source")
    return proof_body, dict(block="b8", original_block_sha256=sha(old),
                            proof_block_sha256=sha(new), proof_body_sha256=sha(proof_body),
                            complete_five_argument_continuation_preserved=True,
                            entire_cutpoint_inverse_exact=True,
                            production_source_modified=False)


def prove_branch_domains(actual, canonical, guard, partition):
    """Internal proof core, also exercised directly by mutation controls.

    The public prove function binds every complete actual/canonical body first.
    Tests may call this core on a deliberately mutated body to challenge the
    branch proof independently of those outer pins.
    """
    S = guard.Symbol
    state = "the_entire_original_state"
    row = S("whole_resource_row_address", minimum=1, maximum=U64_MAX)
    storage = S("whole_storage_row_address", minimum=1, maximum=U64_MAX)
    descriptor = S("whole_descriptor_address", minimum=0, maximum=U64_MAX)
    offset = S("resource_byte_offset", minimum=0, maximum=OFFSET_MAX)
    span = S("resource_byte_span", minimum=0, maximum=U64_MAX)
    total = S("original_next_node", minimum=1, maximum=65536)
    descriptor_offset = S("unchanged_descriptor_offset_word", minimum=0, maximum=U64_MAX)
    continuation_result = S("the_original_continuation_return", minimum=0, maximum=U64_MAX)
    original_index_classes = (
        ("zero", 0),
        ("potentially_in_range", S("original_descriptor_index", minimum=1, maximum=65535)),
        ("always_outside", S("original_descriptor_index", minimum=65536, maximum=U64_MAX)),
    )
    reports = []
    for name in NAMES:
        actual_cut, actual_edit = cut_continuation(actual[name])
        old_cut, old_edit = cut_continuation(canonical[name])
        field_offset, field_span = (40, 48) if name == "so_saved_live" else (32, 40)
        cases = original_index_classes if name == "so_tensor_live" else (("unused", 0),)
        for index_class, index in cases:
            def make(read_body):
                def uget(args):
                    need(len(args) == 2 and args[0] == state, "complete resource-row read arguments")
                    at = args[1]
                    fields = {field_offset: offset, field_span: span}
                    if name == "so_tensor_live":
                        fields[48] = index
                    need(isinstance(at, S) and at.name == row.name and at.offset in fields,
                         "only declared complete row field reads in this prefix")
                    return fields[at.offset]
                def getw(args):
                    need(len(args) == 2 and args[0] == state, "complete core read arguments")
                    if args[1] == 8:
                        return total
                    need(isinstance(args[1], S) and args[1].name == descriptor.name
                         and args[1].offset == 232, "the exact unchanged descriptor offset read")
                    return descriptor_offset
                def dptr(args):
                    need(args == (state, index), "unchanged descriptor lookup arguments")
                    return descriptor
                def continuation(args):
                    need(args == (state, row, storage, offset, span),
                         "all five original continuation arguments unchanged")
                    return continuation_result
                return guard.GuardVM({name: read_body},
                    readers={"so_uget": uget, "getw": getw, "dptr": dptr},
                    delegates={"resource_lookup_original_continuation": continuation},
                    max_steps=256)
            def check(value, vm):
                old_vm = make(old_cut)
                old_value = old_vm.run(name, (state, row, storage), entry="b6")
                need(value == old_value, "whole prefix return and continuation result agree")
                need(vm.calls == old_vm.calls, "all read and continuation calls keep exact order and arguments")
                forbidden = {"encoded_empty", "encoded_f64", "encoded_f32_valid", "large_f32_offset"}
                need(not any(block in forbidden for _, block in vm.path),
                     "every new empty-offset branch is unreachable under the explicit physical domain")
                need(all(c["function"] in {"so_uget", "getw", "dptr", "resource_lookup_original_continuation"}
                         for c in vm.calls), "closed read-only prefix; no hidden side effects")
                return dict(canonical_prefix_evidence=old_vm.evidence(),
                            exact_observable_calls_and_return=True,
                            new_empty_offset_branches_unreachable=True)
            proof = partition.complete(guard, lambda: make(actual_cut), name,
                (state, row, storage), check, entry="b6",
                maximum_leaves=32, maximum_attempts=127)
            reports.append(dict(function=name, index_class=index_class,
                                actual_cut=actual_edit, canonical_cut=old_edit, partition=proof))
    return reports


def prove(actual, canonical, guard, partition):
    actual, canonical = functions(actual), functions(canonical)
    need(PINS, "the complete input body pin table is installed")
    for name, expected in PINS.items():
        need(name in actual and name in canonical, "complete required source body " + name)
        need(sha(actual[name]) == expected["actual"] and sha(canonical[name]) == expected["canonical"],
             "complete actual and canonical body identity: " + name)
        guard.parse(actual[name])
        guard.parse(canonical[name])
    inverse = inverses(actual, canonical)
    cases = prove_branch_domains(actual, canonical, guard, partition)
    return dict(schema="heptatorch.original35.resource-lookup-domain.v1",
        status="PASS_COMPLETE_LOOKUP_PREFIX_EQUIVALENCE_UNDER_EXPLICIT_OFFSET_DOMAIN",
        body_pins=PINS, whole_function_inverses=inverse,
        complete_symbolic_partitions=cases,
        completed_leaves=sum(x["partition"]["leaf_count"] for x in cases),
        unfinished_or_discarded_branches=0,
        domain=dict(resource_byte_offsets=[0, OFFSET_MAX], empty_spans_included=True,
                    resource_byte_span=[0, U64_MAX], descriptor_offset_word=[0, U64_MAX],
                    original_next_node=[1, 65536],
                    descriptor_index=[0, U64_MAX],
                    symbolic_addresses_cover_unsigned_word=True,
                    required="For every state admitted to resource auditing, independently certify the byte offsets of every complete live Tensor and Saved row are in [0, 1073741824]. Original Owner checks remain mandatory."),
        original_owner_implies_offset_bound=False,
        per_state_physical_domain_reader_still_required=True,
        old_common_prefix_and_full_continuations_unchanged=True,
        original_resource22_callee_closure_still_required=True,
        native_execution_performed=False, full_original35_qualified=False)


def load_module(path, name, expected=None):
    raw = path.read_bytes()
    if expected:
        need(sha(raw) == expected, "whole frozen helper " + name)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole helper unchanged through import")
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for option in ("actual", "canonical", "guard", "partition", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    a = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source proof with assertions and no bytecode side effects")
    guard_raw, partition_raw = a.guard.read_bytes(), a.partition.read_bytes()
    need(sha(guard_raw) == GUARD_SHA, "whole frozen bounded guard")
    partition = load_module(a.partition, "lookup_domain_partition", PARTITION_SHA)
    guard = partition.load_guard(a.guard)
    before = {str(p): sha(p.read_bytes()) for p in (a.actual, a.canonical, a.guard, a.partition)}
    report = prove(a.actual.read_bytes(), a.canonical.read_bytes(), guard, partition)
    need(before == {str(p): sha(p.read_bytes()) for p in (a.actual, a.canonical, a.guard, a.partition)},
         "complete inputs unchanged")
    report["physical_inputs"] = before
    need(not a.output.exists(), "new output path")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "completed_leaves", "unfinished_or_discarded_branches")}, sort_keys=True))


if __name__ == "__main__":
    main()
