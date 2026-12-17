#!/usr/bin/env python3
"""Native low-rank F16/BF16 direct-leaf backward and gradient assignment.

All tensor values, Saved checks, gradients and ownership execute in HIA.
Python only composes exact native source and proves the complete old inverse.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = dict(bytes=9197173, sha256="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd")
PARENT_FUNCTIONS = 2805
PREFIX = "halfleafad_"
WRAPPED = ("backward_execute", "gradient_assign", "half_dtype_audit", "f64ad_global_dtype_audit")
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
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "whole unique function census")
    return result

def generate(parent, repository):
    need(identity(parent) == PARENT, "entire exact actual F64 AD2805 parent")
    old = functions(parent)
    need(len(old) == PARENT_FUNCTIONS and PREFIX.encode() not in parent, "parent census and fresh namespace")
    dsl_path = Path(repository).resolve(strict=True) / DSL
    dsl_raw = dsl_path.read_bytes()
    need(identity(dsl_raw) == DSL_IDENTITY, "whole fixed original native DSL")
    spec = importlib.util.spec_from_file_location("halfleafad_original_native_DSL", dsl_path)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    added, replacements, derivations = {}, {}, []

    def add(f, public=None):
        body = f.done().encode()
        if public is None:
            need(f.name not in old and f.name not in added, "fresh complete helper")
            added[f.name] = body
        else:
            need(public in WRAPPED and public not in replacements, "declared native wrapper")
            replacements[public] = body.replace(("fn " + f.name + "(").encode(),
                                                ("fn " + public + "(").encode(), 1)

    def derive(name, new_name, changes):
        original = old[name].decode()
        body = original
        steps = []
        if new_name != name:
            changes = [("fn " + name + "(", "fn " + new_name + "(", 1)] + list(changes)
        for before, after, count in changes:
            need(before != after and body.count(before) == count and after not in body,
                 "one exact body edit " + name)
            body = body.replace(before, after)
            steps.append(dict(before=before, after=after, occurrences=count))
        restored = body
        for step in reversed(steps):
            need(restored.count(step["after"]) == step["occurrences"], "whole inverse occurrence")
            restored = restored.replace(step["after"], step["before"])
        need(restored == original, "entire original function inverse " + name)
        row = dict(original_name=name, emitted_name=new_name, original=identity(original),
                   emitted=identity(body), edits=steps, complete_original_inverse=True)
        derivations.append(row)
        if new_name == name:
            need(name in WRAPPED and name not in replacements, "one exact public replacement")
            replacements[name] = body.encode()
        else:
            need(new_name not in old and new_name not in added, "one exact private derivation")
            added[new_name] = body.encode()

    def all_of(f, checks):
        result = checks[0]
        for check in checks[1:]:
            result = f.op("bool.and", result, check)
        return result

    def any_of(f, checks):
        result = checks[0]
        for check in checks[1:]:
            result = f.op("bool.or", result, check)
        return result

    def result(f, label, value):
        f.block(label, [])
        f.ret(f.const(value))

    def error(f, label, status):
        s, = f.block(label, A("s"))
        f.ret(f.call("terror", s, f.const(status)))

    # Whole descriptor, Storage, Version and binding predicates are retained.
    derive("f64ad_geometry", PREFIX + "geometry", [
        ('  v11:u64 = const() {"value":4}\n  v12:bool = compare.eq(v8,v11)\n',
         '  halfleafad_f16:u64 = const() {"value":5}\n'
         '  halfleafad_bf16:u64 = const() {"value":6}\n'
         '  halfleafad_is_f16:bool = compare.eq(v8,halfleafad_f16)\n'
         '  halfleafad_is_bf16:bool = compare.eq(v8,halfleafad_bf16)\n'
         '  v12:bool = bool.or(halfleafad_is_f16,halfleafad_is_bf16)\n', 1)])
    derive("f64clone_previous_f64ad_node_valid", PREFIX + "node_structure", [
        ('{"function":"f64ad_geometry"}', '{"function":"' + PREFIX + 'geometry"}', 2)])
    derive("f64clone_leaf_valid", PREFIX + "leaf_valid", [
        ('{"function":"f64clone_previous_f64ad_node_valid"}',
         '{"function":"' + PREFIX + 'node_structure"}', 1)])

    # The complete existing assignment retains validity, shape, cycle checks,
    # incarnation binding, retain and unbind. Only its dtype predicate differs.
    derive("f64ad_assign", PREFIX + "assign", [
        ('  v62:u64 = const() {"value":4}\n  v63:bool = compare.ne(v61,v62)\n',
         '  halfleafad_f16:u64 = const() {"value":5}\n'
         '  halfleafad_bf16:u64 = const() {"value":6}\n'
         '  halfleafad_not_f16:bool = compare.ne(v61,halfleafad_f16)\n'
         '  halfleafad_not_bf16:bool = compare.ne(v61,halfleafad_bf16)\n'
         '  v63:bool = bool.and(halfleafad_not_f16,halfleafad_not_bf16)\n', 1)])

    # Whole copy logic retains dense target strides, contiguous hole gradients,
    # separate Storage/Version and the existing Version policy.
    derive("f64clone_gradient_copy", PREFIX + "gradient_copy", [
        ('  v7:u64 = const() {"value":4}\n',
         '  v7:u64 = call(start_s,start_target) {"function":"tensor_dtype"}\n', 1),
        ('  v44:u64 = const() {"value":4607182418800017408}\n',
         '  halfleafad_dtype:u64 = call(one_s,one_target) {"function":"tensor_dtype"}\n'
         '  halfleafad_f16:u64 = const() {"value":5}\n'
         '  halfleafad_is_f16:bool = compare.eq(halfleafad_dtype,halfleafad_f16)\n'
         '  halfleafad_one_f16:u64 = const() {"value":15360}\n'
         '  halfleafad_one_bf16:u64 = const() {"value":16256}\n'
         '  v44:u64 = select(halfleafad_is_f16,halfleafad_one_f16,halfleafad_one_bf16)\n', 1),
        ('  v47:u64 = const() {"value":8}\n',
         '  v47:u64 = const() {"value":2}\n', 1)])

    # Both complete dtype censuses still run. Their node decisions additionally
    # admit the fully validated new leaf; public descriptor validators stay.
    f = F("audit_node", A("s", "node")); s, node = f.start
    good = f.call("f64ad_node_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "yes", [], "half", [s, node])
    s, node = f.block("half", A("s", "node"))
    f.ret(f.own("leaf_valid", s, node)); result(f, "yes", 1); add(f)
    f = F("audit_admit", A("s", "node")); s, node = f.start
    good = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "yes", [], "previous", [s, node])
    s, node = f.block("previous", A("s", "node"))
    f.ret(f.call("u1542_rankn_adview_admit", s, node)); result(f, "yes", 1); add(f)
    derive("f64ad_global_dtype_audit", "f64ad_global_dtype_audit", [
        ('{"function":"f64ad_node_valid"}', '{"function":"' + PREFIX + 'audit_node"}', 1)])
    derive("half_dtype_audit", "half_dtype_audit", [
        ('{"function":"u1542_rankn_adview_admit"}', '{"function":"' + PREFIX + 'audit_admit"}', 1)])

    # Existing bound gradient identity persists. The existing complete Half
    # arithmetic provides the actual rounding and scalar/vector NaN semantics.
    # Empty accumulation writes no elements and still bumps Version once.
    f = F("accumulate", A("s", "target", "contribution")); s, target, contribution = f.start
    binding = f.call("gradient_binding", s, target)
    f.branch(f.op("compare.eq", binding, f.const(0)), "first", [s, target, contribution],
             "shape", [s, target, contribution, binding])
    s, target, contribution = f.block("first", A("s", "target", "contribution"))
    f.ret(f.own("assign", s, target, contribution))
    s, target, contribution, binding = f.block("shape", A("s", "target", "contribution", "binding"))
    good = f.call("gradient_shape_matches", s, binding, contribution)
    f.branch(f.op("compare.eq", good, f.const(1)), "version", [s, contribution, binding], "bad", [s])
    s, contribution, binding = f.block("version", A("s", "contribution", "binding"))
    good = f.call("version_can_bump", s, binding, f.const(1))
    f.branch(f.op("compare.eq", good, f.const(1)), "count", [s, contribution, binding], "zero", [])
    s, contribution, binding = f.block("count", A("s", "contribution", "binding"))
    p = f.call("dptr", s, binding); count = f.load(s, p, 8)
    f.branch(f.op("compare.eq", count, f.const(0)), "bump", [s, binding],
             "fill", [s, contribution, binding])
    s, contribution, binding = f.block("fill", A("s", "contribution", "binding"))
    good = f.call("rankn_half_arithmetic_fill", s, binding, contribution, binding, f.const(1))
    f.branch(f.op("compare.eq", good, f.const(1)), "bump", [s, binding], "zero", [])
    s, binding = f.block("bump", A("s", "binding"))
    f.ret(f.call("bump_version", s, binding))
    error(f, "bad", 9); result(f, "zero", 0); add(f)

    f = F("backward", A("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    good = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "seed_kind", [s, node, seed], "unsupported", [s])
    s, node, seed = f.block("seed_kind", A("s", "node", "seed"))
    f.branch(f.op("compare.eq", seed, f.const(0)), "implicit", [s, node, seed],
             "explicit", [s, node, seed])
    s, node, seed = f.block("implicit", A("s", "node", "seed"))
    p = f.call("dptr", s, node); count = f.load(s, p, 8)
    f.branch(f.op("compare.eq", count, f.const(1)), "allocate", [s, node, seed], "shape", [s])
    s, node, seed = f.block("explicit", A("s", "node", "seed"))
    good = f.call("valid", s, seed)
    f.branch(f.op("compare.ne", good, f.const(0)), "seed_shape", [s, node, seed], "shape", [s])
    s, node, seed = f.block("seed_shape", A("s", "node", "seed"))
    same = f.call("gradient_shape_matches", s, node, seed)
    f.branch(f.op("compare.eq", same, f.const(1)), "allocate", [s, node, seed], "shape", [s])
    s, node, seed = f.block("allocate", A("s", "node", "seed"))
    contribution = f.own("gradient_copy", s, node, seed, f.const(1))
    f.branch(f.op("compare.ne", contribution, f.const(0)), "accumulate", [s, node, contribution], "zero", [])
    s, node, contribution = f.block("accumulate", A("s", "node", "contribution"))
    f.ret(f.own("accumulate", s, node, contribution))
    error(f, "unsupported", 7); error(f, "shape", 2); result(f, "zero", 0); add(f)

    # Preserve the original floor and finish-command temporary collection.
    f = F("wrap_backward_execute", A("s", "node", "seed", "retain")); s, node, seed, retain = f.start
    good = f.call("valid", s, node)
    f.branch(f.op("compare.ne", good, f.const(0)), "admit", [s, node, seed, retain], "zero", [])
    s, node, seed, retain = f.block("admit", A("s", "node", "seed", "retain"))
    good = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "native", [s, node, seed, retain],
             "previous", [s, node, seed, retain])
    s, node, seed, retain = f.block("native", A("s", "node", "seed", "retain"))
    floor = f.call("getw", s, f.const(8))
    good = f.own("backward", s, node, seed, retain)
    f.branch(f.op("compare.eq", good, f.const(1)), "finish", [s, floor], "zero", [])
    s, floor = f.block("finish", A("s", "floor"))
    f.ret(f.call("finish_command", s, floor))
    s, node, seed, retain = f.block("previous", A("s", "node", "seed", "retain"))
    f.ret(f.call(PREFIX + "previous_backward_execute", s, node, seed, retain))
    result(f, "zero", 0); add(f, "backward_execute")

    f = F("wrap_gradient_assign", A("s", "node", "gradient")); s, node, gradient = f.start
    good = f.call("valid", s, node)
    f.branch(f.op("compare.ne", good, f.const(0)), "admit", [s, node, gradient], "zero", [])
    s, node, gradient = f.block("admit", A("s", "node", "gradient"))
    good = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", good, f.const(1)), "native", [s, node, gradient],
             "previous", [s, node, gradient])
    s, node, gradient = f.block("native", A("s", "node", "gradient"))
    f.ret(f.own("assign", s, node, gradient))
    s, node, gradient = f.block("previous", A("s", "node", "gradient"))
    f.ret(f.call(PREFIX + "previous_gradient_assign", s, node, gradient))
    result(f, "zero", 0); add(f, "gradient_assign")

    need(set(replacements) == set(WRAPPED), "entire explicit replacement inventory")
    for name in WRAPPED:
        alias = PREFIX + "previous_" + name
        need(alias not in old and alias not in added, "unused complete original alias")
        added[alias] = old[name].replace(("fn " + name + "(").encode(), ("fn " + alias + "(").encode(), 1)
    source = parent
    for name in WRAPPED:
        need(source.count(old[name]) == 1, "one complete old body")
        source = source.replace(old[name], replacements[name], 1)
    order = sorted(added)
    suffix = b"".join(added[n] for n in order)
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias = PREFIX + "previous_" + name
        original = added[alias].replace(("fn " + alias + "(").encode(), ("fn " + name + "(").encode(), 1)
        need(original == old[name], "complete old alias restoration")
        restored = restored.replace(replacements[name], original, 1)
    need(restored == parent, "every complete parent byte and separator restored")
    new = functions(source)
    need(len(new) == len(old) + len(added), "exact successor function census")
    need(all(new[n] == b for n, b in old.items() if n not in WRAPPED), "all other original functions unchanged")
    need(dsl_path.read_bytes() == dsl_raw, "fixed full emitter unchanged")
    kernels = b"".join(replacements[n] for n in WRAPPED) + suffix
    report = dict(schema="heptatorch.half-leaf-ad-support.emission.v1",
        parent=PARENT, source=identity(source), kernels=identity(kernels), functions=len(new),
        changed_functions=list(WRAPPED), added_functions=order,
        original_bodies={n: identity(old[n]) for n in WRAPPED},
        replacement_bodies={n: identity(replacements[n]) for n in WRAPPED},
        complete_parent_inverse=True, all_other_original_functions_unchanged=True,
        complete_native_derivations=derivations, original_DSL=dict(path=DSL, **DSL_IDENTITY),
        public_command_bodies_unchanged=True,
        scope=dict(dtypes=["F16", "BF16"], rank_min=0, rank_max=4, max_elements=256,
            backward_inputs="owned direct requires_grad leaf",
            implicit_seed="one logical element", explicit_seed="same shape and dtype",
            first_gradient="independent storage; exact dense target strides, otherwise contiguous",
            existing_gradient_identity_preserved=True, empty_accumulation_bumps_version=True,
            existing_complete_arithmetic="rankn_half_arithmetic_fill",
            no_new_graph_operation=True, complete_old_release_chain_unchanged=True),
        native_executed=False)
    return source, kernels, report

