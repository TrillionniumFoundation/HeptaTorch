#!/usr/bin/env python3
"""Extend only direct F32 clone leaves to valid overlapping native geometry."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
PREFIX = "cloneoverlap_"
DSL = HERE.parent / "rankn_strided_autograd_v1/emit.py"
DSL_SHA = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw.encode() if isinstance(raw, str) else raw).hexdigest()


def functions(raw):
    text = raw.decode() if isinstance(raw, bytes) else raw
    matches = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", text, re.M))
    result = {match[1]: match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(r"^fn ", text, re.M)), "all complete unique functions")
    return result


def generate(parent):
    need(sha(parent) == PARENT, "fixed whole common2699 parent")
    original = functions(parent)
    need(len(original) == 2699 and not any(name.startswith(PREFIX) for name in original), "unused overlap namespace")
    raw = DSL.read_bytes()
    need(sha(raw) == DSL_SHA, "whole original native HIA emitter")
    spec = importlib.util.spec_from_file_location("clone_overlap_original_emitter", DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, args, result = dsl.Function, dsl.args, dsl.result
    added, replacements, derivations = {}, {}, []

    def transform(name, target, calls=None, extra=()):
        before = original[name]
        edits = [] if target == name else [("fn " + name + "(", "fn " + target + "(")]
        edits += [('"function":"' + old + '"', '"function":"' + new + '"') for old, new in (calls or {}).items()]
        edits += list(extra)
        after, log = before, []
        for old, new in edits:
            count = after.count(old)
            need(count > 0 and old != new and new not in after, (name, "exact native specialization", old))
            after = after.replace(old, new)
            log.append(dict(before=old, after=new, occurrences=count))
        inverse = after
        for edit in reversed(log):
            need(inverse.count(edit["after"]) == edit["occurrences"], "one full inverse occurrence population")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse == before, "complete original native function recovered: " + name)
        derivations.append(dict(original=name, emitted=target, before_sha256=sha(before), after_sha256=sha(after),
                                edits=log, complete_original_inverse=True))
        return after

    def derive(name, suffix, calls=None, extra=()):
        name_ = PREFIX + suffix
        need(name_ not in added and name_ not in original, "new private native helper")
        added[name_] = transform(name, name_, calls, extra)

    def previous(name):
        name_ = PREFIX + "previous_" + name
        need(name_ not in added and name not in replacements, "one retained complete previous body")
        added[name_] = transform(name, name_)
        return name_

    def rewrite(name, calls):
        previous(name)
        replacements[name] = transform(name, name, calls)

    def add(f):
        need(f.name not in added and f.name not in original, "new handwritten native helper")
        added[f.name] = f.done()

    # Preserve every complete geometry, Storage/Version, owner, graph and
    # gradient binding predicate, and the original 256-element admission cap.
    # Only the explicit non-overlap restriction is absent in this private copy.
    derive("retainedlayout_leaf_valid", "leaf_valid", extra=[
        ('  v11:u64 = call(layout_s,layout_node) {"function":"rankn_as_strided_vjp_nonoverlap"}',
         '  v11:u64 = const() {"value":1}')])
    derive("retainedlayout_accumulate", "accumulate_extended",
           {"retainedlayout_leaf_valid": PREFIX + "leaf_valid"})

    # Old clone gradient-get/clear refusals outside the newly overlapping leaf
    # domain stay refusals. Existing contiguous leaves keep the original route.
    f = F("leaf_actions_valid", args("s", "node")); s, node = f.start
    old = f.call("strided60015_leaf_valid", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
    s, node = f.block("extension", args("s", "node"))
    admitted = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", admitted, f.const(1)), "overlap", [s, node], "no", [])
    s, node = f.block("overlap", args("s", "node"))
    nonoverlap = f.call("rankn_as_strided_vjp_nonoverlap", s, node)
    f.branch(f.op("compare.eq", nonoverlap, f.const(0)), "yes", [], "no", [])
    result(f, "yes", 1); result(f, "no", 0); add(f)
    derive("strided60015_grad_get", "grad_get", {"strided60015_leaf_valid": PREFIX + "leaf_actions_valid"})

    f = F("accumulate", args("s", "leaf", "contribution")); s, leaf, contribution = f.start
    old = f.call("retainedlayout_leaf_valid", s, leaf)
    f.branch(f.op("compare.eq", old, f.const(1)), "original", [s, leaf, contribution],
             "extension", [s, leaf, contribution])
    s, leaf, contribution = f.block("original", args("s", "leaf", "contribution"))
    f.ret(f.call("strided60015_accumulate", s, leaf, contribution))
    s, leaf, contribution = f.block("extension", args("s", "leaf", "contribution"))
    f.ret(f.own("accumulate_extended", s, leaf, contribution)); add(f)

    f = F("node_valid", args("s", "node")); s, node = f.start
    old = f.call("rankn_clone_ad_node_valid", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
    s, node = f.block("extension", args("s", "node"))
    f.ret(f.own("leaf_valid", s, node)); result(f, "yes", 1); add(f)
    derive("rankn_clone_ad_lookup", "lookup", {"rankn_clone_ad_node_valid": PREFIX + "node_valid"})
    derive("rankn_clone_ad_drop", "drop", {"rankn_clone_ad_lookup": PREFIX + "lookup"})

    # The common lookup is also called by60025; it deliberately stays unchanged.
    # All new clone command lookups and drops use the separate private variants.
    rewrite("rankn_clone_ad_source_valid", {"retainedlayout_leaf_valid": PREFIX + "leaf_valid"})
    rewrite("rankn_clone_ad_backward", {"retainedlayout_leaf_valid": PREFIX + "leaf_valid",
            "strided60015_accumulate": PREFIX + "accumulate"})
    rewrite("rankn_clone_ad_command", {"rankn_clone_ad_lookup": PREFIX + "lookup",
            "rankn_clone_ad_drop": PREFIX + "drop", "strided60015_leaf_valid": PREFIX + "leaf_actions_valid",
            "strided60015_grad_get": PREFIX + "grad_get"})

    # Full lifecycle collection must recognize the same legitimate leaf after
    # its public capability is removed. This readonly structural wrapper does
    # not relax any operation-specific parent/seed/retained-view admission.
    name = "rankn_descriptor_valid"
    alias = previous(name)
    f = F("descriptor_valid", args("s", "node")); s, node = f.start
    old = f.call(alias, s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
    s, node = f.block("extension", args("s", "node"))
    f.ret(f.own("leaf_valid", s, node)); result(f, "yes", 1)
    f.name = name
    replacements[name] = f.done()

    need(DSL.read_bytes() == raw, "whole source emitter unchanged")
    kernels = ("".join(replacements.values()) + "".join(added.values())).encode()
    need(set(functions(kernels)) == set(replacements) | set(added), "complete new native function census")
    report = dict(schema="heptatorch.clone-leaf-overlap.emission.v1", parent_sha256=PARENT,
        parent_functions=2699, functions=2699 + len(added), kernels_bytes=len(kernels), kernels_sha256=sha(kernels),
        replacements={name: dict(before_sha256=sha(original[name]), after_sha256=sha(body),
                                alias=PREFIX + "previous_" + name) for name, body in replacements.items()},
        additions={name: sha(body) for name, body in added.items()}, derivations=derivations,
        original_clone_forward_allocator_and_value_copy_unchanged=True,
        original_gradient_copy_and_addition_algorithms_unchanged=True,
        old_retained60025_nonoverlap_parent_and_target_admission_unchanged=True,
        original_256element_leaf_cap_preserved=True, no_new_opcode_or_wire_version=True,
        native_executed=False, actual_Torch_expected_values_generated=False)
    return kernels, report
