#!/usr/bin/env python3
"""Execute all 72 native mixed chains against elementary signed64 arithmetic.

This gate executes HIA; it does not collect or claim a real Torch oracle.
Every raw frame and every selected whole Owner is preserved.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MASK = (1 << 64) - 1
RANKS = (0, 1, 4, 5, 63, 64)
MASK_VALUE = -(1 << 63) + 0xF3
PINS = {
    "tests/rankn_i64_reduce/qualify.py": "3fcd3d84625343a4d1f4bd4c42b536063bfaf459f88fbc38ce17181b047a56b6",
    "tests/rankn_i64_reduce/cases.py": "f6346d92d832036c900ce12a297118b365123b1bcd131816faa8381439b9d219",
    "tests/rankn_i64_reduce/replay.py": "5de3a9369b4b5abe2d0c4b9e6eb29724be95adfa7247eb09a4b11bd65363fee4",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_kernels_v1/build_binding.py": "3dccd96f0720982fb433fec265fac1348fe4ba879376706d04cb96c3f9a19f3d",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative, name):
    path = REPO / relative
    need(sha(path.read_bytes()) == PINS[relative], "unchanged dependency: " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def signed(value):
    value &= MASK
    return value - (1 << 64) if value >> 63 else value


def tensor(shape, values, *, fortran=False, guarded=False, dtype=2):
    shape = list(shape)
    steps = [math.prod(shape[i + 1:]) for i in range(len(shape))]
    if fortran and len(shape) >= 2:
        steps[:2] = [1, 2]
    offset, width = int(guarded), 1 if dtype == 1 else 8
    physical = [0] * (math.prod(shape) + 2 * offset)
    if guarded:
        physical[0], physical[-1] = 101, -102
    for coordinate, value in zip(itertools.product(*(range(n) for n in shape)), values):
        physical[offset + sum(a * b for a, b in zip(coordinate, steps))] = value
    def pack(items):
        return b"".join((v & ((1 << (8 * width)) - 1)).to_bytes(width, "little") for v in items).hex()
    return dict(dtype=dtype, width=width, shape=shape, strides=steps, offset=offset,
                storage_elements=len(physical), physical_hex=pack(physical),
                values=list(values), logical_hex=pack(values))


def recipes(rank, unary, bitwise):
    shape = [] if rank == 0 else [3] if rank == 1 else [2, 3] + [1] * (rank - 2)
    count = math.prod(shape)
    a = tensor(shape, [-(1 << 63), -3, -1, 0, 2, (1 << 63) - 1][:count], guarded=True)
    b = tensor(shape, [7, -8, 9, -10, 11, -12][:count], fortran=True, guarded=True)
    joined_shape = [3] if rank == 0 else [shape[0] * 3] + shape[1:]
    inputs = [a, b, tensor([], [MASK_VALUE], guarded=True),
              tensor([2], [joined_shape[0] - 1, 0], guarded=True), tensor([], [0], guarded=True)]
    joined = a["values"] + b["values"] + a["values"]
    unary_values = [signed(-v if unary == 1 else abs(v) if unary == 2
                           else (v > 0) - (v < 0) if unary == 3 else ~v) for v in joined]
    bit_values = [signed(v & MASK_VALUE if bitwise == 1 else v | MASK_VALUE if bitwise == 2
                        else v ^ MASK_VALUE) for v in unary_values]
    width = math.prod(joined_shape[1:])
    selected = bit_values[-width:] + bit_values[:width]
    outputs = [tensor(joined_shape, joined), tensor(joined_shape, unary_values),
               tensor(joined_shape, bit_values), tensor(joined_shape, [int(v > 0) for v in bit_values], dtype=1),
               tensor([2] + joined_shape[1:], selected), tensor([], [signed(sum(selected))])]
    return inputs, outputs


def chain(run, rank, unary, bitwise, inputs):
    ref = run.wire.reference
    commands = [run.create(row) for row in inputs]
    commands += [(156, 1, 2 if rank == 0 else 1, 3,
                  run.wire.Payload(struct.pack("<3Q", ref(1), ref(2), ref(1))), 0, 0, 0),
                 (157, 1, unary, ref(6)), (158, 1, bitwise, ref(7), ref(3)),
                 (153, 1, 5, ref(8), ref(5)), (154, 1, 1, ref(8), ref(4), 0),
                 (148, 1, 1, ref(10))]
    for ordinal in range(6, 12):
        commands += [(147, 1, 2, ref(ordinal)), (147, 1, 3, ref(ordinal))]
    need(len(commands) == 23, "fixed complete chain length")
    return commands


def inspect(memory, handle, expected, query=None, read=None):
    actual = memory.tensor(handle)
    for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex", "logical_hex"):
        need(actual[key] == expected[key], ("physical tensor", handle, key))
    need(actual["numel"] == math.prod(expected["shape"])
         and actual["storage_bytes"] == expected["storage_elements"] * expected["width"]
         and actual["storage_references"] == 1 and actual["version"] == 0,
         "exact fresh physical extent, ownership and Version")
    if query is not None:
        q = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
        wanted = (1, expected["dtype"], len(expected["shape"]), math.prod(expected["shape"]),
                  expected["offset"], expected["storage_elements"], actual["storage"], actual["version_handle"],
                  0, 0, 0, 0, actual["geometry_hold"], actual["geometry_bytes"],
                  *expected["shape"], *expected["strides"])
        need(q == wanted and query["opcode"] == read["opcode"] == 147
             and query["value"] == read["value"] == handle
             and read["payload"].hex() == expected["logical_hex"],
             "query IDs/geometry bind physical Owner; exact logical read")
    return actual


def case(run, support, rank, unary, bitwise, previous_handles):
    label = f"r{rank:02d}-u{unary}-b{bitwise}"
    inputs, expected = recipes(rank, unary, bitwise)
    commands = chain(run, rank, unary, bitwise, inputs)
    run.call(commands + [(157, 1, 0, run.wire.reference(6))], label=label + "-invalid-unary", error=7)
    run.call(commands + [(155,)], label=label + "-reserved-opcode", error=4)
    records = run.call(commands, label=label + "-chain")
    handles = [record["value"] for record in records[:11]]
    need(len(set(handles)) == 11 and not (set(handles) & previous_handles)
         and all(not r["payload"] and r["value"] >> 24 & 255 == 1 for r in records[:11]),
         "eleven fresh Tensor handles including generation reuse")
    previous_handles.update(handles)
    memory = run.observe.Memory(run.owner(label + "-success", True)["bytes"])
    need(memory.live_tensor_count() == 11, "complete successful live population")
    physical = [inspect(memory, h, row) for h, row in zip(handles[:5], inputs)]
    for index, (handle, row) in enumerate(zip(handles[5:], expected)):
        physical.append(inspect(memory, handle, row, records[11 + 2 * index], records[12 + 2 * index]))
    for field in ("node", "storage", "version_handle"):
        need(len({p[field] for p in physical}) == 11, "eleven independent physical " + field)
    need(len(memory.geometry_holds()) == (7 if rank > 4 else 0), "all live private geometry owners")
    witnesses = [support.input_witness(memory, h) for h in handles[5:]]
    release = [(147, 1, 5, h) for h in handles[:5]]
    for handle in handles[5:]:
        release += [(147, 1, 2, handle), (147, 1, 3, handle)]
    survivors = run.call(release, label=label + "-release-inputs")
    need(all(r["value"] == 1 and not r["payload"] for r in survivors[:5]), "five inputs released")
    after = run.observe.Memory(run.owner(label + "-inputs-released", True)["bytes"])
    need(after.live_tensor_count() == 6 and len(after.geometry_holds()) == (5 if rank > 4 else 0),
         "six outputs survive with their own geometry")
    for index, (handle, row) in enumerate(zip(handles[5:], expected)):
        inspect(after, handle, row, survivors[5 + 2 * index], survivors[6 + 2 * index])
    need(witnesses == [support.input_witness(after, h) for h in handles[5:]],
         "all surviving output-owned descriptor/Storage/Version/geometry bytes unchanged")
    released = run.call([(147, 1, 5, h) for h in handles[5:]], label=label + "-release-outputs")
    need(all(r["value"] == 1 and not r["payload"] for r in released), "all outputs released")
    final = run.observe.Memory(run.owner(label + "-released", True)["bytes"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no public or private geometry leak")
    return dict(id=label, rank=rank, unary=unary, bitwise=bitwise, status="PASS",
                input_handles=handles[:5], output_handles=handles[5:],
                expected_output_logical_hex=[x["logical_hex"] for x in expected],
                guarded_input_storage_equals_creation_payload=True, input_versions_zero=True,
                fresh_tensor_storage_version_count=11, full_owner_snapshots=7)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run without optimization")
    for path, digest in PINS.items():
        need(sha((REPO / path).read_bytes()) == digest, "complete dependency identity " + path)
    binding = load("tests/rankn_kernels_v1/build_binding.py", "mixed_exact_build")
    bound = binding.bind_build(args.build_report.resolve(), args.binary.resolve())
    support = load("tests/rankn_i64_reduce/qualify.py", "mixed_unchanged_live_support")
    wire = load("tests/differentiable_view_native_review/protocol.py", "mixed_unchanged_live_wire")
    observe = load("tests/rankn_tensor/observer.py", "mixed_unchanged_physical_observer")
    args.output.mkdir(parents=True, exist_ok=False)
    source_paths = sorted(set(PINS) | {"tests/rankn_kernels_v1/mixed.py", "tests/rankn_kernels_v1/mixed_replay.py"})
    sources = {}
    for relative in source_paths:
        raw = (REPO / relative).read_bytes()
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        sources[relative] = sha(raw)
    identity = dict(build=bound, sources=sources, expectation="elementary signed64 arithmetic; no Torch oracle")
    save(args.output / "inputs.json", identity)
    active, runs, completed = None, [], 0
    started = time.monotonic()
    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for rank in RANKS:
                active = support.Run(wire, observe, args.binary.resolve(), args.output / f"rank-{rank:02d}")
                active.call([], label="initialize")
                previous_handles = set()
                for unary, bitwise in itertools.product(range(1, 5), range(1, 4)):
                    result = case(active, support, rank, unary, bitwise, previous_handles)
                    stream.write(json.dumps(result, sort_keys=True) + "\n")
                    stream.flush()
                    completed += 1
                pid = active.session.pid
                active.finish()
                need(active.session.frames == 61 and len(active.owners) == 84, "one complete rank session")
                transport_raw = (active.path / "transport/transport.json").read_bytes()
                save(active.path / "termination.json", dict(
                    pid=pid, exit_code=active.session.exit_code, stdout_EOF=True, stderr_EOF=True,
                    pinned_owner_session_finish_returned=True,
                    owner_client_sha256=PINS["tests/differentiable_view_native_review/owner_client.py"],
                    transport_sha256=sha(transport_raw)))
                runs.append(dict(name=active.path.name, rank=rank, frames=61, owner_records=84,
                                 pid=pid, exit_code=active.session.exit_code,
                                 rollback_bytes=active.rollback_bytes))
                active = None
                print(json.dumps(dict(stage="native-mixed-kernels", cases=completed, total=72)), flush=True)
        need(sha(args.binary.read_bytes()) == bound["native_sha256"], "image unchanged after every process")
        report = dict(schema="heptatorch.kernels1466-mixed-native.v1", status="PASS_MIXED_KERNELS_NATIVE",
                      cases=72, full_matrix=True, ranks=list(RANKS), unary_actions=4, bitwise_actions=3,
                      frames=366, owner_observations=504, rejected_transactions=144, derived_results=432,
                      fresh_tensor_storage_versions=792, logical_output_reads=864, native_processes=6,
                      rollback_bytes=sum(r["rollback_bytes"] for r in runs), runs=runs, identity=identity,
                      native_executed=True, actual_torch_reference=False, model_execution_used=False,
                      mathematical_expectation=True, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - started)
        save(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        code = active.failure() if active else None
        save(args.output / "failure.json", dict(status="FAIL_MIXED_KERNELS_NATIVE", completed=completed,
             child_exit=code, identity=identity, traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
