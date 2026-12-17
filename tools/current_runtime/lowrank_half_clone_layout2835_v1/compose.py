#!/usr/bin/env python3
"""Keep normal Half retained gradients contiguous and honor leaf copy versions.

All gradient allocation, logical iteration, accumulation and Version changes
execute in HIA. This composer only makes two bounded source transformations.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT = dict(bytes=9396091, sha256="ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820")
CHANGES = (
    dict(function="halfclone2806_empty_like", alias="halfclonelayout2835_previous_empty_like",
         before="""  branch v10 layout(start_s,start_node,v8) zero()
block layout(layout_s:mutbuf,layout_node:u64,layout_y:u64)
""",
         after="""  branch v10 leaf_or_retained(start_s,start_node,v8) zero()
block leaf_or_retained(kind_s:mutbuf,kind_node:u64,kind_y:u64)
  kind_pointer:u64 = call(kind_s,kind_node) {"function":"dptr"}
  kind_offset:u64 = const() {"value":40}
  kind_address:u64 = int.add.wrap(kind_pointer,kind_offset)
  kind_opcode:u64 = call(kind_s,kind_address) {"function":"getw"}
  kind_zero:u64 = const() {"value":0}
  kind_leaf:bool = compare.eq(kind_opcode,kind_zero)
  branch kind_leaf layout(kind_s,kind_node,kind_y) done(kind_y)
block layout(layout_s:mutbuf,layout_node:u64,layout_y:u64)
"""),
    dict(function="halfclone2806_accumulate", alias="halfclonelayout2835_previous_accumulate",
         before="""  first_leaf:bool = compare.eq(first_op,first_zero)
  branch first_leaf first_leaf_check(first_s,first_node,first_contribution) first_assign(first_s,first_node,first_contribution)
""",
         after="""  first_leaf:bool = compare.eq(first_op,first_zero)
  first_dense:u64 = call(first_s,first_node) {"function":"is_dense"}
  first_one:u64 = const() {"value":1}
  first_dense_leaf:bool = compare.eq(first_dense,first_one)
  first_copy_bump:bool = bool.and(first_leaf,first_dense_leaf)
  branch first_copy_bump first_leaf_check(first_s,first_node,first_contribution) first_assign(first_s,first_node,first_contribution)
"""),
)


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(value):
    if isinstance(value, str):
        value = value.encode()
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def functions(source):
    matches = list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    result = {m[1]: m[0] for m in matches}
    need(len(result) == len(matches), "all complete HIA functions have unique names")
    return result


def calls(bodies):
    arities = {}
    for name, body in bodies.items():
        signature = re.match(r"^fn \w+\(([^)]*)\)", body)[1]
        arities[name] = 0 if not signature else len(signature.split(","))
    edges = {name: set() for name in bodies}
    outside = {}
    for name, body in bodies.items():
        for match in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}', body):
            arity = 0 if not match[1] else len(match[1].split(","))
            target = match[2]
            if target in bodies:
                need(arity == arities[target], ("call arity", name, target, arity))
                edges[name].add(target)
            else:
                outside.setdefault(target, set()).add(arity)
    active, completed = set(), set()
    def visit(name):
        need(name not in active, ("call cycle", name))
        if name in completed:
            return
        active.add(name)
        for target in edges[name]:
            visit(target)
        active.remove(name)
        completed.add(name)
    for name in bodies:
        visit(name)
    return {name: sorted(arity) for name, arity in outside.items()}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.parent.read_bytes()
    need(pin(raw) == PARENT, "entire exact source2833 parent")
    original = raw.decode()
    old = functions(original)
    need(len(old) == 2833, "complete source2833 function population")
    emitted, aliases, changed = original, [], []
    for change in CHANGES:
        name, alias = change["function"], change["alias"]
        before = old[name]
        need(alias not in original and before.count(change["before"]) == 1
             and change["after"] not in before, "unique source edit and fresh alias")
        after = before.replace(change["before"], change["after"])
        preserved = before.replace("fn " + name + "(", "fn " + alias + "(", 1)
        need(after.replace(change["after"], change["before"]) == before
             and preserved.replace("fn " + alias + "(", "fn " + name + "(", 1) == before,
             "complete function inverse")
        need(emitted.count(before) == 1, "one original complete body")
        emitted = emitted.replace(before, after)
        aliases.append(preserved)
        changed.append(dict(**change, original=pin(before), derived=pin(after),
                            preserved=pin(preserved), original_body=before, derived_body=after))
    inverse = emitted
    for change in reversed(changed):
        inverse = inverse.replace(change["derived_body"], change["original_body"])
    need(inverse.encode() == raw, "whole exact parent recovered byte for byte")
    emitted += "".join(aliases)
    current = functions(emitted)
    changed_names = {change["function"] for change in CHANGES}
    need(len(current) == 2835 and all(current[name] == body for name, body in old.items()
                                    if name not in changed_names), "all other 2831 original functions unchanged")
    outside = calls(current)
    need(outside == calls(old), "all external dependencies unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(emitted.encode())
    (args.output / "complete-delta.hepta").write_text("".join(change["derived_body"] for change in changed) + "".join(aliases))
    report = dict(schema="heptatorch.normal-half-clone-layout2835.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=pin(raw), source=pin(emitted), functions=len(current), added_functions=2,
                  changed_functions=sorted(changed_names), original_unchanged_functions=2831,
                  complete_parent_inverse=True, changes=changed,
                  all_native_call_arities_and_DAG_checked=True, external_dependencies=outside,
                  native_executed=False, full_pytorch_rewrite_complete=False,
                  scope="Ordinary low-rank Half/BFloat16 clone chains: canonical retained gradient storage; first leaf copy Version follows non-overlapping dense versus hole/overlap layout. Existing leaf in-place accumulation and public admission are unchanged.")
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions", "changed_functions")}), flush=True)


if __name__ == "__main__":
    main()
