#!/usr/bin/env python3
"""Actual Softsign ownership, saved-version, dtype and allocation-refusal gates."""
import json
import math
from pathlib import Path
import resource
import struct

_state = None
_counters = None

def configure(state, counters):
    global _state, _counters, need, tensor, snapshot, logical_raw, release, dump, vm_size, sha
    _state, _counters = state, counters
    strict = state["strict"]
    need, tensor, snapshot = state["project"].need, strict.tensor, strict.snapshot
    logical_raw, release, dump = strict.logical_raw, strict.release, strict.dump
    vm_size, sha = strict.vm_size, strict.sha

def check_tensor(ctx, native, handle, expected):
    from_types = _state["check_result"]
    return from_types(_state, native, handle, expected, "lifecycle-result", _counters)

def lifecycle(torch, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    results = []
    geometries = (
        ("overlap", (33, 3), (0, 1), (1, 33), 3),
        ("dense-singleton", (2, 1, 3), (1, 100, 2), (1, 100, 2), 6),
        ("empty", (2, 0), (1, 2), (1, 2), 4),
    )
    for label, shape, input_strides, seed_strides, extent in geometries:
        for mode in ("repeat", "release-root-first", "saved-version"):
            native.phase = "lifecycle-" + label + "-" + mode
            first = native.frames + 1
            baseline = life.counts(native.owner(), memory)
            source = struct.pack("<f", 0.5) * extent
            seed_extent = 4 if math.prod(shape) == 0 else 1 + sum((n - 1) * s for n, s in zip(shape, seed_strides))
            seed_raw = struct.pack("<f", 2.0) * seed_extent
            tr = tensor(torch, source).requires_grad_()
            tv = torch.as_strided(tr, shape, input_strides, 0)
            tv.retain_grad()
            tsr = tensor(torch, seed_raw)
            ts = torch.as_strided(tsr, shape, seed_strides, 0)
            ty = torch.nn.functional.softsign(tv)
            root = prod.create(wire, native, 0, (extent,), source, 1)
            view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
            need(native.run([(93, view)])[0]["value"] == 1, "lifecycle retain_grad")
            target = native.run([(3, 65551, view)])[0]["value"]
            seed_root = prod.create(wire, native, 0, (seed_extent,), seed_raw, 0)
            seed = native.run([old.view_packet(wire, seed_root, shape, seed_strides, 0)])[0]["value"]
            rounds = []
            root_live = True
            if mode == "release-root-first":
                release(native, root)
                root_live = False
                native.error([(13, root)], 1)
            if mode == "saved-version":
                need(native.run([(95, root, 0x3f800000)])[0]["value"] == root,
                     "public in-place source mutation")
                with torch.no_grad():
                    tr.add_(1)
                refused = False
                try:
                    ty.backward(ts, retain_graph=True)
                except RuntimeError:
                    refused = True
                need(refused, "actual Torch saved-version refusal")
                native.error([(29, target, seed)], 6)
                need(prod.meta(wire, native, root)["version"] == 1,
                     "shared source Version increments exactly once")
            else:
                for number in range(2 if mode == "repeat" else 1):
                    ty.backward(ts, retain_graph=True)
                    need(native.run([(29, target, seed)])[0]["value"] == 1,
                         "lifecycle actual backward")
                    root_hex = logical_raw(tr.grad).hex()
                    if root_live:
                        row = native.run([(11, root)])[0]
                        need(row["value"] == extent and row["payload"].hex() == root_hex,
                             "exact accumulated root gradient")
                    retained = native.run([(91, view)])[0]["value"]
                    expected = snapshot(tv.grad)
                    check_tensor(ctx, native, retained, expected)
                    release(native, retained)
                    rounds.append(dict(round=number + 1, root_gradient_hex=root_hex,
                                       retained_gradient=expected))
            release(native, target, seed, seed_root, view)
            if root_live:
                release(native, root)
            native.error([(3, 65551, view)], 1)
            terminal = life.counts(native.owner(), memory)
            life.assert_results(baseline, terminal, 0)
            results.append(dict(name=label, mode=mode, rounds=rounds,
                                first_frame=first, last_frame=native.frames,
                                terminal_counts=terminal))
    for label, shape in (("scalar", ()), ("tail17", (17,)), ("empty", (0,))):
        native.phase = "lifecycle-direct-leaf-" + label
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        count = math.prod(shape)
        source = struct.pack("<f", 0.5) * count
        seed_raw = struct.pack("<f", 2.0) * count
        tr = tensor(torch, source).reshape(shape).clone().requires_grad_()
        tr.retain_grad()
        ts = tensor(torch, seed_raw).reshape(shape)
        ty = torch.nn.functional.softsign(tr)
        need(tr.is_leaf, "actual direct-leaf reference remains a leaf")
        root = prod.create(wire, native, 0, shape, source, 1)
        root_meta = prod.meta(wire, native, root)
        need(native.run([(93, root)])[0]["value"] == 1, "direct-leaf retain_grad")
        target = native.run([(3, 65551, root)])[0]["value"]
        seed = prod.create(wire, native, 0, shape, seed_raw, 0)
        seed_meta = prod.meta(wire, native, seed)
        handles, rounds = [], []
        first_meta = first_torch = None
        for number in range(2):
            ty.backward(ts, retain_graph=True)
            need(native.run([(29, target, seed)])[0]["value"] == 1,
                 "actual first and repeated direct-leaf backward")
            expected = snapshot(tr.grad)
            need(expected["version"] == number + 1,
                 "Torch composite first two-edge merge and later leaf accumulation Versions")
            gradient = native.run([(91, root)])[0]["value"]
            handles.append(gradient)
            check_tensor(ctx, native, gradient, expected)
            meta = prod.meta(wire, native, gradient)
            need(all(meta[key] != old_meta[key] for old_meta in (root_meta, seed_meta)
                     for key in ("storage_id", "version_id")),
                 "owned composite gradient Storage and Version are independent of input and seed")
            if first_meta is None:
                first_meta, first_torch = meta, tr.grad
            else:
                need(gradient == handles[0] and tr.grad is first_torch
                    and all(meta[key] == first_meta[key]
                    for key in ("storage_id", "version_id")),
                    "second backward mutates the existing leaf gradient and repeated public lookup is idempotent")
                check_tensor(ctx, native, handles[0], snapshot(first_torch))
            need(prod.meta(wire, native, root) == root_meta
                 and prod.physical(native, memory, root, root_meta)[0] == source
                 and prod.meta(wire, native, seed) == seed_meta
                 and prod.physical(native, memory, seed, seed_meta)[0] == seed_raw
                 and tr._version == ts._version == 0,
                 "both real edge contributions preserve the source and incoming seed")
            rounds.append(dict(round=number + 1, gradient=expected,
                               public_handle=gradient, storage_id=meta["storage_id"],
                               version_id=meta["version_id"]))
        # Opcode 91 publishes the same live tensor handle again. It does not
        # acquire another public reference. Prove that duplicate release is a
        # rejected transaction, then release the one live publication once.
        before_refusal = native.owner()
        native.error([(41, handles[0]), (41, handles[1])], 1)
        need(native.owner() == before_refusal,
             "duplicate release of one public handle rolls back the complete owner")
        check_tensor(ctx, native, handles[0], snapshot(first_torch))
        release(native, handles[0], target, seed, root)
        native.error([(13, handles[0])], 1)
        native.error([(3, 65551, root)], 1)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(name="direct-leaf-" + label, mode="repeat-two-contributions",
                            rounds=rounds, first_frame=first, last_frame=native.frames,
                            terminal_counts=terminal))
    for dtype, width in ((1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
        native.phase = "lifecycle-dtype-%d" % dtype
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        handle = prod.create(wire, native, dtype, (2,), bytes(2 * width), 0)
        native.error([(3, 65551, handle)], 7)
        release(native, handle)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(dtype=dtype, expected_status=7, first_frame=first,
                            last_frame=native.frames, terminal_counts=terminal))
    need(len(results) == 17, "nine view lifecycle, three direct-leaf accumulation and five dtype cases")
    dump(output / "lifecycle.json", results)
    return results



def forward_resource(torch, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    baseline = life.counts(native.owner(), memory)
    native.phase = "forward-resource-create"
    shape, strides, extent = (64, 128), (256, 1), 16256
    source = struct.pack("<f", 0.5) * extent
    tr = tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, strides, 0)
    ty = torch.nn.functional.softsign(tv)
    root = prod.create(wire, native, 0, (extent,), source, 1)
    view = native.run([old.view_packet(wire, root, shape, strides, 0)])[0]["value"]
    command = (3, 65551, view)
    packet = wire.packet([command])
    before_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
    before_status = Path("/proc/%d/status" % native.pid).read_bytes()
    (output / "resource-limits-before.txt").write_bytes(before_limits)
    (output / "resource-status-before.txt").write_bytes(before_status)
    original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)
    restricted = vm_size(native.pid) + 65536
    held = []
    refusal = None
    try:
        resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))
        (output / "resource-limits-restricted.txt").write_bytes(Path("/proc/%d/limits" % native.pid).read_bytes())
        native.phase = "forward-resource-pressure"
        for attempt in range(1, 129):
            before = native.owner()
            status, records = wire.parse(native.exchange(packet))
            if status:
                need(status == 3 and records == [] and native.owner() == before,
                     "real memory refusal returns status 3 and rolls back the entire owner")
                refusal = dict(attempt=attempt, frame=native.frames, status=status)
                break
            need(len(records) == 1 and records[0]["opcode"] == 3, "actual pressure allocation")
            held.append(records[0]["value"])
        need(refusal is not None, "bounded pressure reaches a real native allocation refusal")
    finally:
        resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)
    after_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
    (output / "resource-limits-after.txt").write_bytes(after_limits)
    need(after_limits == before_limits, "native address-space limit restored exactly")
    native.phase = "forward-resource-recovery"
    target = native.run([command])[0]["value"]
    forward_reference = snapshot(ty)
    check_tensor(ctx, native, target, forward_reference)
    seed_raw = struct.pack("<f", 1.0) * math.prod(shape)
    ts = tensor(torch, seed_raw).reshape(shape)
    seed = prod.create(wire, native, 0, shape, seed_raw, 0)
    ty.backward(ts)
    need(native.run([(29, target, seed)])[0]["value"] == 1, "backward after allocation-refusal recovery")
    dump(output / "resource-reference.json", dict(forward=forward_reference, seed=snapshot(ts),
        root_gradient=snapshot(tr.grad)))
    actual = native.run([(11, root)])[0]
    need(actual["value"] == extent and actual["payload"] == logical_raw(tr.grad),
         "exact complete root cotangent after resource recovery")
    native.phase = "forward-resource-release"
    release(native, *held, target, seed, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    result = dict(**refusal, request_sha256=sha(packet), native_limit_bytes=restricted,
                  successful_pressure_allocations=len(held), recovery_forward_succeeded=True,
                  recovery_backward_succeeded=True, terminal_counts=terminal)
    dump(output / "resource.json", result)
    return result
