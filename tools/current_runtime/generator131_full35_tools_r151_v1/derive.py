#!/usr/bin/env python3
"""Reproduce the exact current3397 source adapter from the complete prior helper."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = (25521, "a66d507decfe1381a2ea1409436466b555098318c5c53395e6bda88b6e3ef940")
OLD_PREFIX = "tools/current_runtime/generator131_full35_tools_v1/"
NEW_PREFIX = "tools/current_runtime/generator131_full35_tools_r151_v1/"
PRODUCER_IDENTITIES = {
    "bd36a76f5f15b5473b5a75ce3317d8da31fc9bbea3aafaf76b681ea5503da6f2":
        "c77287ea13e98acc8b098697d5578a4df6e75b2d57b2e012aa0989ceaab7bd40",
    "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a":
        "897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091",
}


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def derive(parent):
    need((len(parent), pin(parent)["sha256"]) == PARENT, "whole published prior source helper")
    text = parent.decode("utf-8")
    need(text.count("2831") == 4 and text.count(OLD_PREFIX) == 3,
         "two exact schema guards, two labels and three helper locations")
    need(all(text.count(before) == 1 and after not in text
             for before, after in PRODUCER_IDENTITIES.items()), "two complete portable producer identities")
    rows = []
    output = text
    for line in text.splitlines(keepends=True):
        after = line.replace("2831", "3397").replace(OLD_PREFIX, NEW_PREFIX)
        for before, current in PRODUCER_IDENTITIES.items():
            after = after.replace(before, current)
        if after == line:
            continue
        need(text.count(line) == 1 and output.count(line) == 1 and after not in output,
             "one whole declared source line")
        output = output.replace(line, after, 1)
        rows.append(dict(before=line, after=after, count=1))
    need(len(rows) == 8, "exact eight source lines")
    restored = output
    for row in reversed(rows):
        need(restored.count(row["after"]) == 1, "one complete inverse anchor")
        restored = restored.replace(row["after"], row["before"], 1)
    need(restored.encode() == parent, "complete prior source recovered")
    child = output.encode()
    old, new = definitions(parent), definitions(child)
    need(old.keys() == new.keys(), "no function added or removed")
    changed = sorted(name for name in old if old[name] != new[name])
    need(changed == ["_tools_portable", "repository_sources"],
         "only profile schemas, labels and the two actual portable producer identities change inside functions")
    need(parent.count(b"original_entry_deadline_seconds=30") == child.count(b"original_entry_deadline_seconds=30"),
         "original entry deadline retained")
    return child, dict(schema="heptatorch.generator131.current3397-tool-adapter-inverse.v1",
        original=pin(parent), derived=pin(child), replacements=rows,
        changed_definitions=changed, whole_file_inverse_exact=True,
        unchanged_function_definitions=len(old)-len(changed),
        schema_guard_changes=2, diagnostic_and_docstring_changes=2,
        isolated_helper_location_changes=3,
        actual_portable_producer_identity_changes=PRODUCER_IDENTITIES,
        complete_portable_producer_equality_predicate_retained=True,
        native_tool_identities_unchanged=True, complete_tool_reader_unchanged=True,
        all_original_case_and_process_predicates_unchanged=True,
        native_or_reference_execution_performed=False,
        source33_execution_performed=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    need(not sys.flags.optimize, "original assertions enabled")
    expected, proof = derive((HERE / "basis-source.py").read_bytes())
    need((HERE / "source.py").read_bytes() == expected, "complete source adapter reproduction")
    need(json.loads((HERE / "derivation.json").read_bytes()) == proof, "complete source derivation record")
    print(json.dumps(dict(status="PASS_COMPLETE_CURRENT3397_TOOL_ADAPTER_INVERSE", **proof), sort_keys=True))


if __name__ == "__main__":
    main()
