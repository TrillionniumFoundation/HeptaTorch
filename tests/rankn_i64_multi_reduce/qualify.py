#!/usr/bin/env python3
"""Real opcode152 qualification against separately captured fixed CPU Torch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
SUPPORT_SHA="3fcd3d84625343a4d1f4bd4c42b536063bfaf459f88fbc38ce17181b047a56b6"


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    loaded=importlib.util.module_from_spec(spec);spec.loader.exec_module(loaded)
    return loaded


inputs=module(HERE/"cases.py","multi_numeric_inputs")


def command(wire,handle,request):
    dims=request["dims"]
    payload=wire.Payload(inputs.data(dims)) if dims else 0
    return (152,1,request["action"],handle,len(dims),payload,int(request["keepdim"]),0)


def bind_reference(directory):
    report=json.loads((directory/"report.json").read_text())
    raw=(directory/"observations.jsonl").read_bytes()
    need(report["status"] == "PASS_RANKN_I64_MULTI_PINNED_TORCH_REFERENCE"
         and report["cases"] == 489 and report["reduction_calls"] == 47694
         and report["invalid_axis_errors"] == 660 and report["observations_sha256"] == sha(raw),
         "complete real reference census and bytes")
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed Torch identity")
    for name in ("base_cases.py","cases.py","reference.py"):
        need(report["sources"][name] == sha((HERE/name).read_bytes()),"reference source: "+name)
    process=json.loads((directory/"process.json").read_text())
    stdout=(directory/"process.stdout").read_bytes();stderr=(directory/"process.stderr").read_bytes()
    need(process["exit_code"] == 0 and process["stderr_bytes"] == len(stderr) == 0
         and process["stdout_bytes"] == len(stdout) and json.loads(stdout.splitlines()[-1]) == report,
         "real reference process and complete streams")
    need(process["collector_sha256"] == sha((HERE/"collect_reference.py").read_bytes()),"actual collector")
    provenance=json.loads((directory/"provenance.json").read_text())
    need(provenance["observations_sha256"] == sha(raw)
         and provenance["process_sha256"] == sha((directory/"process.json").read_bytes()),"reference custody")
    rows=[json.loads(line) for line in raw.splitlines()]
    need([r["input"] for r in rows] == inputs.cases()
         and inputs.digest(inputs.cases()) == report["cases_sha256"],"every physical recipe")
    take=lambda x:{k:x[k] for k in ("action","name","dims","keepdim")}
    for row in rows:
        need([take(x) for x in row["reductions"]] == inputs.requests(row["input"]),"all reduction requests")
        need([take(x) for x in row["invalid_axes"]] == inputs.invalid_requests(row["input"]),"all invalid axes")
    return rows,dict(report_sha256=sha((directory/"report.json").read_bytes()),observations_sha256=sha(raw),
                     process_sha256=sha((directory/"process.json").read_bytes()),provenance=provenance)


def numerical_case(run,reference,support):
    row=reference["input"];label=row["id"];wire=run.wire
    records=run.call([run.create(row),(147,1,2,wire.reference(1)),(147,1,3,wire.reference(1))],label=label+"-create")
    source=records[0]["value"]
    query=run.metadata(records[1],records[2],source,reference["source"],label+"-input")
    lifetime=len(row["shape"]) in (0,5,32,64) and row["layout"] == "dense"
    if lifetime:
        alias=run.call([run.alias(source,row)],label=label+"-input-alias")[0]["value"]
        run.call([(147,1,5,source)],label=label+"-release-input-base")
        source=alias
        q,r=run.call([(147,1,2,source),(147,1,3,source)],label=label+"-surviving-alias",readonly=True)
        other=run.metadata(q,r,source,reference["source"],label+"-alias-metadata")
        need(other[6:8] == query[6:8],"alias retains input Storage/Version")
        query=other
    before=run.owner(label+"-input-before",True)
    mem=run.observe.Memory(before["bytes"]);witness=support.input_witness(mem,source)
    need(mem.tensor(source)["physical_hex"] == row["physical_hex"],"whole original input Storage")
    successful=[x for x in reference["reductions"] if x["status"] == "success"]
    observations=[]
    for begin in range(0,len(successful),8):
        chunk=successful[begin:begin+8];commands=[]
        for request in chunk:
            ordinal=len(commands)+1
            commands.extend((command(wire,source,request),(147,1,2,wire.reference(ordinal)),(147,1,3,wire.reference(ordinal))))
        got=run.call(commands,label=label+f"-reductions-{begin}")
        state=run.owner(label+f"-physical-{begin}",True);memory=run.observe.Memory(state["bytes"])
        need(support.input_witness(memory,source) == witness,"complete input-owned bytes unchanged")
        handles=[];storages=[];versions=[]
        for index,request in enumerate(chunk):
            result,meta,read=got[index*3:index*3+3]
            need(result["payload"] == b"","no reduction response payload")
            handle=result["value"];handles.append(handle)
            q=run.metadata(meta,read,handle,request["result"],label+f"-result-{begin+index}")
            storages.append(q[6]);versions.append(q[7])
            actual=memory.tensor(handle);expected=request["result"]
            for field in ("shape","strides","offset","physical_hex","logical_hex","storage_bytes","version"):
                need(actual[field] == expected[field],(label,begin+index,"full physical result",field))
            need(q[4] == 0 and not actual["requires_grad"],"fresh no-gradient result")
            observations.append(dict(request=request,handle=handle,owner_sha256=sha(state["bytes"]),frame=run.session.frames))
        for values,old in ((handles,source),(storages,query[6]),(versions,query[7])):
            need(len(set(values)) == len(values) and old not in values,"fresh output object identity")
        if lifetime and begin == 0:
            expected=chunk[0]["result"]
            geo=dict(dtype=2,shape=expected["shape"],strides=expected["strides"],offset=0,storage_elements=expected["numel"])
            alias=run.call([run.alias(handles[0],geo)],label=label+"-output-alias")[0]["value"]
            run.call([(147,1,5,handles[0])],label=label+"-release-output-base")
            q,r=run.call([(147,1,2,alias),(147,1,3,alias)],label=label+"-output-alias-survives",readonly=True)
            run.metadata(q,r,alias,expected,label+"-output-alias-value");handles[0]=alias
        run.call([(147,1,5,h) for h in handles],label=label+f"-release-results-{begin}")
    for index,request in enumerate(reference["reductions"]+reference["invalid_axes"]):
        if request["status"] == "error":
            run.call([command(wire,source,request)],label=label+f"-refusal-{index}",error=2)
    q,r=run.call([(147,1,2,source),(147,1,3,source)],label=label+"-input-unchanged",readonly=True)
    need(run.metadata(q,r,source,reference["source"],label+"-final-input") == query,"all source metadata unchanged")
    after=run.owner(label+"-input-after",True)
    need(support.input_witness(run.observe.Memory(after["bytes"]),source) == witness,"whole final input ownership")
    run.call([(147,1,5,source)],label=label+"-release-source")
    final=run.owner(label+"-released",True);mem=run.observe.Memory(final["bytes"])
    need(mem.live_tensor_count() == 0 and not mem.geometry_holds(),"all Tensor/geometry ownership reclaimed")
    run.structural.append(dict(id=label,input_handle=source,input_before_sha256=sha(before["bytes"]),
        input_after_sha256=sha(after["bytes"]),released_sha256=sha(final["bytes"]),outputs=observations,lifetime=lifetime))
    return dict(id=label,status="PASS",input_handle=source,successes=len(successful),
        refusals=sum(x["status"] == "error" for x in reference["reductions"]+reference["invalid_axes"]),
        frames=run.session.frames,lifetime=lifetime)


def main():
    parser=argparse.ArgumentParser()
    for option in ("binary","build-report","reference","output"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--case-limit",type=int)
    args=parser.parse_args();need(not sys.flags.optimize,"assertions enabled")
    support_path=REPO/"tests/rankn_i64_reduce/qualify.py"
    need(sha(support_path.read_bytes()) == SUPPORT_SHA,"unchanged native observer support")
    support=module(support_path,"multi_owned_native_support")
    for name,digest in support.PINS.items():
        need(sha((REPO/name).read_bytes()) == digest,"unchanged helper: "+name)
    need(sha((REPO/"tests/rankn_i64_reduce/cases.py").read_bytes()) == inputs.BASE_SHA,"original support input recipes")
    wire=module(REPO/"tests/differentiable_view_native_review/protocol.py","multi_native_wire")
    observe=module(REPO/"tests/rankn_tensor/observer.py","multi_physical_reader")
    builder=module(HERE/"build_binding.py","multi_cold_build_binder")
    rows,reference=bind_reference(args.reference.resolve())
    build=builder.bind_build(args.build_report.resolve(),args.binary.resolve())
    if args.case_limit is not None:
        rows=rows[:args.case_limit]
    args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
    identity=dict(build=build,reference=reference,reused_sources=support.PINS,support_sha256=SUPPORT_SHA,
                  sources={p.name:sha(p.read_bytes()) for p in HERE.glob("*.py")})
    (args.output/"inputs.json").write_text(json.dumps(identity,indent=2,sort_keys=True)+"\n")
    active=None;results=[];runs=[];started=time.monotonic();current="initialization"
    try:
        with (args.output/"results.jsonl").open("x") as stream:
            for index,row in enumerate(rows):
                current=row["input"]["id"]
                active=support.Run(wire,observe,args.binary.resolve(),args.output/f"case-{index:03d}")
                result=numerical_case(active,row,support);active.finish()
                result["directory"]=active.path.name
                runs.append(dict(directory=active.path.name,frames=active.session.frames,exit_code=active.session.exit_code,
                    rollback_bytes=active.rollback_bytes,readonly_bytes=active.readonly_bytes,owner_records=len(active.owners)))
                results.append(result);stream.write(json.dumps(result,sort_keys=True)+"\n");active=None
                if (index+1)%25 == 0:
                    stream.flush();print(json.dumps(dict(stage="native-multi-i64",completed=index+1,total=len(rows))),flush=True)
        need(sha(args.binary.read_bytes()) == build["native_sha256"],"executed image unchanged")
        report=dict(status="PASS_RANKN_I64_MULTI_NATIVE_NUMERIC_LAYOUT_LIFETIME",cases=len(results),
            reduction_calls=sum(len(r["reductions"]) for r in rows),invalid_axis_calls=sum(len(r["invalid_axes"]) for r in rows),
            successful_outputs=sum(r["successes"] for r in results),refused_requests=sum(r["refusals"] for r in results),
            frames=sum(r["frames"] for r in runs),native_processes=len(runs),runs=runs,
            lifecycle_cases=sum(r["lifetime"] for r in results),full_matrix=len(results)==489,
            rollback_bytes=sum(r["rollback_bytes"] for r in runs),readonly_bytes=sum(r["readonly_bytes"] for r in runs),
            native_executed=True,torch_executed_separately=True,model_execution_used=False,identity=identity,
            protocol_controls_qualified=False,resource_qualification_complete=False,
            full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
        (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
        print(json.dumps({k:v for k,v in report.items() if k not in ("identity","runs")},sort_keys=True))
    except BaseException:
        code=active.failure() if active is not None else None
        failure=dict(status="FAIL_RANKN_I64_MULTI_NATIVE",current=current,completed=len(results),
                     active_child_exit_code=code,traceback=traceback.format_exc(),identity=identity)
        (args.output/"failure.json").write_text(json.dumps(failure,indent=2,sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
