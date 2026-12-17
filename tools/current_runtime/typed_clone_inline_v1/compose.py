#!/usr/bin/env python3
"""Extend the exact common2757 HIA runtime with rank 0..4 typed CloneBackward.

All rank 5..64 paths continue through complete original functions. New inline
paths reuse those same validators with only their rank partition changed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT_SHA256 = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
PARENT_FUNCTIONS = 2757
FUNCTIONS = 2765
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(r'"function"\s*:\s*"([^"]+)"')
SPECS = {
    "typedclone2711_header": ("header", [
        ('av13:bool = compare.gt(av8,av12)', 'av13:bool = compare.le(av8,av12)')]),
    "typedclone2711_clone_selected": ("clone_selected", [
        ('v9:u64 = const() {"value":5}', 'v9:u64 = const() {"value":0}'),
        ('v11:u64 = const() {"value":64}', 'v11:u64 = const() {"value":4}')]),
    "typed_autograd217_gradient_valid": ("gradient_valid", [
        ('a46:bool = compare.gt(a4,a45)', 'a46:bool = compare.le(a4,a45)')]),
    "typed_autograd217_shape_equal": ("shape_equal", [
        ('a11:u64 = const() {"value":5}', 'a11:u64 = const() {"value":0}'),
        ('a13:u64 = const() {"value":64}', 'a13:u64 = const() {"value":4}')]),
}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(source, count):
    rows = list(FUNCTION.finditer(source))
    values = {row[1]: row[0] for row in rows}
    need(len(values) == len(rows) == len(re.findall(r"^fn ", source, re.M)) == count,
         "complete unique function population")
    return values


def rename(body, before, after):
    token = "fn " + before + "("
    need(body.startswith(token) and body.count(token) == 1, "exact function declaration")
    return body.replace(token, "fn " + after + "(", 1)


def wrapper(name, previous, inline, body):
    parameters = re.match(r"^fn [^(]+\(([^)]*)\)", body)[1].split(",")
    types = [parameter.split(":")[1] for parameter in parameters]
    need(types in (["mutbuf", "u64"], ["mutbuf", "u64", "u64"]), "complete validator ABI")
    values = ["state", "node"] + (["scratch"] if len(types) == 3 else [])
    declaration = ",".join(value + ":" + type_name for value, type_name in zip(values, types))
    arguments = ",".join(values)
    fallback = ["fallback_" + value for value in values]
    fallback_declaration = ",".join(value + ":" + type_name for value, type_name in zip(fallback, types))
    fallback_arguments = ",".join(fallback)
    return (
        f"fn {name}({declaration}) -> (u64) effects(read,write,trap) entry(start)\n"
        f"block start({declaration})\n"
        f'  old:u64 = call({arguments}) {{"function":"{previous}"}}\n'
        '  one:u64 = const() {"value":1}\n'
        "  accepted:bool = compare.eq(old,one)\n"
        f"  branch accepted done(old) inline({arguments})\n"
        "block done(result:u64)\n"
        "  ret(result)\n"
        f"block inline({fallback_declaration})\n"
        f'  value:u64 = call({fallback_arguments}) {{"function":"{inline}"}}\n'
        "  ret(value)\n"
        "end\n"
    )


def graph(bodies):
    edges = {name: set(CALL.findall(body)) for name, body in bodies.items()}
    external = set().union(*edges.values()) - bodies.keys()
    visited, active = set(), set()
    def visit(name):
        need(name not in active, "native call cycle: " + name)
        if name in visited:
            return
        active.add(name)
        for target in sorted(edges[name] & bodies.keys()):
            visit(target)
        active.remove(name)
        visited.add(name)
    for name in sorted(bodies):
        visit(name)
    return external


def compose(parent):
    raw = Path(parent).read_bytes()
    need(pin(raw)["sha256"] == PARENT_SHA256, "whole exact common2757 source")
    source = raw.decode()
    original = functions(source, PARENT_FUNCTIONS)
    replacements, added, changes = {}, {}, {}
    for name, (suffix, edits) in SPECS.items():
        previous = "typedinline2757_previous_" + suffix
        inline = "typedinline2757_" + suffix
        need(previous not in original and inline not in original, "fresh native namespace")
        body = original[name]
        alias = rename(body, name, previous)
        helper = rename(body, name, inline)
        for before, after in edits:
            need(helper.count(before) == 1 and after not in helper, "exact rank partition edit")
            helper = helper.replace(before, after)
        inverse = helper
        for before, after in reversed(edits):
            need(inverse.count(after) == 1, "exact rank edit inverse")
            inverse = inverse.replace(after, before)
        need(rename(inverse, inline, name) == body
             and rename(alias, previous, name) == body, "every complete parent predicate preserved")
        replacements[name] = wrapper(name, previous, inline, body)
        added[previous], added[inline] = alias, helper
        changes[name] = dict(original=pin(body), wrapper=pin(replacements[name]),
            previous_alias=previous, inline_function=inline, alias=pin(alias), inline=pin(helper),
            rank_edits=[dict(before=before, after=after, count=1) for before, after in edits],
            complete_original_function_inverse=True)
    combined = FUNCTION.sub(lambda match: replacements.get(match[1], match[0]), source)
    combined += "".join(added.values())
    successor = functions(combined, FUNCTIONS)
    need(set(original) <= set(successor), "every original function remains")
    for name, body in original.items():
        need(successor[name] == replacements.get(name, body), "complete unchanged parent body: " + name)
    recovered = FUNCTION.sub(lambda match: "" if match[1] in added
                             else original[match[1]], combined)
    need(recovered == source, "whole parent source inverse including all nonfunction bytes")
    need(graph(successor) == graph(original), "same external dependencies and acyclic native calls")
    need(Path(parent).read_bytes() == raw, "whole parent unchanged after composition")
    report = dict(status="PASS_COMPLETE_COMMON2757_INLINE_TYPED_CLONE_SOURCE_INVERSE",
        schema="heptatorch.typed-inline-clone2765.source.v1",
        parent=pin(raw), source=pin(combined), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        changed_functions=changes, added_functions=list(added),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(SPECS),
        complete_parent_source_inverse=True, native_call_graph_acyclic=True,
        all_original_high_rank_validator_bodies_preserved=True,
        new_rank_range=[0,4], new_dtypes=[5,6],
        descriptor_storage_version_hold_and_graph_predicates_preserved=True,
        numerical_functions_modified=False, native_executed=False, Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return combined.encode(), report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, report = compose(args.parent.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(raw)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","functions","source")}))


if __name__ == "__main__":
    main()

