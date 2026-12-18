#!/usr/bin/env python3
"""Compose bounded F32 three-matmul graphs from the exact admitted double parent.

The new path retains every intermediate Saved value until all branch gradients
have propagated, then releases the bounded graph when retain_graph is false.
The old four entry bodies remain complete under fresh names.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11117974, sha256="efe1f0747ae8223b0b98a2b7accd47dbc3d7654c1535300d4c64bbbca0087890")
PREFIX = "ranknf32triple_"
ALIASES = {
    "ranknmmad3128_input": PREFIX + "previous_input",
    "ranknmmad3128_backward": PREFIX + "previous_backward",
    "ranknf64suffix_preflight": PREFIX + "previous_preflight",
    "ranknf64prefix_contains": PREFIX + "previous_contains",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(value):
    raw = value.encode() if isinstance(value, str) else value
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input " + str(path))
    return raw


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def module(filename):
    spec = importlib.util.spec_from_file_location("triple_" + filename.replace(".", "_"), HERE / filename)
    result = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = result
    spec.loader.exec_module(result)
    return result


def derive(old):
    added, replaced, inverses = {}, {}, []

    def transform(original, target, edits=(), replacement=False):
        before = old[original]
        value = before
        changes = []
        sequence = [] if original == target else [("fn " + original + "(", "fn " + target + "(", 1)]
        sequence.extend(edits)
        for previous, current, count in sequence:
            need(previous != current and value.count(previous) == count and current not in value,
                 ("unambiguous whole-body edit", original, previous, count))
            value = value.replace(previous, current)
            changes.append(dict(before=previous, after=current, count=count))
        recovered = value
        for change in reversed(changes):
            need(recovered.count(change["after"]) == change["count"], "whole-body inverse count")
            recovered = recovered.replace(change["after"], change["before"])
        need(recovered == before, "entire original function recovered")
        if replacement:
            need(target in old and target not in replaced, "unique existing entry replacement")
            replaced[target] = value
        else:
            need(target not in old and target not in added, "unique new bounded function")
            added[target] = value
        inverses.append(dict(original=original, derived=target, original_identity=pin(before),
                             derived_identity=pin(value), edits=changes, complete_original_inverse=True))

    def call(before, after, count=1):
        return ('"function":"' + before + '"', '"function":"' + after + '"', count)

    for previous, current in ALIASES.items():
        transform(previous, current)
    for suffix in ("direct", "held"):
        transform("ranknf64double_inner_" + suffix, PREFIX + "inner_" + suffix,
                  [call("ranknf64prefix_previous_ranknmmad3128_input", ALIASES["ranknmmad3128_input"], 2)])
    transform("ranknf64double_inner_node", PREFIX + "inner_node", [
        call("ranknf64double_inner_direct", PREFIX + "inner_direct"),
        call("ranknf64double_inner_held", PREFIX + "inner_held"),
    ])
    old_return = '''  v14:u64 = const() {"value":1}
  v15:u64 = const() {"value":0}
  v16:u64 = select(v13,v14,v15)
  ret(v16)
block zero()
'''
    depth_guard = '''  branch v13 parents(dtype_s,v4) zero()
block parents(parents_s:mutbuf,parents_p:u64)
  depth_left_offset:u64 = const() {"value":48}
  depth_left_at:u64 = int.add.wrap(parents_p,depth_left_offset)
  depth_left:u64 = call(parents_s,depth_left_at) {"function":"getw"}
  depth_left_inner:u64 = call(parents_s,depth_left) {"function":"ranknf64double_inner"}
  depth_one:u64 = const() {"value":1}
  depth_left_yes:bool = compare.eq(depth_left_inner,depth_one)
  depth_right_offset:u64 = const() {"value":56}
  depth_right_at:u64 = int.add.wrap(parents_p,depth_right_offset)
  depth_right:u64 = call(parents_s,depth_right_at) {"function":"getw"}
  depth_right_inner:u64 = call(parents_s,depth_right) {"function":"ranknf64double_inner"}
  depth_right_yes:bool = compare.eq(depth_right_inner,depth_one)
  depth_any:bool = bool.or(depth_left_yes,depth_right_yes)
  depth_zero:u64 = const() {"value":0}
  depth_result:u64 = select(depth_any,depth_one,depth_zero)
  ret(depth_result)
block zero()
'''
    transform("ranknf64double_inner", PREFIX + "inner", [
        call("ranknf64double_inner_node", PREFIX + "inner_node"),
        ("  v9:bool = bool.or(v9_f64,f32_dtype_match)\n", "  v9:bool = compare.eq(v7,f32_dtype_zero)\n", 1),
        (old_return, depth_guard, 1),
    ])
    transform("ranknf64double_input_preflight", PREFIX + "input_preflight", [
        call("ranknf64double_inner", PREFIX + "inner"),
        call("ranknf64prefix_previous_ranknf64suffix_preflight", ALIASES["ranknf64suffix_preflight"]),
        call("ranknf64prefix_preflight", "ranknf64double_input_preflight"),
    ])
    single = old["ranknf64double_single_backward"]
    prefix_start = single.index("block prefix(")
    prefix_end = single.index("block one()\n", prefix_start)
    fallback = '''block prefix(prefix_s:mutbuf,prefix_node:u64,prefix_gradient:u64,prefix_retain:u64)
  triple_fallback_retain:u64 = const() {"value":1}
  triple_fallback:u64 = call(prefix_s,prefix_node,prefix_gradient,triple_fallback_retain) {"function":"ranknf64double_single_backward"}
  ret(triple_fallback)
'''
    transform("ranknf64double_single_backward", PREFIX + "single_backward", [
        call("ranknf64double_inner", PREFIX + "inner"),
        ('  v6:u64 = call(matmul_s,matmul_node,matmul_gradient,matmul_retain) {"function":"ranknf64prefix_previous_ranknmmad3128_backward"}\n',
         '  triple_inner_retain:u64 = const() {"value":1}\n  v6:u64 = call(matmul_s,matmul_node,matmul_gradient,triple_inner_retain) {"function":"' + ALIASES["ranknmmad3128_backward"] + '"}\n', 1),
        (single[prefix_start:prefix_end], fallback, 1),
    ])
    transform("ranknf64double_pair_backward", PREFIX + "pair_backward", [
        call("ranknf64double_single_backward", PREFIX + "single_backward", 3),
    ])
    transform("ranknf64double_outer_backward_body", PREFIX + "outer_backward_body", [
        call("ranknf64double_pair_backward", PREFIX + "pair_backward"),
        call("release_backward_saved_body", PREFIX + "release_3"),
    ])
    release_template = '''fn NAME(start_s:mutbuf,start_node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_node:u64)
  v1:u64 = call(start_s,start_node) {"function":"dptr"}
  v2:u64 = const() {"value":40}
  v3:u64 = int.add.wrap(v1,v2)
  v4:u64 = call(start_s,v3) {"function":"getw"}
  v5:u64 = const() {"value":0}
  v6:bool = compare.eq(v4,v5)
  branch v6 one() live(start_s,start_node,v1,v4)
block live(live_s:mutbuf,live_node:u64,live_p:u64,live_kind:u64)
  v7:u64 = const() {"value":328}
  v8:u64 = int.add.wrap(live_p,v7)
  v9:u64 = call(live_s,v8) {"function":"getw"}
  v10:u64 = const() {"value":0}
  v11:bool = compare.eq(v9,v10)
  branch v11 kind(live_s,live_node,live_p,live_kind) one()
block kind(kind_s:mutbuf,kind_node:u64,kind_p:u64,kind_kind:u64)
  v12:u64 = const() {"value":25}
  v13:bool = compare.eq(kind_kind,v12)
  branch v13 parents(kind_s,kind_node,kind_p) prefix(kind_s,kind_node)
block parents(parents_s:mutbuf,parents_node:u64,parents_p:u64)
  v14:u64 = const() {"value":48}
  v15:u64 = int.add.wrap(parents_p,v14)
  v16:u64 = call(parents_s,v15) {"function":"getw"}
  v17:u64 = const() {"value":56}
  v18:u64 = int.add.wrap(parents_p,v17)
  v19:u64 = call(parents_s,v18) {"function":"getw"}
  v20:u64 = call(parents_s,v16) {"function":"PREVIOUS"}
  v21:u64 = const() {"value":1}
  v22:bool = compare.eq(v20,v21)
  branch v22 right(parents_s,parents_node,v19) zero()
block right(right_s:mutbuf,right_node:u64,right_parent:u64)
  v23:u64 = call(right_s,right_parent) {"function":"PREVIOUS"}
  v24:u64 = const() {"value":1}
  v25:bool = compare.eq(v23,v24)
  branch v25 release(right_s,right_node) zero()
block release(release_s:mutbuf,release_node:u64)
  v26:u64 = call(release_s,release_node) {"function":"release_backward_saved_body"}
  ret(v26)
block prefix(prefix_s:mutbuf,prefix_node:u64)
  v27:u64 = call(prefix_s,prefix_node) {"function":"ranknf64prefix_release"}
  ret(v27)
block one()
  v28:u64 = const() {"value":1}
  ret(v28)
block zero()
  v29:u64 = const() {"value":0}
  ret(v29)
end
'''
    for depth in (1, 2, 3):
        name = PREFIX + "release_" + str(depth)
        previous = "ranknf64prefix_release" if depth == 1 else PREFIX + "release_" + str(depth - 1)
        need(name not in old and name not in added, "new bounded release name")
        added[name] = release_template.replace("NAME", name).replace("PREVIOUS", previous)
    transform("ranknmmad3128_input", "ranknmmad3128_input", [
        call("ranknf64double_previous_ranknmmad3128_input", ALIASES["ranknmmad3128_input"]),
        call("ranknf64double_inner", PREFIX + "inner"),
    ], replacement=True)
    transform("ranknmmad3128_backward", "ranknmmad3128_backward", [
        call("ranknf64double_inner", PREFIX + "inner", 2),
        call("ranknf64double_outer_backward_body", PREFIX + "outer_backward_body"),
        call("ranknf64double_previous_ranknmmad3128_backward", ALIASES["ranknmmad3128_backward"]),
    ], replacement=True)
    transform("ranknf64suffix_preflight", "ranknf64suffix_preflight", [
        call("ranknf64double_input_preflight", PREFIX + "input_preflight", 2),
    ], replacement=True)
    transform("ranknf64prefix_contains", "ranknf64prefix_contains", [
        call("ranknf64double_previous_ranknf64prefix_contains", ALIASES["ranknf64prefix_contains"]),
        call("ranknf64double_inner", PREFIX + "inner", 2),
    ], replacement=True)
    need(len(added) == 15 and set(replaced) == set(ALIASES), "bounded15 additions and4 entries")
    return added, replaced, inverses


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated checked source composition")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C, S, K = (module(n) for n in ("basis-call-checker.py", "basis-source-checker.py", "basis-ssa-slot-checker.py"))
    lock_raw = read(HERE / "source-index.json")
    lock = json.loads(lock_raw)
    need({p.name for p in HERE.iterdir()} == set(lock["files"]) | {"source-index.json"}, "entire source package")
    for name, identity in lock["files"].items():
        value = read(HERE / name)
        need(pin(value) == identity, "whole package input " + name)
        if name.endswith(".py"):
            ast.parse(value)
    raw = read(args.parent)
    need(pin(raw) == PARENT and PREFIX.encode() not in raw, "entire exact double3395 parent")
    old = C.functions(raw.decode())
    need(len(old) == 3395, "complete3395 original functions")
    basis = json.loads(read(HERE / "basis-functions.json"))
    for name, value in basis.items():
        need(old[name] == value["body"] and pin(old[name]) == value["identity"], "whole original body " + name)
    added, replaced, inverses = derive(old)
    current = dict(old)
    current.update(replaced)
    current.update(added)
    source = raw.decode()
    for name, body in replaced.items():
        need(source.count(old[name]) == 1, "unique complete original entry")
        source = source.replace(old[name], body, 1)
    for body in added.values():
        source += body
    recovered = source
    for body in reversed(list(added.values())):
        need(recovered.endswith(body), "entire added suffix inverse")
        recovered = recovered[:-len(body)]
    for name, body in replaced.items():
        need(recovered.count(body) == 1, "unique entry inverse")
        recovered = recovered.replace(body, old[name], 1)
    need(recovered.encode() == raw and C.functions(source) == current and len(current) == 3410,
         "entire original parent inverse and exact emitted function census")
    need(all(current[n] == old[n] for n in set(old) - set(replaced)), "all3391 other original functions unchanged")
    slots = {}
    for name, body in current.items():
        S.check_function(name, body.encode())
        slots[name] = K.highest_slot(body.encode())
        need(slots[name] <= 2047, "original SSA slot limit")
    external = C.check_calls(old, current)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "aggregate.hepta").open("xb") as stream:
        stream.write(source.encode())
    delta = "".join([*replaced.values(), *added.values()])
    with (args.output / "complete-delta.hepta").open("x") as stream:
        stream.write(delta)
    inverse = dict(schema="heptatorch.f32-triple3410.whole-parent-inverse.v1", parent=PARENT,
                   source=pin(source), changed=replaced, added=added,
                   whole_original_entries={n: old[n] for n in replaced}, clone_inverses=inverses,
                   whole_parent_inverse=True)
    save(args.output / "whole-parent-inverse.json", inverse)
    need(read(args.parent) == raw and read(HERE / "source-index.json") == lock_raw and
         all(pin(read(HERE / n)) == p for n, p in lock["files"].items()), "all complete inputs unchanged")
    result = dict(schema="heptatorch.f32-triple3410.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=PARENT, source=pin(source), functions=3410, added=list(added), changed=list(replaced),
                  source_index=pin(lock_raw), source_inputs=lock, whole_delta=pin(delta),
                  whole_parent_inverse=pin(read(args.output / "whole-parent-inverse.json")),
                  complete_parent_inverse=True, all3391_other_function_bodies_unchanged=True,
                  all3410_function_SSA_checked=True, original_native_highest_SSA_slot_limit=2047,
                  actual_source_highest_SSA_slot=max(slots.values()), whole_call_arities_and_DAG_checked=True,
                  external_calls=external, original_four_entry_bodies_retained_under_aliases=True,
                  new_domain=dict(dtype=0, rank_min=5, rank_max=64, maximum_matmul_depth=3),
                  inner_saved_retained_until_all_branches_propagate=True,
                  bounded_idempotent_release_after_success=True, existing_F32_math_bodies_unchanged=True,
                  no_expected_tensor_words_embedded=True, all_inputs_unchanged=True,
                  native_built=False, native_executed=False, numerically_qualified=False,
                  full_pytorch_rewrite_complete=False)
    save(args.output / "source-admission.json", result)
    print(json.dumps({k: result[k] for k in ("status", "source", "functions", "added", "changed")}), flush=True)


if __name__ == "__main__":
    main()
