#!/usr/bin/env python3
"""Native repeat/tile protocol, bound, explicit AD refusal and real allocation controls."""
import argparse
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("repeat_native_controls",HERE/"native.py")
native=importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
s,fixtures=native.s,native.fixtures


def refusals(run,dtype):
    source=run.call([s.create(run.wire,fixtures.operand(dtype,[2,3]))],label="create-domain-source")[0]["value"]
    memory=run.observer.Memory(run.owner("domain-source-owner")["bytes"])
    witness=run.observer.source_witness(memory,source)
    tensor=memory.tensor(source)
    baseline=native.operation(run.wire,source,[1,2])
    rejected=0
    def reject(label,commands,status):
        nonlocal rejected
        run.call(commands,label=label,error=status)
        rejected+=1
    for field,values in ((1,(0,2,s.MASK)),(2,(0,3,s.MASK)),(6,(1,s.MASK)),(7,(1,s.MASK)),
                         (4,(0,32,95,97,104,s.MASK)),(5,(1,65,s.MASK))):
        for value in values:
            command=list(baseline)
            command[field]=value
            reject(f"malformed-{field}-{value}",[tuple(command)],2 if field==5 and value==1 else 7)
    for factors in ([],[1],[-1,1],[1,-1],[-(1<<63),1],[1,-(1<<63)],[262145,1]):
        reject("invalid-factors-"+str(factors),[native.operation(run.wire,source,factors)],2)
    for index,handle in enumerate((0,s.MASK,tensor["storage"],tensor["version_handle"],
                                   tensor["geometry_hold"],run.wire.reference(1))):
        reject("invalid-handle-"+str(index),[native.operation(run.wire,handle,[1,1])],1)
    stale=run.call([s.create(run.wire,fixtures.operand(dtype,[1]))],label="create-stale")[0]["value"]
    run.call([(147,1,5,stale)],label="release-stale")
    reject("stale-handle",[native.operation(run.wire,stale,[1])],1)
    reject("late-created-output-invalid-count",[baseline,native.operation(run.wire,source,[])],2)
    reject("late-release-then-use",[(147,1,5,source),baseline],1)
    after=run.observer.Memory(run.owner("domain-source-after")["bytes"])
    s.need(run.observer.source_witness(after,source)==witness,"all refused transactions preserve the entire source")
    s.need(rejected==35,"exact frozen protocol/control population per dtype")
    run.call([(147,1,5,source)],label="release-domain-source")
    run.observer.Memory(run.owner("domain-reclaimed")["bytes"]).population([],[])
    return rejected


def dimension_caps(run,dtype):
    source=run.call([s.create(run.wire,fixtures.operand(dtype,[0,1]))],label="cap-source")[0]["value"]
    before=run.observer.Memory(run.owner("cap-source-owner")["bytes"])
    original=before.tensor(source)
    witness=run.observer.source_witness(before,source)
    expected=dict(dtype=fixtures.DTYPES[dtype][0],shape=[0,262144],strides=[262144,1],
                  offset=0,numel=0,width=fixtures.DTYPES[dtype][1],storage_bytes=0,
                  physical_hex="",logical_hex="",version=0,is_view=False)
    for action in (1,2):
        replies=run.call([native.operation(run.wire,source,[1,262144],action),
            (147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=f"cap-{action}-accepted")
        output=replies[0]["value"]
        after=run.observer.Memory(run.owner(f"cap-{action}-accepted-owner")["bytes"])
        value=s.observed_tensor(after,output,expected,replies[1],replies[2],is_view=False,base_handle=0)
        s.need(value["storage"]!=original["storage"] and value["version_handle"]!=original["version_handle"],
               "empty result has independent Storage and Version identities")
        after.population([source,output],[source,output])
        s.need(run.observer.source_witness(after,source)==witness,"exact dimension cap preserves source")
        run.call([native.operation(run.wire,source,[1,262145],action)],label=f"cap-{action}-refused",error=2)
        run.call([(147,1,5,output)],label=f"cap-{action}-release")
    run.call([(147,1,5,source)],label="cap-source-release")
    run.observer.Memory(run.owner("cap-reclaimed")["bytes"]).population([],[])
    return dict(exact_dimension_cap_successes=2,above_dimension_cap_refusals=2)


def autograd_refusals(run,dtype):
    count=0
    if dtype==0:
        legacy=run.call([run.wire.tensor([2],[1.0,2.0],requires=1)],label="legacy-grad-leaf")[0]["value"]
        for action in (1,2):
            run.call([native.operation(run.wire,legacy,[1],action)],label=f"legacy-grad-{action}-refused",error=7)
            count+=1
        run.call([(41,legacy)],label="legacy-grad-release")
        run.observer.Memory(run.owner("legacy-grad-reclaimed")["bytes"]).population([],[])
    if dtype in (0,4,5,6):
        for rank in (1,5,64):
            recipe=fixtures.operand(dtype,[1]*rank)
            source=run.call([s.create(run.wire,recipe),(202,1,1,run.wire.reference(1))],
                            label=f"typed-grad-r{rank}-leaf")[0]["value"]
            memory=run.observer.Memory(run.owner(f"typed-grad-r{rank}-owner")["bytes"])
            node=memory.node(memory.row(1,source)[6])
            s.need(node[0]==rank and node[4]==1 and node[72]==dtype,"actual typed rank-N requires-grad leaf")
            for action in (1,2):
                run.call([native.operation(run.wire,source,[1]*rank,action)],
                         label=f"typed-grad-r{rank}-a{action}-refused",error=7)
                count+=1
            run.call([(202,1,4,source)],label=f"typed-grad-r{rank}-release")
            run.observer.Memory(run.owner(f"typed-grad-r{rank}-reclaimed")["bytes"]).population([],[])
    return count

def allocation_failure(run,dtype):
    width = fixtures.DTYPES[dtype][1]
    one = {0:0x3f800000,1:1,2:1,4:0x3ff0000000000000,5:0x3c00,6:0x3f80}[dtype]
    template = dict(dtype=dtype,width=width,strides=[0,0],offset=0,storage_elements=1,
                    physical_hex=one.to_bytes(width,"little").hex())
    handles = [r["value"] for r in run.call([
        s.create(run.wire,dict(template,shape=[4096,4096])),
        s.create(run.wire,dict(template,shape=[4096,1]))],label="allocation-inputs")]
    initial = run.observer.Memory(run.owner("allocation-input-owner")["bytes"])
    source_witnesses = {h:run.observer.source_witness(initial,h) for h in handles}
    # A real 16/32/64/128 MiB output exceeds the observed 20 MiB address limit.
    run.call([native.operation(run.wire,handles[0],[1,1])],label="real-allocation-refusal",error=3)
    replies = run.call([native.operation(run.wire,handles[1],[1,1]),
        (147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label="same-child-recovery")
    output = replies[0]["value"]
    memory = run.observer.Memory(run.owner("allocation-recovery-owner")["bytes"])
    value = memory.tensor(output)
    s.need(value["shape"] == [4096,1] and value["dtype"] == dtype and value["numel"] == 4096
           and value["storage_bytes"] == 4096*width and value["version"] == value["offset"] == 0,
           "complete recovery output shape, dtype, storage, offset and Version")
    s.need(replies[2]["payload"] == one.to_bytes(width,"little")*4096,"complete recovered native values")
    s.need(value["storage"] not in {w["node"][27] for w in source_witnesses.values()}
           and value["version_handle"] not in {w["node"][28] for w in source_witnesses.values()},
           "recovered output independent Storage and Version")
    s.need(set(memory.owned_tokens()) == {*handles,output},"exact resource input/output Tensor population")
    s.need(all(run.observer.source_witness(memory,h) == w for h,w in source_witnesses.items()),
           "all physical source bytes and ownership are unchanged")
    run.call([(147,1,5,h) for h in [*handles,output]],label="allocation-cleanup")
    run.observer.Memory(run.owner("allocation-reclaimed")["bytes"]).population([],[])
    return dict(real_allocation_failures=1,same_process_small_recoveries=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary","build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    s.pin_helpers()
    bound = native.bind_build(args.build_report.resolve(),args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py","repeat_control_wire")
    observer = s.load("tests/rankn_views/observer.py","repeat_control_owner")
    storage = s.load("tests/rankn_views/owner_cas.py","repeat_control_cas")
    args.output.mkdir(parents=True,exist_ok=False)
    sources = native.producer_sources()
    for relative,digest in sources.items():
        target = args.output/"producer"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        raw = (native.ROOT/relative).read_bytes()
        s.need(s.sha(raw) == digest,"complete source snapshot")
        target.write_bytes(raw)
    s.save(args.output/"inputs.json",dict(build=bound,sources=sources))
    cas = storage.Writer(args.output/"owner-cas")
    sessions,results,active = [],{},None
    try:
        for dtype in fixtures.DTYPES:
            active = s.Run(args.binary.resolve(),args.output/f"d{dtype}-controls",cas,wire,observer)
            active.call([],label="initialize")
            result = dict(refusal_transactions=refusals(active,dtype))
            result["dimension_caps"] = dimension_caps(active,dtype)
            result["autograd_refusals"] = autograd_refusals(active,dtype)
            sessions.append(dict(active.finish(),name=active.path.name))
            active = None
            limited = SimpleNamespace(**{key:getattr(wire,key) for key in ("packet","parse","Payload","reference")},
                Session=lambda executable,directory:wire.Session(executable,directory=directory,address_limit=20<<20))
            active = s.Run(args.binary.resolve(),args.output/f"d{dtype}-resources",cas,limited,observer)
            active.call([],label="initialize")
            limits = Path(f"/proc/{active.session.pid}/limits").read_bytes()
            (active.path/"child-limits.txt").write_bytes(limits)
            line = next(x for x in limits.decode().splitlines() if x.startswith("Max address space"))
            s.need(line.split()[-3:-1] == [str(20<<20)]*2,"actual child address limit")
            result["resources"] = allocation_failure(active,dtype)
            result["limits_sha256"] = s.sha(limits)
            sessions.append(dict(active.finish(),name=active.path.name))
            active = None
            results[str(dtype)] = result
        s.need(native.bind_build(args.build_report.resolve(),args.binary.resolve()) == bound,"complete build unchanged")
        s.need(all(s.sha((native.ROOT/p).read_bytes()) == digest for p,digest in sources.items()),"source unchanged")
        counts = dict(protocol_refusals=sum(r["refusal_transactions"] for r in results.values()),
            dimension_cap_successes=sum(r["dimension_caps"]["exact_dimension_cap_successes"] for r in results.values()),
            dimension_cap_refusals=sum(r["dimension_caps"]["above_dimension_cap_refusals"] for r in results.values()),
            autograd_refusals=sum(r["autograd_refusals"] for r in results.values()),
            actual_allocation_failures=sum(r["resources"]["real_allocation_failures"] for r in results.values()),
            same_child_recoveries=sum(r["resources"]["same_process_small_recoveries"] for r in results.values()))
        s.need(counts == dict(protocol_refusals=210,dimension_cap_successes=12,dimension_cap_refusals=12,
            autograd_refusals=26,actual_allocation_failures=6,same_child_recoveries=6), "complete declared control population")
        report = dict(schema="heptatorch.rankn-repeat.controls.v1",status="PASS_NATIVE_REPEAT_CONTROLS",counts=counts,
            build=bound,results=results,sessions=sessions,owner_cas=cas.report(),native_executed=True,
            frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
            whole_pytorch_contract_qualified=False,full_pytorch_rewrite_complete=False)
        s.save(args.output/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("sessions","owner_cas")},sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        s.save(args.output/"failure.json",dict(traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
