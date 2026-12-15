#!/usr/bin/env python3
"""Emit native first-grad layout cloning and pure-geometry Version semantics.

All Tensor bytes and gradient arithmetic remain in HIA. Python only emits
source and proves exact inherited-function derivations.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_BYTES = 7477254
PARENT_SHA256 = "896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3"
PARENT_FUNCTIONS = 2394
PREFIX = "stridedfix2398_"
DSL = HERE.parent / "rankn_strided_autograd_v1/emit.py"
DSL_SHA256 = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def generate(parent):
    need(identity(parent) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "exact complete frozen2394 parent")
    parent_text = parent.decode()
    matches = list(FUNCTION.finditer(parent_text))
    originals = {match[1]: match[0] for match in matches}
    need(len(matches) == len(originals) == PARENT_FUNCTIONS and PREFIX not in parent_text,
         "all2394 original functions and unused successor names")
    dsl_raw = DSL.read_bytes()
    need(identity(dsl_raw)["sha256"] == DSL_SHA256, "whole fixed original HIA emitter primitives")
    spec = importlib.util.spec_from_file_location("strided2398_unchanged_hia_dsl", DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)

    class Function(dsl.Function):
        def __init__(self, suffix, arguments):
            super().__init__(suffix, arguments)
            self.name = PREFIX + suffix

        def own(self, suffix, *values):
            return self.call(PREFIX + suffix, *values)

    args = dsl.args
    bodies = {}

    def add(function):
        body = function.done()
        need(function.name not in bodies, "unique emitted native function")
        bodies[function.name] = body

    # Every admitted nonempty leaf is contiguous and therefore non-overlapping
    # and dense. The full per-dimension layout contract is also applied to empty
    # geometry; it does not use a host calculation of gradient values.
    f = Function("obeys_contract", args("s", "leaf", "gradient"))
    s, leaf, gradient = f.start
    lp = f.call("dptr", s, leaf)
    rank = f.load(s, lp)
    shape = f.call("rankn_shape_base", s, leaf)
    leaf_strides = f.call("rankn_stride_base", s, leaf)
    grad_strides = f.call("rankn_stride_base", s, gradient)
    f.jump("loop", [s, rank, shape, leaf_strides, grad_strides, f.const(0)])
    s, rank, shape, ls, gs, axis = f.block("loop", args("s", "rank", "shape", "ls", "gs", "axis"))
    f.branch(f.op("compare.lt", axis, rank), "dimension", [s, rank, shape, ls, gs, axis], "yes", [])
    s, rank, shape, ls, gs, axis = f.block("dimension", args("s", "rank", "shape", "ls", "gs", "axis"))
    delta = f.op("int.mul.wrap", axis, f.const(8))
    size = f.call("getw", s, f.op("int.add.wrap", shape, delta))
    left = f.call("getw", s, f.op("int.add.wrap", ls, delta))
    right = f.call("getw", s, f.op("int.add.wrap", gs, delta))
    f.branch(f.op("compare.eq", size, f.const(1)), "singleton", [s, rank, shape, ls, gs, axis, right],
             "ordinary", [s, rank, shape, ls, gs, axis, left, right])
    s, rank, shape, ls, gs, axis, right = f.block("singleton", args("s", "rank", "shape", "ls", "gs", "axis", "right"))
    f.branch(f.op("compare.ne", right, f.const(0)), "next", [s, rank, shape, ls, gs, axis], "no", [])
    s, rank, shape, ls, gs, axis, left, right = f.block("ordinary", args("s", "rank", "shape", "ls", "gs", "axis", "left", "right"))
    f.branch(f.op("compare.eq", left, right), "next", [s, rank, shape, ls, gs, axis], "no", [])
    s, rank, shape, ls, gs, axis = f.block("next", args("s", "rank", "shape", "ls", "gs", "axis"))
    f.jump("loop", [s, rank, shape, ls, gs, f.op("int.add.wrap", axis, f.const(1))])
    dsl.result(f, "yes", 1)
    dsl.result(f, "no", 0)
    add(f)

    # Match clone_obey_contract: new compact Storage, original leaf strides,
    # offset zero, exact logical bytes, a single Version bump. The old temporary
    # loses its public marker only after the complete native clone succeeds.
    f = Function("clone_gradient", args("s", "leaf", "gradient"))
    s, leaf, gradient = f.start
    lp = f.call("dptr", s, leaf)
    rank, count = f.load(s, lp), f.load(s, lp, 8)
    geometry = f.call("alloc", s, f.op("int.add.wrap", f.const(64), f.op("int.mul.wrap", rank, f.const(16))))
    f.branch(f.op("compare.ne", geometry, f.const(0)), "prepare", [s, leaf, gradient, rank, count, geometry], "zero", [])
    s, leaf, gradient, rank, count, geometry = f.block("prepare", args("s", "leaf", "gradient", "rank", "count", "geometry"))
    hold = f.call("getw", s, f.const(80))
    dimensions = f.op("int.mul.wrap", rank, f.const(8))
    shape = f.at(geometry, 64)
    strides = f.op("int.add.wrap", shape, dimensions)
    leaf_shape = f.call("rankn_shape_base", s, leaf)
    leaf_strides = f.call("rankn_stride_base", s, leaf)
    f.call("rankn_copy_same_buffer_bytes", s, leaf_shape, shape, dimensions)
    f.call("rankn_copy_same_buffer_bytes", s, leaf_strides, strides, dimensions)
    zero = f.const(0)
    clone = f.call("rankn_make_descriptor", s, zero, rank, count, count, zero, geometry, hold, zero)
    f.branch(f.op("compare.ne", clone, zero), "copy", [s, gradient, clone, count], "zero", [])
    s, gradient, clone, count = f.block("copy", args("s", "gradient", "clone", "count"))
    gp, cp = f.call("dptr", s, gradient), f.call("dptr", s, clone)
    data, output = f.load(s, gp, 16), f.load(s, cp, 16)
    f.call("rankn_copy_same_buffer_bytes", s, data, output, f.op("int.mul.wrap", count, f.const(4)))
    status = f.call("getw", s, f.const(0))
    f.branch(f.op("compare.eq", status, f.const(0)), "version", [s, gradient, clone], "zero", [])
    s, gradient, clone = f.block("version", args("s", "gradient", "clone"))
    bumped = f.call("bump_version", s, clone)
    f.branch(f.op("compare.eq", bumped, f.const(1)), "release_temporary", [s, gradient, clone], "zero", [])
    s, gradient, clone = f.block("release_temporary", args("s", "gradient", "clone"))
    gp = f.call("dptr", s, gradient)
    f.put(s, gp, 200, f.const(0))
    f.ret(clone)
    dsl.result(f, "zero", 0)
    add(f)

    f = Function("contribution", args("s", "view", "seed"))
    s, view, seed = f.start
    gradient = f.own("previous_contribution", s, view, seed)
    f.branch(f.op("compare.ne", gradient, f.const(0)), "leaf", [s, view, gradient], "zero", [])
    s, view, gradient = f.block("leaf", args("s", "view", "gradient"))
    vp = f.call("dptr", s, view)
    leaf = f.load(s, vp, 48)
    lp = f.call("dptr", s, leaf)
    bound = f.load(s, lp, 384)
    f.branch(f.op("compare.eq", bound, f.const(0)), "contract", [s, leaf, gradient], "return", [gradient])
    s, leaf, gradient = f.block("contract", args("s", "leaf", "gradient"))
    obeys = f.own("obeys_contract", s, leaf, gradient)
    f.branch(f.op("compare.eq", obeys, f.const(1)), "return", [gradient], "clone", [s, leaf, gradient])
    s, leaf, gradient = f.block("clone", args("s", "leaf", "gradient"))
    copied = f.own("clone_gradient", s, leaf, gradient)
    f.ret(copied)
    gradient, = f.block("return", args("gradient"))
    f.ret(gradient)
    dsl.result(f, "zero", 0)
    add(f)

    old_backward = originals["strided60015_backward"]
    removed = '''  v32:bool = compare.eq(v25,v26)
  v33:bool = bool.and(v31,v32)
  branch v33 finite(metadata_s,metadata_view,metadata_seed,v15) unsupported(metadata_s)
'''
    replacement = '''  branch v31 finite(metadata_s,metadata_view,metadata_seed,v15) unsupported(metadata_s)
'''
    need(old_backward.count(removed) == 1 and replacement not in old_backward,
         "one exact pure geometry backward Version refusal")
    backward = old_backward.replace(removed, replacement)
    backward = backward.replace("fn strided60015_backward(", "fn " + PREFIX + "backward(", 1)
    inverse = backward.replace("fn " + PREFIX + "backward(", "fn strided60015_backward(", 1).replace(replacement, removed, 1)
    need(inverse == old_backward, "complete original backward inverse with only the Version precondition removed")
    bodies[PREFIX + "backward"] = backward
    need(len(bodies) == 4 and DSL.read_bytes() == dsl_raw, "four complete functions and unchanged DSL source")
    generated = "".join(bodies.values())
    report = dict(schema="heptatorch.strided-autograd-fix.native-emission.v1",
        status="SOURCE_ONLY_NATIVE_EMISSION_WITH_COMPLETE_PARENT_IDENTITIES",
        parent=identity(parent), parent_functions=PARENT_FUNCTIONS, source=identity(generated),
        functions={name:identity(body) for name,body in bodies.items()},
        original_hia_dsl=dict(repository_path="tools/current_runtime/rankn_strided_autograd_v1/emit.py", **identity(dsl_raw)),
        backward_derivation=dict(original=identity(old_backward), derived=identity(backward),
            before=removed, after=replacement, complete_original_inverse=True),
        wrapper_names=["strided60015_contribution", "strided60015_backward"],
        deferred_exact_parent_aliases=[PREFIX+"previous_contribution"],
        first_binding_layout_contract_and_compact_clone=True,
        zero_singleton_gradient_stride_triggers_clone=True,
        existing_gradient_accumulation_unchanged=True,
        obsolete_contribution_public_marker_cleared_after_success=True,
        native_copy_preserves_all_logical_F32_bits=True,
        pure_as_strided_backward_uses_geometry_without_saved_tensor_values=True,
        creation_version_metadata_and_shared_version_counter_unchanged=True,
        dtype_ids=[0], ranks=[5,64], direct_contiguous_leaf_only=True,
        chained_ad_views=False, create_graph=False,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return generated, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = generate(args.parent.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "kernels.hepta").write_text(source)
    (args.output / "emission.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    print(json.dumps(dict(status=report["status"], functions=len(report["functions"]), source=report["source"]), sort_keys=True))


if __name__ == "__main__":
    main()
