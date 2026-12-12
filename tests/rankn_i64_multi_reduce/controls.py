#!/usr/bin/env python3
"""Actual152 protocol precedence, transaction rollback and allocation controls."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
import traceback
import importlib.util

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("multi_control_qualifier",HERE/"qualify.py")
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)


def protocol(run,row):
    wire=run.wire;inputs=q.inputs;MAX=inputs.MASK
    source=run.call([run.create(row["input"])],label="source")[0]["value"]
    request=next(r for r in row["reductions"] if r["dims"] == [] and r["action"] == 1 and not r["keepdim"])
    valid=list(q.command(wire,source,request));before=run.owner("before-controls",True)
    bad=[]
    for at,values,status in ((1,(0,2,MAX),7),(2,(0,2,5,MAX),7),(6,(2,MAX),7),
                             (7,(1,MAX),7),(4,(65,MAX),2),(5,(8,MAX),7)):
        for value in values:
            command=valid.copy();command[at]=value;bad.append((f"field-{at}-{value}",command,status))
    for offset in (0,97,104,MAX):
        command=valid.copy();command[4]=1;command[5]=offset;bad.append((f"span-{offset}",command,7))
    bad.append(("short-payload",[152,1,1,source,2,wire.Payload(inputs.data([0])),0,0],7))
    for name,command,status in bad:
        run.call([command],label=name,error=status)
    for action in inputs.ACTIONS:
        for handle in (0,MAX,wire.reference(1)):
            command=valid.copy();command[2]=action;command[3]=handle
            run.call([command],label=f"bad-handle-{action}-{handle}",error=1)
    wrong=[]
    for dtype,(width,word) in {0:(4,0x3f800000),1:(1,1),4:(8,0x3ff0000000000000),5:(2,0x3c00),6:(2,0x3f80)}.items():
        physical=dict(row["input"],dtype=dtype,width=width,
                      physical_hex=(word.to_bytes(width,"little")*row["input"]["storage_elements"]).hex())
        handle=run.call([run.create(physical)],label=f"dtype-{dtype}")[0]["value"];wrong.append(handle)
        for action in inputs.ACTIONS:
            run.call([q.command(wire,handle,dict(request,action=action,dims=[MAX]))],label=f"dtype-before-axis-{dtype}-{action}",error=7)
    for name,commands,status in (
        ("allocation-then-action",[run.create(row["input"]),q.command(wire,wire.reference(1),request),[152,1,2,source]],7),
        ("result-then-duplicate",[valid,q.command(wire,source,dict(request,dims=[0,-len(row["input"]["shape"])]))],2),
        ("release-then-use",[(147,1,5,source),valid],1),
        ("new-result-release-then-bad-version",[valid,(147,1,5,wire.reference(1)),[152,2,1,source]],7),
    ):
        run.call(commands,label="late-"+name,error=status)
    result=run.call([run.create(row["input"]),q.command(wire,wire.reference(1),request),
                    (147,1,2,wire.reference(2)),(147,1,3,wire.reference(2))],label="positive-local-reference")
    run.metadata(result[2],result[3],result[1]["value"],request["result"],"actual-local-reference-value")
    after=run.owner("after-controls",True)
    q.need(q.support.input_witness(run.observe.Memory(before["bytes"]),source) ==
           q.support.input_witness(run.observe.Memory(after["bytes"]),source),"source-owned bytes survive all controls")
    run.structural.append(dict(input_handle=source,before_sha256=q.sha(before["bytes"]),
                               after_sha256=q.sha(after["bytes"]),local_result=result[1]["value"]))
    run.call([(147,1,5,h) for h in wrong+[source,result[0]["value"],result[1]["value"]]],label="release-controls")
    final=run.observe.Memory(run.owner("control-final",True)["bytes"])
    q.need(final.live_tensor_count() == 0 and not final.geometry_holds(),"control ownership cleanup")
    return dict(invalid_headers=len(bad),late_transactions=4,wrong_dtype_requests=15,positive_local_references=1)


def resource(run,row):
    # The source owns sixteen bytes and has no logical elements. Reducing its
    # empty first axis is legal for sum and requests 128 MiB of result storage.
    # The child's observed 56 MiB address-space limit forces real allocation
    # refusal, with no assumptions about Owner slot capacity or free-list size.
    source=dict(dtype=2,width=8,shape=[0,4096,4096],strides=[16777216,4096,1],offset=0,
                storage_elements=2,physical_hex=q.inputs.data([-(1<<63),(1<<63)-1]).hex())
    handle=run.call([run.create(source)],label="resource-tiny-empty-source")[0]["value"]
    limits=Path(f"/proc/{run.session.pid}/limits").read_bytes()
    (run.path/"child-limits.txt").write_bytes(limits)
    line=next(x for x in limits.decode().splitlines() if x.startswith("Max address space"))
    q.need(line.split()[-3:-1] == [str(56<<20)]*2,"observed actual child soft/hard RLIMIT_AS")
    for keep in (False,True):
        request=dict(action=1,dims=[0],keepdim=keep)
        run.call([q.command(run.wire,handle,request)],label=f"real-result-allocation-refusal-{int(keep)}",error=3)
    for action in (3,4):
        run.call([q.command(run.wire,handle,dict(action=action,dims=[0],keepdim=False))],
                 label=f"empty-extrema-before-allocation-{action}",error=2)
    huge=dict(source,shape=[0,4097,4096],strides=[4097*4096,4096,1])
    huge_handle=run.call([run.create(huge)],label="output-count-limit-source")[0]["value"]
    run.call([q.command(run.wire,huge_handle,dict(action=1,dims=[0],keepdim=False))],
             label="output-count-before-allocation",error=2)
    run.call([(147,1,5,handle),(147,1,5,huge_handle)],label="release-resource-inputs")
    request=next(r for r in row["reductions"] if r["dims"] == [] and r["action"] == 1 and not r["keepdim"])
    got=run.call([run.create(row["input"]),q.command(run.wire,run.wire.reference(1),request),
                  (147,1,2,run.wire.reference(2)),(147,1,3,run.wire.reference(2))],label="small-operation-recovers")
    run.metadata(got[2],got[3],got[1]["value"],request["result"],"actual-post-allocation-recovery")
    run.owner("recovered-live-output",True)
    run.call([(147,1,5,got[0]["value"]),(147,1,5,got[1]["value"])],label="release-recovery")
    final=run.observe.Memory(run.owner("resource-final",True)["bytes"])
    q.need(final.live_tensor_count() == 0 and not final.geometry_holds(),"allocation failure and recovery leak no ownership")
    return dict(actual_allocation_refusals=2,empty_before_allocation_refusals=2,output_count_refusals=1,
                post_failure_small_operation_successes=1,address_limit_bytes=56<<20,
                same_large_request_recovery_claimed=False)


def main():
    parser=argparse.ArgumentParser()
    for name in ("binary","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    support_path=q.REPO/"tests/rankn_i64_reduce/qualify.py"
    q.need(q.sha(support_path.read_bytes()) == q.SUPPORT_SHA,"frozen observer driver")
    support=q.module(support_path,"multi_controls_support");q.support=support
    for name,digest in support.PINS.items():
        q.need(q.sha((q.REPO/name).read_bytes()) == digest,"frozen support "+name)
    wire=q.module(q.REPO/"tests/differentiable_view_native_review/protocol.py","multi_controls_wire")
    observe=q.module(q.REPO/"tests/rankn_tensor/observer.py","multi_controls_owner")
    builder=q.module(HERE/"build_binding.py","multi_controls_cold_build")
    build=builder.bind_build(args.build_report.resolve(),args.binary.resolve())
    rows,reference=q.bind_reference(args.reference.resolve())
    sample=next(x for x in rows if len(x["input"]["shape"]) == 5 and x["input"]["layout"] == "dense")
    scalar=next(x for x in rows if x["input"]["shape"] == [] and x["input"]["layout"] == "dense")
    args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
    identity=dict(build=build,reference=reference,qualifier_sha256=q.sha((HERE/"qualify.py").read_bytes()),
                  controls_sha256=q.sha(Path(__file__).read_bytes()),support_sha256=q.SUPPORT_SHA)
    (args.output/"inputs.json").write_text(json.dumps(identity,indent=2,sort_keys=True)+"\n")
    active=None;runs=[];results={}
    try:
        for name,api,row,operation in (("protocol",wire,sample,protocol),
            ("resource",SimpleNamespace(packet=wire.packet,parse=wire.parse,Payload=wire.Payload,
                reference=wire.reference,Session=lambda binary,directory: wire.Session(binary,directory=directory,address_limit=56<<20)),scalar,resource)):
            active=support.Run(api,observe,args.binary.resolve(),args.output/name)
            results[name]=operation(active,row);active.finish()
            runs.append(dict(name=name,frames=active.session.frames,exit_code=active.session.exit_code,
                rollback_bytes=active.rollback_bytes,readonly_bytes=active.readonly_bytes,
                rejected_transactions=sum(bool(x["observed_status"]) for x in active.frames),
                owner_records=len(active.owners)))
            active=None
        q.need(q.sha(args.binary.read_bytes()) == build["native_sha256"],"same actual ELF after controls")
        report=dict(status="PASS_RANKN_I64_MULTI_NATIVE_PROTOCOL_AND_ALLOCATION_CONTROLS",identity=identity,
                    native_executed=True,native_processes=len(runs),runs=runs,results=results,
                    frames=sum(x["frames"] for x in runs),rejected_transactions=sum(x["rejected_transactions"] for x in runs),
                    rollback_bytes=sum(x["rollback_bytes"] for x in runs),readonly_bytes=sum(x["readonly_bytes"] for x in runs),
                    full_pytorch_rewrite_complete=False)
        (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
        print(json.dumps({k:v for k,v in report.items() if k != "identity"},sort_keys=True))
    except BaseException:
        code=active.failure() if active else None
        (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_MULTI_CONTROLS",completed=list(results),
            exit_code=code,identity=identity,traceback=traceback.format_exc()),indent=2,sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
