#!/usr/bin/env python3
"""Source-bound LogSigmoid lifecycle, dtype and real forward resource recovery."""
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
LOGSIGMOID=65550
main_gate=None
tensor=None
logical_raw=None
snapshot=None
need=None
dump=None
sha=None
release=None
check_tensor=None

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
            source = struct.pack("<f", 0.0) * extent
            seed_extent = 4 if math.prod(shape) == 0 else 1 + sum((n - 1) * s for n, s in zip(shape, seed_strides))
            seed_raw = struct.pack("<f", 2.0) * seed_extent
            tr = tensor(torch, source).requires_grad_()
            tv = torch.as_strided(tr, shape, input_strides, 0)
            tv.retain_grad()
            tsr = tensor(torch, seed_raw)
            ts = torch.as_strided(tsr, shape, seed_strides, 0)
            ty = torch.nn.functional.logsigmoid(tv)
            root = prod.create(wire, native, 0, (extent,), source, 1)
            view = native.run([old.view_packet(wire, root, shape, input_strides, 0)])[0]["value"]
            need(native.run([(93, view)])[0]["value"] == 1, "lifecycle retain_grad")
            target = native.run([(3, LOGSIGMOID, view)])[0]["value"]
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
                dump(output / ("saved-version-reference-%s.json" % label),
                     dict(label=label, mode=mode, actual_Torch_saved_version_refusal=refused))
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
            native.error([(3, LOGSIGMOID, view)], 1)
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
        native.error([(3, LOGSIGMOID, handle)], 7)
        release(native, handle)
        terminal = life.counts(native.owner(), memory)
        life.assert_results(baseline, terminal, 0)
        results.append(dict(dtype=dtype, expected_status=7, first_frame=first,
                            last_frame=native.frames, terminal_counts=terminal))
    need(len(results) == 14, "all nine lifecycle and five dtype cases")
    dump(output / "lifecycle.json", results)
    return results


def extra_lifetime(state, torch, native, ctx, output, counters):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire","prod","life","Memory","old"))
    rows=[]
    geometries=(("dense",(2,3),(3,1),(1,2),6),
                ("overlap",(3,3),(0,1),(3,1),3),
                ("empty",(2,0),(1,2),(1,2),4))
    modes=("release-without-backward","release-input-first","output-mutation",
           "default-saved-free","atomic-prefix-rollback")
    for label,shape,input_strides,seed_strides,extent in geometries:
        for mode in modes:
            native.phase="private-buffer-"+label+"-"+mode
            first=native.frames+1
            baseline=life.counts(native.owner(),memory)
            source=struct.pack("<f",0.0)*extent
            seed_extent=4 if math.prod(shape)==0 else 1+sum((n-1)*s for n,s in zip(shape,seed_strides))
            seed_raw=struct.pack("<f",2.0)*seed_extent
            tr=tensor(torch,source).requires_grad_()
            tv=torch.as_strided(tr,shape,input_strides,0)
            ts=torch.as_strided(tensor(torch,seed_raw),shape,seed_strides,0)
            ty,tbuffer=torch.ops.aten.log_sigmoid_forward.default(tv)
            reference=dict(output=snapshot(ty),buffer=snapshot(tbuffer),mode=mode,name=label)
            root=prod.create(wire,native,0,(extent,),source,1)
            view=native.run([old.view_packet(wire,root,shape,input_strides,0)])[0]["value"]
            target=native.run([(3,LOGSIGMOID,view)])[0]["value"]
            actual_buffer=main_gate.check_saved_buffer(state,native,target,reference["buffer"],counters)
            seed_root=prod.create(wire,native,0,(seed_extent,),seed_raw,0)
            seed=native.run([old.view_packet(wire,seed_root,shape,seed_strides,0)])[0]["value"]
            view_live=True
            result=dict(name=label,mode=mode,first_frame=first,saved_buffer=actual_buffer)
            if mode=="release-input-first":
                release(native,view)
                view_live=False
                native.error([(13,view)],1)
            if mode=="output-mutation":
                with torch.no_grad():ty.add_(1)
                need(native.run([(95,target,0x3f800000)])[0]["value"]==target,
                     "mutate unsaved LogSigmoid output without changing either saved parent")
                reference["mutated_output"]=snapshot(ty)
                result["mutated_output"]=main_gate.check_result(state,native,target,
                    reference["mutated_output"],"mutated-output",counters)
            if mode=="atomic-prefix-rollback":
                before=native.owner()
                native.error([(3,LOGSIGMOID,view),(3,18446744073709551615,view)],4)
                need(native.owner()==before,"valid forward and private buffer allocation roll back on suffix error")
                result["prefix_owner_rollback"]=True
            if mode!="release-without-backward":
                default=mode=="default-saved-free"
                ty.backward(ts,retain_graph=not default)
                command=(58,target,seed,0) if default else (29,target,seed)
                need(native.run([command])[0]["value"]==(0 if default else 1),
                     "actual backward with original private input and saved buffer")
                reference["root_gradient"]=snapshot(tr.grad)
                gradient=native.run([(11,root)])[0]
                need(gradient["value"]==extent,"complete post-lifetime root gradient")
                main_gate.compare(gradient["payload"],bytes.fromhex(reference["root_gradient"]["logical_hex"]),
                                  "private-buffer-root-gradient",counters)
                result["root_gradient_hex"]=gradient["payload"].hex()
                if default:
                    refused=False
                    try:ty.backward(ts)
                    except RuntimeError:refused=True
                    need(refused,"actual Torch rejects a second default backward after saved-buffer release")
                    root_before=prod.meta(wire,native,root)
                    root_bytes_before=prod.physical(native,memory,root,root_before)[0]
                    seed_before=prod.meta(wire,native,seed)
                    seed_bytes_before=prod.physical(native,memory,seed,seed_before)[0]
                    target_before=prod.meta(wire,native,target)
                    public_gradient=native.run([(91,root)])[0]["value"]
                    check_tensor(ctx,native,public_gradient,reference["root_gradient"])
                    before=native.owner()
                    native.error([(29,target,seed)],10)
                    need(native.owner()==before,"saved-free atomic refusal preserves prior gradients and entire Owner")
                    engine=native.run([(58,target,seed,0)])[0]
                    need(engine["value"]==10 and engine["payload"]==struct.pack("<4Q",10,0,0,71),
                         "native second default backward reports the original saved-free engine status")
                    after_gradient=native.run([(11,root)])[0]
                    need(after_gradient["value"]==extent
                         and after_gradient["payload"].hex()==reference["root_gradient"]["logical_hex"],
                         "engine saved-free refusal preserves the complete original root cotangent")
                    check_tensor(ctx,native,public_gradient,reference["root_gradient"])
                    need(prod.meta(wire,native,root)==root_before
                         and prod.physical(native,memory,root,root_before)[0]==root_bytes_before
                         and prod.meta(wire,native,seed)==seed_before
                         and prod.physical(native,memory,seed,seed_before)[0]==seed_bytes_before
                         and prod.meta(wire,native,target)==target_before,
                         "engine refusal preserves complete source, seed and output metadata and source/seed storage")
                    release(native,public_gradient)
                    result["atomic_saved_free_owner_rollback"]=True
                    result["engine_saved_free_status"]=10
                    reference["default_saved_free_refusal"]=True
                    result["default_saved_free_refusal"]=True
            release(native,target,seed,seed_root)
            if view_live:release(native,view)
            release(native,root)
            need(native.run([(53,)])[0]["value"]==1,"all private buffer graph edges satisfy public Owner audit")
            terminal=life.counts(native.owner(),memory)
            life.assert_results(baseline,terminal,0)
            result.update(last_frame=native.frames,terminal_counts=terminal)
            dump(output/("private-buffer-reference-"+label+"-"+mode+".json"),reference)
            rows.append(result)
    need(len(rows)==15,"all15 private-buffer lifecycle controls executed")
    dump(output/"private-buffer-lifecycle.json",rows)
    return rows


def vm_size(pid):
    for line in Path("/proc/%d/status" % pid).read_text().splitlines():
        if line.startswith("VmSize:"):
            fields = line.split()
            need(fields[2] == "kB", "Linux VmSize unit")
            return int(fields[1]) * 1024
    raise AssertionError("actual native VmSize is present")


def forward_resource(state, torch, native, ctx, output, counters):
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    baseline = life.counts(native.owner(), memory)
    native.phase = "forward-resource-create"
    shape, strides, extent = (64, 128), (256, 1), 16256
    source = struct.pack("<f", 0.0) * extent
    tr = tensor(torch, source).requires_grad_()
    tv = torch.as_strided(tr, shape, strides, 0)
    ty = torch.nn.functional.logsigmoid(tv)
    dump(output / "forward-recovery-reference.json", snapshot(ty))
    root = prod.create(wire, native, 0, (extent,), source, 1)
    view = native.run([old.view_packet(wire, root, shape, strides, 0)])[0]["value"]
    command = (3, LOGSIGMOID, view)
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
    main_gate.check_result(state,native,target,snapshot(ty),"resource-recovery-forward",counters)
    seed_raw = struct.pack("<f", 1.0) * math.prod(shape)
    ts = tensor(torch, seed_raw).reshape(shape)
    seed = prod.create(wire, native, 0, shape, seed_raw, 0)
    ty.backward(ts)
    (output / "forward-root-gradient-reference.bin").write_bytes(logical_raw(tr.grad))
    dump(output / "forward-root-gradient-reference.json", snapshot(tr.grad))
    need(native.run([(29, target, seed)])[0]["value"] == 1, "backward after allocation-refusal recovery")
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



def main():
    global main_gate,tensor,logical_raw,snapshot,need,dump,sha,release,check_tensor
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","oracle-lock"):
        parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256",
                 "expected-qualifier-sha256","expected-resource-qualifier-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    raw=Path(__file__).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.expected_resource_qualifier_sha256:
        raise ValueError("complete actual resource qualifier source")
    source=(ADMISSION/"qualify_main.py").read_bytes()
    if hashlib.sha256(source).hexdigest()!=MAIN or args.expected_qualifier_sha256!=MAIN:
        raise ValueError("frozen complete main admission")
    spec=importlib.util.spec_from_file_location("logsigmoid_original_main_admission",ADMISSION/"qualify_main.py")
    main_gate=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=main_gate
    exec(compile(source,str(ADMISSION/"qualify_main.py"),"exec",dont_inherit=True,optimize=0),main_gate.__dict__)
    state=native=None
    processes=[]
    try:
        state=main_gate.admit(args)
        derivation = main_gate.load(INTEGRATION / "derive_components.py",
                                    "combined_logsigmoid_lifecycle_derivation", '95da753147fd5a6c3eb764444803d6ae26fb132e7c068aa28c320fb08b301a3e')
        derivation.verify_generated(Path(__file__).resolve(), "logsigmoid", 'lifecycle',
                                    '73e92e9775440b9479da80a5f5fb335ab9606c4682f7b246eca60a506d68cf9e')
        if main_gate.COMPONENT_PROJECT != '09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a':
            raise ValueError("complete original component project remains fixed")
        strict,q,ctx=state["strict"],state["q"],state["ctx"]
        for name in ("tensor","logical_raw","snapshot","need","dump","sha","release","check_tensor"):
            globals()[name]=getattr(strict,name)
        self_path=str(Path(__file__).resolve())
        need(self_path in state["sources"] and state["sources"][self_path]["sha256"]==sha(raw),
             "resource qualifier complete source snapshot before reference execution")
        strict.progress(args.output,"waiting-resource-oracle-lock")
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            torch=strict.start_oracle(state,args.output)
            owners=q.Owners(args.output)
            Capture=q.capture_session_class(ctx["wire"])
            native=Capture(args.build/"heptatorch",args.output/"native-lifecycle",owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            counters=dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,
                          max_absolute_error=0.0,max_relative_error=0.0)
            rows=lifecycle(torch,native,ctx,args.output)
            rows.extend(extra_lifetime(state,torch,native,ctx,args.output,counters))
            strict.finish_session(native,ctx,args.output,processes,"logsigmoid-lifecycle",0,len(rows))
            native=None
            native=Capture(args.build/"heptatorch",args.output/"native-forward-resource",owners)
            ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            recovery=forward_resource(state,torch,native,ctx,args.output,counters)
            strict.finish_session(native,ctx,args.output,processes,"logsigmoid-real-forward-OOM",0,1)
            native=None
            custody=strict.finish_oracle(state,args.output)
            report=dict(schema="heptatorch.integrated-activation1052.logsigmoid.lifecycle-resource.v1",
                status="PASS_LIFECYCLE_DTYPE_AND_FORWARD_RESOURCE_ONLY",
                source_sha256=main_gate.SOURCE,native_sha256=main_gate.IMAGE,functions=1052,two_cold_builds_checked=True,
                lifecycle_cases=len(rows),real_forward_resource_cases=1,
                lifecycle=rows,resource=recovery,numerical_checks=counters,
                reference_custody=custody,native_processes=processes,owner_files=owners.records,
                source_input_manifest_sha256=sha((args.output/"source-input-manifest.json").read_bytes()),
                all_inputs_unchanged=True,native_executed=True,Torch_executed=True,
                independent_physical_readback_completed=False,
                additional_backward_resource_completed=False,
                full_bounded_logsigmoid_qualification_complete=False,full_pytorch_rewrite_complete=False)
            dump(args.output/"report.json",report)
            print(json.dumps({key:report[key] for key in ("status","source_sha256","native_sha256",
                "lifecycle_cases","real_forward_resource_cases")},sort_keys=True),flush=True)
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
