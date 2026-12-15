#!/usr/bin/env python3
"""Replay retained native frames and Owner archives without native execution."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def frames(path,magic):
    raw = path.read_bytes()
    at,result = 0,[]
    while at < len(raw):
        need(at+16 <= len(raw),"complete outer frame header")
        observed,size = struct.unpack_from("<8sQ",raw,at)
        need(observed == magic and 32 <= size <= 1<<20,"outer frame type and bounded length")
        at += 16
        need(at+size <= len(raw),"complete outer frame body")
        result.append(raw[at:at+size])
        at += size
    return result


def commands(request):
    need(len(request)>=32,"complete request header")
    magic,count,size,reserved = struct.unpack_from("<8s3Q",request)
    need(magic==b"HTORCH03" and size==len(request) and reserved==0
         and 32+64*count<=len(request),"request body extent")
    return [struct.unpack_from("<8Q",request,32+i*64) for i in range(count)]


def scalar(query,read,handle,expected):
    need(len(query["payload"])%8==0,"whole scalar query words")
    q = struct.unpack("<"+"Q"*(len(query["payload"])//8),query["payload"])
    need(query["opcode"]==read["opcode"]==147 and query["value"]==read["value"]==handle,"real query/read result")
    need(len(q)==14 and q[:6]==(1,expected["dtype"],0,1,0,1)
         and q[8:14]==(0,0,0,0,0,0),"exact scalar dtype, shape, ownership flags and version")
    need(read["payload"].hex()==expected["logical_hex"],"exact retained actual Torch result bytes")
    return q


def owned_regions(memory,handle):
    public = memory.row(1,handle)
    node = memory.node(public[6])
    data_row,data = memory.storage(node[27])
    result = [public,node,data_row,data,memory.row(3,node[28])]
    if node[0]>4:
        hold = memory.row(6,node[13])
        geo_row,geometry = memory.storage(hold[2])
        result += [hold,geo_row,geometry]
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--native",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    driver = module(HERE/"native.py","logical230_receipt_reader")
    for name,pin in driver.PINS.items():
        need(sha((ROOT/name).read_bytes())==pin,"unchanged frozen helper")
    wire = module(ROOT/"tests/differentiable_view_native_review/protocol.py","logical230_frame_reader")
    observe = module(ROOT/"tests/rankn_tensor/observer.py","logical230_owner_reader")
    args.build,args.reference,args.native = args.build.resolve(),args.reference.resolve(),args.native.resolve()
    build = driver.bind_build(args.build,args.build/"native/heptatorch")
    references,reference = driver.bind_reference(args.reference)
    expected = {row["input"]["id"]:row for row in references}
    native_report_raw = (args.native/"report.json").read_bytes()
    native_report = json.loads(native_report_raw)
    need(native_report["status"]=="PASS_FINITE_NATIVE_DIFFERENTIAL" and native_report["cases_completed"]==489
         and native_report["cases_planned"]==489 and native_report["native"]==build["native"],
         "complete finite differential result")
    binding_raw = (args.native/"inputs.json").read_bytes()
    binding = json.loads(binding_raw)
    need(driver.identity(binding_raw)==native_report["inputs"] and binding["build"]==build
         and binding["reference"]==reference,"complete retained execution binding")
    for path,pin in binding["sources"].items():
        need(driver.identity(Path(path).read_bytes())==pin,"unchanged native source")
    result_raw = (args.native/"results.jsonl").read_bytes()
    results = [json.loads(line) for line in result_raw.splitlines()]
    need(driver.identity(result_raw)==native_report["results"]
         and [row["id"] for row in results]==[row["input"]["id"] for row in references],
         "complete ordered numerical population")
    batches,archives,total_frames,rollback_frames,readonly_frames = {},0,0,0,0
    for run in native_report["runs"]:
        root = args.native/run["name"]
        need(root.parent==args.native and run["exit_code"]==0,"contained successful native child")
        observation = json.loads((root/"observations.json").read_bytes())
        transport = json.loads((root/"transport/transport.json").read_bytes())
        request_frames = frames(root/"transport/requests.frames.bin",b"HTOWNR01")
        response_frames = frames(root/"transport/responses.frames.bin",b"HTOWNS01")
        need(len(request_frames)==len(response_frames)==len(observation["frames"])==run["frames"]==transport["frames"]
             and transport["exit_code"]==0 and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"]==build["native"]["sha256"],"all complete child exchanges and image")
        owners,by_label = {},{}
        for record in observation["owners"]:
            need(re.fullmatch(r"owners/[0-9a-f]{64}\.bin\.gz",record["file"]) is not None,"contained content-addressed Owner")
            raw = gzip.decompress((root/record["file"]).read_bytes())
            need(len(raw)==record["length"] and sha(raw)==record["sha256"],"every complete saved Owner")
            memory = observe.Memory(raw)
            memory.geometry_holds()
            owners[record["sha256"]] = record
            by_label[record["label"]] = record
            archives += 1
        parsed = {}
        for index,(request,response,frame) in enumerate(zip(request_frames,response_frames,observation["frames"]),1):
            cmd = commands(request)
            status,rows = wire.parse(response)
            need(frame["frame"]==index and len(cmd)==frame["commands"]
                 and sha(request)==frame["request_sha256"] and sha(response)==frame["response_sha256"]
                 and status==frame["expected_status"]==frame["observed_status"],"exact retained frame identity/status")
            if status:
                need(not rows and frame.get("rollback"),"failed complete transaction has no result records")
            else:
                need(len(rows)==len(cmd) and [row["opcode"] for row in rows]==[c[0] for c in cmd],
                     "complete ordered successful response records")
            if frame.get("rollback") or frame.get("readonly"):
                before = by_label[frame["label"]+"-before"]
                after = by_label[frame["label"]+"-after"]
                need(before["frame"]==index-1 and after["frame"]==index
                     and before["length"]==after["length"]==frame["owner_length"]
                     and before["sha256"]==after["sha256"]==frame["owner_before_sha256"]==frame["owner_after_sha256"],
                     "full retained Owner unchanged across refusal/read-only frame")
                if frame.get("rollback"):
                    need(before["pointer"]==after["pointer"],"rollback retains committed Owner pointer")
                    rollback_frames += 1
                else:
                    readonly_frames += 1
            parsed[index] = dict(commands=cmd,rows=rows,status=status)
        batches[run["name"]] = dict(root=root,frames=parsed,owners=owners,structural=observation["structural"])
        total_frames += len(request_frames)
    structural_count = 0
    for result in results:
        ref = expected[result["id"]]
        batch = batches[result["batch"]]
        before_frame = batch["frames"][result["create_frame"]]
        reduce_frame = batch["frames"][result["reduce_frame"]]
        survive_frame = batch["frames"][result["survive_frame"]]
        need(before_frame["rows"][0]["value"]==result["input_handle"] and result["status"]=="PASS","actual native input handle")
        input_handle = result["input_handle"]
        outputs = reduce_frame["rows"]
        identities = {"handle":set(),"storage":set(),"version":set()}
        for i,reduction in enumerate(ref["reductions"]):
            command = reduce_frame["commands"][i*3]
            value,query,read = outputs[i*3:i*3+3]
            need(command==(230,1,reduction["action"],input_handle,0,0,0,0)
                 and value["opcode"]==230 and not value["payload"],"exact logical230 invocation/response")
            q = scalar(query,read,value["value"],reduction["result"])
            recorded = result["outputs"][i]
            need(recorded==dict(handle=value["value"],storage=q[6],version=q[7],action=reduction["action"],
                               dtype=q[1],logical_hex=read["payload"].hex()),"complete recorded numerical output")
            scalar(survive_frame["rows"][i*2],survive_frame["rows"][i*2+1],value["value"],reduction["result"])
            for field in identities:
                identities[field].add(recorded[field])
        need(all(len(values)==3 for values in identities.values()) and input_handle not in identities["handle"],
             "three independent result identities")
        release_input = batch["frames"][result["release_input_frame"]]
        release_all = batch["frames"][result["release_frame"]]
        need(release_input["commands"]==[(147,1,5,input_handle,0,0,0,0)]
             and release_input["rows"][0]["value"]==1,"input released before surviving result queries")
        need([c[3] for c in release_all["commands"]]==[row["handle"] for row in result["outputs"]]
             and all(c[:3]==(147,1,5) for c in release_all["commands"])
             and all(row["value"]==1 and not row["payload"] for row in release_all["rows"]),"all results released")
        need(result["input_regions_before_sha256"]==result["input_regions_after_sha256"],"recorded whole-input witness equality")
        if result["structural_owner_archive"]:
            def memory_at(key):
                record = batch["owners"][result[key]]
                return observe.Memory(gzip.decompress((batch["root"]/record["file"]).read_bytes()))
            before,after,released = memory_at("before_owner_sha256"),memory_at("after_owner_sha256"),memory_at("released_owner_sha256")
            need(owned_regions(before,input_handle)==owned_regions(after,input_handle),"independent full input-region replay")
            source = before.tensor(input_handle)
            for field in ("storage","version"):
                source_field = "version_handle" if field=="version" else field
                need(source[source_field] not in identities[field],"result storage/version independent of input")
            for observed,reduction in zip(result["outputs"],ref["reductions"]):
                actual = after.tensor(observed["handle"])
                for field in ("dtype","shape","strides","offset","numel","width","logical_hex","storage_bytes","version","requires_grad","is_view"):
                    need(actual[field]==reduction["result"][field],"independent saved physical result "+field)
            need(released.live_tensor_count()==0 and not released.geometry_holds(),"independent final owner reclamation")
            structural_count += 1
    grad_rows = json.loads((args.reference/"grad-observations.json").read_bytes())
    for index,ref in enumerate(grad_rows):
        batch = batches[f"grad-input-{index:02d}"]
        need(len(batch["structural"])==1,"one complete grad-input witness")
        result = batch["structural"][0]
        need(result["id"]==ref["input"]["id"] and result["status"]=="PASS","exact grad-input recipe")
        before_record = batch["owners"][result["before_owner_sha256"]]
        after_record = batch["owners"][result["after_owner_sha256"]]
        need(before_record["frame"]+1==after_record["frame"]==result["reduce_frame"],
             "grad snapshots straddle the exact reduction frame")
        before = observe.Memory(gzip.decompress((batch["root"]/before_record["file"]).read_bytes()))
        after = observe.Memory(gzip.decompress((batch["root"]/after_record["file"]).read_bytes()))
        for handle,expected_input in ((result["source"],ref["source"]),(result["view"],ref["view"])):
            need(owned_regions(before,handle)==owned_regions(after,handle),"complete original grad input unchanged")
            need(driver.grad_snapshot(before,handle)==expected_input,"admitted actual-Torch grad input")
        frame = batch["frames"][result["reduce_frame"]]
        expected_outputs = [reduction for target in ref["targets"] for reduction in target["reductions"]]
        need(len(frame["commands"])==len(frame["rows"])==18 and len(result["outputs"])==6,
             "complete six grad-input reduction result triples")
        for i,(handle,reduction) in enumerate(zip(result["outputs"],expected_outputs)):
            source = result["source"] if i<3 else result["view"]
            need(frame["commands"][3*i]==(230,1,reduction["action"],source,0,0,0,0),
                 "grad-bearing public input was supplied to logical230")
            value,query,read = frame["rows"][3*i:3*i+3]
            need(value["value"]==handle and value["opcode"]==230 and not value["payload"],"grad-input scalar response")
            scalar(query,read,handle,reduction["result"])
            actual = after.tensor(handle)
            need(not actual["requires_grad"] and not actual["is_view"]
                 and actual["logical_hex"]==reduction["result"]["logical_hex"],"physical nondifferentiable scalar")
    need(rollback_frames>0 and readonly_frames>0 and structural_count==21 and "structural" in batches,
         "structural witnesses, rollback and read-only population executed")
    report = dict(schema="heptatorch.rankn-logical230.replay.v1",status="PASS_RETAINED_FINITE_EVIDENCE",
        cases=len(results),reduction_results=3*len(results),native_frames=total_frames,
        grad_input_cases=len(grad_rows),grad_input_reduction_results=30,
        owner_records=archives,structural_numerical_cases=structural_count,
        rollback_frames=rollback_frames,readonly_frames=readonly_frames,
        native_report_sha256=sha(native_report_raw),native=build["native"],source_sha256=build["source_sha256"],
        native_executed_in_replay=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
