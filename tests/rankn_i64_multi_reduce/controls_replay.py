#!/usr/bin/env python3
"""Independent first-error replay for original152 control transactions."""
import argparse
import copy
import gzip
import importlib.util
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("multi_frozen_numeric_replay",HERE/"replay.py")
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
r.need(r.sha((HERE/"replay.py").read_bytes()) ==
       "23fa80a57cbede5abac1f52dc501862891d9fafd9941083b0f175306438c40ca","frozen independent numeric reader")
wire=r.wire;need=r.need;sha=r.sha


def first_error(raw,commands,original,oracle,address_limit):
    live=copy.deepcopy(original);previous=[]
    for index,command in enumerate(commands):
        code,version,action=command[:3]
        if code == 152:
            if version != 1 or action not in (1,3,4) or command[6] not in (0,1) or command[7]:
                return 7
            count,offset=command[4:6]
            if count > 64:
                return 2
            if count == 0:
                if offset:
                    return 7
                dims=[]
            else:
                if offset%8 or offset < 32+64*len(commands) or count*8 > len(raw)-offset:
                    return 7
                dims=[int.from_bytes(raw[at:at+8],"little",signed=True)
                      for at in range(offset,offset+count*8,8)]
            handle=wire.resolve(command[3],previous)
            if handle not in live:
                return 1
            desc=live[handle]
            if desc["dtype"] != 2 or desc.get("requires_grad",False):
                return 7
            rank=len(desc["shape"]);axes=[]
            for axis in dims:
                if not -max(rank,1) <= axis < max(rank,1):
                    return 2
                axis%=max(rank,1)
                if axis in axes:
                    return 2
                axes.append(axis)
            if not dims:
                axes=list(range(rank))
            if action in (3,4) and any(desc["shape"][i] == 0 for i in axes if i < rank):
                return 2
            shape=([1 if i in axes else n for i,n in enumerate(desc["shape"])] if command[6]
                   else [n for i,n in enumerate(desc["shape"]) if i not in axes])
            count=math.prod(shape)
            if count > 16777216:
                return 2
            stride=1
            for extent in reversed(shape):
                if stride > (1<<63)-1:
                    return 2
                stride*=max(extent,1)
            if address_limit is not None and count*8 > address_limit:
                return 3
            key=r.key(desc,action,dims,bool(command[6]))
            need(key in oracle and oracle[key] is not None,"successful prefix is separately observed Torch input")
            temporary=-(index+1);live[temporary]=copy.deepcopy(oracle[key]);previous.append(temporary)
        elif code == 147 and action in (1,6):
            need(version == 1 and command[7] == 0,"valid Tensor prefix")
            desc=wire.geometry(raw,command,len(commands),alias=action == 6)
            if action == 1:
                desc["physical"]=wire.payload(raw,command[5],command[6],len(commands))
            else:
                handle=wire.resolve(command[3],previous)
                need(handle in live,"valid live alias prefix")
                desc["physical"]=live[handle]["physical"]
            temporary=-(index+1);live[temporary]=desc;previous.append(temporary)
        elif code == 147 and action == 5:
            need(version == 1 and not any(command[4:]),"valid release prefix")
            handle=wire.resolve(command[3],previous)
            need(handle in live,"release prefix is live")
            del live[handle];previous.append(1)
        else:
            raise AssertionError(("unrecognized prefix",command))
    raise AssertionError("failure must be independently derivable")


def main():
    parser=argparse.ArgumentParser()
    for name in ("native","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();native=json.loads((args.native/"report.json").read_text())
    need(native["status"] == "PASS_RANKN_I64_MULTI_NATIVE_PROTOCOL_AND_ALLOCATION_CONTROLS"
         and native["native_executed"] and native["native_processes"] == 2,"actual original native controls")
    need(native["identity"]["controls_sha256"] == sha((HERE/"controls.py").read_bytes())
         and native["identity"]["qualifier_sha256"] == sha((HERE/"qualify.py").read_bytes()),"exact producing source")
    _,reference,oracle=r.reference_rows(args.reference)
    need(reference["observations_sha256"] == native["identity"]["reference"]["observations_sha256"],"same actual reference")
    observer=r.load(HERE.parent/"rankn_tensor/observer.py","control_independent_owner",
                    "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
    totals=dict(frames=0,rejected_transactions=0,rollback_bytes=0,successful_operations=0,
                logical_reads=0,allocation_refusals=0,late_failures=0)
    for run in native["runs"]:
        directory=args.native/run["name"]
        requests=wire.split((directory/"transport/requests.frames.bin").read_bytes(),b"HTOWNR01")
        responses=wire.split((directory/"transport/responses.frames.bin").read_bytes(),b"HTOWNS01")
        transport=json.loads((directory/"transport/transport.json").read_text())
        observations=json.loads((directory/"observations.json").read_text())
        need(len(requests) == len(responses) == len(observations["frames"]) == run["frames"] == transport["frames"],"all control frames")
        need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"],"executed exact ELF and clean exit")
        need(len(transport["rows"]) == len(requests) and all(x["frame"] == i+1 and x["stdin_open"]
             for i,x in enumerate(transport["rows"])),"response with stdin open")
        by_label={x["label"]:x for x in observations["owners"]}
        by_hash={x["sha256"]:x for x in observations["owners"]};cache={}
        for digest,row in by_hash.items():
            raw=gzip.decompress((directory/row["file"]).read_bytes())
            need(sha(raw) == digest and len(raw) == row["length"],"every complete original Owner")
            cache[digest]=raw
        address_limit=None
        if run["name"] == "resource":
            address_limit=native["results"]["resource"]["address_limit_bytes"]
            limits=(directory/"child-limits.txt").read_text()
            line=next(x for x in limits.splitlines() if x.startswith("Max address space"))
            need(line.split()[-3:-1] == [str(address_limit)]*2 and address_limit == 56<<20,"actual observed native address-space limit")
        reader=r.Reader(oracle);run_rejections=run_rollback=0
        for i,(req,res,row) in enumerate(zip(requests,responses,observations["frames"])):
            need(row["frame"] == i+1 and row["request_sha256"] == sha(req) and row["response_sha256"] == sha(res),"control original frame identity")
            commands=wire.request(req);status,records=wire.response(res)
            need(status == row["observed_status"] == row["expected_status"] and len(commands) == row["commands"],"observed status/count")
            if status:
                need(first_error(req,commands,reader.live,oracle,address_limit) == status,"independent exact first error")
                before=by_label[row["label"]+"-before"];after=by_label[row["label"]+"-after"]
                need(cache[before["sha256"]] == cache[after["sha256"]]
                     and before["length"] == after["length"] == row["owner_length"]
                     and before["pointer"] == after["pointer"] and row["rollback"],"full original transaction rollback")
                run_rejections+=1;run_rollback+=before["length"]
                totals["allocation_refusals"]+=status == 3
                totals["late_failures"]+=len(commands)>1
            else:
                reader.success(req,commands,records)
        need(not reader.live,"all control Tensors released")
        need(run_rejections == run["rejected_transactions"] and run_rollback == run["rollback_bytes"],"run refusal census")
        if run["name"] == "protocol":
            need(len(observations["structural"]) == 1,"control source witness")
            record=observations["structural"][0]
            before=observer.Memory(cache[record["before_sha256"]]);after=observer.Memory(cache[record["after_sha256"]])
            need(wire.owned_regions(before,record["input_handle"]) == wire.owned_regions(after,record["input_handle"]),"all control source ownership unchanged")
            final=observer.Memory(cache[by_label["control-final"]["sha256"]])
        else:
            final=observer.Memory(cache[by_label["resource-final"]["sha256"]])
        need(final.live_tensor_count() == 0 and not final.geometry_holds(),"complete no-leak final Owner")
        totals["frames"]+=len(requests);totals["rejected_transactions"]+=run_rejections
        totals["rollback_bytes"]+=run_rollback;totals["successful_operations"]+=reader.operations;totals["logical_reads"]+=reader.reads
    need(totals["frames"] == native["frames"] == 66 and totals["rejected_transactions"] == native["rejected_transactions"] == 53
         and totals["rollback_bytes"] == native["rollback_bytes"] and totals["allocation_refusals"] == 2 and totals["late_failures"] == 4,
         "complete original control denominator")
    report=dict(status="PASS_INDEPENDENT_RANKN_I64_MULTI_CONTROLS_REPLAY",**totals,
                native_report_sha256=sha((args.native/"report.json").read_bytes()),
                replay_source_sha256=sha(Path(__file__).read_bytes()),runtime_executed_here=False,
                original_native_execution_verified=True,original_reference_execution_verified=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n");print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
