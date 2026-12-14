#!/usr/bin/env python3
"""Native flip malformed-domain, ownership, rollback and real allocation controls."""
import argparse
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("flip_native_controls",HERE/"native.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
s,fixtures = native.s,native.fixtures


def refusals(run,dtype):
    source = run.call([s.create(run.wire,fixtures.operand(dtype,[2,3]))],label="create-domain-source")[0]["value"]
    memory = run.observer.Memory(run.owner("domain-source-owner")["bytes"])
    witness = run.observer.source_witness(memory,source)
    tensor = memory.tensor(source)
    baseline = native.operation(run.wire,source,[1])
    rejected = 0
    def reject(label,commands,status):
        nonlocal rejected
        run.call(commands,label=label,error=status)
        rejected += 1
    for field,values in ((1,(0,2,s.MASK)),(2,(0,2,s.MASK)),(6,(1,s.MASK)),(7,(1,s.MASK)),
                         (4,(0,32,95,97,104,s.MASK)),(5,(2,65,s.MASK))):
        for value in values:
            command = list(baseline)
            command[field] = value
            reject(f"malformed-{field}-{value}",[tuple(command)],7)
    for dims in ([2],[-3],[0,0],[0,-2],[1,-1],[-(1<<63)],[(1<<63)-1]):
        reject("invalid-dims-"+str(dims),[native.operation(run.wire,source,dims)],2)
    for index,handle in enumerate((0,s.MASK,tensor["storage"],tensor["version_handle"],
                                   tensor["geometry_hold"],run.wire.reference(1))):
        reject("invalid-handle-"+str(index),[native.operation(run.wire,handle,[0])],1)
    stale = run.call([s.create(run.wire,fixtures.operand(dtype,[1]))],label="create-stale")[0]["value"]
    run.call([(147,1,5,stale)],label="release-stale")
    reject("stale-handle",[native.operation(run.wire,stale,[0])],1)
    reject("late-created-output-bad-axis",[baseline,native.operation(run.wire,source,[2])],2)
    reject("late-release-then-use",[(147,1,5,source),baseline],1)
    after = run.observer.Memory(run.owner("domain-source-after")["bytes"])
    s.need(run.observer.source_witness(after,source) == witness,"all domain refusals preserve the whole source")
    run.call([(147,1,5,source)],label="release-domain-source")
    run.observer.Memory(run.owner("domain-reclaimed")["bytes"]).population([],[])
    return rejected


def raw_bool_case(run,byte,number,shape,strides,dims,raw,expected):
    label=f"raw-bool-{byte}-{number}"
    recipe=dict(dtype=1,shape=shape,strides=strides,offset=0,storage_elements=len(raw),physical_hex=raw.hex())
    source=run.call([s.create(run.wire,recipe)],label=label+"/create")[0]["value"]
    before=run.observer.Memory(run.owner(label+"/source-owner")["bytes"])
    original=before.tensor(source)
    witness=run.observer.source_witness(before,source)
    command=native.operation(run.wire,source,dims)
    legacy=(205,*command[1:])
    run.call([legacy],label=label+"/legacy-205-refusal",error=7)
    run.call([command,legacy],label=label+"/late-legacy-rollback",error=7)
    result=run.call([command,(147,1,3,run.wire.reference(1))],label=label+"/success")
    output=result[0]["value"]
    after=run.observer.Memory(run.owner(label+"/output-owner")["bytes"])
    value=after.tensor(output)
    s.need(result[1]["payload"]==expected and value["logical_hex"]==expected.hex(),"literal raw/normalized Bool output")
    s.need(value["storage"]!=original["storage"] and value["version_handle"]!=original["version_handle"],"independent Bool copy ownership")
    s.need(run.observer.source_witness(after,source)==witness,"complete raw Bool input unchanged")
    run.call([(147,1,5,source),(147,1,5,output)],label=label+"/release")


def bool_controls(run):
    accepted = 0
    for byte in (2,127,255):
        variants=(
            ([3],[1],[],bytes((0,byte,1)),bytes((0,1,1))),
            ([3],[1],[0],bytes((0,byte,1)),bytes((1,1,0))),
            ([2,3],[3,1],[0],bytes((0,byte,1,byte,0,byte)),bytes((byte,0,byte,0,byte,1))),
            ([2,3],[3,1],[1],bytes((0,byte,1,byte,0,byte)),bytes((1,1,0,1,0,1))))
        for number,variant in enumerate(variants):
            raw_bool_case(run,byte,number,*variant)
            accepted+=1
    recipe = dict(dtype=1,shape=[3],strides=[2],offset=1,storage_elements=7,physical_hex="02000201020102")
    source = run.call([s.create(run.wire,recipe)],label="ignored-padding-create")[0]["value"]
    replies = run.call([native.operation(run.wire,source,[0]),(147,1,3,run.wire.reference(1))],label="ignored-padding-flip")
    s.need(replies[1]["payload"] == b"\x01\x01\x00","only logical Bool bytes must be canonical")
    run.call([(147,1,5,source),(147,1,5,replies[0]["value"])],label="ignored-padding-release")
    run.observer.Memory(run.owner("bool-reclaimed")["bytes"]).population([],[])
    return dict(raw_bool_acceptances=accepted,legacy205_refusals=2*accepted,
                raw_copy_paths=3,canonicalizing_paths=9,padding_flip_calls=1)


def autograd_refusal(run):
    source = run.call([run.wire.tensor([2],[1.0,2.0],requires=1)],label="requires-grad-source")[0]["value"]
    run.call([native.operation(run.wire,source,[0])],label="requires-grad-refused",error=7)
    # The original public release route owns this legacy differentiable tensor.
    run.call([(41,source)],label="requires-grad-release")
    run.observer.Memory(run.owner("grad-reclaimed")["bytes"]).population([],[])
    return 1


def raw_bool_allocation_failure(run):
    recipe=dict(dtype=1,strides=[1,1],offset=0,storage_elements=8191,physical_hex=(b"\xff"*8191).hex())
    handles=[r["value"] for r in run.call([
        s.create(run.wire,dict(recipe,shape=[4096,4096])),
        s.create(run.wire,dict(recipe,shape=[64,2]))],label="raw-allocation-inputs")]
    before=run.observer.Memory(run.owner("raw-allocation-before")["bytes"])
    witnesses={h:run.observer.source_witness(before,h) for h in handles}
    run.call([native.operation(run.wire,handles[0],[0])],label="raw-copy-allocation-refusal",error=3)
    result=run.call([native.operation(run.wire,handles[1],[0]),
        (147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label="raw-copy-same-child-recovery")
    output=result[0]["value"]
    after=run.observer.Memory(run.owner("raw-allocation-recovery")["bytes"])
    value=after.tensor(output)
    s.need(value["shape"]==[64,2] and value["strides"]==[2,1] and value["dtype"]==1
           and value["offset"]==value["version"]==0 and value["storage_bytes"]==128,"raw recovery output geometry")
    s.need(result[2]["payload"]==b"\xff"*128 and value["physical_hex"]==(b"\xff"*128).hex(),"complete raw-preserving recovery values")
    s.need(value["storage"] not in {w["node"][27] for w in witnesses.values()}
           and value["version_handle"] not in {w["node"][28] for w in witnesses.values()},"independent raw recovery ownership")
    s.need(set(after.owned_tokens())=={*handles,output},"exact raw resource Tensor population")
    s.need(all(run.observer.source_witness(after,h)==w for h,w in witnesses.items()),"raw resource sources unchanged")
    run.call([(147,1,5,h) for h in [*handles,output]],label="raw-allocation-cleanup")
    run.observer.Memory(run.owner("raw-allocation-reclaimed")["bytes"]).population([],[])
    return dict(real_allocation_failures=1,same_process_raw_recoveries=1)


def allocation_failure(run,dtype):
    width = fixtures.DTYPES[dtype][1]
    one = {0:0x3f800000,1:255,2:1,4:0x3ff0000000000000,5:0x3c00,6:0x3f80}[dtype]
    expected_word = 1 if dtype == 1 else one
    template = dict(dtype=dtype,width=width,strides=[0,0],offset=0,storage_elements=1,
                    physical_hex=one.to_bytes(width,"little").hex())
    handles = [r["value"] for r in run.call([
        s.create(run.wire,dict(template,shape=[4096,4096])),
        s.create(run.wire,dict(template,shape=[4096,1]))],label="allocation-inputs")]
    initial = run.observer.Memory(run.owner("allocation-input-owner")["bytes"])
    source_witnesses = {h:run.observer.source_witness(initial,h) for h in handles}
    # A real 16/32/64/128 MiB output exceeds the observed 20 MiB address limit.
    run.call([native.operation(run.wire,handles[0],[0,1])],label="real-allocation-refusal",error=3)
    replies = run.call([native.operation(run.wire,handles[1],[0,1]),
        (147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label="same-child-recovery")
    output = replies[0]["value"]
    memory = run.observer.Memory(run.owner("allocation-recovery-owner")["bytes"])
    value = memory.tensor(output)
    s.need(value["shape"] == [4096,1] and value["dtype"] == dtype and value["numel"] == 4096
           and value["storage_bytes"] == 4096*width and value["version"] == value["offset"] == 0,
           "complete recovery output shape, dtype, storage, offset and Version")
    s.need(replies[2]["payload"] == expected_word.to_bytes(width,"little")*4096,"complete recovered native values")
    s.need(value["storage"] not in {w["node"][27] for w in source_witnesses.values()}
           and value["version_handle"] not in {w["node"][28] for w in source_witnesses.values()},
           "recovered output independent Storage and Version")
    s.need(set(memory.owned_tokens()) == {*handles,output},"exact resource input/output Tensor population")
    s.need(all(run.observer.source_witness(memory,h) == w for h,w in source_witnesses.items()),
           "all physical source bytes and ownership are unchanged")
    run.call([(147,1,5,h) for h in [*handles,output]],label="allocation-cleanup")
    run.observer.Memory(run.owner("allocation-reclaimed")["bytes"]).population([],[])
    result=dict(real_allocation_failures=1,same_process_small_recoveries=1)
    if dtype == 1:
        raw_bool_allocation_failure(run)
        result.update(real_allocation_failures=2,same_process_small_recoveries=2,
                      bool_normalizing_recoveries=1,bool_raw_recoveries=1)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary","build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    s.pin_helpers()
    bound = native.bind_build(args.build_report.resolve(),args.binary.resolve())
    wire = s.load("tests/differentiable_view_native_review/protocol.py","flip_control_wire")
    observer = s.load("tests/rankn_views/observer.py","flip_control_owner")
    storage = s.load("tests/rankn_views/owner_cas.py","flip_control_cas")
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
            if dtype == 1:
                result["bool"] = bool_controls(active)
            if dtype == 0:
                result["autograd_refusals"] = autograd_refusal(active)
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
        report = dict(schema="heptatorch.rankn-flip-rawbool.controls.v2",status="PASS_NATIVE_FLIP_RAWBOOL_CONTROLS",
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
