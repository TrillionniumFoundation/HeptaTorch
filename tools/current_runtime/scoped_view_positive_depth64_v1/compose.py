#!/usr/bin/env python3
"""Derive an explicit positive-element depth64 scoped-view successor from sealed canonical2440."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
LEDGER_SHA256 = "b14e5218f07985c6cd8df3a9db003efb8d91c567111a13eb7c71875495b33320"
REPLACEMENT_SHA256 = "0d386c1ebd8df90bea5002e9bcd2e46157da96df69740cb2d40100e9afddb65f"
TARGETS = ["cross217220_canonical","cross217220_view_meta","cross217220_attach217","cross217220_create220","cross217220_gradient_canonical"]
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
    need(parent == "2440", "explicit fixed canonical2440 parent selection")
    ledger_path, replacement_path = HERE / "source-edits.json", HERE / "patches.hepta"
    ledger_raw, replacement = ledger_path.read_bytes(), replacement_path.read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA256, "whole source ledger")
    need(identity(replacement)["sha256"] == REPLACEMENT_SHA256, "all five complete HIA replacements")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-view-positive-depth64.source-edits.v1"
         and ledger["profile"] == "scoped_view_positive_depth64_2440",
         "explicit successor scope and exact source derivation")
    same(source, ledger["parent"])
    original = parse(source, 2440)
    records = ledger["changed_functions"]
    targets = [row["name"] for row in records]
    need(targets == TARGETS and len(set(targets)) == 5, "five complete explicit scope boundaries")
    need(b"".join(row["current"]["body"].encode("ascii") for row in records) == replacement,
         "physical replacement source equals all five complete current bodies")
    local_journals = {}
    whole_edits = []
    for row in records:
        name = row["name"]
        before = row["original"]["body"].encode("ascii")
        after = row["current"]["body"].encode("ascii")
        same(before, row["original"])
        same(after, row["current"])
        need(original[name] == before, "entire fixed original boundary body")
        local, journal = rewrite(before, row["local_edits"])
        need(local == after and len(journal) == 1, "one exact local boundary change per complete function")
        need(before.splitlines()[0] == after.splitlines()[0]
             and [line for line in before.splitlines() if line.startswith(b"block ")]
                 == [line for line in after.splitlines() if line.startswith(b"block ")]
             and re.findall(rb"^  (\w+):(\w+) =", before, re.M)
                 == re.findall(rb"^  (\w+):(\w+) =", after, re.M)
             and CALL.findall(before) == CALL.findall(after),
             "entire function ABI, block parameters, SSA declarations and exact call sequence unchanged")
        need(row["whole_edit"] == dict(before=row["original"]["body"],
             after=row["current"]["body"], count=1), "complete function forward and both inverses")
        local_journals[name] = journal
        whole_edits.append(row["whole_edit"])
    result, whole_journal = rewrite(source, whole_edits)
    same(result, ledger["candidate"])
    current = parse(result, 2440)
    need(list(current) == list(original)
         and [name for name in original if original[name] != current[name]] == targets,
         "exactly five changed complete functions in original order")
    need(len(ledger["unchanged_complete_functions"]) == 2435
         and set(ledger["unchanged_complete_functions"]) == set(original) - set(targets),
         "complete untouched body census")
    for name, fact in ledger["unchanged_complete_functions"].items():
        same(original[name], fact)
        need(current[name] == original[name], "entire other original function preserved")
    before_calls = {name:sorted(calls(body)) for name,body in original.items()}
    after_calls = {name:sorted(calls(body)) for name,body in current.items()}
    need(before_calls == after_calls == ledger["all_original_call_edges"],
         "complete original2440 call graph unchanged")
    dependencies = sorted(set().union(*(set(closure(original, name)) for name in targets)))
    current_dependencies = sorted(set().union(*(set(closure(current, name)) for name in targets)))
    need(dependencies == current_dependencies == ledger["complete_dependency_names"]
         and len(dependencies) == 225, "same complete225 local dependency closure")
    for name in dependencies:
        same(current[name], ledger["complete_dependency_identities"][name])
    callers = {target:sorted(name for name in current if target in calls(current[name]))
               for target in targets}
    need(callers == ledger["complete_direct_callers"], "all actual complete direct callers")
    reverse, pending = set(), list(targets)
    while pending:
        name = pending.pop()
        if name in reverse:
            continue
        reverse.add(name)
        pending.extend(caller for caller in current if name in calls(current[caller]))
    need(sorted(reverse) == ledger["complete_reverse_callers"] and len(reverse) == 500,
         "whole original reverse caller closure")
    need(current["tad218_chain_leaf"] == original["tad218_chain_leaf"]
         and b'  v16:u64 = const() {"value":8}\n' in current["tad218_chain_leaf"],
         "complete legacy218 function and its original8 boundary")
    need(ledger_path.read_bytes() == ledger_raw and replacement_path.read_bytes() == replacement,
         "all complete source inputs unchanged")
    proof = dict(schema="heptatorch.scoped-view-positive-depth64.source-admission.v1",
        status="SOURCE_ONLY_SCOPED_POSITIVE_DEPTH64_DERIVED",
        profile=ledger["profile"], functions=2440,
        original_source=identity(source), source=identity(result),
        source_sha256=identity(result)["sha256"], parent_identity=ledger["parent"],
        complete_source_ledger=identity(ledger_raw), complete_replacement=identity(replacement),
        local_edits=local_journals, whole_source_edits=whole_journal,
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        entire_function_order=list(current), unchanged_function_count=2435,
        complete_unchanged_functions={name:identity(body) for name,body in current.items()
                                      if name not in targets},
        complete_scope_dependencies={name:identity(current[name]) for name in dependencies},
        complete_direct_callers={name:{caller:identity(current[caller]) for caller in names}
                                 for name,names in callers.items()},
        complete_reverse_callers=sorted(reverse),
        original_call_graph_unchanged=True, complete_original3104_inputs_unchanged=True,
        scopes=ledger["scope_boundaries"],
        old88_parent_depth9_refusals_preserved=True,
        old88_depth9_refusals_apply_to_successor=False,
        successor_depth65_refusals_require_actual_qualification=True,
        original_empty_scoped_view_refusal_preserved=True,
        legacy218_depth8_unchanged=True,
        Owner_layout_changed=False, Owner_header_fields_added=False,
        function_arity_changed=False, command_format_or_version_changed=False,
        host_response_projection_used=False, transaction_or_post_sync_changed=False,
        source_only=True, compiler_executed=False, native_executed=False, Torch_executed=False,
        saved_failure_cause_confirmed=False, previous_qualification_transferred=False,
        runtime_qualified=False, public_qualification="HOLD")
    return result, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", choices=("2440",), required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    producer_paths = (Path(__file__).resolve(), HERE / "source-edits.json", HERE / "patches.hepta")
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
