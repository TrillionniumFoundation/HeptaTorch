#!/usr/bin/env python3
"""Derive a canonical public leaf return from one complete sealed HIA parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
LEDGER_SHA256 = "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
REPLACEMENT_SHA256 = "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
TARGET = "u1524_rankn_leaf_enable"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\"function\":\"([A-Za-z_][A-Za-z0-9_]*)\"')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(raw, expected):
    need(identity(raw) == {key:expected[key] for key in ("bytes", "sha256")},
         "complete byte and SHA256 identity")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def parse(raw, count):
    need(raw.startswith(HEADER), "complete original aggregate header")
    end, bodies = len(HEADER), {}
    for match in FUNCTION.finditer(raw):
        name = match[1].decode("ascii")
        need(match.start() == end and name not in bodies, "complete ordered unique HIA functions")
        bodies[name] = match[0]
        end = match.end()
    need(end == len(raw) and len(bodies) == count, "entire aggregate and exact function count")
    need(HEADER + b"".join(bodies.values()) == raw, "no unparsed aggregate bytes")
    return bodies


def calls(body):
    return {name.decode("ascii") for name in CALL.findall(body)}


def closure(bodies, root):
    pending, found = [root], set()
    while pending:
        name = pending.pop()
        if name in found:
            continue
        need(name in bodies, "complete local leaf dependency: " + name)
        found.add(name)
        pending.extend(sorted(calls(bodies[name]) - found))
    return sorted(found)


def rewrite(raw, edits):
    original, journal = raw, []
    for edit in edits:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        count = edit["count"]
        need(before and after and before != after and type(count) is int and count > 0,
             "explicit nonempty literal edit")
        need(raw.count(before) == count, "complete literal multiplicity")
        positions, cursor = [], 0
        for _ in range(count):
            offset = raw.index(before, cursor)
            positions.append(offset)
            cursor = offset + len(before)
        prior = raw
        raw = raw.replace(before, after)
        journal.append(dict(before=identity(prior), after=identity(raw),
            before_text=edit["before"], after_text=edit["after"], count=count,
            positions_before=positions,
            positions_after=[at + index * (len(after) - len(before))
                             for index,at in enumerate(positions)]))
    global_inverse = positional_inverse = raw
    for row in reversed(journal):
        before, after = row["before_text"].encode("ascii"), row["after_text"].encode("ascii")
        same(global_inverse, row["after"])
        need(global_inverse.count(after) == row["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
        same(global_inverse, row["before"])
        same(positional_inverse, row["after"])
        parts, cursor = [], 0
        for at in row["positions_after"]:
            need(positional_inverse[at:at + len(after)] == after, "whole positional inverse interval")
            parts.extend((positional_inverse[cursor:at], before))
            cursor = at + len(after)
        positional_inverse = b"".join(parts) + positional_inverse[cursor:]
        same(positional_inverse, row["before"])
    need(global_inverse == positional_inverse == original, "both complete inverses restore every parent byte")
    return raw, journal


def compose(source, parent):
    need(parent in {"2440", "2469", "2483"}, "explicit sealed parent selection")
    ledger_path, replacement_path = HERE / "source-edits.json", HERE / "leaf_enable.hepta"
    ledger_raw, replacement = ledger_path.read_bytes(), replacement_path.read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA256, "whole source ledger")
    need(identity(replacement)["sha256"] == REPLACEMENT_SHA256, "whole HIA replacement")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.public-leaf-canonical-handle.source-edits.v1"
         and ledger["target"] == TARGET, "declared source derivation")
    expected = ledger["parents"][parent]
    same(source, expected["parent"])
    before = ledger["original"]["body"].encode("ascii")
    after = ledger["current"]["body"].encode("ascii")
    same(before, ledger["original"])
    same(after, ledger["current"])
    need(after == replacement, "actual HIA source equals the complete declared replacement")
    local, local_journal = rewrite(before, ledger["local_edits"])
    need(local == after, "all three exact local edits")
    need(source.index(before) == expected["target_start"], "fixed parent whole-function interval")
    result, whole_journal = rewrite(source, [ledger["whole_source_edit"]])
    same(result, expected["candidate"])
    original = parse(source, int(parent))
    current = parse(result, int(parent))
    need(original[TARGET] == before and current[TARGET] == after,
         "one complete actual function replaced")
    need(list(original) == list(current)
         and [name for name in original if original[name] != current[name]] == [TARGET],
         "all other complete functions and their order are unchanged")
    need(before.splitlines()[0] == after.splitlines()[0], "unchanged public function signature")
    for name, fact in ledger["unchanged_complete_leaf_support"].items():
        same(original[name], fact)
        need(current[name] == original[name], "entire original leaf validation and command support")
    prior_closure, final_closure = closure(original, TARGET), closure(current, TARGET)
    need(prior_closure == final_closure and len(prior_closure) == 28,
         "same complete leaf dependency closure")
    prior_callers = {name:body.count(b'{"function":"' + TARGET.encode("ascii") + b'"}')
                     for name,body in original.items() if TARGET in calls(body)}
    final_callers = {name:body.count(b'{"function":"' + TARGET.encode("ascii") + b'"}')
                     for name,body in current.items() if TARGET in calls(body)}
    need(prior_callers == final_callers == {ledger["direct_caller"]:1},
         "one unchanged complete command caller")
    need(ledger_path.read_bytes() == ledger_raw and replacement_path.read_bytes() == replacement,
         "complete source derivation inputs unchanged")
    proof = dict(schema="heptatorch.public-leaf-canonical-handle.source-admission.v1",
        status="SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED",
        profile="public_leaf_canonical_handle_" + parent, functions=int(parent),
        original_source=identity(source), source=identity(result),
        source_sha256=identity(result)["sha256"], parent_identity=expected["parent"],
        complete_source_ledger=identity(ledger_raw), complete_replacement=identity(replacement),
        original_target=identity(before), current_target=identity(after),
        local_edits=local_journal, whole_source_edits=whole_journal,
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        entire_function_order=list(current), unchanged_function_count=len(current)-1,
        complete_unchanged_functions={name:identity(body) for name,body in current.items() if name != TARGET},
        complete_leaf_dependencies={name:identity(current[name]) for name in final_closure},
        complete_direct_callers={name:identity(current[name]) for name in final_callers},
        original_validation_and_requires_grad_write_preserved=True,
        Owner_layout_changed=False, Owner_header_fields_added=False,
        function_arity_changed=False, command_format_or_version_changed=False,
        host_response_projection_used=False, transaction_or_post_sync_changed=False,
        source_only=True, compiler_executed=False, native_executed=False, Torch_executed=False,
        saved_failure_cause_confirmed=False, previous_qualification_transferred=False,
        runtime_qualified=False, public_qualification="HOLD")
    return result, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", choices=("2440", "2469", "2483"), required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    producer_paths = (Path(__file__).resolve(), HERE / "source-edits.json", HERE / "leaf_enable.hepta")
    producer = {path:path.read_bytes() for path in producer_paths}
    source = source_path.read_bytes()
    result, proof = compose(source, args.parent)
    need(source_path.read_bytes() == source
         and all(path.read_bytes() == raw for path,raw in producer.items()),
         "complete parent and actual constructor inputs unchanged")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "producer").mkdir()
    (output / "parent.hepta").write_bytes(source)
    (output / "aggregate.hepta").write_bytes(result)
    for path, raw in producer.items():
        (output / "producer" / path.name).write_bytes(raw)
    proof.update(parent_path=str(source_path),
        complete_parent_copy="parent.hepta", complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in producer.items()})
    need((output / "parent.hepta").read_bytes() == source
         and (output / "aggregate.hepta").read_bytes() == result,
         "both complete archived aggregate sources")
    need(source_path.read_bytes() == source
         and all(path.read_bytes() == raw == (output / "producer" / path.name).read_bytes()
                 for path,raw in producer.items()), "all complete source copies and original inputs")
    (output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(canonical({key:proof[key] for key in
        ("status", "profile", "functions", "source_sha256", "unchanged_function_count",
         "runtime_qualified", "public_qualification")}))


if __name__ == "__main__":
    main()
