#!/usr/bin/env python3
"""Admit a new image through a complete inverse of both original strided216 gates."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE.parent / "rankn_strided_view_v1"
FILES = ("derive.py", "edits.json", "native.py", "replay.py")
ORIGINALS = {'native': '2f7db24dbeb1470a46bae70835f1031a540027b7a59cdcc76fc51cf94174dde8', 'replay': '91dc920cb4815326bf92e35f50a4780966c92960548d1ba92b03cd43567d88dc'}
DERIVED = {'native': '8e471877248a2a7464f2d659314a8a54e8cad96dddc5836585f63e19c0d4dcf7', 'replay': 'e51a0a62f6cda0e50cc77f684c5b3f77dd1baa536386310f5384990330e453ed'}
SPEC_SHA = "eb7ea70f7e1a2b3abc1d45376e35edc25e3e58ee846e283a2b6a6acd137757e0"
PINNED = {
    FROZEN / (name + ".py"): value for name, value in ORIGINALS.items()
}
PINNED.update({
    HERE.parent / "rankn_triangle_write_overlap_v1/admission.py":
        "29bc8780859ecb3aa2bd5c76aed406424c49f73639ccecce07f376e44299dbaa",
    HERE.parent / "rankn_triangle_write_v1/cases.py":
        "bb79efc44e369dca4a76e53790354d2fdbdea94f5cbb716bc9bce66a6f46e4e5",
    HERE.parent / "rankn_triangle_write_v1/observer.py":
        "e6aab1676d34c93658f763ac81916d4d85b97b168a8d62058886187026ef9d4a",
    HERE / "edits.json": SPEC_SHA,
})


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=digest(raw))


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary producer: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in fields), "stable complete producer: " + str(path))
    return raw


def census():
    result = {}
    for path in sorted(set(PINNED) | {HERE / name for name in FILES}):
        raw = read(path)
        if path in PINNED:
            need(digest(raw) == PINNED[path], "entire frozen source: " + str(path))
        result[path.relative_to(ROOT).as_posix()] = identity(raw)
    return result


def unchanged(before):
    need(census() == before, "all complete original and derived producers unchanged")


def definitions(source):
    text = source.decode()
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique whole source definition")
            result[node.name] = ast.get_source_segment(text, node).encode()
    return result


def retained(name, original, derived):
    old, new = definitions(original), definitions(derived)
    need(set(old) == set(new), "all original complete function and class definitions retained")
    result = {}
    changed = {"bind", "producer_paths", "main"} if name == "native" else {"main"}
    for key in sorted(set(old) - changed):
        need(old[key] == new[key], "unchanged entire original function: " + key)
        result[key] = identity(old[key])
    if name == "native":
        need(set(result) >= {"load", "command", "population", "check_view", "execute", "controls"},
             "every original native execution, comparator and control body is identical")
    else:
        start, finish = b"    cursor, sessions = 0, []\n", b"    s.need(native.bind(binary, build_path) == build,"
        need(original.count(start) == derived.count(start) == 1 and
             original.count(finish) == derived.count(finish) == 1, "unique entire original pure replay region")
        before = original[original.index(start):original.index(finish)]
        after = derived[derived.index(start):derived.index(finish)]
        need(before == after, "all original raw frames, Owner reconstruction, controls and counts unchanged")
        result["entire_original_raw_replay_and_controls"] = identity(before)
    return result


def derive(name):
    need(name in ORIGINALS, "one explicit original strided gate")
    before = census()
    spec = json.loads(read(HERE / "edits.json"))
    need(spec["schema"] == "heptatorch.triangle-write-with-views-strided.complete-source-edits.v1"
         and set(spec["gates"]) == set(ORIGINALS), "whole explicit two-gate edit specification")
    rule = spec["gates"][name]
    need(rule["original_sha256"] == ORIGINALS[name] and rule["derived_sha256"] == DERIVED[name],
         "whole original and derived source identities")
    path = FROZEN / (name + ".py")
    original = read(path)
    source, names, edits = original, set(), []
    for edit in rule["edits"]:
        need(set(edit) == {"name", "before", "after", "count"} and edit["name"] not in names
             and type(edit["count"]) is int and edit["count"] > 0, "unique complete counted source edit")
        names.add(edit["name"])
        old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(old and new and source.count(old) == count and new not in source,
             "whole exact forward edit: " + edit["name"])
        source = source.replace(old, new)
        edits.append(dict(name=edit["name"], count=count, before=identity(old), after=identity(new)))
    need(digest(source) == DERIVED[name], "entire expected derived source")
    inverse = source
    for edit in reversed(rule["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(new) == edit["count"], "whole exact inverse edit: " + edit["name"])
        inverse = inverse.replace(new, old)
    need(inverse == original == read(path), "entire original source recovered byte for byte")
    proof = retained(name, original, source)
    compile(source, str(HERE / ("derived-" + name + ".py")), "exec")
    unchanged(before)
    return source, dict(schema="heptatorch.triangle-write-with-views-strided.complete-source-inverse.v1",
        status="PASS_COMPLETE_ORIGINAL_STRIDED216_GATE_SOURCE_INVERSE", gate=name,
        original=dict(path=path.relative_to(ROOT).as_posix(), **identity(original)),
        derived=identity(source), complete_parent_inverse=True, edits=edits,
        retained_semantics=proof, inputs=before, original_sources_modified=False,
        numerical_predicates_modified=False, native_executed=False, torch_executed=False,
        source_qualification_only=True)


def install(namespace, name):
    entry_name, entry_file = namespace["__name__"], namespace["__file__"]
    source, proof = derive(name)
    generated = {"__name__": "heptatorch_strided2350_original_" + name,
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
        need(read(args.output / (name + ".py")) == source, "complete emitted original gate source readback")
    print(json.dumps(dict(status="PASS_COMPLETE_TWO_ORIGINAL_STRIDED216_SOURCE_INVERSES",
        native_executed=False, torch_executed=False,
        gates={name: proof["derived"] for name, (_, proof) in outputs.items()}), sort_keys=True))


if __name__ == "__main__":
    main()
