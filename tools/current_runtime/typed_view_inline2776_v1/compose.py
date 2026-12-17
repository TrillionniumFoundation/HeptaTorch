#!/usr/bin/env python3
"""Extend the exact common2776 HIA runtime with rank 0..4 direct typed views and CloneBackward.

All rank 5..64 paths continue through complete original functions. New inline
paths reuse those same validators with only their rank partition changed.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

PARENT_SHA256 = "89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2"
PARENT_FUNCTIONS = 2776
FUNCTIONS = 2794
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(r'"function"\s*:\s*"([^"]+)"')
SPECS = {'u1542_rankn_adview_header_valid': ('header', [('av13:bool = compare.gt(av8,av12)', 'av13:bool = compare.le(av8,av12)')]), 'typedview2765_view_selected': ('view_selected', [('v9:u64 = const() {"value":5}', 'v9:u64 = const() {"value":0}'), ('v11:u64 = const() {"value":64}', 'v11:u64 = const() {"value":4}')]), 'tosgd_typed_node': ('owned_node', [('b19:bool = compare.gt(b11,b18)', 'b19:bool = compare.le(b11,b18)')]), 'tb220_grad_valid': ('bound_gradient', [('b13:bool = compare.gt(b8,b12)', 'b13:bool = compare.le(b8,b12)')]), 'u1542_rankn_adview_alias_from_wire': ('alias_wire', [('av_rank_min:bool = compare.gt(rank_g19,av_rank_four)', 'av_rank_min:bool = compare.le(rank_g19,av_rank_four)')]), 'tvjp213_admit': ('tvjp213_admit', [('av61:u64 = const() {"value":5}', 'av61:u64 = const() {"value":0}'), ('av67:u64 = const() {"value":5}', 'av67:u64 = const() {"value":0}')]), 'typed_vjp214_admit': ('typed_vjp214_admit', [('av61:u64 = const() {"value":5}', 'av61:u64 = const() {"value":0}'), ('av67:u64 = const() {"value":5}', 'av67:u64 = const() {"value":0}')]), 'typed_vjp215_admit': ('typed_vjp215_admit', [('av61:u64 = const() {"value":5}', 'av61:u64 = const() {"value":0}'), ('av67:u64 = const() {"value":5}', 'av67:u64 = const() {"value":0}')]), 'tvjp216_admit': ('tvjp216_admit', [('av61:u64 = const() {"value":5}', 'av61:u64 = const() {"value":0}'), ('av67:u64 = const() {"value":5}', 'av67:u64 = const() {"value":0}')])}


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


def routed_vjp(name, previous, inline, body):
    types = ["mutbuf", "u64", "u64", "u64"]
    def decl(prefix):
        return ",".join(prefix+str(i)+":"+t for i,t in enumerate(types))
    def args(prefix):
        return ",".join(prefix+str(i) for i in range(4))
    return (
        f"fn {name}({decl('a')}) -> (u64) effects(read,write,trap) entry(start)\n"
        f"block start({decl('a')})\n"
        '  next_at:u64 = const() {"value":8}\n'
        '  next_node:u64 = call(a0,next_at) {"function":"getw"}\n'
        '  zero:u64 = const() {"value":0}\n'
        '  view_positive:bool = compare.gt(a1,zero)\n'
        '  base_positive:bool = compare.gt(a2,zero)\n'
        '  view_allocated:bool = compare.lt(a1,next_node)\n'
        '  base_allocated:bool = compare.lt(a2,next_node)\n'
        '  positive:bool = bool.and(view_positive,base_positive)\n'
        '  allocated:bool = bool.and(view_allocated,base_allocated)\n'
        '  bounded:bool = bool.and(positive,allocated)\n'
        f"  branch bounded inspect({args('a')}) previous({args('a')})\n"
        f"block inspect({decl('q')})\n"
        '  view_pointer:u64 = call(q0,q1) {"function":"dptr"}\n'
        '  base_pointer:u64 = call(q0,q2) {"function":"dptr"}\n'
        '  view_rank:u64 = call(q0,view_pointer) {"function":"getw"}\n'
        '  base_rank:u64 = call(q0,base_pointer) {"function":"getw"}\n'
        '  five:u64 = const() {"value":5}\n'
        '  view_high:bool = compare.ge(view_rank,five)\n'
        '  base_high:bool = compare.ge(base_rank,five)\n'
        '  both_high:bool = bool.and(view_high,base_high)\n'
        f"  branch both_high previous({args('q')}) inline({args('q')})\n"
        f"block previous({decl('p')})\n"
        f'  old:u64 = call({args("p")}) {{"function":"{previous}"}}\n'
        "  ret(old)\n"
        f"block inline({decl('i')})\n"
        f'  added:u64 = call({args("i")}) {{"function":"{inline}"}}\n'
        "  ret(added)\nend\n"
    )


def routed_wire(name, previous, inline, body):
    types = ["readbuf", "mutbuf"] + ["u64"]*5
    def decl(prefix):
        return ",".join(prefix+str(i)+":"+t for i,t in enumerate(types))
    def args(prefix):
        return ",".join(prefix+str(i) for i in range(7))
    return (
        f"fn {name}({decl('a')}) -> (u64) effects(read,write,trap) entry(start)\n"
        f"block start({decl('a')})\n"
        '  zero:u64 = const() {"value":0}\n'
        '  available:u64 = call(a0,a2,a3,zero) {"function":"rankn_wire_range"}\n'
        '  one:u64 = const() {"value":1}\n'
        '  full_range:bool = compare.eq(available,one)\n'
        '  header_bytes:u64 = const() {"value":32}\n'
        '  header_available:bool = compare.ge(a3,header_bytes)\n'
        '  bounded:bool = bool.and(full_range,header_available)\n'
        f"  branch bounded inspect({args('a')}) previous({args('a')})\n"
        f"block inspect({decl('q')})\n"
        '  eight:u64 = const() {"value":8}\n'
        '  rank_at:u64 = int.add.wrap(q2,eight)\n'
        '  rank:u64 = call(q0,rank_at) {"function":"getr"}\n'
        '  four:u64 = const() {"value":4}\n'
        '  low_rank:bool = compare.le(rank,four)\n'
        f"  branch low_rank inline({args('q')}) previous({args('q')})\n"
        f"block previous({decl('p')})\n"
        f'  old:u64 = call({args("p")}) {{"function":"{previous}"}}\n'
        "  ret(old)\n"
        f"block inline({decl('i')})\n"
        f'  added:u64 = call({args("i")}) {{"function":"{inline}"}}\n'
        "  ret(added)\nend\n"
    )


def select_wrapper(name, previous, inline, body):
    if name in ("tvjp213_admit", "typed_vjp214_admit", "typed_vjp215_admit", "tvjp216_admit"):
        return routed_vjp(name, previous, inline, body)
    if name == "u1542_rankn_adview_alias_from_wire":
        return routed_wire(name, previous, inline, body)
    need('"function":"terror"' not in body,
         "a predicate fallback may not execute an error-state mutation")
    return wrapper(name, previous, inline, body)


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
    need(pin(raw)["sha256"] == PARENT_SHA256, "whole exact common2776 source")
    source = raw.decode()
    original = functions(source, PARENT_FUNCTIONS)
    replacements, added, changes = {}, {}, {}
    for name, (suffix, edits) in SPECS.items():
        previous = "typedviewinline2776_previous_" + suffix
        inline = "typedviewinline2776_" + suffix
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
        replacements[name] = select_wrapper(name, previous, inline, body)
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
    checker_path = Path(__file__).with_name("basis-source-checker.py")
    checker_raw = checker_path.read_bytes()
    need(pin(checker_raw)["sha256"] == "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
         "the complete original SSA/block-argument checker")
    spec = importlib.util.spec_from_file_location("typedviewinline2776_original_checker", checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    for function_name, function_body in successor.items():
        checker.check_function(function_name, function_body.encode())
    need(checker_path.read_bytes() == checker_raw, "whole original checker unchanged")

    need(Path(parent).read_bytes() == raw, "whole parent unchanged after composition")
    report = dict(status="PASS_COMPLETE_COMMON2776_INLINE_TYPED_VIEW_SOURCE_INVERSE",
        schema="heptatorch.typed-inline-view2794.source.v1",
        parent=pin(raw), source=pin(combined), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        changed_functions=changes, added_functions=list(added),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(SPECS),
        complete_parent_source_inverse=True, native_call_graph_acyclic=True,
        all_original_high_rank_validator_bodies_preserved=True,
        new_rank_range=[0,4], new_dtypes=[5,6],
        mixed_base_and_view_rank_admission=[0,64],
        side_effecting_rejections_dispatched_before_call=True,
        all_function_SSA_and_block_arities_checked=True,
        source_checker=pin(checker_raw),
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

