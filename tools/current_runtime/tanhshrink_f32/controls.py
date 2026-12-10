#!/usr/bin/env python3
"""Actual Tanhshrink ownership, saved-version, dtype and allocation-refusal gates."""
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
        for mode in ("repeat", "release-root-first", "input-mutation-allowed",
                     "output-mutation-allowed", "saved-tanh-version-refusal"):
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
            ty = torch.nn.functional.tanhshrink(tv)
            root = prod.create(wire, native, 0, (extent,), source, 1)
            view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
            need(native.run([(93, view)])[0]["value"] == 1, "lifecycle retain_grad")
            target = native.run([(3, 65552, view)])[0]["value"]
            target_meta = prod.meta(wire, native, target)
            _, target_node = prod.physical(native, memory, target, target_meta)
            saved_handle = target_node[35]
            need(saved_handle != 0 and target_node[36] == target_node[37] == 0,
                 "only the hidden tanh result is saved")
            saved_tensor = native.run([(56, saved_handle)])[0]["value"]
            saved_reference = ty.grad_fn.next_functions[1][0]._saved_result
            saved_expected = snapshot(saved_reference.detach())
            check_tensor(ctx, native, saved_tensor, saved_expected)
            saved_meta = prod.meta(wire, native, saved_tensor)
            input_meta = prod.meta(wire, native, view)
            need(saved_meta["storage_id"] not in (target_meta["storage_id"], input_meta["storage_id"])
                 and saved_meta["version_id"] not in (target_meta["version_id"], input_meta["version_id"]),
                 "hidden tanh Storage and Version are independent from input and output")
            seed_root = prod.create(wire, native, 0, (seed_extent,), seed_raw, 0)
            seed = native.run([old.view_packet(wire, seed_root, shape, seed_strides, 0)])[0]["value"]
            rounds = []
            root_live = True
            if mode == "release-root-first":
                release(native, root)
                root_live = False
                native.error([(13, root)], 1)
            if mode in ("input-mutation-allowed", "output-mutation-allowed", "saved-tanh-version-refusal"):
                destination = {"input-mutation-allowed":root,
                               "output-mutation-allowed":target,
                               "saved-tanh-version-refusal":saved_tensor}[mode]
                reference_destination = {"input-mutation-allowed":tr,
                    "output-mutation-allowed":ty, "saved-tanh-version-refusal":saved_reference}[mode]
                need(native.run([(95, destination, 0x3f800000)])[0]["value"] == destination,
                     "public in-place mutation of the requested object")
                with torch.no_grad():
                    reference_destination.add_(1)
                need(prod.meta(wire, native, destination)["version"] == 1,
                     "only the selected Version increments exactly once")
            if mode == "saved-tanh-version-refusal":
                refused = False
                try:
                    ty.backward(ts, retain_graph=True)
                except RuntimeError:
                    refused = True
                need(refused, "actual Torch hidden tanh saved-version refusal")
                native.error([(29, target, seed)], 6)
            else:
                for number in range(2 if mode == "repeat" else 1):
                    ty.backward(ts, retain_graph=True)
                    need(native.run([(29, target, seed)])[0]["value"] == 1,
                         "lifecycle actual backward")
                    root_hex = logical_raw(tr.grad).hex()
                    if root_live:
                        row = native.run([(11, root)])[0]
                        need(row["value"] == extent, "complete accumulated root gradient")
                        _state["compare"](row["payload"], bytes.fromhex(root_hex),
                                          "lifecycle-root-gradient", _counters)
                    retained = native.run([(91, view)])[0]["value"]
                    expected = snapshot(tv.grad)
                    check_tensor(ctx, native, retained, expected)
                    release(native, retained)
                    rounds.append(dict(round=number + 1, root_gradient_hex=root_hex,
                                       retained_gradient=expected))
            release(native, saved_tensor, target, seed, seed_root, view)
            if root_live:
                release(native, root)
            native.error([(3, 65552, view)], 1)
            terminal = life.counts(native.owner(), memory)
            life.assert_results(baseline, terminal, 0)
            results.append(dict(name=label, mode=mode, rounds=rounds,
                                first_frame=first, last_frame=native.frames,
                                terminal_counts=terminal))
    for dtype, width in ((1, 1), (2, 8), (4, 8), (5, 2), (6, 2)):
        native.phase = "lifecycle-dtype-%d" % dtype
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        handle = prod.create(wire, native, dtype, (2,), bytes(2 * width), 0)
        native.error([(3, 65552, handle)], 7)
        release(native, handle)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(dtype=dtype, expected_status=7, first_frame=first,
                            last_frame=native.frames, terminal_counts=terminal))
    need(len(results) == 20, "all fifteen lifecycle and five dtype cases")
    results.extend(direct_leaf_twice(torch, native, ctx))
    need(len(results) == 23, "all original20 plus three direct-leaf repeated-backward controls")
    dump(output / "lifecycle.json", results)
    return results



def direct_leaf_twice(torch, native, ctx):
    state, counters = _state, _counters
    strict, ctx, need = state["strict"], state["ctx"], state["project"].need
    wire, prod, life, memory = (ctx[key] for key in ("wire", "prod", "life", "Memory"))
    rows = []
    for shape in ((4,), (2, 1, 3), (2, 0)):
        label = "direct-leaf-" + "x".join(str(v) for v in shape)
        native.phase = label + "-create"
        first = native.frames + 1
        baseline = life.counts(native.owner(), memory)
        count = math.prod(shape)
        values = (0.5, -1.0, 0.0, -0.0, 0.125, -4.0)
        raw = b"".join(struct.pack("<f", values[i % len(values)]) for i in range(count))
        seed_raw = b"".join(struct.pack("<f", 2.0 if i % 2 else -0.5) for i in range(count))
        tr = strict.tensor(torch, raw).reshape(shape).clone().requires_grad_()
        ts = strict.tensor(torch, seed_raw).reshape(shape).clone()
        need(tr.is_leaf, "the real reference input is a direct leaf")
        ty = torch.nn.functional.tanhshrink(tr)
        root = prod.create(wire, native, 0, shape, raw, 1)
        need(native.run([(93, root)])[0]["value"] == 1, "actual native leaf retain_grad")
        target = native.run([(3, 65552, root)])[0]["value"]
        seed = prod.create(wire, native, 0, shape, seed_raw, 0)
        input_expected, seed_expected = strict.snapshot(tr), strict.snapshot(ts)
        state["check_result"](state, native, target, strict.snapshot(ty), label + "-forward", counters)
        root_before, seed_before = prod.meta(wire, native, root), prod.meta(wire, native, seed)
        first_handle, first_meta, rounds = None, None, []
        for number in range(2):
            native.phase = label + "-backward-" + str(number + 1)
            ty.backward(ts, retain_graph=True)
            need(native.run([(29, target, seed)])[0]["value"] == 1, "actual direct-leaf repeated backward")
            expected = strict.snapshot(tr.grad)
            need(expected["version"] == number, "actual Torch direct-leaf gradient Version 0 then 1")
            handle = native.run([(91, root)])[0]["value"]
            actual = state["check_result"](state, native, handle, expected,
                                           label + "-retained-" + str(number + 1), counters)
            meta = actual["metadata"]
            if number == 0:
                first_handle, first_meta = handle, meta
            else:
                need(handle == first_handle, "public gradient lookup is idempotent while the handle is live")
                need(meta["storage_id"] == first_meta["storage_id"]
                     and meta["version_id"] == first_meta["version_id"],
                     "second accumulation updates the original retained Storage and Version")
                state["check_result"](state, native, first_handle, expected,
                                       label + "-first-public-alias-after-second-backward", counters)
            root_result = native.run([(11, root)])[0]
            need(root_result["value"] == count, "complete direct-leaf accumulated gradient")
            state["compare"](root_result["payload"], bytes.fromhex(expected["logical_hex"]),
                             label + "-gradient-" + str(number + 1), counters)
            strict.check_tensor(ctx, native, root, input_expected)
            strict.check_tensor(ctx, native, seed, seed_expected)
            need(prod.meta(wire, native, root) == root_before
                 and prod.meta(wire, native, seed) == seed_before,
                 "input and seed Storage, Version and all metadata stay unchanged")
            rounds.append(dict(round=number + 1, expected=expected, actual=actual))
        native.phase = label + "-release"
        strict.release(native, first_handle)
        native.error([(13, first_handle)], 1)
        strict.release(native, target, seed, root)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        rows.append(dict(shape=list(shape), first_frame=first, last_frame=native.frames,
                         rounds=rounds, terminal_counts=terminal))
    need(len(rows) == 3, "all three direct-leaf geometries and six backwards")
    return rows



def forward_resource(torch, native, ctx, output):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    baseline = life.counts(native.owner(), memory)
    native.phase = "forward-resource-create"
    shape, strides, extent = (64, 128), (256, 1), 16256
    source = struct.pack("<f", 0.5) * extent
    tr = tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, strides, 0)
    ty = torch.nn.functional.tanhshrink(tv)
    root = prod.create(wire, native, 0, (extent,), source, 1)
    view = native.run([old.view_packet(wire, root, shape, strides, 0)])[0]["value"]
    command = (3, 65552, view)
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
    need(actual["value"] == extent, "complete root cotangent after resource recovery")
    _state["compare"](actual["payload"], logical_raw(tr.grad),
                      "resource-recovery-root-gradient", _counters)
    native.phase = "forward-resource-release"
    release(native, *held, target, seed, view, root)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    result = dict(**refusal, request_sha256=sha(packet), native_limit_bytes=restricted,
                  successful_pressure_allocations=len(held), recovery_forward_succeeded=True,
                  recovery_backward_succeeded=True, terminal_counts=terminal)
    dump(output / "resource.json", result)
    return result
