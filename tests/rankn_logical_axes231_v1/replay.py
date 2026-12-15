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


def tensor(driver,query,read,handle,expected):
    return driver.Run.metadata(None,query,read,handle,expected,"retained axis result")


def axis_invocation(frame,index,expected,handle):
    command = frame["commands"][index]
    need(command[:4]==(231,1,expected["action"],handle)
         and command[6:]==(int(expected["keepdim"]),0),"exact axis invocation header")
    dims = expected["dim"]
    count = (1<<64)-1 if dims is None else len(dims)
    need(command[4]==count,"None and explicit dimension-count semantics")
    if not dims:
        need(command[5]==0,"absent axis payload has zero offset")
    else:
        offset,length = command[5],8*len(dims)
        request = frame["request"]
        need(offset%8==0 and offset>=32+64*len(frame["commands"])
             and offset+length<=len(request)
             and request[offset:offset+length]==struct.pack("<"+"q"*len(dims),*dims),
             "exact signed axis words in a contained aligned payload")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--native",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    driver = module(HERE/"native.py","axis231_receipt_reader")
    for name,pin in driver.PINS.items():
        need(sha((ROOT/name).read_bytes())==pin,"unchanged frozen helper")
    wire = module(ROOT/"tests/differentiable_view_native_review/protocol.py","axis231_frame_reader")
    observe = module(ROOT/"tests/rankn_tensor/observer.py","axis231_owner_reader")
    args.build,args.reference,args.native = args.build.resolve(),args.reference.resolve(),args.native.resolve()
    build = driver.bind_build(args.build,args.build/"native/heptatorch")
    references,reference = driver.bind_reference(args.reference)
    expected = {row["input"]["id"]:row for row in references}
    native_report_raw = (args.native/"report.json").read_bytes()
    native_report = json.loads(native_report_raw)
    need(native_report["status"]=="PASS_FINITE_NATIVE_DIFFERENTIAL" and native_report["cases_completed"]==285
         and native_report["cases_planned"]==285 and native_report["native"]==build["native"],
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
        need(len(observation["owners"])==run["owners"],"complete recorded Owner census")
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
            parsed[index] = dict(commands=cmd,rows=rows,status=status,request=request)
        batches[run["name"]] = dict(root=root,frames=parsed,owners=owners,by_label=by_label,structural=observation["structural"])
        total_frames += len(request_frames)
    structural_count = 0
    result_fields = ("dtype","shape","strides","offset","numel","width","logical_hex",
                     "storage_bytes","version","requires_grad","is_view")
    for result in results:
        ref = expected[result["id"]]
        batch = batches[result["batch"]]
        creation = batch["frames"][result["create_frame"]]
        reduction = batch["frames"][result["reduce_frame"]]
        survival = batch["frames"][result["survive_frame"]]
        handle = result["input_handle"]
        need(result["status"]=="PASS" and creation["rows"][0]["value"]==handle,
             "actual created numerical input")
        identities = {"handle":set(),"storage":set(),"version":set()}
        for index,observed in enumerate(ref["reductions"]):
            axis_invocation(reduction,3*index,observed,handle)
            value,query,read = reduction["rows"][3*index:3*index+3]
            need(value["opcode"]==231 and not value["payload"],"axis result wire schema")
            q = tensor(driver,query,read,value["value"],observed["result"])
            recorded = result["outputs"][index]
            need(recorded==dict(handle=value["value"],storage=q[6],version=q[7],
                 action=observed["action"],dtype=q[1],logical_hex=read["payload"].hex()),
                 "complete recorded axis output")
            tensor(driver,survival["rows"][2*index],survival["rows"][2*index+1],
                   value["value"],observed["result"])
            for key in identities:
                identities[key].add(recorded[key])
        population = len(ref["reductions"])
        need(len(result["outputs"])==population and len(reduction["commands"])==3*population+2
             and all(len(values)==population for values in identities.values())
             and handle not in identities["handle"],"entire axis-call population and independent identities")
        released_input = batch["frames"][result["release_input_frame"]]
        released_outputs = batch["frames"][result["release_frame"]]
        need(released_input["commands"]==[(147,1,5,handle,0,0,0,0)]
             and released_input["rows"][0]["value"]==1,"input released before result survival")
        need([c[3] for c in released_outputs["commands"]]==[row["handle"] for row in result["outputs"]]
             and all(c[:3]==(147,1,5) for c in released_outputs["commands"])
             and all(row["value"]==1 and not row["payload"] for row in released_outputs["rows"]),
             "all numerical outputs released")
        need(result["structural_owner_archive"] and
             result["input_regions_before_sha256"]==result["input_regions_after_sha256"],
             "every numerical case retains complete physical Owner witnesses")
        def memory_at(key):
            record = batch["owners"][result[key]]
            return observe.Memory(gzip.decompress((batch["root"]/record["file"]).read_bytes()))
        before,after,released = (memory_at(key) for key in
            ("before_owner_sha256","after_owner_sha256","released_owner_sha256"))
        need(owned_regions(before,handle)==owned_regions(after,handle),"entire input-owned bytes preserved")
        source = before.tensor(handle)
        for key,source_key in (("storage","storage"),("version","version_handle")):
            need(source[source_key] not in identities[key],"all outputs independent of input ownership")
        for recorded,observed in zip(result["outputs"],ref["reductions"]):
            physical = after.tensor(recorded["handle"])
            for field in result_fields:
                need(physical[field]==observed["result"][field],"physical axis output "+field)
        need(released.live_tensor_count()==0 and not released.geometry_holds(),"numerical owners reclaimed")
        structural_count += 1

    grad_rows = json.loads((args.reference/"grad-observations.json").read_bytes())
    grad_results = 0
    for index,ref in enumerate(grad_rows):
        batch = batches[f"grad-input-{index:02d}"]
        need(len(batch["structural"])==1,"one complete grad leaf/view witness")
        result = batch["structural"][0]
        need(result["id"]==ref["input"]["id"] and result["status"]=="PASS","exact grad input identity")
        before_record,after_record = (batch["owners"][result[key]] for key in
                                     ("before_owner_sha256","after_owner_sha256"))
        need(before_record["frame"]+1==after_record["frame"]==result["reduce_frame"],
             "complete snapshots straddle grad reductions")
        before = observe.Memory(gzip.decompress((batch["root"]/before_record["file"]).read_bytes()))
        after = observe.Memory(gzip.decompress((batch["root"]/after_record["file"]).read_bytes()))
        input_ids = (result["source"],result["view"])
        for handle,expected_input in zip(input_ids,(ref["source"],ref["view"])):
            need(owned_regions(before,handle)==owned_regions(after,handle),"every grad input region unchanged")
            need(driver.grad_snapshot(before,handle)==expected_input,"actual grad input observed")
        expected_outputs = [(input_ids[i],r) for i,target in enumerate(ref["targets"])
                            for r in target["reductions"]]
        frame = batch["frames"][result["reduce_frame"]]
        need(len(frame["commands"])==len(frame["rows"])==3*len(expected_outputs)
             and len(result["outputs"])==len(expected_outputs),"complete grad axis population")
        storage_ids,version_ids = set(),set()
        for index,(handle,(source,observed)) in enumerate(zip(result["outputs"],expected_outputs)):
            axis_invocation(frame,3*index,observed,source)
            value,query,read = frame["rows"][3*index:3*index+3]
            need(value["value"]==handle and value["opcode"]==231 and not value["payload"],"grad axis response")
            q = tensor(driver,query,read,handle,observed["result"])
            actual = after.tensor(handle)
            for field in result_fields:
                need(actual[field]==observed["result"][field],"complete physical grad output")
            storage_ids.add(q[6])
            version_ids.add(q[7])
            source_node = before.node(before.row(1,source)[6])
            need(q[6]!=source_node[27] and q[7]!=source_node[28],"grad output ownership independent")
        need(len(storage_ids)==len(version_ids)==len(expected_outputs),"distinct grad output Storage/Versions")
        final_record = batch["by_label"][ref["input"]["id"]+"-released"]
        final = observe.Memory(gzip.decompress((batch["root"]/final_record["file"]).read_bytes()))
        need(final.live_tensor_count()==0 and not final.geometry_holds(),"every grad owner reclaimed")
        grad_results += len(expected_outputs)

    structural = batches["structural"]
    aliases = [record for record in structural["structural"] if record.get("kind")=="alias"]
    need(len(aliases)==6 and len({record["reference_id"] for record in aliases})==6,
         "all six retained alias lifetimes")
    for result in aliases:
        ref = expected[result["reference_id"]]
        selected = [r for r in ref["reductions"] if r["form"]=="int" and r["dim"]==[-1]]
        need(len(selected)==len(result["outputs"])==5,"all supported alias axis/keepdim calls")
        frame,survival = (structural["frames"][result[key]] for key in ("reduce_frame","survive_frame"))
        before_record,after_record,released_record = (structural["owners"][result[key]] for key in
            ("before_owner_sha256","after_owner_sha256","released_owner_sha256"))
        before,after,released = (observe.Memory(gzip.decompress((structural["root"]/record["file"]).read_bytes()))
                                for record in (before_record,after_record,released_record))
        need(before_record["frame"]+1==after_record["frame"]==result["reduce_frame"]
             and owned_regions(before,result["alias"])==owned_regions(after,result["alias"]),
             "alias input complete snapshot preservation")
        storage_ids,version_ids = set(),set()
        source = before.tensor(result["alias"])
        for index,(handle,observed) in enumerate(zip(result["outputs"],selected)):
            axis_invocation(frame,3*index,observed,result["alias"])
            value,query,read = frame["rows"][3*index:3*index+3]
            need(value["value"]==handle and value["opcode"]==231 and not value["payload"],"alias axis result")
            q = tensor(driver,query,read,handle,observed["alias_result"])
            tensor(driver,survival["rows"][2*index],survival["rows"][2*index+1],handle,observed["alias_result"])
            for field in result_fields:
                need(after.tensor(handle)[field]==observed["alias_result"][field],"physical alias output")
            need(q[6]!=source["storage"] and q[7]!=source["version_handle"],"alias output independent")
            storage_ids.add(q[6])
            version_ids.add(q[7])
        need(len(storage_ids)==len(version_ids)==5 and released.live_tensor_count()==0
             and not released.geometry_holds(),"independent aliases and complete release")

    labels = {row["label"]:row for run in native_report["runs"]
              for row in json.loads((args.native/run["name"]/"observations.json").read_bytes())["frames"]}
    for config in driver.inputs.invalid_axes():
        need(config["id"] in labels and labels[config["id"]]["observed_status"]==2,
             "each actual-Torch normalized-axis refusal executed")
    for action in (1,2,3):
        for keep in ((0,1) if action in (1,2) else (0,)):
            need(labels[f"axis-empty-huge-output-{action}-{keep}"]["observed_status"]==2,
                 "empty-input huge-output limit rollback")
    need(structural_count==285 and grad_results==reference["grad_reduction_calls"]
         and rollback_frames>0 and readonly_frames>0,"complete finite source/grad/rollback population")
    report = dict(schema="heptatorch.rankn-logical231.replay.v1",status="PASS_RETAINED_FINITE_EVIDENCE",
        cases=285,reduction_results=reference["reduction_calls"],grad_input_cases=5,
        grad_input_reduction_results=grad_results,alias_lifetimes=6,alias_reduction_results=30,
        normalized_axis_refusals=reference["refused_cases"],native_frames=total_frames,
        owner_records=archives,structural_numerical_cases=structural_count,
        rollback_frames=rollback_frames,readonly_frames=readonly_frames,
        native_report_sha256=sha(native_report_raw),native=build["native"],source_sha256=build["source_sha256"],
        native_executed_in_replay=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
