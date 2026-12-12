#!/usr/bin/env python3
"""Execute old native kernels on true views after root public release.

The 36 groups use fixed bytes and elementary I64 arithmetic, without Torch.
All result Storage/Version/geometry, source bytes and lifetime owners are read.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHARED = HERE.parent / "rankn_views"
RANKS = (0, 1, 3, 4, 62, 63)
INDEX_BINDER = 'f32c7341a81cc78cdb35c65a16b21f962fc03544c0d64b8cb9eb53ab102b0252'
CONTROL_SHA = "21d1a2f8f2076499e62caaf737b96b12c57def3e372e11b595e20008d1311f44"
assert hashlib.sha256((SHARED / "controls.py").read_bytes()).hexdigest() == CONTROL_SHA
spec = importlib.util.spec_from_file_location("views_interop_fixed_support", SHARED / "controls.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
s = c.s
MASK = (1 << 64) - 1


def signed(value):
    value &= MASK
    return value - (1 << 64) if value >> 63 else value


def strides(shape):
    return [math.prod(shape[i + 1:]) for i in range(len(shape))]


def tensor(dtype, shape, values, *, steps=None, guarded=False):
    shape = list(shape); steps = strides(shape) if steps is None else list(steps)
    offset = int(guarded); count = math.prod(shape); width = c.WIDTHS[dtype]
    physical = [0] * (count + 2 * offset)
    if guarded:
        physical[0], physical[-1] = 101, -102
    for point, value in zip(itertools.product(*(range(n) for n in shape)), values):
        physical[offset + sum(a * b for a, b in zip(point, steps))] = value
    data = b"".join((value & ((1 << (width * 8)) - 1)).to_bytes(width, "little") for value in physical)
    return dict(dtype=dtype, shape=shape, strides=steps, offset=offset,
                storage_elements=len(physical), physical_hex=data.hex())


def inputs(dtype, rank):
    shape = [] if rank == 0 else [3] if rank == 1 else [2, 3] + [1] * (rank - 2)
    count = math.prod(shape)
    values = ([-(1 << 63), -3, -1, 0, 2, (1 << 63) - 1] if dtype == 2 else
              [0, 1, 1, 0, 1, 0] if dtype == 1 else [37, 74, 111, 148, 185, 222])[:count]
    root = tensor(dtype, [2] + shape, [17] * count + values, guarded=True)
    one = c.swapped(root, 1, 2) if rank >= 2 else dict(root)
    two = dict(one, shape=[1] + one["shape"][1:], offset=one["offset"] + one["strides"][0])
    three = dict(two, strides=[2 * two["strides"][0]] + two["strides"][1:])
    viewed = dict(three, shape=three["shape"][1:], strides=three["strides"][1:])
    indices = [viewed["shape"][0] - 1, 0] if rank else [0]
    return root, viewed, tensor(2, [len(indices)], indices, guarded=True), indices, (one, two, three)


def values(row):
    raw, width = bytes.fromhex(row["physical_hex"]), c.WIDTHS[row["dtype"]]
    result = []
    for point in itertools.product(*(range(n) for n in row["shape"])):
        at = width * (row["offset"] + sum(a * b for a, b in zip(point, row["strides"])))
        value = int.from_bytes(raw[at:at + width], "little", signed=row["dtype"] == 2)
        result.append(value)
    return result


def reduction(row, axes, keep, action):
    shape = row["shape"]; selected = set(axes)
    output_shape = [1 if i in selected else n for i, n in enumerate(shape)] if keep else [n for i, n in enumerate(shape) if i not in selected]
    groups = {}
    for coordinate, value in zip(itertools.product(*(range(n) for n in shape)), values(row)):
        target = tuple(0 if i in selected else x for i, x in enumerate(coordinate)) if keep else tuple(x for i, x in enumerate(coordinate) if i not in selected)
        groups.setdefault(target, []).append(value)
    output = []
    for coordinate in itertools.product(*(range(n) for n in output_shape)):
        group = groups[coordinate]
        output.append(signed(sum(group)) if action == 1 else signed(math.prod(group)) if action == 2
                      else min(group) if action == 3 else max(group))
    return tensor(2, output_shape, output)


def catalog(row, indices):
    dtype, shape = row["dtype"], row["shape"]; rank = len(shape); raw = values(row)
    result = [("copy", 147, 4, {}, tensor(dtype, shape, raw))]
    if dtype == 2:
        for action in range(1, 5):
            result.append((f"all-{action}", 148, action, {}, reduction(row, range(rank), False, action)))
        for opcode in (149, 150):
            for action in range(1, 4):
                mapped = [signed(x + x if action == 1 else 0 if action == 2 else x * x) for x in raw]
                result.append((f"binary-{opcode}-{action}", opcode, action, {},
                               tensor(2, shape, mapped, steps=row["strides"] if opcode == 150 else None)))
        for action in range(1, 5):
            for keep in (0, 1):
                result.append((f"dimension-{action}-{keep}", 151, action, dict(keep=keep),
                               reduction(row, [0] if rank else [], keep, action)))
        dimensions = [] if rank == 0 else [0] if rank == 1 else [0, rank - 1]
        for action in (1, 3, 4):
            for keep in (0, 1):
                result.append((f"dimensions-{action}-{keep}", 152, action, dict(keep=keep, dimensions=dimensions),
                               reduction(row, dimensions, keep, action)))
        for action in range(1, 7):
            result.append((f"compare-{action}", 153, action, {},
                           tensor(1, shape, [int(action in (1, 4, 6))] * len(raw), steps=row["strides"])))
    width = math.prod(shape[1:]) if rank else 1
    selected = [x for index in indices for x in raw[index * width:(index + 1) * width]]
    result.append(("index-select", 154, 1, {}, tensor(dtype, [len(indices)] + shape[1:] if rank else [], selected)))
    result.append(("join", 156, 1 if rank else 2, {}, tensor(dtype, [shape[0] * 2] + shape[1:] if rank else [2], raw + raw)))
    if dtype == 2:
        for action in range(1, 5):
            mapped = [signed(-x if action == 1 else abs(x) if action == 2 else (x > 0) - (x < 0) if action == 3 else ~x) for x in raw]
            result.append((f"unary-{action}", 157, action, {}, tensor(2, shape, mapped, steps=row["strides"])))
        for action in range(1, 4):
            result.append((f"bitwise-{action}", 158, action, {}, tensor(2, shape, raw if action != 3 else [0] * len(raw), steps=row["strides"])))
    s.need(len(result) == (40 if dtype == 2 else 3), "complete fixed interoperability action population")
    return result


def command(wire, item, view, index):
    _, opcode, action, options, _ = item
    if opcode == 147:
        return (147, 1, 4, view)
    if opcode in (148, 157):
        return (opcode, 1, action, view)
    if opcode in (149, 150, 153, 158):
        return (opcode, 1, action, view, view)
    if opcode == 151:
        return (151, 1, action, view, 0, options["keep"], 0, 0)
    if opcode == 152:
        axes = options["dimensions"]
        payload = wire.Payload(struct.pack("<" + "Q" * len(axes), *axes)) if axes else 0
        return (152, 1, action, view, len(axes), payload, options["keep"], 0)
    if opcode == 154:
        return (154, 1, 1, view, index, 0)
    s.need(opcode == 156, "declared kernel opcode")
    return (156, 1, action, 2, wire.Payload(struct.pack("<2Q", view, view)), 0, 0, 0)


def case(run, dtype, rank):
    label = f"index-interop-d{dtype}-r{rank:02d}"
    row, expected_view, index_row, indices, intermediate_rows = inputs(dtype, rank)
    ref = run.wire.reference
    commands = [s.create(run.wire, row), c.view(run.wire, ref(1), 1, (1, 2) if rank >= 2 else (0, 0)),
                (160, 1, 2, ref(2), 0, 1, 1, 0), (160, 1, 3, ref(3), 0, 0, 1, 2),
                (160, 1, 1, ref(4), 0, 0, 0, 0), s.create(run.wire, index_row)]
    for ordinal in (1, 5, 6, 2, 3, 4):
        commands += [(147, 1, 2, ref(ordinal)), (147, 1, 3, ref(ordinal))]
    created = run.call(commands, label=label + "-create")
    root, first, second, third, view, index = [v["value"] for v in created[:6]]
    intermediates = [first, second, third]
    s.need(all(not v["payload"] for v in created[:6]), "all six creation results contain only handles")
    memory = run.observer.Memory(run.owner(label + "-created")["bytes"])
    memory.population([root] + intermediates + [view, index], [root] + intermediates + [view, index])
    c.inspect(memory, root, row, created[6], created[7])
    c.inspect(memory, view, expected_view, created[8], created[9], root)
    c.inspect(memory, index, index_row, created[10], created[11])
    for i, (token, expected) in enumerate(zip(intermediates, intermediate_rows)):
        c.inspect(memory, token, expected, created[12 + 2 * i], created[13 + 2 * i], root)
    released = run.call([(147, 1, 5, token) for token in [root] + intermediates], label=label + "-release-root")
    s.need(all(v["value"] == 1 and not v["payload"] for v in released), "root and intermediate releases")
    retained = run.observer.Memory(run.owner(label + "-retained")["bytes"])
    retained.population([root, view, index], [view, index])
    witnesses = [run.observer.source_witness(retained, h) for h in (root, view, index)]
    items = catalog(expected_view, indices)
    commands = [command(run.wire, item, view, index) for item in items]
    for ordinal in range(1, len(items) + 1):
        commands += [(147, 1, 2, ref(ordinal)), (147, 1, 3, ref(ordinal))]
    results = run.call(commands, label=label + "-kernels")
    handles = [v["value"] for v in results[:len(items)]]
    physical = run.observer.Memory(run.owner(label + "-results")["bytes"])
    population = physical.population([root, view, index] + handles, [view, index] + handles)
    s.need(len(set([root] + intermediates + [view, index] + handles)) == len(handles) + 6, "fresh interoperability Tensor handles")
    for field in ("storage", "version_handle"):
        tokens = [population[h][field] for h in handles]
        s.need(len(set(tokens)) == len(handles) and not set(tokens).intersection(population[h][field] for h in (root, view, index)),
               "fresh independent result " + field)
    for i, (handle, item) in enumerate(zip(handles, items)):
        s.need(not results[i]["payload"], "fresh result response")
        c.inspect(physical, handle, item[4], results[len(items) + 2 * i], results[len(items) + 2 * i + 1])
    s.need(witnesses == [run.observer.source_witness(physical, h) for h in (root, view, index)],
           "old kernels preserve every original input/root byte and ownership count")
    run.call(commands + [(160, 1, 0, view)], label=label + "-late-rollback", error=7)
    output_witnesses = [run.observer.source_witness(physical, h) for h in handles]
    released = [(147, 1, 5, view), (147, 1, 5, index)]
    for handle in handles:
        released += [(147, 1, 2, handle), (147, 1, 3, handle)]
    replies = run.call(released, label=label + "-release-inputs")
    s.need(all(v["value"] == 1 and not v["payload"] for v in replies[:2]), "last source view and indices released")
    survivors = run.observer.Memory(run.owner(label + "-survivors")["bytes"])
    survivors.population(handles, handles)
    for i, (handle, item) in enumerate(zip(handles, items)):
        c.inspect(survivors, handle, item[4], replies[2 + 2 * i], replies[3 + 2 * i])
    s.need(output_witnesses == [run.observer.source_witness(survivors, h) for h in handles], "all fresh outputs survive source/root reclamation unchanged")
    final = run.call([(147, 1, 5, h) for h in handles], label=label + "-cleanup")
    s.need(all(v["value"] == 1 and not v["payload"] for v in final), "all interoperability outputs released")
    run.observer.Memory(run.owner(label + "-empty")["bytes"]).population([], [])
    return dict(id=label, dtype=dtype, rank=rank, input_rank=rank + 1, root=root, intermediates=intermediates, view=view, indices=index,
                outputs=handles, operations=[item[0] for item in items], old_kernel_results=len(handles),
                source_public_released_before_kernels=True, input_owned_bytes_unchanged=True,
                fresh_outputs_survive_source_reclamation=True, all_owners_reclaimed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.need(__debug__, "assertions enabled"); s.pin_helpers()
    observer = c.load("tests/rankn_views/observer.py", "views_interop_physical")
    cas_module = c.load("tests/rankn_views/owner_cas.py", "views_interop_cas")
    s.need(s.sha((HERE / "build_binding.py").read_bytes()) == INDEX_BINDER, "exact index-view cold binder")
    binder = c.load("tests/rankn_index_views/build_binding.py", "index_views_interop_binding")
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "views_interop_wire")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(c.PINNED) | set(s.PINS) | {"tests/rankn_views/controls.py", "tests/rankn_views/controls_replay.py"}
    names |= {"tests/rankn_index_views/" + name for name in ("build_binding.py", "interop.py", "interop_replay.py")}
    sources = {}
    for name in sorted(names):
        raw = (ROOT / name).read_bytes(); target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw); sources[name] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, literal_oracle=True, actual_torch_reference_used=False))
    cas = cas_module.Writer(args.output / "owner-cas")
    run = s.Run(args.binary.resolve(), args.output / "native", cas, wire, observer)
    cases = []
    try:
        run.call([], label="initialize")
        for dtype in c.WIDTHS:
            for rank in RANKS:
                cases.append(case(run, dtype, rank))
            print(json.dumps(dict(stage="index-views-old-kernel-interop", completed=len(cases), dtype=dtype,
                                  results=sum(row["old_kernel_results"] for row in cases))), flush=True)
        terminal = run.finish()
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "same pinned native build")
        for name, digest in sources.items():
            s.need(s.sha((ROOT / name).read_bytes()) == digest, "executed source unchanged " + name)
        s.need(len(cases) == 36 and sum(row["old_kernel_results"] for row in cases) == 330
               and terminal["frames"] == 217 and terminal["owner_observations"] == 252, "complete fixed compatibility population")
        result = dict(schema="heptatorch.rankn-index-views-interop.v1", status="PASS_RANKN_INDEX_VIEWS_NATIVE_INTEROP", cases=cases,
                      groups=36, old_kernel_results=330, genuine_source_views=144, index_source_views=108, late_refusals=36, termination=terminal,
                      build=bound, owner_cas=cas.report(), native_executed=True, torch_executed=False,
                      actual_torch_reference_used=False, runtime_fallback_used=False, full_pytorch_rewrite_complete=False)
        s.save(args.output / "report.json", result); print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException:
        run.failure(); s.save(args.output / "failure.json", dict(status="FAIL_RANKN_INDEX_VIEWS_NATIVE_INTEROP", completed_groups=len(cases),
                                                                 owner_cas=cas.report(), traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
