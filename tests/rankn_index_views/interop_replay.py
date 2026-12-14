#!/usr/bin/env python3
"""Pure physical replay of old kernels receiving genuine rank-N view inputs."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / "rankn_views"
RANKS = (0, 1, 3, 4, 62, 63)
INDEX_BINDER = 'f32c7341a81cc78cdb35c65a16b21f962fc03544c0d64b8cb9eb53ab102b0252'
PURE_SHA = "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd"
INTEROP_SHA = "2c1a80245b37a8b5c0cfeafe281d328772cd54558a5c9cccc2372f0b1311dbda"
assert hashlib.sha256((SHARED / "controls_replay.py").read_bytes()).hexdigest() == PURE_SHA
spec = importlib.util.spec_from_file_location("view_interop_pure_wire", SHARED / "controls_replay.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
MASK = (1 << 64) - 1


def wrap(number):
    word = number % (1 << 64)
    return word if word < 1 << 63 else word - (1 << 64)


def c_strides(shape):
    result, step = [0] * len(shape), 1
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = step; step *= shape[axis]
    return result


def encoded(dtype, shape, logical, layout=None, guards=False):
    shape = list(shape); stride = c_strides(shape) if layout is None else list(layout)
    width = r.WIDTH[dtype]; offset = int(guards); count = math.prod(shape)
    raw = bytearray((count + 2 * offset) * width)
    if guards:
        raw[:width] = (101).to_bytes(width, "little")
        raw[-width:] = ((-102) % (1 << (8 * width))).to_bytes(width, "little")
    dense = c_strides(shape)
    for index, value in enumerate(logical):
        position = offset + sum(((index // step) % size) * target for step, size, target in zip(dense, shape, stride))
        raw[position * width:(position + 1) * width] = (value % (1 << (width * 8))).to_bytes(width, "little")
    return dict(dtype=dtype, shape=shape, strides=stride, offset=offset,
                storage_elements=count + 2 * offset, physical_hex=raw.hex())


def literal(dtype, rank):
    shape = [] if not rank else [3] if rank == 1 else [2, 3] + [1] * (rank - 2)
    candidates = {1: [0, 1, 1, 0, 1, 0], 2: [-(1 << 63), -3, -1, 0, 2, (1 << 63) - 1]}
    values = candidates.get(dtype, [37, 74, 111, 148, 185, 222])[:math.prod(shape)]
    root = encoded(dtype, [2] + shape, [17] * math.prod(shape) + values, guards=True)
    permutation = list(range(rank + 1))
    if rank >= 2:
        permutation[1], permutation[2] = permutation[2], permutation[1]
    first = dict(root, shape=[root["shape"][i] for i in permutation],
                 strides=[root["strides"][i] for i in permutation])
    second = dict(first, shape=[1] + first["shape"][1:], offset=1 + math.prod(shape))
    third = dict(second, strides=[2 * math.prod(shape)] + second["strides"][1:])
    viewed = dict(root, shape=third["shape"][1:], strides=third["strides"][1:], offset=1 + math.prod(shape))
    indices = [viewed["shape"][0] - 1, 0] if rank else [0]
    index_row = encoded(2, [len(indices)], indices, guards=True)
    return root, viewed, index_row, indices, (first, second, third)


def logical(row):
    data = bytes.fromhex(row["physical_hex"]); width = r.WIDTH[row["dtype"]]
    result = []
    for coordinate in itertools.product(*(range(n) for n in row["shape"])):
        at = (row["offset"] + sum(i * stride for i, stride in zip(coordinate, row["strides"]))) * width
        result.append(int.from_bytes(data[at:at + width], "little", signed=row["dtype"] == 2))
    return result


def reduced(row, selected, keep, action):
    rank = len(row["shape"]); selected = set(selected); old = logical(row)
    output_shape = [(1 if axis in selected else row["shape"][axis]) for axis in range(rank)] if keep else [row["shape"][axis] for axis in range(rank) if axis not in selected]
    dense = c_strides(row["shape"]); output = []
    for coordinate in itertools.product(*(range(n) for n in output_shape)):
        base, cursor = [0] * rank, 0
        for axis in range(rank):
            if axis not in selected:
                base[axis] = coordinate[axis] if keep else coordinate[cursor]; cursor += 1
        group = []
        ordered = sorted(selected)
        for changing in itertools.product(*(range(row["shape"][axis]) for axis in ordered)):
            point = list(base)
            for axis, value in zip(ordered, changing):
                point[axis] = value
            group.append(old[sum(x * stride for x, stride in zip(point, dense))])
        if action == 1:
            answer = wrap(sum(group))
        elif action == 2:
            answer = wrap(math.prod(group))
        elif action == 3:
            answer = min(group)
        else:
            answer = max(group)
        output.append(answer)
    return encoded(2, output_shape, output)


def operations(row, indices, view, index):
    dtype, shape, values = row["dtype"], row["shape"], logical(row)
    rank = len(shape)
    result = [("copy", (147, 1, 4, view), encoded(dtype, shape, values))]
    if dtype == 2:
        for action in (1, 2, 3, 4):
            result.append((f"all-{action}", (148, 1, action, view), reduced(row, range(rank), False, action)))
        for opcode in (149, 150):
            for action in (1, 2, 3):
                answer = [wrap(value * 2) if action == 1 else 0 if action == 2 else wrap(value ** 2) for value in values]
                layout = row["strides"] if opcode == 150 else None
                result.append((f"binary-{opcode}-{action}", (opcode, 1, action, view, view), encoded(2, shape, answer, layout)))
        for action in (1, 2, 3, 4):
            for keep in (0, 1):
                result.append((f"dimension-{action}-{keep}", (151, 1, action, view, 0, keep, 0, 0),
                               reduced(row, [0] if rank else [], keep, action)))
        axes = [] if not rank else [0] if rank == 1 else [0, rank - 1]
        for action in (1, 3, 4):
            for keep in (0, 1):
                payload = r.Payload(b"".join(struct.pack("<Q", axis) for axis in axes)) if axes else 0
                result.append((f"dimensions-{action}-{keep}", (152, 1, action, view, len(axes), payload, keep, 0),
                               reduced(row, axes, keep, action)))
        for action in (1, 2, 3, 4, 5, 6):
            comparison = 1 if action in (1, 4, 6) else 0
            result.append((f"compare-{action}", (153, 1, action, view, view), encoded(1, shape, [comparison] * len(values), row["strides"])))
    span = math.prod(shape[1:]) if rank else 1
    selected = sum((values[i * span:(i + 1) * span] for i in indices), [])
    result.append(("index-select", (154, 1, 1, view, index, 0), encoded(dtype, [len(indices)] + shape[1:] if rank else [], selected)))
    result.append(("join", (156, 1, 1 if rank else 2, 2, r.Payload(struct.pack("<2Q", view, view)), 0, 0, 0),
                   encoded(dtype, [2 * shape[0]] + shape[1:] if rank else [2], values * 2)))
    if dtype == 2:
        for action in (1, 2, 3, 4):
            if action == 1:
                answer = [wrap(0 - value) for value in values]
            elif action == 2:
                answer = [wrap(value if value >= 0 else -value) for value in values]
            elif action == 3:
                answer = [0 if value == 0 else 1 if value > 0 else -1 for value in values]
            else:
                answer = [wrap((value & MASK) ^ MASK) for value in values]
            result.append((f"unary-{action}", (157, 1, action, view), encoded(2, shape, answer, row["strides"])))
        for action in (1, 2, 3):
            answer = [0] * len(values) if action == 3 else list(values)
            result.append((f"bitwise-{action}", (158, 1, action, view, view), encoded(2, shape, answer, row["strides"])))
    r.need(len(result) == (40 if dtype == 2 else 3), "complete independently enumerated kernel action population")
    return result


def case(session, dtype, rank):
    label = f"index-interop-d{dtype}-r{rank:02d}"
    root_row, viewed, index_row, indices, intermediate_rows = literal(dtype, rank)
    left, right = (1, 2) if rank >= 2 else (0, 0)
    create = [r.creation(root_row), r.transpose(r.ref(1), left, right),
              (160, 1, 2, r.ref(2), 0, 1, 1, 0), (160, 1, 3, r.ref(3), 0, 0, 1, 2),
              (160, 1, 1, r.ref(4), 0, 0, 0, 0), r.creation(index_row)]
    create.extend((147, 1, action, r.ref(ordinal)) for ordinal in (1, 5, 6, 2, 3, 4) for action in (2, 3))
    replies = session.call(create, label + "-create")
    root, first, second, third, view, index = [value["value"] for value in replies[:6]]
    intermediates = [first, second, third]
    r.need(all(not value["payload"] for value in replies[:6]), "all six creation records")
    initial = session.memory(label + "-created")
    initial.population([root] + intermediates + [view, index], [root] + intermediates + [view, index])
    r.tensor(initial, root, root_row, replies[6], replies[7])
    r.tensor(initial, view, viewed, replies[8], replies[9], root)
    r.tensor(initial, index, index_row, replies[10], replies[11])
    for n, (token, expected) in enumerate(zip(intermediates, intermediate_rows)):
        r.tensor(initial, token, expected, replies[12 + n * 2], replies[13 + n * 2], root)
    dropped = session.call([(147, 1, 5, token) for token in [root] + intermediates], label + "-release-root")
    r.need(all(value["value"] == 1 and not value["payload"] for value in dropped), "released public root/intermediate")
    retained = session.memory(label + "-retained")
    owned = retained.population([root, view, index], [view, index])
    r.need(owned[root]["public_count"] == 0 and owned[root]["view_children"] == 1,
           "old kernels receive a genuine view of a privately retained root")
    witnesses = [session.observer.source_witness(retained, h) for h in (root, view, index)]
    specs = operations(viewed, indices, view, index)
    commands = [entry[1] for entry in specs]
    commands += [entry for ordinal in range(1, len(specs) + 1) for entry in ((147, 1, 2, r.ref(ordinal)), (147, 1, 3, r.ref(ordinal)))]
    computed = session.call(commands, label + "-kernels")
    handles = [value["value"] for value in computed[:len(specs)]]
    memory = session.memory(label + "-results")
    population = memory.population([root, view, index] + handles, [view, index] + handles)
    r.need(len(set([root] + intermediates + [view, index] + handles)) == len(handles) + 6, "fresh Tensor identities")
    for field in ("storage", "version_handle"):
        observed = {population[handle][field] for handle in handles}
        r.need(len(observed) == len(handles) and not observed.intersection(population[h][field] for h in (root, view, index)),
               "fresh independent output " + field)
    for number, (handle, (_, _, expected)) in enumerate(zip(handles, specs)):
        r.need(not computed[number]["payload"], "old kernel returns fresh Tensor only")
        r.tensor(memory, handle, expected, computed[len(specs) + 2 * number], computed[len(specs) + 2 * number + 1])
    r.need(witnesses == [session.observer.source_witness(memory, h) for h in (root, view, index)],
           "full root, source-view and index ownership/data bytes remain unchanged")
    session.call(commands + [(160, 1, 0, view)], label + "-late-rollback", 7)
    outputs_before = [session.observer.source_witness(memory, h) for h in handles]
    cleanup_inputs = [(147, 1, 5, view), (147, 1, 5, index)] + [(147, 1, a, h) for h in handles for a in (2, 3)]
    remaining = session.call(cleanup_inputs, label + "-release-inputs")
    r.need(all(value["value"] == 1 and not value["payload"] for value in remaining[:2]), "last view/index released")
    physical = session.memory(label + "-survivors"); physical.population(handles, handles)
    for number, (handle, (_, _, expected)) in enumerate(zip(handles, specs)):
        r.tensor(physical, handle, expected, remaining[2 + 2 * number], remaining[3 + 2 * number])
    r.need(outputs_before == [session.observer.source_witness(physical, h) for h in handles],
           "all output-owned bytes survive source and original root destruction")
    released = session.call([(147, 1, 5, h) for h in handles], label + "-cleanup")
    r.need(all(value["value"] == 1 and not value["payload"] for value in released), "all final public references released")
    session.memory(label + "-empty").population([], [])
    return dict(id=label, dtype=dtype, rank=rank, input_rank=rank + 1, root=root, intermediates=intermediates, view=view, indices=index,
                outputs=handles, operations=[entry[0] for entry in specs], old_kernel_results=len(handles),
                source_public_released_before_kernels=True, input_owned_bytes_unchanged=True,
                fresh_outputs_survive_source_reclamation=True, all_owners_reclaimed=True)


def verify(execution, build_report):
    report, inputs = r.document(execution / "report.json"), r.document(execution / "inputs.json")
    r.need(report["schema"] == "heptatorch.rankn-index-views-interop.v1" and report["status"] == "PASS_RANKN_INDEX_VIEWS_NATIVE_INTEROP"
           and report["native_executed"] is True, "native interoperability execution provenance")
    for name in ("torch_executed", "actual_torch_reference_used", "runtime_fallback_used", "full_pytorch_rewrite_complete"):
        r.need(report[name] is False, "bounded literal compatibility claim")
    pins = dict(r.PINS, **{"tests/rankn_views/controls.py": r.CONTROLLER, "tests/rankn_views/controls_replay.py": PURE_SHA,
                           "tests/rankn_index_views/build_binding.py": INDEX_BINDER,
                           "tests/rankn_index_views/interop.py": INTEROP_SHA,
                           "tests/rankn_index_views/interop_replay.py": r.sha(r.read(Path(__file__)))})
    r.need(inputs["sources"] == pins and inputs["literal_oracle"] is True and inputs["actual_torch_reference_used"] is False,
           "exact native source population and literal oracle scope")
    producer = execution / "producer"
    for name, digest in pins.items():
        r.need(r.sha(r.read(producer / name)) == digest, "original producer bytes " + name)
    binder = r.load(producer / "tests/rankn_index_views/build_binding.py", INDEX_BINDER, "interop_archive_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    r.need(inputs["build"] == report["build"] and set(bound) == set(inputs["build"]), "exact selected cold build")
    for key, value in bound.items():
        if key != "report_path":
            r.need(report["build"][key] == value, "complete native build " + key)
    observer = r.load(producer / "tests/rankn_views/observer.py", r.PINS["tests/rankn_views/observer.py"], "interop_archive_owner")
    store_module = r.load(producer / "tests/rankn_views/owner_cas.py", r.PINS["tests/rankn_views/owner_cas.py"], "interop_archive_cas")
    cas = store_module.Reader(execution / "owner-cas")
    session = r.Session(execution / "native", bound, observer, cas, dict(report["termination"], name="native"))
    session.call([], "initialize")
    cases = [case(session, dtype, rank) for dtype in r.WIDTH for rank in RANKS]
    session.finish()
    r.need(cases == report["cases"] and report["groups"] == len(cases) == 36
           and report["old_kernel_results"] == sum(case["old_kernel_results"] for case in cases) == 330
           and report["genuine_source_views"] == 144 and report["index_source_views"] == 108 and report["late_refusals"] == session.refusals == 36,
           "complete finite kernel/lifetime population")
    r.need((session.at, session.owner_at) == (217, 252) and session.readonly == 0, "all raw frames and physical Owners")
    owners = {p.stem for p in (execution / "owner-cas/owners").iterdir()}
    blocks = list((execution / "owner-cas/blocks").iterdir())
    r.need(owners == cas.used_owners and {p.stem for p in blocks} == cas.used_blocks, "every original Owner and raw block consumed")
    store = dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=65536, unique_blocks=len(blocks), unique_owners=len(owners),
                 actual_observations=session.owner_at, cumulative_raw_bytes=session.observed_bytes,
                 stored_compressed_block_bytes=sum(p.stat().st_size for p in blocks), full_raw_owner_bytes_retained=True)
    r.need(report["owner_cas"] == store, "complete physical evidence census")
    return dict(status="PASS_RANKN_INDEX_VIEWS_INTEROP_PURE_REPLAY", groups=36, old_kernel_results=330,
                genuine_source_views=144, index_source_views=108, late_refusals=36, frames=session.at, owner_observations=session.owner_at,
                rollback_bytes=session.rollback, cumulative_owner_bytes=session.observed_bytes,
                native_children=1, all_requests_reconstructed=True, all_owner_bytes_verified=True,
                all_sources_and_outputs_reclaimed=True, source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                native_executed=False, torch_executed=False, controller_imported=False, full_pytorch_rewrite_complete=False,
                execution_report_sha256=r.sha(r.read(execution / "report.json")), reader_sha256=r.sha(r.read(Path(__file__))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); r.need(__debug__ and not args.output.exists(), "assertions and fresh replay output")
    result = verify(args.execution.resolve(), args.build_report.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
