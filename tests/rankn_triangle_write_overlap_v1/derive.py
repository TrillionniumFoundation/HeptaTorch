#!/usr/bin/env python3
"""Whole-source inverses for the independent joint2350 write qualification gates."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE.parent / "rankn_triangle_write_v1"
FILES = ("admission.py", "derive.py", "edits.json", "native.py", "replay.py", "negative.py")
SPEC_SHA = "e0fbd0887c03340c27e226a9667ee369928151b888762991d37f3e55525911d5"
ORIGINALS = {
    "native": "156ecbf4413db76e8e3ad26273a924fbefef70b918d8ee6bf96463c484e2c8bd",
    "replay": "391e69ad872c14a445fe4eea5cbcb830d3fba755533900c318091ece00c3fdfa",
    "negative": "8a90d73f13eaba7104ad10c401fc5d79ff80480c6989149d99957d187cde588f",
}
DERIVED = {
    "native": "79b1a0e6a8e3c4d33100993b90400d5327e7eb53a953b8693dc72286fcab1c4b",
    "replay": "9236995bd3f96c4bb8053121f07db67e300398c93846bcd9a5460f439435a269",
    "negative": "b9b684238b9e5eaf2917687b0075cd8e0d8f88c8f79dc7f988cbce2ae1689dc3",
}
PINNED = {
    FROZEN / "observer.py": "e6aab1676d34c93658f763ac81916d4d85b97b168a8d62058886187026ef9d4a",
    FROZEN / "cases.py": "bb79efc44e369dca4a76e53790354d2fdbdea94f5cbb716bc9bce66a6f46e4e5",
    HERE / "admission.py": "29bc8780859ecb3aa2bd5c76aed406424c49f73639ccecce07f376e44299dbaa",
    HERE / "edits.json": SPEC_SHA,
}
PINNED.update({FROZEN / (name + ".py"): digest for name, digest in ORIGINALS.items()})


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary gate producer: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, field) == getattr(after, field) for field in fields),
         "stable whole gate producer: " + str(path))
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=digest(raw))


def census():
    paths = sorted(set(PINNED) | {HERE / name for name in FILES})
    result = {}
    for path in paths:
        raw = read(path)
        if path in PINNED:
            need(digest(raw) == PINNED[path], "entire frozen gate producer: " + str(path))
        result[path.relative_to(ROOT).as_posix()] = identity(raw)
    return result


def unchanged(before):
    need(census() == before, "all complete gate sources remain unchanged")


def definitions(source):
    text = source.decode("utf-8")
    tree = ast.parse(text)
    output = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in output, "unique complete gate definition")
            output[node.name] = ast.get_source_segment(text, node).encode()
    return output


def one_replace(source, before, after, label):
    need(source.count(before) == 1 and after not in source, "unique " + label)
    return source.replace(before, after)


def preserved(name, original, derived):
    old, new = definitions(original), definitions(derived)
    proof = {}
    if name == "native":
        need(set(new) == set(old) | {"expected_native_status"}, "all original native definitions retained")
        altered = {"storage_alias", "bind", "setup", "execute", "producer_paths", "main"}
        for key in sorted(set(old) - altered):
            need(new[key] == old[key], "whole original numerical/Owner/transport predicate: " + key)
            proof[key] = identity(old[key])
        before = b'    native_status = 0 if row["bounded_contract"] else 7'
        after = b'    native_status = expected_native_status(row)'
        need(one_replace(old["execute"], before, after, "native admission") == new["execute"],
             "whole original execute body except declared request-status admission")
        proof["execute_except_declared_request_status"] = identity(old["execute"])
        before = b"    return (147, 1, 6, source, s.wire.Payload(raw), len(raw), 0, 0)"
        after = b"    return (60014, 1, 1, source, s.wire.Payload(raw), len(raw), 0, 0)"
        need(one_replace(old["storage_alias"], before, after, "true-view constructor opcode") == new["storage_alias"],
             "whole original view geometry except the actual native true-root entry")
        proof["storage_alias_except_true_view_opcode"] = identity(old["storage_alias"])
    elif name == "replay":
        need(set(new) == set(old), "all original pure-reader definitions retained")
        for key in sorted(set(old) - {"main"}):
            need(new[key] == old[key], "whole original pure-reader definition: " + key)
            proof[key] = identity(old[key])
        start = b"    replayed,outcomes=[],[]\n"
        end = b"    counts=native.summed(outcomes)\n"
        need(original.count(start) == derived.count(start) == 1 and
             original.count(end) == derived.count(end) == 1, "unique entire raw replay region")
        first = original[original.index(start):original.index(end)]
        second = derived[derived.index(start):derived.index(end)]
        need(first == second, "every original replay loop and complete Owner predicate unchanged")
        proof["entire_raw_replay_loop"] = identity(first)
    else:
        need(name == "negative" and set(new) == set(old), "all original negative-reader definitions retained")
        start = b'        if kind == "physical":\n'
        end = b"        else:\n"
        begin = original.index(start)
        finish = original.index(end, begin)
        first = original[begin:finish]
        begin = derived.index(start)
        finish = derived.index(end, begin)
        need(first == derived[begin:finish], "whole original single physical-byte corruption unchanged")
        proof["entire_physical_byte_corruption"] = identity(first)
        for needle in (
            b'        need(replay.inventory(private) == before, "every private original byte copied completely")',
            b'             "exactly one private claim file changed; every raw response, Owner and producer unchanged")',
            b'        need(child.returncode == 1 and reason in child.stderr,',
            b'        need(replay.inventory(private) == changed, "actual pure reader leaves all private evidence unchanged")',
            b'        need(replay.inventory(original) == before, "every original native file remains byte-identical")',
        ):
            need(original.count(needle) == derived.count(needle) == 1, "whole original private-copy/rejection predicate")
        proof["whole_original_recovered_by_inverse"] = identity(original)
    return proof


def derive(name):
    need(name in ORIGINALS, "one explicit frozen qualification gate")
    before = census()
    specification = read(HERE / "edits.json")
    need(digest(specification) == SPEC_SHA, "entire fixed gate derivation manifest")
    spec = json.loads(specification)
    need(spec["schema"] == "heptatorch.triangle-write-overlap.complete-gate-derivations.v1"
         and set(spec["gates"]) == set(ORIGINALS), "complete explicit three-gate derivation manifest")
    rule = spec["gates"][name]
    need(rule["original_sha256"] == ORIGINALS[name] and rule["derived_sha256"] == DERIVED[name],
         "fixed full original and derived gate identities")
    original_path = FROZEN / (name + ".py")
    original = read(original_path)
    need(digest(original) == ORIGINALS[name], "entire exact original gate bytes")
    source = original
    names = set()
    edits = []
    for row in rule["edits"]:
        need(set(row) == {"name", "before", "after", "count"}
             and isinstance(row["name"], str) and row["name"] not in names
             and isinstance(row["count"], int) and row["count"] > 0,
             "complete unique counted source edit")
        names.add(row["name"])
        old, new, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(old and new and source.count(old) == count and new not in source,
             "exact complete forward gate edit: " + row["name"])
        source = source.replace(old, new)
        edits.append(dict(name=row["name"], count=count, before=identity(old), after=identity(new)))
    need(digest(source) == DERIVED[name], "entire derived gate identity")
    inverse = source
    for row in reversed(rule["edits"]):
        old, new, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(inverse.count(new) == count, "exact complete inverse gate edit: " + row["name"])
        inverse = inverse.replace(new, old)
    need(inverse == original and read(original_path) == original,
         "entire byte-for-byte original gate recovered without modifying it")
    retained = preserved(name, original, source)
    compile(source, str(HERE / ("derived-" + name + ".py")), "exec")
    unchanged(before)
    proof = dict(schema="heptatorch.triangle-write-overlap.complete-gate-inverse.v1",
        status="PASS_COMPLETE_FROZEN_WRITE_GATE_SOURCE_INVERSE", gate=name,
        original=dict(path=original_path.relative_to(ROOT).as_posix(), **identity(original)),
        derived=identity(source), complete_parent_inverse=True, edits=edits,
        retained_semantics=retained, frozen_owner_observer=identity(read(FROZEN / "observer.py")),
        frozen_population=identity(read(FROZEN / "cases.py")), inputs=before,
        original_sources_modified=False, native_executed=False, torch_executed=False,
        tensor_math_implemented_in_host=False, source_qualification_only=True)
    return source, proof


def install(namespace, name):
    entry_name, entry_file = namespace["__name__"], namespace["__file__"]
    source, proof = derive(name)
    generated = {"__name__": "heptatorch_triangle_overlap_derived_" + name,
                 "__file__": entry_file, "DERIVATION": proof}
    exec(compile(source, str(HERE / ("derived-" + name + ".py")), "exec"), generated)
    unchanged(proof["inputs"])
    excluded = {"__name__", "__file__", "__builtins__", "__loader__", "__spec__", "__package__"}
    namespace.update({key: value for key, value in generated.items() if key not in excluded})
    if entry_name == "__main__":
        try:
            generated["main"]()
        finally:
            unchanged(proof["inputs"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    outputs = {name: derive(name) for name in ORIGINALS}
    args.output.mkdir(parents=True, exist_ok=False)
    for name, (source, proof) in outputs.items():
        (args.output / (name + ".py")).write_bytes(source)
        (args.output / (name + ".inverse.json")).write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
        need(read(args.output / (name + ".py")) == source, "complete emitted gate source readback")
    print(json.dumps(dict(status="PASS_COMPLETE_THREE_GATE_SOURCE_INVERSES",
                         native_executed=False, torch_executed=False,
                         gates={name: proof["derived"] for name, (_, proof) in outputs.items()}),
                     sort_keys=True))


if __name__ == "__main__":
    main()
