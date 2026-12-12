#!/usr/bin/env python3
"""Independent pure replay of every recorded152 frame and physical Owner."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path,name,digest):
    need(sha(path.read_bytes()) == digest,"fixed independent dependency")
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


wire=load(HERE.parent/"rankn_i64_reduce/replay.py","independent_multi_frames",
          "5de3a9369b4b5abe2d0c4b9e6eb29724be95adfa7247eb09a4b11bd65363fee4")


def key(desc,action,dims,keep):
    return (desc["dtype"],tuple(desc["shape"]),tuple(desc["strides"]),desc["offset"],
            desc["storage_elements"],desc["physical"],action,tuple(dims),keep)


def mathematical(desc,action,dims,keep):
    rank=len(desc["shape"]);axes=[]
    for axis in dims:
        if not -max(rank,1) <= axis < max(rank,1):
            return None
        axis=axis%max(rank,1)
        if axis in axes:
            return None
        axes.append(axis)
    if not dims:
        axes=list(range(rank))
    if action in (3,4) and any(desc["shape"][i] == 0 for i in axes if i < rank):
        return None
    kept=[i for i in range(rank) if i not in axes]
    reduced=[i for i in range(rank) if i in axes]
    out_shape=[1 if i in axes else n for i,n in enumerate(desc["shape"])] if keep else [desc["shape"][i] for i in kept]
    values=[]
    for fixed in itertools.product(*(range(desc["shape"][i]) for i in kept)):
        group=[]
        for varied in itertools.product(*(range(desc["shape"][i]) for i in reduced)):
            coords=dict(zip(kept,fixed));coords.update(zip(reduced,varied))
            offset=desc["offset"]+sum(coords[i]*stride for i,stride in enumerate(desc["strides"]))
            need(0 <= offset*8 <= len(desc["physical"])-8,"reference real physical address")
            group.append(int.from_bytes(desc["physical"][offset*8:offset*8+8],"little",signed=True))
        value=sum(group) if action == 1 else min(group) if action == 3 else max(group)
        values.append(value & wire.MASK)
    raw=b"".join(v.to_bytes(8,"little") for v in values)
    stride=[0]*len(out_shape);step=1
    for i in reversed(range(len(out_shape))):
        stride[i]=step;step*=max(out_shape[i],1)
    return dict(dtype=2,shape=out_shape,strides=stride,offset=0,storage_elements=math.prod(out_shape),physical=raw)


def reference_rows(root):
    raw=(root/"observations.jsonl").read_bytes();report=json.loads((root/"report.json").read_text())
    process=json.loads((root/"process.json").read_text());stdout=(root/"process.stdout").read_bytes()
    need(report["observations_sha256"] == sha(raw) and report["cases"] == 489
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","complete fixed reference")
    need(process["exit_code"] == 0 and process["stderr_bytes"] == 0 and (root/"process.stderr").read_bytes() == b""
         and process["stdout_bytes"] == len(stdout) and json.loads(stdout.splitlines()[-1]) == report,"actual reference process")
    rows=[json.loads(line) for line in raw.splitlines()];oracle={};successes=errors=0
    for row in rows:
        desc=dict(row["input"],physical=bytes.fromhex(row["input"]["physical_hex"]))
        need(wire.logical(desc).hex() == row["source"]["logical_hex"],"independent input addressing")
        for request in row["reductions"]+row["invalid_axes"]:
            expected=mathematical(desc,request["action"],request["dims"],request["keepdim"])
            need((expected is None) == (request["status"] == "error"),"independent acceptance domain")
            if expected is not None:
                r=request["result"]
                need(expected["shape"] == r["shape"] and expected["strides"] == r["strides"]
                     and expected["physical"].hex() == r["logical_hex"] == r["physical_hex"],"independent grouped I64 reduction")
                successes+=1
            else:
                errors+=1
            k=key(desc,request["action"],request["dims"],request["keepdim"])
            need(k not in oracle or oracle[k] == expected,"repeat independent input observations agree")
            oracle[k]=expected
    need((successes,errors) == (45342,3012),"full reference output/refusal census")
    return rows,report,oracle


def dimensions(raw,command,total):
    need(command[1] == 1 and command[2] in (1,3,4) and command[6] in (0,1)
         and command[7] == 0 and command[4] <= 64,"valid152 header")
    if command[4] == 0:
        need(command[5] == 0,"empty dimension payload absent")
        return []
    data=wire.payload(raw,command[5],command[4]*8,total)
    return [int.from_bytes(data[i:i+8],"little",signed=True) for i in range(0,len(data),8)]


class Reader(wire.Reader):
    def __init__(self,oracle):
        super().__init__();self.oracle=oracle;self.operations=0

    def success(self,raw,commands,records):
        need(len(commands) == len(records),"all native response records")
        previous=[]
        for command,(code,value,data) in zip(commands,records):
            need(code == command[0],"exact opcode order")
            if code == 152:
                dims=dimensions(raw,command,len(commands));handle=wire.resolve(command[3],previous)
                need(handle in self.live and self.live[handle]["dtype"] == 2,"live I64 input")
                expected=copy.deepcopy(self.oracle[key(self.live[handle],command[2],dims,bool(command[6]))])
                need(expected is not None and value not in self.live and value >> 24 & 255 == 1 and not data,
                     "fresh supported multi-axis result")
                self.live[value]=self.fresh(expected);self.operations+=1
            else:
                adjusted=list(command)
                if code == 147:
                    if command[2] in (1,6):
                        wire.geometry(raw,command,len(commands),alias=command[2] == 6)
                    if command[2] == 1:
                        wire.payload(raw,command[5],command[6],len(commands))
                    if command[2] in (2,3,5,6):
                        adjusted[3]=wire.resolve(command[3],previous)
                super().success(raw,[adjusted],[(code,value,data)])
            previous.append(value)

    def failure_status(self,raw,commands):
        need(len(commands) == 1 and commands[0][0] == 152,"one numeric domain refusal")
        command=commands[0];dims=dimensions(raw,command,1)
        handle=wire.resolve(command[3],[])
        need(handle in self.live,"reference domain refusal has live input")
        expected=self.oracle[key(self.live[handle],command[2],dims,bool(command[6]))]
        need(expected is None,"actual fixed-Torch and independent mathematical refusal")
        return 2


def replay_run(directory,run,native,reference,oracle,observer):
    requests=wire.split((directory/"transport/requests.frames.bin").read_bytes(),b"HTOWNR01")
    responses=wire.split((directory/"transport/responses.frames.bin").read_bytes(),b"HTOWNS01")
    transport=json.loads((directory/"transport/transport.json").read_text())
    observations=json.loads((directory/"observations.json").read_text())
    need(len(requests) == len(responses) == len(observations["frames"]) == transport["frames"] == run["frames"],"all frames")
    need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"],"executed ELF and EOF")
    need(len(transport["rows"]) == len(requests)
         and all(x["frame"] == i+1 and x["stdin_open"] for i,x in enumerate(transport["rows"])),"responses while stdin open")
    by_label={x["label"]:x for x in observations["owners"]}
    by_hash={x["sha256"]:x for x in observations["owners"]};cache={}

    def owner(digest):
        if digest not in cache:
            row=by_hash[digest];raw=gzip.decompress((directory/row["file"]).read_bytes())
            need(sha(raw) == digest and len(raw) == row["length"],"complete original Owner bytes")
            cache[digest]=raw
        return cache[digest]

    for row in observations["owners"]:
        owner(row["sha256"])
    reader=Reader(oracle);totals=dict(frames=len(requests),operations=0,reads=0,refusals=0,
                                     rollback_bytes=0,readonly_bytes=0,physical_outputs=0)
    results_by_frame={}
    for index,(req,res,row) in enumerate(zip(requests,responses,observations["frames"])):
        need(row["frame"] == index+1 and row["request_sha256"] == sha(req) and row["response_sha256"] == sha(res),"frame identity")
        commands=wire.request(req);status,records=wire.response(res);results_by_frame[index+1]=records
        need(status == row["observed_status"] == row["expected_status"] and len(commands) == row["commands"],"frame status/count")
        if status:
            need(reader.failure_status(req,commands) == status,"independent refusal")
            totals["refusals"]+=1
        else:
            reader.success(req,commands,records)
            if index == 0:
                desc=reader.live[records[0][1]];expected=reference["input"]
                need(all(desc[k] == expected[k] for k in ("dtype","shape","strides","offset","storage_elements"))
                     and desc["physical"].hex() == expected["physical_hex"],"actual input equals original Torch recipe")
        if row.get("rollback") or row.get("readonly"):
            before=by_label[row["label"]+"-before"];after=by_label[row["label"]+"-after"]
            need(owner(before["sha256"]) == owner(after["sha256"])
                 and before["length"] == after["length"] == row["owner_length"],"complete unchanged Owner")
            if row.get("rollback"):
                need(status and before["pointer"] == after["pointer"],"committed mapping retained")
                totals["rollback_bytes"]+=before["length"]
            else:
                need(status == 0,"read-only success");totals["readonly_bytes"]+=before["length"]
    need(not reader.live,"all public native Tensors released")
    totals.update(operations=reader.operations,reads=reader.reads)
    need(len(observations["structural"]) == 1,"one physical matrix case")
    record=observations["structural"][0];need(record["id"] == reference["input"]["id"],"physical case identity")
    before=observer.Memory(owner(record["input_before_sha256"]))
    after=observer.Memory(owner(record["input_after_sha256"]))
    handle=record["input_handle"]
    need(wire.owned_regions(before,handle) == wire.owned_regions(after,handle),"entire input ownership byte-identical")
    source=before.tensor(handle)
    need(source["physical_hex"] == reference["input"]["physical_hex"],"original physical operand")
    successes=[r for r in reference["reductions"] if r["status"] == "success"]
    need([x["request"] for x in record["outputs"]] == successes,"all original physical output expectations")
    simultaneous={}
    for item,expected in zip(record["outputs"],successes):
        need((152,item["handle"],b"") in results_by_frame[item["frame"]],"physical output is actual response handle")
        need(any(x["sha256"] == item["owner_sha256"] and x["frame"] == item["frame"]
                 for x in observations["owners"]),"Owner snapshot bound to output frame")
        memory=observer.Memory(owner(item["owner_sha256"]));value=memory.tensor(item["handle"])
        need(wire.owned_regions(before,handle) == wire.owned_regions(memory,handle),"input stable across each output batch")
        for field in ("shape","strides","offset","physical_hex","logical_hex","storage_bytes","version"):
            need(value[field] == expected["result"][field],"archived exact physical result: "+field)
        for field in ("token","storage","version_handle"):
            need(value[field] != source[field],"output independent of input")
        simultaneous.setdefault(item["owner_sha256"],[]).append(value);totals["physical_outputs"]+=1
    for group in simultaneous.values():
        for field in ("token","storage","version_handle"):
            need(len({v[field] for v in group}) == len(group),"all live outputs independent")
    final=observer.Memory(owner(record["released_sha256"]))
    need(final.live_tensor_count() == 0 and not final.geometry_holds(),"all archived ownership reclaimed")
    return totals


def main():
    parser=argparse.ArgumentParser()
    for name in ("native","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    native=json.loads((args.native/"report.json").read_text())
    need(native["status"] == "PASS_RANKN_I64_MULTI_NATIVE_NUMERIC_LAYOUT_LIFETIME"
         and native["cases"] == 489 and native["full_matrix"] and native["native_executed"],"complete native execution")
    refs,reference,oracle=reference_rows(args.reference)
    need(reference["observations_sha256"] == native["identity"]["reference"]["observations_sha256"],"native binds same reference")
    results=[json.loads(line) for line in (args.native/"results.jsonl").read_text().splitlines()]
    need([r["id"] for r in results] == [r["input"]["id"] for r in refs]
         and all(r["status"] == "PASS" for r in results),"complete case order")
    observer=load(HERE.parent/"rankn_tensor/observer.py","multi_independent_physical_reader",
                  "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
    need(len(native["runs"]) == len(results) == len(refs),"one actual process per case")
    totals={}
    for index,(run,result,ref) in enumerate(zip(native["runs"],results,refs)):
        need(run["directory"] == result["directory"] == f"case-{index:03d}","exact native directory")
        measured=replay_run(args.native/run["directory"],run,native,ref,oracle,observer)
        need(measured["operations"] == result["successes"] and measured["refusals"] == result["refusals"],"case census")
        for key,value in measured.items():
            totals[key]=totals.get(key,0)+value
        if (index+1)%50 == 0:
            print(json.dumps(dict(stage="independent-replay",cases=index+1,total=len(refs))),flush=True)
    need(totals["frames"] == native["frames"] and totals["operations"] == native["successful_outputs"] == 45342
         and totals["physical_outputs"] == 45342 and totals["refusals"] == native["refused_requests"] == 3012,
         "complete unchanged native and physical denominators")
    need(totals["rollback_bytes"] == native["rollback_bytes"] and totals["readonly_bytes"] == native["readonly_bytes"],"complete Owner comparison census")
    report=dict(status="PASS_INDEPENDENT_RANKN_I64_MULTI_EVIDENCE_REPLAY",cases=489,**totals,
        native_report_sha256=sha((args.native/"report.json").read_bytes()),
        torch_observations_sha256=reference["observations_sha256"],replay_source_sha256=sha(Path(__file__).read_bytes()),
        runtime_executed_here=False,original_native_execution_verified=True,original_reference_execution_verified=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
