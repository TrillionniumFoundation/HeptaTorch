#!/usr/bin/env python3
"""Probe public native cast forward, adjoint, layout and retained lifetime."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
import sys
import traceback

sys.dont_write_bytecode = True


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def flat(value):
    return [item for row in value for item in flat(row)] if isinstance(value, list) else [value]


def create(session, ht, dtype, values, shape, requires=False):
    return session.from_bytes(struct.pack("<" + ("f" if dtype == "float32" else "d") * len(values), *values),
                              shape, dtype=getattr(ht, dtype), requires_grad=requires)


def rowmajor(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.append(stride)
        stride *= max(size, 1)
    return tuple(reversed(result))


def case(session, ht, dtype, target, shape, layout, mode, tracked, release, route):
    count = 1
    for size in shape:
        count *= size
    values = [-2.25, -0.5, 0., 1.25, 3.5, 4.75][:count]
    if count == 0:
        values = []
    root = create(session, ht, dtype, values, shape, requires=True)
    owned = [root]
    released = set()

    def drop(tensor):
        if id(tensor) not in released:
            tensor.release()
            released.add(id(tensor))

    order = tuple(range(len(shape)))
    source = root
    if layout == "transpose":
        source = root.transpose(len(shape) - 2, len(shape) - 1)
        order = order[:-2] + tuple(reversed(order[-2:]))
        owned.append(source)
    elif layout == "permute":
        order = tuple(reversed(order))
        source = root.permute(order)
        owned.append(source)
    elif layout == "negative":
        source = -root
        owned.append(source)
    source_meta = source.metadata()
    mapping = []
    for logical in itertools.product(*(range(size) for size in source_meta.shape)):
        original = [0] * len(shape)
        for axis, original_axis in enumerate(order):
            original[original_axis] = logical[axis]
        mapping.append(sum(index * stride for index, stride in zip(original, rowmajor(shape))))
    expected_values = [(-values[i] if layout == "negative" else values[i]) for i in mapping]
    format_value = ht.contiguous_format if mode == "contiguous" else ht.preserve_format
    with ht.set_grad_enabled(tracked):
        if route == "public":
            output = source.to(getattr(ht, target), copy=True, memory_format=format_value)
        else:
            output = session._wrap(session.native.command(109, session._handle(source),
                                   getattr(ht, target).value, int(mode == "contiguous")))
    owned.append(output)
    meta = output.metadata()
    require(flat(output.tolist()) == expected_values, "cast forward values")
    require(meta.shape == source_meta.shape, "cast shape")
    require(meta.dtype is getattr(ht, target), "cast dtype")
    expected_strides = rowmajor(meta.shape) if mode == "contiguous" else source_meta.strides
    require(meta.strides == expected_strides, "cast destination strides")
    require(meta.storage_id != source_meta.storage_id, "copy allocates independent Storage")
    require(output.requires_grad == tracked, "cast requires_grad follows native grad mode")
    require(output.is_leaf == (not tracked), "cast leaf state")
    require(root.requires_grad, "cast preserves input requires_grad")
    native_node = None
    derivatives = []
    retained_derivatives = []
    if tracked:
        native_node = type(output.grad_fn).__name__
        require(native_node == "ToCopyBackward0",
                "native cast graph-node type")
        output.retain_grad()
        if release == "source" and source is not root:
            drop(source)
        if release == "root":
            if source is not root:
                drop(source)
            drop(root)
        require(session.audit(), "audit after optional public parent release")
        seed_values = [1., -2., 3., -4., 5., -6.][:count]
        seed = create(session, ht, target, seed_values, meta.shape)
        owned.append(seed)
        expected_gradient = [0.] * count
        for index, origin in enumerate(mapping):
            expected_gradient[origin] = seed_values[index] * (-1 if layout == "negative" else 1)
        for iteration in range(1, 4):
            output.backward(seed, retain_graph=iteration == 1)
            if release != "root":
                gradient = root.grad
                require(gradient is not None, "leaf derivative is present")
                owned.append(gradient)
                actual = flat(gradient.tolist())
                require(gradient.dtype is getattr(ht, dtype), "leaf derivative dtype")
                require(actual == [iteration * value for value in expected_gradient],
                        "cast adjoint and repeated native accumulation")
                derivatives.append(actual)
            retained = output.grad
            require(retained is not None, "retained output derivative")
            owned.append(retained)
            retained_values = flat(retained.tolist())
            require(retained.dtype is getattr(ht, target), "retained derivative dtype")
            require(retained_values == [iteration * value for value in seed_values],
                    "retained output accumulation")
            retained_derivatives.append(retained_values)
            require(session.audit(), "audit after backward")
    else:
        require(output.grad_fn is None, "no_grad copy has no grad_fn")
        require(root.grad is None, "no_grad copy does not accumulate")
    for tensor in reversed(owned):
        drop(tensor)
    require(session.audit(), "audit after all public tensor releases")
    return {"shape": meta.shape, "strides": meta.strides, "values": expected_values,
            "grad_node": native_node, "leaf_derivatives": derivatives,
            "retained_derivatives": retained_derivatives, "native_audit": True}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--client", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--small", action="store_true")
    p.add_argument("--edges", action="store_true")
    args = p.parse_args()
    native = args.native.resolve(strict=True)
    sha = hashlib.sha256(native.read_bytes()).hexdigest()
    client = args.client.resolve(strict=True)
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "explicit selected client")
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    configs = []
    shapes = [(), (6,), (2, 3), (1, 2, 3), (1, 2, 1, 3)]
    for dtype, target in [("float32", "float64"), ("float64", "float32"),
                          ("float64", "float64"), ("float32", "float32")]:
        for shape in shapes:
            layouts = ["contiguous", "negative"] + (["transpose", "permute"] if len(shape) >= 2 else [])
            for layout in layouts:
                for mode in ("preserve", "contiguous"):
                    for tracked in (False, True):
                        configs.append((dtype, target, shape, layout, mode, tracked, "none", "public"))
        for release in ("source", "root"):
            configs.append((dtype, target, (2, 3), "transpose", "preserve", True, release, "public"))
        for tracked in (False, True):
            configs.append((dtype, target, (2, 3), "transpose", "preserve", tracked, "none", "wire109"))
    if args.small:
        configs = [(a, b, (2, 3), layout, "preserve", True, "none", "public")
                   for a, b in [("float32", "float64"), ("float64", "float32"),
                                ("float64", "float64"), ("float32", "float32")]
                   for layout in ("contiguous", "transpose")]
    if args.edges:
        configs = []
        for source, target in [("float32", "float64"), ("float64", "float32"),
                                ("float64", "float64"), ("float32", "float32")]:
            for shape, layout, release in [((2, 3), "permute", "none"),
                                          ((1, 2, 1, 3), "transpose", "none"),
                                          ((2, 3), "transpose", "source"),
                                          ((2, 3), "transpose", "root")]:
                configs.append((source, target, shape, layout, "preserve", True, release, "public"))
    for index, config in enumerate(configs):
        row = dict(zip(("source_dtype", "target_dtype", "source_shape", "layout", "memory_format",
                        "tracked", "release", "route"), config))
        name = str(index).zfill(4)
        try:
            with ht.TensorSession(native, expected_sha256=sha,
                                  trace_directory=args.output / "traces" / name) as session:
                row["observations"] = case(session, ht, *config)
            row["passed"] = True
        except Exception as error:
            row.update(passed=False, error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc())
            print(name, config, type(error).__name__, str(error), flush=True)
        rows.append(row)
    report = {"schema": "heptatorch.public-native-cast-adjoint.r48.v1", "native_sha256": sha,
              "native": str(native), "client": str(client), "cases": len(rows),
              "passed": sum(row["passed"] for row in rows),
              "failed": sum(not row["passed"] for row in rows), "observations": rows,
              "native_executed": True, "torch_executed": False,
              "reference": "independent elementary index permutation and cast adjoint over exactly representable values",
              "full_pytorch_qualification": False, "original_3043_matrix_executed": False}
    (args.output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("cases", "passed", "failed")}), flush=True)
    return int(report["failed"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
