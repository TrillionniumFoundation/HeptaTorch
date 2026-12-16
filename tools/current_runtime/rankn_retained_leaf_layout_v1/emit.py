#!/usr/bin/env python3
"""Emit the retained/direct-clone noncontiguous leaf-layout repair in HIA.

Python derives source and checks complete inverses. Layout admission, logical
gradient copies, graph updates and all lifetime handling execute in HIA.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"
PARENT_FUNCTIONS = 2678
PREFIX = "retainedlayout_"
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
    need(len(result) == len(matches) == len(re.findall(r"^fn ", text, re.M)), "all distinct complete HIA functions")
    return result


def generate(parent):
    need(sha(parent) == PARENT, "fixed complete common2678 parent")
    original = functions(parent)
    need(len(original) == PARENT_FUNCTIONS and not any(name.startswith(PREFIX) for name in original),
         "exact parent function population and unused repair namespace")
    dsl_raw = DSL.read_bytes()
    need(sha(dsl_raw) == DSL_SHA, "complete original HIA source emitter")
    spec = importlib.util.spec_from_file_location("retained_layout_original_hia_emitter", DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, args, result = dsl.Function, dsl.args, dsl.result
    added, replacements, derivations = {}, {}, []

    def transformed(name, target, calls):
        before = original[name]
        edits = [("fn " + name + "(", "fn " + target + "(")] if target != name else []
        edits.extend(('"function":"' + a + '"', '"function":"' + b + '"') for a, b in calls.items())
        current, log = before, []
        for old, new in edits:
            count = current.count(old)
            need(count > 0 and old != new and new not in current, (name, "unambiguous substitution", old))
            current = current.replace(old, new)
            log.append(dict(before=old, after=new, occurrences=count))
        inverse = current
        for edit in reversed(log):
            need(inverse.count(edit["after"]) == edit["occurrences"], "whole substitution inverse")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse == before, (name, "complete original function inverse"))
        derivations.append(dict(original=name, emitted=target, original_sha256=sha(before),
                                emitted_sha256=sha(current), edits=log, complete_original_inverse=True))
        return current

    def derive(name, suffix, calls):
        target = PREFIX + suffix
        need(target not in added and target not in original, "new derived helper")
        added[target] = transformed(name, target, calls)

    def save_previous(name):
        alias = PREFIX + "previous_" + name
        need(alias not in added and name not in replacements, "one complete alias for each changed function")
        added[alias] = transformed(name, alias, {})
        return alias

    def rewrite(name, calls):
        save_previous(name)
        replacements[name] = transformed(name, name, calls)

    def add(f):
        need(f.name not in added and f.name not in original, "new HIA helper")
        added[f.name] = f.done()

    def replace(f, name):
        save_previous(name)
        f.name = name
        replacements[name] = f.done()

    # Every original leaf, geometry, Storage/Version, gradient generation and
    # reference-count predicate remains present. The inherited <=256 leaf cap
    # is unchanged; only the former contiguous classification is specialized.
    derive("strided60015_gradient_valid", "gradient_valid",
           {"strided60015_contiguous": "rankn_i64_default_dense"})
    derive("strided60015_binding_valid", "binding_valid",
           {"strided60015_gradient_valid": PREFIX + "gradient_valid"})
    derive("strided60015_leaf_valid", "leaf_valid",
           {"strided60015_binding_valid": PREFIX + "binding_valid",
            "strided60015_contiguous": "rankn_as_strided_vjp_nonoverlap"})
    derive("strided60015_accumulate", "accumulate",
           {"strided60015_leaf_valid": PREFIX + "leaf_valid",
            "strided60015_gradient_valid": PREFIX + "gradient_valid",
            "strided60015_binding_valid": PREFIX + "binding_valid"})

    # Scope new leaf admission to the retained60025 path and direct-leaf
    # CloneBackward60020. The old leaf/seed validators and old view creation
    # entry points themselves are not changed.
    for name in ("stridedretain60025_parent_valid", "stridedretain60025_refresh",
                 "stridedretain60025_root_structure", "stridedretain60025_readonly_root_structure",
                 "stridedretain60025_retain", "rankn_clone_ad_source_valid",
                 "rankn_clone_ad_backward", "cloneretain2611_clone_target_valid",
                 "rankn_adview_common_private_base"):
        rewrite(name, {"strided60015_leaf_valid": PREFIX + "leaf_valid"})
    rewrite("stridedretain60025_chain_contribution",
            {"strided60015_leaf_valid": PREFIX + "leaf_valid",
             "stridedlayout60021_leaf_contribution": PREFIX + "leaf_contribution"})

    # Read-only descriptor/public admission accepts the complete new leaf and
    # dense gradient state. Original strict bodies remain the first branch.
    f = F("node_valid", args("s", "node")); s, node = f.start
    old = f.call(PREFIX + "previous_strided60015_node_valid", s, node)
    f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "leaf", [s, node])
    s, node = f.block("leaf", args("s", "node"))
    leaf = f.own("leaf_valid", s, node)
    f.branch(f.op("compare.eq", leaf, f.const(1)), "yes", [], "gradient", [s, node])
    s, node = f.block("gradient", args("s", "node"))
    f.ret(f.own("gradient_valid", s, node, f.const(0)))
    result(f, "yes", 1); replace(f, "strided60015_node_valid")

    for name, suffix, fallback in (
            ("strided60015_public_valid", "public_valid", "gradient_valid"),
            ("stridedretain60025_target_valid", "target_valid", "leaf_valid")):
        f = F(suffix, args("s", "node")); s, node = f.start
        old = f.call(PREFIX + "previous_" + name, s, node)
        f.branch(f.op("compare.eq", old, f.const(1)), "yes", [], "extension", [s, node])
        s, node = f.block("extension", args("s", "node"))
        f.ret(f.own(fallback, s, node, *([f.const(0)] if fallback == "gradient_valid" else [])))
        result(f, "yes", 1); replace(f, name)

    f = F("accumulate_wrapper", args("s", "leaf", "contribution")); s, leaf, contribution = f.start
    old = f.call("strided60015_leaf_valid", s, leaf)
    f.branch(f.op("compare.eq", old, f.const(1)), "original", [s, leaf, contribution],
             "extension", [s, leaf, contribution])
    s, leaf, contribution = f.block("original", args("s", "leaf", "contribution"))
    f.ret(f.call(PREFIX + "previous_strided60015_accumulate", s, leaf, contribution))
    s, leaf, contribution = f.block("extension", args("s", "leaf", "contribution"))
    f.ret(f.own("accumulate", s, leaf, contribution)); replace(f, "strided60015_accumulate")

    # A leaf which is non-overlapping and dense preserves its own strides.
    # A leaf with holes receives a canonical contiguous gradient. Logical
    # addressing performs the copy, never physical memcpy into a count-sized
    # allocation with a potentially larger-stride span.
    f = F("gradient_copy", args("s", "leaf", "incoming", "retire")); s, leaf, incoming, retire = f.start
    p = f.call("dptr", s, leaf)
    rank, count = f.load(s, p), f.load(s, p, 8)
    dense = f.call("rankn_i64_default_dense", s, leaf)
    geometry = f.call("alloc", s, f.op("int.add.wrap", f.const(64), f.op("int.mul.wrap", rank, f.const(16))))
    f.branch(f.op("compare.ne", geometry, f.const(0)), "prepare",
             [s, leaf, incoming, retire, rank, count, dense, geometry], "zero", [])
    s, leaf, incoming, retire, rank, count, dense, geometry = f.block("prepare",
        args("s", "leaf", "incoming", "retire", "rank", "count", "dense", "geometry"))
    hold = f.call("getw", s, f.const(80))
    width = f.op("int.mul.wrap", rank, f.const(8))
    shape = f.at(geometry, 64); strides = f.op("int.add.wrap", shape, width)
    f.call("rankn_copy_same_buffer_bytes", s, f.call("rankn_shape_base", s, leaf), shape, width)
    state = [s, leaf, incoming, retire, rank, count, dense, geometry, hold, shape, strides, width]
    f.branch(f.op("compare.eq", dense, f.const(1)), "preserve", state, "contiguous", state)
    names = args("s", "leaf", "incoming", "retire", "rank", "count", "dense", "geometry", "hold", "shape", "strides", "width")
    s, leaf, incoming, retire, rank, count, dense, geometry, hold, shape, strides, width = f.block("preserve", names)
    f.call("rankn_copy_same_buffer_bytes", s, f.call("rankn_stride_base", s, leaf), strides, width)
    f.jump("make", [s, incoming, retire, rank, count, dense, geometry, hold])
    s, leaf, incoming, retire, rank, count, dense, geometry, hold, shape, strides, width = f.block("contiguous", names)
    f.call("rankn_i64_binary_strides", s, rank, shape, strides)
    f.jump("make", [s, incoming, retire, rank, count, dense, geometry, hold])
    s, incoming, retire, rank, count, dense, geometry, hold = f.block("make",
        args("s", "incoming", "retire", "rank", "count", "dense", "geometry", "hold"))
    zero = f.const(0)
    output = f.call("rankn_make_descriptor", s, zero, rank, count, count, zero, geometry, hold, zero)
    f.branch(f.op("compare.ne", output, zero), "fill", [s, incoming, retire, count, dense, output], "zero", [])
    s, incoming, retire, count, dense, output = f.block("fill", args("s", "incoming", "retire", "count", "dense", "output"))
    copied = f.call("rankn_clone_ad_identity_fill", s, incoming, output, count)
    f.branch(f.op("compare.eq", copied, f.const(1)), "version_kind", [s, incoming, retire, dense, output], "zero", [])
    s, incoming, retire, dense, output = f.block("version_kind", args("s", "incoming", "retire", "dense", "output"))
    f.branch(f.op("compare.eq", dense, f.const(1)), "version", [s, incoming, retire, output],
             "finish", [s, incoming, retire, output])
    s, incoming, retire, output = f.block("version", args("s", "incoming", "retire", "output"))
    bumped = f.call("bump_version", s, output)
    f.branch(f.op("compare.eq", bumped, f.const(1)), "finish", [s, incoming, retire, output], "zero", [])
    s, incoming, retire, output = f.block("finish", args("s", "incoming", "retire", "output"))
    f.branch(f.op("compare.eq", retire, f.const(1)), "retire", [s, incoming, output], "return", [output])
    s, incoming, output = f.block("retire", args("s", "incoming", "output"))
    f.put(s, f.call("dptr", s, incoming), 200, f.const(0)); f.jump("return", [output])
    output, = f.block("return", args("output")); f.ret(output)
    result(f, "zero", 0); add(f)

    f = F("leaf_contribution", args("s", "view", "seed")); s, view, seed = f.start
    leaf = f.load(s, f.call("dptr", s, view), 48)
    original_leaf = f.call("strided60015_leaf_valid", s, leaf)
    f.branch(f.op("compare.eq", original_leaf, f.const(1)), "original", [s, view, seed],
             "scatter", [s, view, seed, leaf])
    s, view, seed = f.block("original", args("s", "view", "seed"))
    f.ret(f.call("stridedlayout60021_leaf_contribution", s, view, seed))
    s, view, seed, leaf = f.block("scatter", args("s", "view", "seed", "leaf"))
    gradient = f.call("stridedlayout60021_edge_contribution", s, view, seed)
    f.branch(f.op("compare.ne", gradient, f.const(0)), "contract", [s, leaf, gradient], "zero", [])
    s, leaf, gradient = f.block("contract", args("s", "leaf", "gradient"))
    dense = f.call("rankn_i64_default_dense", s, leaf)
    exact = f.call("stridedfix2398_obeys_contract", s, leaf, gradient)
    steal = f.op("bool.and", f.op("compare.eq", dense, f.const(1)), f.op("compare.eq", exact, f.const(1)))
    f.branch(steal, "return", [gradient], "copy", [s, leaf, gradient])
    s, leaf, gradient = f.block("copy", args("s", "leaf", "gradient"))
    f.ret(f.own("gradient_copy", s, leaf, gradient, f.const(1)))
    gradient, = f.block("return", args("gradient")); f.ret(gradient)
    result(f, "zero", 0); add(f)

    f = F("identity_gradient", args("s", "leaf", "gradient")); s, leaf, gradient = f.start
    old = f.call("strided60015_leaf_valid", s, leaf)
    f.branch(f.op("compare.eq", old, f.const(1)), "original", [s, leaf, gradient], "extension", [s, leaf, gradient])
    s, leaf, gradient = f.block("original", args("s", "leaf", "gradient"))
    f.ret(f.call(PREFIX + "previous_rankn_clone_ad_identity_gradient", s, leaf, gradient))
    s, leaf, gradient = f.block("extension", args("s", "leaf", "gradient"))
    f.ret(f.own("gradient_copy", s, leaf, gradient, f.const(0))); replace(f, "rankn_clone_ad_identity_gradient")

    need(DSL.read_bytes() == dsl_raw, "emitter source unchanged through generation")
    output = "".join(replacements.values()) + "".join(added.values())
    parsed = functions(output)
    need(set(parsed) == set(replacements) | set(added), "all emitted complete functions")
    report = dict(schema="heptatorch.retained-leaf-layout.emission.v1", parent_sha256=PARENT,
        parent_functions=PARENT_FUNCTIONS, functions=PARENT_FUNCTIONS + len(added),
        kernels_sha256=sha(output), kernels_bytes=len(output.encode()),
        replacements={name: dict(before_sha256=sha(original[name]), after_sha256=sha(body),
             alias=PREFIX + "previous_" + name) for name, body in replacements.items()},
        additions={name: sha(body) for name, body in added.items()}, derivations=derivations,
        inherited_leaf_numel_cap=256, leaf_cap_origin="complete original strided60015_leaf_valid",
        layout_admission="complete original geometry plus rankn_as_strided_vjp_nonoverlap",
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    return output.encode(), report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args_ = parser.parse_args()
    raw, report = generate(args_.parent.read_bytes())
    args_.output.mkdir(parents=True, exist_ok=False)
    (args_.output / "kernels.hepta").write_bytes(raw)
    (args_.output / "emission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("functions", "kernels_sha256", "kernels_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()
