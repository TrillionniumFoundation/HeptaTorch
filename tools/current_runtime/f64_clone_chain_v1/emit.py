#!/usr/bin/env python3
"""Emit native F64 clone-only chain admission and identity VJP on exact2725.

All tensor reads, allocations, copies, graph/gradient references and Version
changes execute in the emitted HIA. Python emits and checks source only.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = dict(bytes=8974063, sha256="e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538")
PREFIX = "f64clonechain_"
WRAPPED = ("clone", "native_memory_format_clone", "command_argument",
           "f64clone_copy_valid", "f64clone_root_backward")
DSL = "tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_IDENTITY = dict(bytes=37691, sha256="67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1")
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "entire native function census")
    return result


def generate(parent, repository):
    need(identity(parent) == PARENT, "complete exact strict2725 parent")
    old = functions(parent)
    need(len(old) == 2725 and PREFIX.encode() not in parent,
         "whole parent and unused chain namespace")
    path = Path(repository).resolve(strict=True) / DSL
    raw_dsl = path.read_bytes()
    need(identity(raw_dsl) == DSL_IDENTITY, "entire fixed native emitter")
    spec = importlib.util.spec_from_file_location("f64clonechain_original_HIA_DSL", path)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    emitted, replacements, derivations = {}, {}, []

    def add(f, public=None):
        raw = f.done().encode()
        if public is None:
            need(f.name not in emitted, "one explicit new helper")
            emitted[f.name] = raw
        else:
            need(public in WRAPPED and public not in replacements, "one declared replacement")
            replacements[public] = raw.replace(("fn " + f.name + "(").encode(),
                                               ("fn " + public + "(").encode(), 1)

    def changes(name, edits, new_name=None):
        before = old[name]
        after = before.decode()
        steps = []
        for left, right, count in edits:
            need(left != right and after.count(left) == count and right not in after,
                 "exact complete body derivation: " + name)
            after = after.replace(left, right)
            steps.append(dict(before=left, after=right, occurrences=count))
        inverse = after
        for step in reversed(steps):
            need(inverse.count(step["after"]) == step["occurrences"], "complete inverse edit count")
            inverse = inverse.replace(step["after"], step["before"])
        need(inverse.encode() == before, "every original complete body byte restored")
        derivations.append(dict(original_function=name, derived_function=new_name or name,
            original=identity(before), derived=identity(after), edits=steps,
            complete_original_body_inverse=True))
        if new_name is None:
            replacements[name] = after.encode()
        else:
            emitted[new_name] = after.encode()

    def result(f, name, value):
        f.block(name, [])
        f.ret(f.const(value))

    def error(f, name, status):
        s, = f.block(name, A("s"))
        f.ret(f.call("terror", s, f.const(status)))

    # One link keeps every complete geometry/binding/reserved-word predicate.
    # The parent geometry is checked here; the full chain below independently
    # checks every parent link and finishes at the original direct-leaf validator.
    changes("f64clone_copy_valid", [
        ("fn f64clone_copy_valid(", "fn " + PREFIX + "link_valid(", 1),
        ('  v263:u64 = call(parent_s,parent_parent) {"function":"f64clone_leaf_valid"}\n',
         '  v263:u64 = call(parent_s,parent_parent) {"function":"f64ad_geometry"}\n', 1),
    ], PREFIX + "link_valid")

    # Return the actual terminal direct leaf, or zero. Every admitted edge
    # retains the strict parent < child predicate from the complete link body,
    # so the iterative walk terminates without recursion or a new depth limit.
    f = F("chain_leaf", A("s", "node")); s, node = f.start
    f.jump("loop", [s, node])
    s, node = f.block("loop", A("s", "node"))
    good = f.own("link_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "parent", [s, node], "no", [])
    s, node = f.block("parent", A("s", "node"))
    p = f.call("dptr", s, node); parent_node = f.load(s, p, 48)
    direct = f.call("f64clone_leaf_valid", s, parent_node)
    f.branch(f.op("compare.eq", direct, f.const(1)), "leaf", [parent_node], "loop", [s, parent_node])
    parent_node, = f.block("leaf", A("parent")); f.ret(parent_node)
    result(f, "no", 0); add(f)

    f = F("parent_valid", A("s", "node")); s, node = f.start
    direct = f.call("f64clone_leaf_valid", s, node)
    f.branch(f.op("compare.eq", direct, f.const(1)), "yes", [], "chain", [s, node])
    s, node = f.block("chain", A("s", "node"))
    leaf = f.own("chain_leaf", s, node)
    f.ret(f.choose(f.op("compare.ne", leaf, f.const(0)), f.const(1), f.const(0)))
    result(f, "yes", 1); add(f)

    # These complete existing bodies retain all old lookup/error/format paths.
    # In command_argument the extra call remains inside the already qualified
    # F64 + opcode18 + original argument-mask CFG branch.
    for name in ("clone", "native_memory_format_clone", "command_argument"):
        changes(name, [
            ('{"function":"f64clone_leaf_valid"}',
             '{"function":"' + PREFIX + 'parent_valid"}', 1),
        ])

    f = F("wrap_copy_valid", A("s", "node")); s, node = f.start
    leaf = f.own("chain_leaf", s, node)
    f.ret(f.choose(f.op("compare.ne", leaf, f.const(0)), f.const(1), f.const(0)))
    add(f, "f64clone_copy_valid")

    f = F("wrap_root_backward", A("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    # Preserve the entire already observed one-edge implementation. The new
    # algorithm is selected only when that original validator refuses the root.
    direct = f.call(PREFIX + "previous_f64clone_copy_valid", s, node)
    f.branch(f.op("compare.eq", direct, f.const(1)), "previous", [s, node, seed, retain],
             "chain", [s, node, seed, retain])
    s, node, seed, retain = f.block("previous", A("s", "node", "seed", "retain"))
    f.ret(f.call(PREFIX + "previous_f64clone_root_backward", s, node, seed, retain))
    s, node, seed, retain = f.block("chain", A("s", "node", "seed", "retain"))
    leaf = f.own("chain_leaf", s, node)
    f.branch(f.op("compare.ne", leaf, f.const(0)), "seed_kind", [s, node, seed, leaf], "unsupported", [s])
    s, node, seed, leaf = f.block("seed_kind", A("s", "node", "seed", "leaf"))
    f.branch(f.op("compare.eq", seed, f.const(0)), "implicit", [s, node, seed, leaf],
             "explicit", [s, node, seed, leaf])
    s, node, seed, leaf = f.block("implicit", A("s", "node", "seed", "leaf"))
    p = f.call("dptr", s, node)
    f.branch(f.op("compare.eq", f.load(s, p, 8), f.const(1)), "allocate", [s, node, seed, leaf], "shape", [s])
    s, node, seed, leaf = f.block("explicit", A("s", "node", "seed", "leaf"))
    valid = f.call("valid", s, seed)
    f.branch(f.op("compare.ne", valid, f.const(0)), "seed_shape", [s, node, seed, leaf], "zero", [])
    s, node, seed, leaf = f.block("seed_shape", A("s", "node", "seed", "leaf"))
    dtype = f.op("compare.eq", f.call("tensor_dtype", s, seed), f.const(4))
    shape = f.op("compare.eq", f.call("gradient_shape_matches", s, node, seed), f.const(1))
    f.branch(f.op("bool.and", dtype, shape), "allocate", [s, node, seed, leaf], "shape", [s])
    s, node, seed, leaf = f.block("allocate", A("s", "node", "seed", "leaf"))
    gradient = f.call("f64clone_gradient_copy", s, leaf, seed, f.const(1))
    f.branch(f.op("compare.ne", gradient, f.const(0)), "loop", [s, node, seed, leaf, gradient], "zero", [])
    s, node, seed, leaf, gradient = f.block("loop", A("s", "node", "seed", "leaf", "gradient"))
    row = f.call("retained_row", s, node)
    f.branch(f.op("compare.ne", row, f.const(0)), "flag", [s, node, seed, leaf, gradient, row], "broken", [s])
    s, node, seed, leaf, gradient, row = f.block("flag", A("s", "node", "seed", "leaf", "gradient", "row"))
    flag = f.call("so_uget", s, f.at(row, 56))
    f.branch(f.op("compare.eq", flag, f.const(1)), "retained_copy", [s, node, seed, leaf, gradient],
             "next", [s, node, seed, leaf, gradient])
    s, node, seed, leaf, gradient = f.block("retained_copy", A("s", "node", "seed", "leaf", "gradient"))
    rg = f.call("f64clone_gradient_copy", s, node, seed, f.const(2))
    f.branch(f.op("compare.ne", rg, f.const(0)), "retained_assign", [s, node, seed, leaf, gradient, rg], "zero", [])
    s, node, seed, leaf, gradient, rg = f.block("retained_assign", A("s", "node", "seed", "leaf", "gradient", "rg"))
    done = f.call("f64ad_accumulate", s, node, rg)
    f.branch(f.op("compare.eq", done, f.const(1)), "next", [s, node, seed, leaf, gradient], "zero", [])
    s, node, seed, leaf, gradient = f.block("next", A("s", "node", "seed", "leaf", "gradient"))
    p = f.call("dptr", s, node); parent_node = f.load(s, p, 48)
    f.branch(f.op("compare.eq", parent_node, leaf), "accumulate_leaf", [s, leaf, gradient],
             "loop", [s, parent_node, seed, leaf, gradient])
    s, leaf, gradient = f.block("accumulate_leaf", A("s", "leaf", "gradient"))
    f.ret(f.call("f64ad_accumulate", s, leaf, gradient))
    result(f, "zero", 0); error(f, "unsupported", 7); error(f, "shape", 2); error(f, "broken", 9)
    add(f, "f64clone_root_backward")

    need(set(replacements) == set(WRAPPED), "all five complete declared replacements")
    for name in WRAPPED:
        alias = PREFIX + "previous_" + name
        emitted[alias] = old[name].replace(("fn " + name + "(").encode(), ("fn " + alias + "(").encode(), 1)
    need(set(emitted).isdisjoint(old), "all eight additions are new")
    source = parent
    for name in WRAPPED:
        need(source.count(old[name]) == 1, "one complete native replacement")
        source = source.replace(old[name], replacements[name], 1)
    suffix = b"".join(emitted.values())
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias = PREFIX + "previous_" + name
        recovered = emitted[alias].replace(("fn " + alias + "(").encode(), ("fn " + name + "(").encode(), 1)
        need(recovered == old[name] and restored.count(replacements[name]) == 1, "entire original fallback and inverse site")
        restored = restored.replace(replacements[name], recovered, 1)
    need(restored == parent, "complete exact2725 parent inverse")
    new = functions(source)
    need(len(new) == 2733 and set(new) == set(old) | set(emitted), "whole2733 native population")
    need(all(new[name] == body for name, body in old.items() if name not in WRAPPED),
         "all2720 untouched original functions remain byte identical")
    need(path.read_bytes() == raw_dsl, "entire DSL unchanged after emission")
    kernels = b"".join(replacements[name] for name in WRAPPED) + suffix
    report = dict(schema="heptatorch.f64-clone-chain.emission.v1",
        status="PASS_COMPLETE_SOURCE_EMISSION_AND_PARENT_INVERSE", parent=PARENT,
        source=identity(source), kernels=identity(kernels), functions=2733,
        added_functions=list(emitted), changed_functions=list(WRAPPED),
        original_dsl=dict(path=DSL, **identity(raw_dsl)), complete_body_derivations=derivations,
        complete_parent_inverse=True, complete_previous_aliases=True,
        original_single_clone_backward_delegated_completely=True,
        no_new_wire_opcodes=True, no_new_descriptor_fields=True,
        clone_only_edges_to_original_direct_leaf=True, first_order_only=True,
        dtype_id=4, ranks=list(range(5)), maximum_leaf_elements=256,
        strict_decreasing_parent_index_preserved=True, original_seed_and_arithmetic_bodies_unchanged=True,
        native_executed=False, Torch_executed=False, numerical_qualification=False,
        full_pytorch_rewrite_complete=False)
    return source, kernels, report
