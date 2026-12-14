#!/usr/bin/env python3
"""Native view lifetimes, malformed requests and real child memory pressure.

Expected bytes come from fixed literals and elementary permutations, not Torch.
The test controller is never a runtime implementation or execution fallback.
"""
import argparse
import collections
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import resource
import struct
import time
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MASK = (1 << 64) - 1
WIDTHS = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
RANKS = (0, 1, 4, 5, 63, 64)
BULK = 512
PINNED = {
    "tests/rankn_views/support.py": "e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_views/build_binding.py": "6a851e1e46f688e0753b6ba6a197fe78c2fbf56fc61768fd14997d58f5982891",
}


def load(relative, name):
    path = REPO / relative
    if relative in PINNED:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == PINNED[relative], relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s = load("tests/rankn_views/support.py", "views_control_transport")


def recipe(dtype, rank):
    shape = [] if rank == 0 else [3] if rank == 1 else [2, 3] + [1] * (rank - 2)
    strides = [] if rank == 0 else [2] if rank == 1 else [7, 2] + [1] * (rank - 2)
    storage = 3 if rank == 0 else 7 if rank == 1 else 14
    width = WIDTHS[dtype]
    raw = b"".join(((i * 37 + 2) % (1 << (8 * width))).to_bytes(width, "little") for i in range(storage))
    return dict(dtype=dtype, shape=shape, strides=strides, offset=1,
                storage_elements=storage, physical_hex=raw.hex())


def rearrange(row, order):
    return dict(row, shape=[row["shape"][i] for i in order], strides=[row["strides"][i] for i in order])


def swapped(row, a, b):
    rank = len(row["shape"])
    order = list(range(rank))
    if rank:
        a, b = a % rank, b % rank
        order[a], order[b] = order[b], order[a]
    return rearrange(row, order)


def snapshot(row):
    width, raw = WIDTHS[row["dtype"]], bytes.fromhex(row["physical_hex"])
    logical = bytearray()
    for point in itertools.product(*(range(n) for n in row["shape"])):
        at = width * (row["offset"] + sum(x * y for x, y in zip(point, row["strides"])))
        logical += raw[at:at + width]
    return dict(shape=row["shape"], strides=row["strides"], offset=row["offset"],
                numel=math.prod(row["shape"]), width=width, storage_bytes=len(raw),
                physical_hex=raw.hex(), logical_hex=logical.hex())


def inspect(memory, handle, row, query, read, base=0):
    actual, wanted = memory.tensor(handle), snapshot(row)
    s.need(actual["dtype"] == row["dtype"] and actual["version"] == 0,
           "literal dtype and unmodified shared Version")
    for key, value in wanted.items():
        s.need(actual[key] == value, ("literal permutation", key, handle))
    s.need(actual["is_view"] is bool(base) and actual["base_handle"] == base,
           "genuine view and non-owning actual root identity")
    words = [1, row["dtype"], len(row["shape"]), wanted["numel"], row["offset"], row["storage_elements"],
             actual["storage"], actual["version_handle"], 0, 0, int(bool(base)), base,
             actual["geometry_hold"], actual["geometry_bytes"], *row["shape"], *row["strides"]]
    s.need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
           "public query/read exact handle binding")
    s.need(query["payload"] == struct.pack("<" + "Q" * len(words), *words)
           and read["payload"].hex() == wanted["logical_hex"], "every query field and logical byte")
    return actual


def view(wire, handle, action=1, dimensions=(0, 0)):
    return s.operation(wire, handle, dict(action=action, dims=list(dimensions)))


def chain_commands(wire, handle, rank):
    commands = [view(wire, handle, 1, (0, rank - 1))]
    commands += [(147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1)),
                 view(wire, wire.reference(1), 2, reversed(range(rank))),
                 (147, 1, 2, wire.reference(4)), (147, 1, 3, wire.reference(4)),
                 view(wire, wire.reference(4)),
                 (147, 1, 2, wire.reference(7)), (147, 1, 3, wire.reference(7))]
    return commands


def chain(run, dtype, rank):
    label = f"chain-d{dtype}-r{rank:02d}"
    row = recipe(dtype, rank)
    first = run.call([s.create(run.wire, row), (147, 1, 2, run.wire.reference(1)),
                      (147, 1, 3, run.wire.reference(1))], label=label + "-create")
    root = first[0]["value"]
    initial = run.observer.Memory(run.owner(label + "-created")["bytes"])
    inspect(initial, root, row, first[1], first[2])
    initial.population([root], [root])
    witness = run.observer.source_witness(initial, root)
    one = swapped(row, 0, rank - 1)
    two = rearrange(one, list(reversed(range(rank))))
    expected = (one, two, two)
    commands = chain_commands(run.wire, root, rank)
    values = run.call(commands, label=label + "-views")
    live = run.observer.Memory(run.owner(label + "-all-live")["bytes"])
    handles = []
    for i, value in enumerate(expected):
        result, query, read = values[3 * i:3 * i + 3]
        s.need(not result["payload"], "view result contains only a Tensor handle")
        handle = result["value"]
        inspect(live, handle, value, query, read, root)
        handles.append(handle)
    s.need(len(set([root] + handles)) == 4, "fresh distinct root and three views")
    live.population([root] + handles, [root] + handles)
    run.observer.unchanged_source(witness, run.observer.source_witness(live, root), 3)
    run.call(commands + [(159, 1, 0, root, 0, 0, 0, 0)], label=label + "-late-rollback", error=7)
    released = run.call([(147, 1, 5, root), (147, 1, 5, handles[0])], label=label + "-release-root-intermediate")
    s.need(all(r["value"] == 1 and not r["payload"] for r in released), "public releases")
    kept = run.observer.Memory(run.owner(label + "-root-retained")["bytes"])
    retained = kept.population([root] + handles[1:], handles[1:])[root]
    s.need(retained["public_count"] == 0 and retained["view_children"] == 2,
           "original root survives through exactly two flattened edges")
    after = run.observer.source_witness(kept, root)
    adjusted = dict(witness)
    node = list(witness["node"]); node[25] = 0
    adjusted["node"] = tuple(node)
    run.observer.unchanged_source(adjusted, after, 2)
    run.call([view(run.wire, root)], label=label + "-stale-root", error=1)
    queries = [(147, 1, action, h) for h in handles[1:] for action in (2, 3)]
    survivors = run.call(queries, label=label + "-survivors", readonly=True)
    surviving = run.observer.Memory(run.owner(label + "-survivors-physical")["bytes"])
    surviving.population([root] + handles[1:], handles[1:])
    for i, h in enumerate(handles[1:]):
        inspect(surviving, h, expected[i + 1], survivors[2 * i], survivors[2 * i + 1], root)
    cleanup = run.call([(147, 1, 5, h) for h in handles[1:]], label=label + "-cleanup")
    s.need(all(r["value"] == 1 and not r["payload"] for r in cleanup), "last view releases")
    run.observer.Memory(run.owner(label + "-empty")["bytes"]).population([], [])
    return dict(id=label, dtype=dtype, rank=rank, root=root, views=handles,
                literal_bytes=True, true_flattened_root=True, all_owners_reclaimed=True)


def protocol(run):
    wire, row = run.wire, recipe(2, 5)
    first = run.call([s.create(wire, row), (147, 1, 2, wire.reference(1)),
                      (147, 1, 3, wire.reference(1))], label="protocol-create")
    root = first[0]["value"]
    memory = run.observer.Memory(run.owner("protocol-created")["bytes"])
    tensor = inspect(memory, root, row, first[1], first[2]); memory.population([root], [root])
    witness = run.observer.source_witness(memory, root)
    refusals = []

    def reject(label, commands, status):
        run.call(commands, label=label, error=status)
        refusals.append(dict(label=label, status=status))

    for action in (1, 2):
        original = view(wire, root, action, (0, 1) if action == 1 else range(5))
        for value in (0, 2, MASK):
            bad = list(original); bad[1] = value
            reject(f"protocol-version-a{action}-{value}", [bad], 7)
        for field in (6, 7):
            for value in (1, MASK):
                bad = list(original); bad[field] = value
                reject(f"protocol-reserved-a{action}-w{field}-{value}", [bad], 7)
        wrong = (0, MASK, tensor["storage"], tensor["version_handle"], tensor["geometry_hold"],
                 tensor["geometry_storage"], wire.reference(1))
        for index, value in enumerate(wrong):
            bad = list(original); bad[3] = value
            reject(f"protocol-handle-a{action}-{index}", [bad], 1)
    for action in (0, 3, MASK):
        reject(f"protocol-action-{action}", [(159, 1, action, root, 0, 0, 0, 0)], 7)
    for index, pair in enumerate(((-6, 0), (5, 0), (0, -6), (0, 5),
                                  (-(1 << 63), 0), ((1 << 63) - 1, 0),
                                  (0, -(1 << 63)), (0, (1 << 63) - 1))):
        reject(f"protocol-transpose-domain-{index}", [view(wire, root, 1, pair)], 2)
    for index, axes in enumerate(([-6, 1, 2, 3, 4], [5, 1, 2, 3, 4],
                                 [0, 1, 2, 3, -(1 << 63)], [0, 1, 2, 3, (1 << 63) - 1])):
        reject(f"protocol-permute-domain-{index}", [view(wire, root, 2, axes)], 2)
    for index, axes in enumerate(([0, 0, 2, 3, 4], [0, -5, 2, 3, 4],
                                 [4, 3, 2, 1, -1], [0, 1, 2, 3, -2])):
        reject(f"protocol-permute-duplicate-{index}", [view(wire, root, 2, axes)], 7)
    for count in (0, 4, 6, MASK):
        bad = list(view(wire, root, 2, range(5))); bad[5] = count
        reject(f"protocol-permute-count-{count}", [bad], 7)
    for pointer in (0, 32, 95, 96, 97, 1 << 63, MASK - 7, MASK):
        reject(f"protocol-payload-{pointer}", [(159, 1, 2, root, pointer, 5, 0, 0)], 100)
    short = list(view(wire, root, 2, range(4))); short[5] = 5
    reject("protocol-payload-short", [short], 100)
    reject("protocol-payload-before-entire-table", [(159, 1, 2, root, 96, 5, 0, 0), (147, 1, 2, root)], 100)
    for name, command, status in (
        ("version-before-handle", (159, 0, 1, 0, MASK, MASK, 0, 0), 7),
        ("action-before-handle", (159, 1, 0, 0, MASK, MASK, 0, 0), 7),
        ("reserved-before-handle", (159, 1, 1, 0, 0, 0, 1, 0), 7),
        ("handle-before-count", (159, 1, 2, 0, 0, 0, 0, 0), 1),
    ): reject("protocol-" + name, [command], status)
    reject("protocol-axis-before-duplicate", [view(wire, root, 2, [5, 0, 0, 3, 4])], 2)
    reject("protocol-duplicate-before-axis", [view(wire, root, 2, [0, 0, 5, 3, 4])], 7)
    scalar_row = recipe(2, 0)
    scalar = run.call([s.create(wire, scalar_row)], label="protocol-scalar-create")[0]["value"]
    scalar_memory = run.observer.Memory(run.owner("protocol-scalar-live")["bytes"])
    scalar_memory.population([root, scalar], [root, scalar])
    for name, command, status in (
        ("scalar-count", view(wire, scalar, 2, [0]), 7),
        ("scalar-empty-payload", (159, 1, 2, scalar, 0, 0, 0, 0), 100),
        ("scalar-first-axis", view(wire, scalar, 1, (1, 0)), 2),
        ("scalar-second-axis", view(wire, scalar, 1, (0, -2)), 2),
    ): reject("protocol-" + name, [command], status)
    grad = run.call([wire.tensor((2,), (2, -3), requires=1)], label="protocol-grad-create")[0]["value"]
    grad_memory = run.observer.Memory(run.owner("protocol-grad-live")["bytes"])
    grad_node = grad_memory.node(grad_memory.row(1, grad)[6])
    s.need(grad_node[4] == 1 and grad_node[72] == 0 and grad_node[1] == 2,
           "actual legacy source requires gradients")
    reject("protocol-noAD-transpose", [view(wire, grad, 1, (0, 0))], 7)
    reject("protocol-noAD-permute", [view(wire, grad, 2, [0])], 7)
    reject("protocol-noAD-before-axis", [view(wire, grad, 1, (MASK >> 1, 0))], 7)
    for name, commands, status in (
        ("view-version", [view(wire, root), (159, 0, 1, root)], 7),
        ("new-root-view-action", [s.create(wire, recipe(2, 64)), view(wire, wire.reference(1)), (159, 1, 0, root)], 7),
        ("release-root-use", [(147, 1, 5, root), view(wire, root)], 1),
        ("view-release-use", [view(wire, root), (147, 1, 5, wire.reference(1)), view(wire, wire.reference(1))], 1),
        ("legacy-mutation-axis", [(12, grad, 0, wire.bits(17)), view(wire, root), view(wire, root, 1, (5, 0))], 2),
        ("forward-reference", [view(wire, wire.reference(2)), s.create(wire, row)], 1),
        ("absent-reference", [view(wire, root), view(wire, wire.reference(16383))], 1),
        ("view-reserved-opcode", [view(wire, root), (155, 1, 1, root)], 4),
        ("view-bad-payload", [view(wire, root), (159, 1, 2, root, 0, 5, 0, 0)], 100),
    ): reject("protocol-late-" + name, commands, status)
    query, read = run.call([(147, 1, 2, root), (147, 1, 3, root)], label="protocol-source-survives", readonly=True)
    unchanged = run.observer.Memory(run.owner("protocol-source-physical")["bytes"])
    inspect(unchanged, root, row, query, read)
    s.need(run.observer.source_witness(unchanged, root) == witness, "source-owned bytes survive all protocol refusals")
    recover = [view(wire, root, 1, (-1, 0)), (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1)),
               view(wire, wire.reference(1), 2, [-1, -2, -3, -4, -5]),
               (147, 1, 2, wire.reference(4)), (147, 1, 3, wire.reference(4))]
    values = run.call(recover, label="protocol-recovery")
    memory = run.observer.Memory(run.owner("protocol-recovery-physical")["bytes"])
    expected = swapped(row, -1, 0)
    a, b = values[0]["value"], values[3]["value"]
    inspect(memory, a, expected, values[1], values[2], root)
    inspect(memory, b, rearrange(expected, list(reversed(range(5)))), values[4], values[5], root)
    s.need(len({root, scalar, grad, a, b}) == 5, "fresh successful recovery identities")
    run.observer.unchanged_source(witness, run.observer.source_witness(memory, root), 2)
    release = run.call([(147, 1, 5, h) for h in (a, b, grad, scalar, root)], label="protocol-cleanup")
    s.need(all(r["value"] == 1 and not r["payload"] for r in release), "protocol cleanup")
    run.observer.Memory(run.owner("protocol-empty")["bytes"]).population([], [])
    return dict(refusals=refusals, status_counts=dict(collections.Counter(str(r["status"]) for r in refusals)),
                recovery_views=2, all_owners_reclaimed=True)


def proc(run, name):
    result = {}
    for kind in ("status", "limits", "maps"):
        raw = Path(f"/proc/{run.session.pid}/{kind}").read_bytes()
        filename = name + "-" + kind + ".txt"
        (run.path / filename).write_bytes(raw)
        result[kind] = dict(file=filename, bytes=len(raw), sha256=s.sha(raw))
    return result


def vm_size(raw, pid):
    lines = raw.decode().splitlines()
    s.need([line.split()[1:] for line in lines if line.startswith("Pid:")] == [[str(pid)]], "saved native PID")
    values = [line.split()[1:] for line in lines if line.startswith("VmSize:")]
    s.need(len(values) == 1 and len(values[0]) == 2 and values[0][1] == "kB", "actual Linux VmSize")
    return int(values[0][0]) * 1024


def pressure(run, dtype, action):
    wire, row = run.wire, recipe(dtype, 64)
    run.call([], label="resource-initialize")
    created = run.call([s.create(wire, row), (147, 1, 2, wire.reference(1)),
                        (147, 1, 3, wire.reference(1))], label="resource-create")
    root = created[0]["value"]
    state = run.owner("resource-created")
    memory = run.observer.Memory(state["bytes"])
    inspect(memory, root, row, created[1], created[2]); memory.population([root], [root])
    witness = run.observer.source_witness(memory, root)
    dimensions = (0, 63) if action == 1 else list(reversed(range(64)))
    wanted = swapped(row, 0, 63) if action == 1 else rearrange(row, list(reversed(range(64))))
    commands = [view(wire, root, action, dimensions) for _ in range(BULK)]
    request = wire.packet(commands)
    original = resource.prlimit(run.session.pid, resource.RLIMIT_AS)
    observations = {"before": proc(run, "resource-before")}
    auxv = Path(f"/proc/{run.session.pid}/auxv").read_bytes()
    (run.path / "resource-auxv.bin").write_bytes(auxv)
    pairs = list(struct.iter_unpack("<QQ", auxv))
    s.need(pairs[-1] == (0, 0) and [value for key, value in pairs if key == 6] == [4096], "actual native page size")
    vm = vm_size((run.path / observations["before"]["status"]["file"]).read_bytes(), run.session.pid)
    page = lambda size: (size + 4095) & -4096
    response_bytes = 32 + BULK * 32
    allowance = page(state["length"]) + page(len(request)) + page(response_bytes) + page(5056) + 65536
    limit = page(vm + allowance)
    s.need((original[0] == -1 or limit < original[0]) and (original[1] == -1 or limit <= original[1]),
           "only lower this owned child's soft address-space limit")
    try:
        resource.prlimit(run.session.pid, resource.RLIMIT_AS, (limit, original[1]))
        observations["restricted"] = proc(run, "resource-restricted")
        s.need(resource.prlimit(run.session.pid, resource.RLIMIT_AS) == (limit, original[1]), "actual imposed child limit")
        query, read = run.call([(147, 1, 2, root), (147, 1, 3, root)], label="resource-baseline-query", readonly=True)
        inspect(memory, root, row, query, read)
        observations["baseline"] = proc(run, "resource-baseline")
        run.call(commands, label="resource-allocation-refusal", error=3)
        observations["refused"] = proc(run, "resource-refused")
    finally:
        resource.prlimit(run.session.pid, resource.RLIMIT_AS, original)
    observations["restored"] = proc(run, "resource-restored")
    s.need(resource.prlimit(run.session.pid, resource.RLIMIT_AS) == original, "original child limit restored")
    recovered = run.call(commands, label="resource-identical-request-recovery")
    s.need(wire.packet(commands) == request, "exact failed request retries unchanged")
    values = [entry["value"] for entry in recovered]
    s.need(len(set([root] + values)) == BULK + 1 and all(not entry["payload"] for entry in recovered),
           "every recovered result is a fresh Tensor")
    recovered_state = run.owner("resource-recovered")
    live = run.observer.Memory(recovered_state["bytes"])
    live.population([root] + values, [root] + values)
    run.observer.unchanged_source(witness, run.observer.source_witness(live, root), BULK)
    s.need(recovered_state["length"] > limit - vm, "successful larger Owner alone exceeds restricted growth allowance")
    replies = run.call([(147, 1, a, h) for h in values for a in (2, 3)], label="resource-recovered-read", readonly=True)
    for i, h in enumerate(values):
        inspect(live, h, wanted, replies[2 * i], replies[2 * i + 1], root)
    released = run.call([(147, 1, 5, h) for h in [root] + values], label="resource-cleanup")
    s.need(all(value["value"] == 1 and not value["payload"] for value in released), "all resource-case releases")
    run.observer.Memory(run.owner("resource-empty")["bytes"]).population([], [])
    record = dict(dtype=dtype, action=action, rank=64, bulk_views=BULK, pid=run.session.pid,
                  source=root, views=values, original_limit=list(original), restricted_soft_limit=limit,
                  vm_size_before=vm, initial_owner_bytes=state["length"], allowance_bytes=allowance,
                  response_bytes=response_bytes, request_bytes=len(request), request_sha256=s.sha(request),
                  larger_owner_bytes=recovered_state["length"], auxiliary_vector_sha256=s.sha(auxv),
                  actual_limited_query_succeeded=True, observed_allocation_status=3,
                  identical_request_recovered=True, allocation_syscall_trace_captured=False,
                  proof_scope="actual child RLIMIT_AS refusal and same-process recovery, not an immutable admission bound",
                  proc_observations=observations, all_owners_reclaimed=True)
    s.save(run.path / "resource.json", record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.need(__debug__, "assertions must be enabled"); s.pin_helpers()
    observer = load("tests/rankn_views/observer.py", "views_control_physical")
    cas_module = load("tests/rankn_views/owner_cas.py", "views_control_cas")
    binder = load("tests/rankn_views/build_binding.py", "views_control_binding")
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "views_control_wire")
    bound = binder.bind_build(args.build_report.resolve(), args.binary.resolve())
    args.output.mkdir(parents=True, exist_ok=False)
    names = set(PINNED) | set(s.PINS) | {"tests/rankn_views/controls.py", "tests/rankn_views/controls_replay.py"}
    sources = {}
    for name in sorted(names):
        raw = (REPO / name).read_bytes(); target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(raw); sources[name] = s.sha(raw)
    s.save(args.output / "inputs.json", dict(build=bound, sources=sources, pinned_helpers=PINNED,
                                            literal_oracle=True, actual_torch_reference_used=False))
    cas = cas_module.Writer(args.output / "owner-cas")
    sessions, chains, resources, run = [], [], [], None
    started = time.monotonic()
    try:
        run = s.Run(args.binary.resolve(), args.output / "regular", cas, wire, observer)
        run.call([], label="initialize")
        for dtype in WIDTHS:
            for rank in RANKS:
                chains.append(chain(run, dtype, rank))
        protocol_result = protocol(run)
        terminal = run.finish(); terminal["name"] = run.path.name; sessions.append(terminal); run = None
        print(json.dumps(dict(stage="views-controls-regular", chains=len(chains), protocol_refusals=len(protocol_result["refusals"]),
                              frames=terminal["frames"], owners=terminal["owner_observations"])), flush=True)
        for dtype in WIDTHS:
            for action in (1, 2):
                run = s.Run(args.binary.resolve(), args.output / f"resource-d{dtype}-a{action}", cas, wire, observer)
                resources.append(pressure(run, dtype, action))
                terminal = run.finish(); terminal["name"] = run.path.name; sessions.append(terminal); run = None
                print(json.dumps(dict(stage="views-controls-memory", completed=len(resources), dtype=dtype, action=action,
                                      limit=resources[-1]["restricted_soft_limit"], recovery_views=BULK)), flush=True)
        s.need(binder.bind_build(args.build_report.resolve(), args.binary.resolve()) == bound, "same complete cold image")
        for name, digest in sources.items():
            s.need(s.sha((REPO / name).read_bytes()) == digest, "unchanged executed producer " + name)
        report = dict(schema="heptatorch.rankn-views-controls.v1", status="PASS_RANKN_VIEWS_NATIVE_CONTROLS",
                      chains=chains, protocol=protocol_result, resources=resources, sessions=sessions,
                      frames=sum(v["frames"] for v in sessions), owner_observations=sum(v["owner_observations"] for v in sessions),
                      rollback_bytes=sum(v["rollback_bytes"] for v in sessions), readonly_bytes=sum(v["readonly_bytes"] for v in sessions),
                      literal_view_chains=36, resource_cases=12, actual_allocation_refusals=12,
                      same_process_recoveries=12, recovered_bulk_views=12 * BULK,
                      build=bound, owner_cas=cas.report(), native_executed=True, torch_executed=False,
                      actual_torch_reference_used=False, runtime_fallback_used=False, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - started)
        s.save(args.output / "report.json", report); print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        if run is not None:
            run.failure()
        s.save(args.output / "failure.json", dict(status="FAIL_RANKN_VIEWS_NATIVE_CONTROLS", completed_chains=len(chains),
                                                 completed_resources=len(resources), sessions=sessions,
                                                 owner_cas=cas.report(), traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
