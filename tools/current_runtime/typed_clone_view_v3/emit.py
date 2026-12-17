#!/usr/bin/env python3
"""Emit HIA direct typed leaf-view to retained-clone support from exact parent2732.

This is recovery-v3 authored after executor loss. It does not claim byte identity
with the unpublished v1/v2 emitters or any old numerical qualification.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_BYTES = 9043306
PARENT_SHA256 = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
PARENT_FUNCTIONS = 2732
PREFIX = "typedview2732_"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
WRAPPERS = {
    "typedclone2696_source_valid": "source_valid",
    "typedclone2696_backward": "backward",
    "u1542_rankn_adview_view_valid": "view_dispatch",
    "rankn_descriptor_valid": "descriptor_dispatch",
    "u1542_rankn_adview_or_original_descriptor_valid": "release_descriptor_dispatch",
    "private_tensor": "private_dispatch",
    "clonelifetime2667_gc_tensor_row_release": "collector_dispatch",
    "stridedretain60025_target_valid": "retained_target_dispatch",
}
DSL_PIN = dict(bytes=50301, sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77")
INCOMING_PIN = dict(bytes=3870, sha256="126e910ba8800254bdab613497d744458e8659fe92841c46ddfa59d681af3be4")

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary source input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in keys) and len(raw) == before.st_size,
         "stable complete source input")
    return raw

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "all unique whole functions")
    return bodies

def generate(raw):
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "whole exact parent2732")
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS and PREFIX.encode() not in raw, "fresh exact parent function set")
    inputs = {}
    def capture(name, pin):
        body = read(HERE / name)
        need(identity(body) == pin, "whole fixed emission source " + name)
        inputs[name] = pin
        return body
    dsl_raw = capture("basis-hia-dsl.py", DSL_PIN)
    incoming = capture("basis-incoming-valid.hepta", INCOMING_PIN)
    original_incoming = before["clonemix2670_previous_stridedchain2414_incoming_valid"]
    canonical = original_incoming.replace(
        b"fn clonemix2670_previous_stridedchain2414_incoming_valid(",
        b"fn stridedchain2414_incoming_valid(", 1)
    need(canonical == incoming, "whole existing incoming census equals original complete3870")
    spec = importlib.util.spec_from_file_location("typed_view2743_fixed_hia_dsl", HERE / "basis-hia-dsl.py")
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    emitted, derivations = [], []

    def add(f):
        emitted.append(f.done().encode())

    def alias(name):
        return PREFIX + "previous_" + name

    f = dsl.Function("view_valid", dsl.args("s", "node"))
    s, node = f.start
    valid = f.own("view_structure", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "bounds", [s, node], "zero", [])
    s, node = f.block("bounds", dsl.args("s", "node"))
    ptr = f.call("dptr", s, node)
    count = f.load(s, ptr, 8)
    base = f.load(s, ptr, 640)
    bounded = f.op("compare.le", count, f.const(4096))
    present = f.op("compare.gt", base, f.const(0))
    older = f.op("compare.lt", base, node)
    selected = f.op("bool.and", bounded, f.op("bool.and", present, older))
    f.branch(selected, "leaf", [s, node, base], "zero", [])
    s, node, base = f.block("leaf", dsl.args("s", "node", "base"))
    leaf = f.call("typedclone2696_leaf_valid", s, base)
    f.branch(f.op("compare.eq", leaf, f.const(1)), "incoming", [s, node], "zero", [])
    s, node = f.block("incoming", dsl.args("s", "node"))
    f.ret(f.call("clonemix2670_previous_stridedchain2414_incoming_valid", s, node))
    dsl.result(f, "zero", 0)
    add(f)

    for suffix, old in (
        ("view_dispatch", "u1542_rankn_adview_view_valid"),
        ("descriptor_dispatch", "rankn_descriptor_valid"),
        ("release_descriptor_dispatch", "u1542_rankn_adview_or_original_descriptor_valid"),
    ):
        f = dsl.Function(suffix, dsl.args("s", "node"))
        s, node = f.start
        valid = f.own("view_valid", s, node)
        f.branch(f.op("compare.eq", valid, f.const(1)), "one", [], "previous", [s, node])
        s, node = f.block("previous", dsl.args("s", "node"))
        f.ret(f.call(alias(old), s, node))
        dsl.result(f, "one", 1)
        add(f)

    f = dsl.Function("private_dispatch", dsl.args("s", "node", "generation"))
    s, node, generation = f.start
    pointer = f.call("rankn_previous_private_tensor", s, node, generation)
    f.branch(f.op("compare.ne", pointer, f.const(0)), "view",
             [s, node, generation, pointer], "previous", [s, node, generation])
    s, node, generation, pointer = f.block("view", dsl.args("s", "node", "generation", "pointer"))
    valid = f.own("view_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "accepted", [pointer], "previous", [s, node, generation])
    pointer, = f.block("accepted", dsl.args("pointer"))
    f.ret(pointer)
    s, node, generation = f.block("previous", dsl.args("s", "node", "generation"))
    f.ret(f.call(alias("private_tensor"), s, node, generation))
    add(f)

    f = dsl.Function("collector_dispatch", dsl.args("s", "node"))
    s, node = f.start
    selected = f.own("view_selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "private", [s, node], "previous", [s, node])
    s, node = f.block("private", dsl.args("s", "node"))
    ptr = f.call("dptr", s, node)
    public = f.load(s, ptr, 200)
    incoming_count = f.load(s, ptr, 208)
    private = f.op("compare.eq", public, f.const(0))
    held = f.op("compare.gt", incoming_count, f.const(0))
    f.branch(f.op("bool.and", private, held), "validate", [s, node], "previous", [s, node])
    s, node = f.block("validate", dsl.args("s", "node"))
    valid = f.own("view_valid", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "one", [], "corrupt", [s])
    s, node = f.block("previous", dsl.args("s", "node"))
    f.ret(f.call(alias("clonelifetime2667_gc_tensor_row_release"), s, node))
    dsl.result(f, "one", 1)
    dsl.error(f, "corrupt", 9)
    add(f)

    f = dsl.Function("retained_target_dispatch", dsl.args("s", "node"))
    s, node = f.start
    selected = f.own("view_selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "zero", [], "previous", [s, node])
    s, node = f.block("previous", dsl.args("s", "node"))
    f.ret(f.call(alias("stridedretain60025_target_valid"), s, node))
    dsl.result(f, "zero", 0)
    add(f)

    def derive(name, suffix, edits):
        original = before[name]
        current = original
        changes = [(("fn " + name + "(").encode(), ("fn " + PREFIX + suffix + "(").encode()), *edits]
        recorded = []
        for old, new in changes:
            need(old and new and old != new and old in current and new not in current,
                 ("unambiguous complete source edit", name, old))
            count = current.count(old)
            current = current.replace(old, new)
            recorded.append(dict(before=old.decode(), after=new.decode(), count=count))
        recovered = current
        for edit in reversed(recorded):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(recovered.count(new) == edit["count"], "whole counted source inverse")
            recovered = recovered.replace(new, old)
        need(recovered == original, "complete original function recovered")
        emitted.append(current)
        derivations.append(dict(original_name=name, emitted_name=PREFIX + suffix,
                                original=identity(original), emitted=identity(current),
                                edits=recorded, complete_original_inverse=True))

    derive("typedclone2696_clone_selected", "view_selected", [
        (b'  v16:u64 = const() {"value":17}\n', b'  v16:u64 = const() {"value":44}\n'),
    ])
    derive("u1542_rankn_adview_view_valid", "view_structure", [
        (b'  av44:u64 = bit.or(av40,av43)\n', b'  av44:u64 = bit.or(av40,av8)\n'),
        (b'  av310:u64 = call(av265,av266) {"function":"tversion"}\n'
         b'  av311:bool = compare.le(av309,av310)\n',
         b'  av311:bool = call(av265,av266,av309) {"function":"rankn_readonly_version_at_least"}\n'),
        (b'{"function":"u1542_rankn_adview_base_valid"}',
         b'{"function":"typedclone2696_leaf_valid"}'),
    ])
    derive("typedclone2696_source_valid", "source_valid", [
        (b'  branch v6 parent(copy_s,copy_node) zero()\n',
         b'  branch v6 parent(copy_s,copy_node) direct_view(copy_s,copy_node)\n'),
        (b'block one()\n',
         b'block direct_view(view_s:mutbuf,view_node:u64)\n'
         b'  view_validated:u64 = call(view_s,view_node) {"function":"typedview2732_view_valid"}\n'
         b'  view_one:u64 = const() {"value":1}\n'
         b'  view_ok:bool = compare.eq(view_validated,view_one)\n'
         b'  branch view_ok one() zero()\n'
         b'block one()\n'),
    ])
    derive("typedclone2696_backward", "backward", [
        (b'  branch v28 capture(next_clone_s,next_clone_node,next_clone_seed,next_clone_floor) corrupt(next_clone_s)\n',
         b'  branch v28 capture(next_clone_s,next_clone_node,next_clone_seed,next_clone_floor) direct_view(next_clone_s,next_clone_node,next_clone_seed,next_clone_floor)\n'),
        (b'block contribution(contribution_s:mutbuf,contribution_leaf:u64,contribution_seed:u64,contribution_floor:u64)\n',
         b'block direct_view(view_s:mutbuf,view_node:u64,view_seed:u64,view_floor:u64)\n'
         b'  view_validated:u64 = call(view_s,view_node) {"function":"typedview2732_view_valid"}\n'
         b'  view_one:u64 = const() {"value":1}\n'
         b'  view_ok:bool = compare.eq(view_validated,view_one)\n'
         b'  branch view_ok view_backward(view_s,view_node,view_seed,view_floor) corrupt(view_s)\n'
         b'block view_backward(vjp_s:mutbuf,vjp_node:u64,vjp_seed:u64,vjp_floor:u64)\n'
         b'  view_result:u64 = call(vjp_s,vjp_node,vjp_seed) {"function":"typed_autograd217_backward"}\n'
         b'  view_success:u64 = const() {"value":1}\n'
         b'  view_done:bool = compare.eq(view_result,view_success)\n'
         b'  branch view_done finish(vjp_s,vjp_floor) zero()\n'
         b'block contribution(contribution_s:mutbuf,contribution_leaf:u64,contribution_seed:u64,contribution_floor:u64)\n'),
    ])
    kernels = b"".join(emitted)
    authored = functions(kernels)
    need(len(authored) == 11 and b"".join(authored.values()) == kernels, "all eleven whole authored functions")
    need(not (set(authored) & set(before)), "all authored function names are fresh")
    need(all(PREFIX + value in authored for value in WRAPPERS.values()), "all eight wrapper implementations")
    need(all(m[1].decode() in set(before) | set(authored) |
             {alias(name) for name in WRAPPERS}
             for body in authored.values() for m in CALL.finditer(body)), "all direct calls bind")
    need(read(HERE / "basis-hia-dsl.py") == dsl_raw and
         read(HERE / "basis-incoming-valid.hepta") == incoming, "all emission bases unchanged")
    report = dict(
        schema="heptatorch.typed-clone-of-view2743.emission.recovery-v3",
        status="PASS_TYPED_CLONE_OF_VIEW_SOURCE_EMISSION_ONLY",
        parent=identity(raw), parent_functions=PARENT_FUNCTIONS, successor_functions=2743,
        kernels=identity(kernels), emitted_functions=list(authored), wrappers=WRAPPERS,
        derivations=derivations, complete_original_inverses=True,
        normal_API_only=True, dtype_ids=[5, 6], rank_min=5, rank_max=64,
        leaf_element_limit=256, view_element_limit=4096,
        direct_contiguous_leaf_to_view_to_clone=True, clone_chain=True,
        retained_clone_gradient=True, retained_view_gradient=False, view_of_clone=False,
        whole_existing_typed_view_VJP_used=True, whole_existing_incoming_census_used=True,
        new_descriptor_fields=False, new_opcodes=False, native_executed=False,
        runtime_qualified=False, numerical_qualifications_transferred=False,
        full_pytorch_rewrite_complete=False, source_bases=inputs,
    )
    return kernels, report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = read(args.parent)
    kernels, report = generate(raw)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "kernels.hepta").write_bytes(kernels)
    (args.output / "emission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.parent) == raw, "whole parent unchanged after emission")
    print(json.dumps(dict(status=report["status"], kernels=report["kernels"],
                          functions=len(report["emitted_functions"])), sort_keys=True))

if __name__ == "__main__":
    main()
