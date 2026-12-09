#!/usr/bin/env python3
"""Actual transactional ELU backward OOM, rollback and recovery qualification."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent


def qualification_module():
    path = HERE / "qualify.py"
    spec = importlib.util.spec_from_file_location("elu_backward_resource_qualification", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(args, source_admission=None):
    q = qualification_module()
    args.output = args.output.absolute()
    args.build = args.build.absolute()
    args.original_source = args.original_source.absolute()
    if not hasattr(args, "second_build"):
        args.second_build = None
    if args.second_build is not None:
        args.second_build = args.second_build.absolute()
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    native = owners = None
    try:
        state = q.admit(args, output, source_admission)
        torch = q.start_oracle(state, output)
        ctx = state["ctx"]
        wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
        owners = state["q"].Owners(output)
        Capture = state["q"].capture_session_class(wire)
        native = Capture(args.build / "heptatorch", output / "backward-resource-native", owners)
        baseline = ctx["count"].initialize(prod, wire, native, memory, life)
        native.phase = "backward-resource-create"
        shape, input_strides, seed_strides = (256, 256), (0, 1), (1, 256)
        source = struct.pack("<f", 0.5) * 256
        seeds = struct.pack("<f", 1.0) * math.prod(shape)
        tr = q.tensor(torch, source).requires_grad_()
        tv = torch.as_strided(tr, shape, input_strides, 0)
        tv.retain_grad()
        tsr = q.tensor(torch, seeds)
        ts = torch.as_strided(tsr, shape, seed_strides, 0)
        ty = torch.nn.functional.elu(tv, alpha=0.5, inplace=False)
        root = prod.create(wire, native, 0, (256,), source, 1)
        view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
        q.need(native.run([(93, view)])[0]["value"] == 1, "retain actual overlapping input-view gradient")
        target = native.run([(3, q.ELU, view, 0x3fe0000000000000)])[0]["value"]
        seed_root = prod.create(wire, native, 0, (math.prod(shape),), seeds, 0)
        seed = native.run([old.view_packet(wire, seed_root, shape, seed_strides, 0)])[0]["value"]
        marker = prod.create(wire, native, 0, (1,), struct.pack("<f", 3.0), 0)
        marker_meta = prod.meta(wire, native, marker)
        filler = prod.create(wire, native, 0, (8192,), struct.pack("<f", 0.5) * 8192, 0)
        ty.backward(ts, retain_graph=True)
        q.need(native.run([(29, target, seed)])[0]["value"] == 1, "initial actual ELU backward")
        first_root = q.logical_raw(tr.grad)
        root_before = native.run([(11, root)])[0]
        q.need(root_before["value"] == 256 and root_before["payload"] == first_root,
               "first complete root cotangent equals Torch")
        old_retained = native.run([(91, view)])[0]["value"]
        first_retained = q.snapshot(tv.grad)
        q.check_tensor(ctx, native, old_retained, first_retained)
        q.dump(output / "first-retained-reference.json", first_retained)
        before_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
        before_status = Path("/proc/%d/status" % native.pid).read_bytes()
        (output / "limits-before.txt").write_bytes(before_limits)
        (output / "status-before.txt").write_bytes(before_status)
        original_limit = resource.prlimit(native.pid, resource.RLIMIT_AS)
        restricted = q.vm_size(native.pid) + 65536
        pressure_command = (3, q.ELU, filler, 0x3fe0000000000000)
        transaction = [(95, marker, 0x3f800000), (29, target, seed)]
        request = wire.packet(transaction)
        held = []
        pressure_refusal = None
        failure_frame = None
        try:
            resource.prlimit(native.pid, resource.RLIMIT_AS, (restricted, original_limit[1]))
            (output / "limits-restricted.txt").write_bytes(Path("/proc/%d/limits" % native.pid).read_bytes())
            native.phase = "backward-resource-pressure"
            for attempt in range(1, 129):
                before = native.owner()
                status, records = wire.parse(native.exchange(wire.packet([pressure_command])))
                if status:
                    q.need(status == 3 and records == [] and native.owner() == before,
                           "real pressure allocation refusal with complete owner rollback")
                    pressure_refusal = dict(attempt=attempt, frame=native.frames, status=status)
                    break
                q.need(len(records) == 1 and records[0]["opcode"] == 3, "real pressure allocation result")
                held.append(records[0]["value"])
            q.need(pressure_refusal is not None, "bounded pressure reaches a real memory refusal")
            native.phase = "backward-resource-transaction-refusal"
            owner_before = native.owner()
            status, records = wire.parse(native.exchange(request))
            failure_frame = native.frames
            q.need(status == 3 and records == [] and native.owner() == owner_before,
                   "whole mutation-plus-backward transaction rolls back every owner byte on OOM")
        finally:
            resource.prlimit(native.pid, resource.RLIMIT_AS, original_limit)
        after_limits = Path("/proc/%d/limits" % native.pid).read_bytes()
        (output / "limits-after.txt").write_bytes(after_limits)
        q.need(after_limits == before_limits, "complete original native address-space limits restored")
        native.phase = "backward-resource-check-rollback"
        q.need(prod.meta(wire, native, marker) == marker_meta
               and prod.physical(native, memory, marker, marker_meta)[0] == struct.pack("<f", 3.0),
               "earlier in-place transaction mutation and Version were both rolled back")
        rolled_root = native.run([(11, root)])[0]
        q.need(rolled_root == root_before, "previous full root gradient survives failed backward")
        q.check_tensor(ctx, native, old_retained, first_retained)
        still_current = native.run([(91, view)])[0]["value"]
        q.check_tensor(ctx, native, still_current, first_retained)
        q.need(still_current == old_retained,
               "repeated retained-gradient getter returns the existing public token without extra ownership")
        native.phase = "backward-resource-recovery"
        records = native.run(transaction)
        q.need(len(records) == 2 and records[0]["value"] == marker and records[1]["value"] == 1,
               "the exact previously rejected transaction succeeds after limit restoration")
        ty.backward(ts, retain_graph=True)
        second_root = native.run([(11, root)])[0]
        q.need(second_root["value"] == 256 and second_root["payload"] == q.logical_raw(tr.grad),
               "complete second root gradient equals actual accumulated Torch result")
        new_retained = native.run([(91, view)])[0]["value"]
        second_retained = q.snapshot(tv.grad)
        q.check_tensor(ctx, native, new_retained, second_retained)
        q.check_tensor(ctx, native, old_retained, first_retained)
        changed_marker = prod.meta(wire, native, marker)
        q.need(changed_marker["version"] == marker_meta["version"] + 1
               and changed_marker["storage_id"] == marker_meta["storage_id"]
               and changed_marker["version_id"] == marker_meta["version_id"]
               and prod.physical(native, memory, marker, changed_marker)[0] == struct.pack("<f", 4.0),
               "recovered transaction commits the marker exactly once")
        q.dump(output / "second-retained-reference.json", second_retained)
        native.phase = "backward-resource-release"
        q.release(native, new_retained, old_retained, *held, target, seed, seed_root, view, root, marker, filler)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        processes = []
        q.finish_session(native, ctx, output, processes, "backward-resource", 0, 1)
        native = None
        q.dump(output / "owners.json", owners.records)
        custody_result = q.finish_oracle(state, output)
        built = state["built"]
        result = dict(schema="heptatorch.parameterized-elu-layout-f32.backward-resource.v1",
                      status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM",
                      source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
                      functions=built["functions"], source_admission=state["source_admission"],
                      shape=list(shape), input_strides=list(input_strides), seed_strides=list(seed_strides),
                      status_code=3, failure_frame=failure_frame, request_sha256=q.sha(request),
                      pressure_refusal=pressure_refusal, pressure_allocations=len(held),
                      native_limit_bytes=restricted, complete_owner_transaction_rollback=True,
                      prior_root_gradient_preserved=True, prior_retained_handle_preserved=True,
                      in_place_marker_data_and_version_rollback=True, same_transaction_recovery=True,
                      terminal_counts=terminal, frames=sum(row["frames"] for row in processes),
                      native_processes=processes, owners=owners.records, source_inputs=state["sources"],
                      evidence_files=q.evidence_manifest(output),
                      **custody_result, oracle_provenance=state["provenance"],
                      actual_process=state["receipt"]["actual_process"],
                      native_execution_performed=True, Torch_execution_performed=True,
                      independent_physical_readback_completed=False, full_pytorch_rewrite_complete=False)
        q.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in
              ("status", "source_sha256", "native_sha256", "pressure_allocations", "failure_frame", "frames")},
              sort_keys=True), flush=True)
        return result
    except BaseException as exc:
        q.dump(output / "failure.json", dict(status="FAIL", exception=repr(exc),
               traceback=traceback.format_exc(), full_pytorch_rewrite_complete=False))
        if owners is not None:
            q.dump(output / "owners.json", owners.records)
        if native is not None and not native.finished:
            try:
                native.finish()
            except BaseException as cleanup:
                q.dump(output / "native-cleanup-failure.json", dict(exception=repr(cleanup)))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--second-build", type=Path)
    parser.add_argument("--original-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
