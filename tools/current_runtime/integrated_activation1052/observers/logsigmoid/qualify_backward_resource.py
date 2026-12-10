#!/usr/bin/env python3
"""Independent source-bound LogSigmoid transactional backward OOM and recovery."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

ADMISSION = Path(__file__).resolve().parent
INTEGRATION = ADMISSION.parents[1]
HERE = ADMISSION.parents[2] / 'logsigmoid_f32'
ROOT = HERE.parents[2]
MAIN='226cfa8e6c52ca6340c1958348400da82d350b073695b4dd8262aaaae4b1c9ac'

def backward_resource(state, torch, native, output):
    q,ctx=state["strict"],state["ctx"]
    wire,prod,life,memory,old=(ctx[key] for key in ("wire","prod","life","Memory","old"))
    baseline=life.counts(native.owner(),memory)
    native.phase = "backward-resource-create"
    shape, input_strides, seed_strides = (256, 256), (0, 1), (1, 256)
    source = struct.pack("<f", 0.0) * 256
    seeds = struct.pack("<f", 1.0) * math.prod(shape)
    tr = q.tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, input_strides, 0)
    tv.retain_grad()
    tsr = q.tensor(torch, seeds)
    ts = torch.as_strided(tsr, shape, seed_strides, 0)
    ty = torch.nn.functional.logsigmoid(tv)
    root = prod.create(wire, native, 0, (256,), source, 1)
    view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
    q.need(native.run([(93, view)])[0]["value"] == 1, "retain actual overlapping input-view gradient")
    target = native.run([(3, 65550, view)])[0]["value"]
    seed_root = prod.create(wire, native, 0, (math.prod(shape),), seeds, 0)
    seed = native.run([old.view_packet(wire, seed_root, shape, seed_strides, 0)])[0]["value"]
    marker = prod.create(wire, native, 0, (1,), struct.pack("<f", 3.0), 0)
    marker_meta = prod.meta(wire, native, marker)
    filler = prod.create(wire, native, 0, (8192,), struct.pack("<f", 0.5) * 8192, 0)
    ty.backward(ts, retain_graph=True)
    q.need(native.run([(29, target, seed)])[0]["value"] == 1, "initial actual LogSigmoid backward")
    first_root = q.logical_raw(tr.grad)
    (output / "first-root-reference.bin").write_bytes(first_root)
    q.dump(output / "first-root-reference.json", q.snapshot(tr.grad))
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
    pressure_command = (3, 65550, filler)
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
    second_root_reference = q.logical_raw(tr.grad)
    (output / "second-root-reference.bin").write_bytes(second_root_reference)
    q.dump(output / "second-root-reference.json", q.snapshot(tr.grad))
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

    return dict(status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM",
        shape=list(shape),input_strides=list(input_strides),seed_strides=list(seed_strides),
        status_code=3,failure_frame=failure_frame,request_sha256=q.sha(request),
        pressure_refusal=pressure_refusal,pressure_allocations=len(held),
        native_limit_bytes=restricted,complete_owner_transaction_rollback=True,
        prior_root_gradient_preserved=True,prior_retained_handle_preserved=True,
        in_place_marker_data_and_version_rollback=True,same_transaction_recovery=True,
        terminal_counts=terminal)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","oracle-lock"):
        parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256",
                 "expected-qualifier-sha256","expected-resource-qualifier-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    own=Path(__file__).read_bytes()
    if hashlib.sha256(own).hexdigest()!=args.expected_resource_qualifier_sha256:
        raise ValueError("complete actual backward-resource qualifier source")
    source=(ADMISSION/"qualify_main.py").read_bytes()
    if hashlib.sha256(source).hexdigest()!=MAIN or args.expected_qualifier_sha256!=MAIN:
        raise ValueError("frozen complete source and two-cold admission")
    spec=importlib.util.spec_from_file_location("logsigmoid_main_admission_for_backward_resource",ADMISSION/"qualify_main.py")
    main_gate=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=main_gate
    exec(compile(source,str(ADMISSION/"qualify_main.py"),"exec",dont_inherit=True,optimize=0),main_gate.__dict__)
    state=native=None
    processes=[]
    try:
        state=main_gate.admit(args)
        derivation = main_gate.load(INTEGRATION / "derive_components.py",
                                    "combined_logsigmoid_backward_resource_derivation", '95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e')
        derivation.verify_generated(Path(__file__).resolve(), "logsigmoid", 'backward_resource',
                                    '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e')
        if main_gate.COMPONENT_PROJECT != '09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a':
            raise ValueError("complete original component project remains fixed")
        q,support,ctx=state["strict"],state["q"],state["ctx"]
        path=str(Path(__file__).resolve())
        q.need(path in state["sources"] and state["sources"][path]["sha256"]==q.sha(own),
               "resource qualifier complete source snapshot before reference execution")
        q.progress(args.output,"waiting-backward-resource-oracle-lock")
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            torch=q.start_oracle(state,args.output)
            owners=support.Owners(args.output)
            Capture=support.capture_session_class(ctx["wire"])
            native=Capture(args.build/"heptatorch",args.output/"native-backward-resource",owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            resource_result=backward_resource(state,torch,native,args.output)
            q.finish_session(native,ctx,args.output,processes,"logsigmoid-real-backward-OOM",0,1)
            native=None
            custody=q.finish_oracle(state,args.output)
            report=dict(schema="heptatorch.integrated-activation1052.logsigmoid.backward-resource.v1",
                status="PASS_ACTUAL_TRANSACTIONAL_BACKWARD_OOM",
                source_sha256=main_gate.SOURCE,native_sha256=main_gate.IMAGE,functions=1052,two_cold_builds_checked=True,
                resource=resource_result,reference_custody=custody,native_processes=processes,
                owner_files=owners.records,
                source_input_manifest_sha256=q.sha((args.output/"source-input-manifest.json").read_bytes()),
                all_inputs_unchanged=True,native_executed=True,Torch_executed=True,
                independent_physical_readback_completed=False,
                full_bounded_logsigmoid_qualification_complete=False,full_pytorch_rewrite_complete=False)
            q.dump(args.output/"report.json",report)
            print(json.dumps(dict(status=report["status"],source_sha256=main_gate.SOURCE,
                native_sha256=main_gate.IMAGE,failure_frame=resource_result["failure_frame"],
                frames=sum(row["frames"] for row in processes)),sort_keys=True),flush=True)
    except BaseException:
        original=traceback.format_exc()
        cleanup={}
        if native is not None:
            try:
                native.finish()
                cleanup["native_finish"]="COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
        if state is not None and "wheel" in state:
            try:cleanup["strict_reference_finalization"]=state["strict"].finish_oracle(state,args.output)
            except BaseException:cleanup["strict_reference_finalization_error"]=traceback.format_exc()
        if args.output.is_dir():
            (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL",traceback=original,
                cleanup=cleanup,partial_run_qualified=False),sort_keys=True,indent=2)+"\n")
        raise


if __name__=="__main__":
    main()
