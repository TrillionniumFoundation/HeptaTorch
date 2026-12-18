#!/usr/bin/env python3
"""Retain the complete MSEv4 source gate and require equal rank for direct gradients."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11625678, sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00")
V4 = dict(bytes=11677336, sha256="6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34")
V4_PROOF = dict(bytes=82538, sha256="b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa")
V4_LOCK = dict(bytes=19437, sha256="66ad1747a3dbbe83ec70d928a0711a002ed7ca8f7b26abbd293a406d4c796836")
TOP = {"compose.py", "interface.json", "gradient_direct.before.hepta", "gradient_direct.hepta",
       "rank-direct-inverse.json", "README.md", "official/ExpandUtils.h",
       "official/input_metadata.cpp", "official/LICENSE", "official/source-index.json"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link complete input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input: " + str(path))
    return raw


def module(path, label):
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def encode(doc):
    return (json.dumps(doc, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete output readback: " + str(path))
    return pin(raw)


def save(path, doc):
    return write(path, encode(doc))


def source_inputs():
    inputs = {"source-lock.json": read(HERE / "source-lock.json")}
    lock = json.loads(inputs["source-lock.json"])
    need(set(lock) == {"schema", "files"} and
         lock["schema"] == "heptatorch.mse-native-node3619.source-lock.v5", "exact source lock schema")
    names = {str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(names == set(lock["files"]) | {"source-lock.json"} and len(names) == 133,
         "complete closed133-file source population")
    for name, wanted in lock["files"].items():
        path = Path(name)
        need(not path.is_absolute() and ".." not in path.parts, "ordinary relative source name")
        inputs[name] = read(HERE / name)
        need(pin(inputs[name]) == wanted, "entire source input: " + name)
    previous_lock = inputs["basis-v4/source-lock.json"]
    need(pin(previous_lock) == V4_LOCK, "unchanged complete original MSEv4 lock")
    old = json.loads(previous_lock)["files"]
    expected = {"basis-v4/" + n for n in old} | {"basis-v4/source-lock.json"}
    need(len(expected) == 122 and names == expected | TOP | {"source-lock.json"},
         "all122 original source files and exact new files")
    for name, wanted in old.items():
        need(pin(inputs["basis-v4/" + name]) == wanted, "all122 original source bytes")
    official = json.loads(inputs["official/source-index.json"])
    need(official["repository"] == "pytorch/pytorch" and
         official["commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
         set(official["files"]) == {"ExpandUtils.h", "input_metadata.cpp", "LICENSE"},
         "fixed official source provenance")
    for name, wanted in official["files"].items():
        raw = inputs["official/" + name]
        need(pin(raw) == wanted["pin"], "complete official input")
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == wanted["git_blob_sha"], "complete official Git blob")
    return inputs


def rank_contract(body, expected):
    need(body == expected, "entire corrected gradient_direct body")
    lines = (
        '  mh28:u64 = call(count_s,count_parent) {"function":"dptr"}\n',
        '  mh40:u64 = call(count_s,mh28) {"function":"getw"}\n',
        '  mh41:bool = compare.eq(mh40,count_rank)\n',
        '  mh42:bool = bool.and(mh32,mh41)\n',
        '  branch mh42 overlap(count_s,count_parent) not_direct()\n',
    )
    need(all(body.count(line.encode()) == 1 for line in lines),
         "exact parent-rank read, equality, conjunction and branch")


def whole_inverse(candidate, current, expected, calls, name):
    target = calls.functions(expected.decode())
    need(set(target).issubset(current), "complete ancestor function population: " + name)
    removed = [n for n in current if n not in target]
    restored = [n for n in target if current[n] != target[n]]
    text = candidate.decode()
    for n in reversed(removed):
        need(text.count(current[n]) == 1, "unique whole extra function: " + name)
        text = text.replace(current[n], "", 1)
    for n in reversed(restored):
        need(text.count(current[n]) == 1, "unique whole replacement: " + name)
        text = text.replace(current[n], target[n], 1)
    need(text.encode() == expected, "entire ancestor byte inverse: " + name)
    return dict(name=name, source=pin(expected), functions=len(target),
                removed_functions=removed, restored_functions=restored, complete_byte_inverse=True)


def compose(parent, output):
    inputs = source_inputs()
    original = read(parent)
    need(pin(original) == PARENT, "entire original L13602 parent")
    output = Path(output)
    resolved = output.resolve()
    need(resolved != HERE and HERE not in resolved.parents, "output outside frozen source package")
    output.mkdir(parents=True, exist_ok=False)
    previous = module(HERE / "basis-v4/compose.py", "mse3619_v5_complete_previous")
    old, oldproof = previous.compose(parent, output / "previous-v4")
    need(pin(old) == V4 and oldproof["source"] == V4 and
         oldproof["status"] == "PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY" and
         oldproof["functions"] == 3619 and oldproof["whole_source_chain_byte_inverses"] and
         oldproof["same_parent_edges_preserved"] and oldproof["explicit_edge_slots"] == [0, 1] and
         oldproof["actual_reduced_scalar_data_capacity"] and oldproof["all_inputs_unchanged"],
         "entire unchanged original MSEv4 source gate")
    previous_proof_pin = save(output / "previous-v4/source-admission.json", oldproof)
    need(previous_proof_pin == V4_PROOF, "complete original82538-byte proof reproduced unchanged")
    chain = oldproof["source_chain"]
    groups = [
        ("v4", oldproof["negative_controls"], 3),
        ("original3608", chain["original3608"]["negative_controls"], 3),
        ("core3617", chain["core3617"]["negative_controls"], 3),
        ("capacity", chain["core3617"]["capacity_source_proof"]["negative_controls"], 4),
        ("contribution_hooks3619", chain["contribution_hooks3619"]["negative_controls"], 5),
    ]
    need(all(len(rows) == count and all(row["status"] == "REJECTED" for row in rows)
             for _, rows, count in groups), "all18 original source controls reexecuted")
    basis = HERE / "basis-v4/basis-core3617"
    C = module(basis / "basis-call-checker.py", "mse3619_v5_calls")
    S = module(basis / "basis-source-checker.py", "mse3619_v5_source")
    A = module(basis / "basis-ssa-slot-checker.py", "mse3619_v5_ssa")
    B = module(basis / "basis-dense-builder.py", "mse3619_v5_dense")
    base = C.functions(old.decode())
    before = inputs["gradient_direct.before.hepta"]
    after = inputs["gradient_direct.hepta"]
    record = json.loads(inputs["rank-direct-inverse.json"])
    need(base["gradient_direct"].encode() == before and pin(before) == record["original"] and
         pin(after) == record["derived"] and len(record["edits"]) == 1 and
         record["function"] == "gradient_direct", "complete rank body identities")
    forward = before.decode()
    for edit in record["edits"]:
        need(forward.count(edit["before"]) == edit["count"] == 1, "one exact rank edit")
        forward = forward.replace(edit["before"], edit["after"], 1)
    back = after.decode()
    for edit in reversed(record["edits"]):
        need(back.count(edit["after"]) == edit["count"], "one exact full-body inverse")
        back = back.replace(edit["after"], edit["before"], 1)
    need(forward.encode() == after and back.encode() == before, "whole corrected body and original inverse")
    rank_contract(after, after)
    need(old.count(before) == 1, "one whole gradient_direct replacement")
    candidate = old.replace(before, after, 1)
    need(len(candidate) == 11677464 and candidate.count(after) == 1 and
         candidate.replace(after, before, 1) == old, "entire original v4 aggregate inverse")
    current = C.functions(candidate.decode())
    need(len(current) == 3619 and set(current) == set(base) and
         {n for n in base if current[n] != base[n]} == {"gradient_direct"} and
         all(current[n] == base[n] for n in base if n != "gradient_direct"),
         "all3618 other complete functions unchanged")
    dense = B.parse_source(candidate)
    need(dense["functions"] == 3619 and
         {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "entire original strict parser consumes every candidate byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged original SSA ceiling: " + name)
        highest = max(highest, slot)
    calls = C.check_calls(base, current)
    sources = {
        "previous_v4": old,
        "contribution_hooks3619": read(output / "previous-v4/hooked3619/aggregate.hepta"),
        "core3617": read(output / "previous-v4/core3617/aggregate.hepta"),
        "original3608": read(output / "previous-v4/basis3608/aggregate.hepta"),
        "l1_3602": original,
    }
    inverses = [whole_inverse(candidate, current, raw, C, name) for name, raw in sources.items()]
    need(len(inverses) == 5 and all(row["complete_byte_inverse"] for row in inverses),
         "all five direct whole-source inverses executed")
    controls = []

    def reject(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted rank source admitted: " + name)

    reject("removed_parent_rank_predicate", lambda: rank_contract(before, after))
    bypass = after.replace(b"branch mh42 overlap(", b"branch mh32 overlap(", 1)
    need(bypass != after, "real branch-bypass mutation")
    reject("rank_branch_bypassed", lambda: rank_contract(bypass, after))
    wrong = dict(current)
    wrong["gradient_direct"] = wrong["gradient_direct"].replace(
        'call(count_s,mh28) {"function":"getw"}',
        'call(count_s) {"function":"getw"}', 1)
    need(wrong != current, "real parent-rank ABI mutation")
    reject("parent_rank_read_wrong_ABI", lambda: C.check_calls(base, wrong))
    reject("duplicate_gradient_direct", lambda: B.parse_source(candidate + after))
    need(len(controls) == 4 and all(row["status"] == "REJECTED" for row in controls),
         "all four added rank source controls rejected")
    interface = json.loads(inputs["interface.json"])
    need(interface["schema"] == "heptatorch.public-mse-native-node3619.interface.v5" and
         interface["functions"] == 3619 and interface["previous_source"] == V4 and
         interface["expected_source_bytes"] == len(candidate) and
         interface["complete_previous_interface"] == json.loads(inputs["basis-v4/interface.json"]) and
         interface["changed_functions"] == ["gradient_direct"] and
         interface["added_functions"] == [], "exact interface and complete unchanged previous interface")
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, "all complete source inputs unchanged: " + name)
    need(read(parent) == original, "entire original L1 parent unchanged")
    write(output / "aggregate.hepta", candidate)
    proof = dict(
        schema="heptatorch.mse-native-node3619.source.v5",
        status="PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY",
        parent=PARENT, previous_source=V4, source=pin(candidate), functions=3619,
        changed_functions=["gradient_direct"], added_functions=[], unchanged_previous_functions=3618,
        complete_v4_source_proof=oldproof, v4_source_proof_identity=previous_proof_pin,
        complete_original_v4_composer_executed=True, whole_previous_v4_source_inverse=True,
        whole_gradient_direct_body_inverse=True, complete_rank_edit_inverse=record,
        rank_guard=dict(
            function="gradient_direct", previous_body=pin(before), derived_body=pin(after),
            parent_rank_read="getw(count_s,mh28)", comparison="parent_rank == count_rank",
            conjunction="numel_equal AND rank_equal", branch_predicate="mh42",
            added_instructions=3, old_nonoverlap_and_ND_fallback_unchanged=True),
        all_five_whole_source_inverses=inverses,
        all_original_source_controls_reexecuted=True, original_source_control_count=18,
        original_source_control_groups=[dict(name=name, count=count, all_rejected=True)
                                        for name, _, count in groups],
        negative_controls=controls, complete_call_ABI_and_DAG=calls,
        dense_envelope={name: dense[name] for name in ("functions", "blocks", "instructions")},
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        public_opcode=60121, graph_tags=[63280, 63281, 63282], explicit_edge_slots=[0, 1],
        same_parent_edges_preserved=True, actual_reduced_scalar_data_capacity=True,
        original_public_wire_and_numeric_rules_unchanged=True,
        official_source_index=pin(inputs["official/source-index.json"]),
        inputs={name: pin(raw) for name, raw in sorted(inputs.items())}, all_inputs_unchanged=True,
        numerical_qualification_transferred=False, native_compilation_executed=False,
        fixed_torch_reference_executed=False, numerical_tests_executed=False,
        public_MSE_API_qualified=False, old14_field_Owner_qualification_complete=False,
        full_PyTorch_rewrite_complete=False, original_six_difference_history_retained=True,
    )
    return candidate, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, proof = compose(args.parent, args.output)
    proof_pin = save(args.output / "source-admission.json", proof)
    print(json.dumps(dict(status=proof["status"], source=pin(raw), functions=3619,
                         previous_proof=proof["v4_source_proof_identity"],
                         unchanged_functions=3618, complete_source_inverses=5,
                         source_proof=proof_pin)), flush=True)


if __name__ == "__main__":
    main()
