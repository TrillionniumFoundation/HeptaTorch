"""Complete saved Module results and original Owner wire readback; no producer execution."""
import struct
from pathlib import Path


def frames(C, raw, magic):
    at=0;result=[]
    while at<len(raw):
        C.need(at+16<=len(raw),"complete original Owner frame header")
        found,size=struct.unpack_from("<8sQ",raw,at);at+=16
        C.need(found==magic and 32<=size<=1<<20 and at+size<=len(raw),
               "original one-MiB frame, exact declared whole body")
        result.append(raw[at:at+size]);at+=size
    C.need(at==len(raw),"whole original frame-stream EOF")
    return result


def read_owner(C,inputs,J,W,root,expected_native,expected_source):
    root=Path(root).resolve(strict=True)
    native=C.decode(inputs.read(root/"runtime.json"))
    state=C.decode(inputs.read(root/"runtime-state.json"))
    transport=C.decode(inputs.read(root/"session/transport.json"))
    saved=C.decode(inputs.read(root/"request-events-readback.json"))
    events=J.read_event_log(root/"request-events.jsonl",saved["identity"],require_terminal=True)
    inputs.read(root/"request-events.jsonl",saved["identity"])
    C.need(events==saved and events["complete_request_events"]==native["complete_request_events"]
        and native["status"]==state["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
        and native["native_exit_code"]==transport["exit_code"]==0
        and native["closed"] is True and native["broken_transport"] is False and not native["errors"]
        and native["native"]==expected_native and native["source"]==expected_source
        and transport["executable_sha256"]==expected_native["sha256"]
        and transport["responses_before_stdin_eof"] is True,
        "whole original Owner exit, complete event history and new image binding")
    requests=frames(C,inputs.read(root/"session/requests.frames.bin"),b"HTOWNR01")
    responses=frames(C,inputs.read(root/"session/responses.frames.bin"),b"HTOWNS01")
    C.need(len(requests)==len(responses)==events["started"]==events["finished"]
        ==native["native_frames"]==transport["frames"]==len(transport["rows"]),
        "every actual frame has request, response, journal and original transport row")
    rows=[]
    for index,(request,response,event,transport_row) in enumerate(zip(
            requests,responses,events["complete_request_events"],transport["rows"])):
        magic,count,size,reserved=struct.unpack_from("<8s3Q",request)
        C.need(magic==b"HTORCH03" and size==len(request) and reserved==0
            and (0<count<=16383 or index==0 and count==0 and size==32
                and response==struct.pack("<8s3Q",b"HTORSP03",3,0,0))
            and 32+64*count<=size,"complete v3 request, exact initial empty bootstrap or positive records")
        commands=[struct.unpack_from("<8Q",request,32+64*i) for i in range(count)]
        status,records=W.parse(response)
        C.need([words[0] for words in commands]==event["opcodes"]
            and event["ordinal"]==index and event["native_frame"]==index+1
            and event["response"]==C.identity(response) and event["native_status"]==status
            and event["response_records"]==len(records)
            and transport_row==dict(frame=index+1,pid=transport["pid"],
                response_bytes=len(response),stdin_open=True),
            "raw request and full original response agree with every saved event")
        if status:
            C.need(event["status"]=="NATIVE_REFUSAL" and not records,
                   "exact refusal carries no trial record")
        else:
            C.need(event["status"]=="SUCCESS" and len(records)==count
                and [r["opcode"] for r in records]==event["opcodes"],
                "whole ordered successful response records")
        rows.append(dict(commands=commands,records=records,status=status,
                         request=C.identity(request),response=C.identity(response)))
    return dict(root=str(root),runtime=native,state=state,transport=transport,
                events=events,rows=rows)


def bind_snapshot(C,row,owners):
    root=row["owner_root"]
    C.need(root in owners,"snapshot names a whole independently read Owner journal")
    first,last=row["query_first_frame"],row["query_last_frame"]
    frames=owners[root]["rows"]
    C.need(type(first) is int and type(last) is int and 1<=first<=last<=len(frames),
           "exact original snapshot frame interval")
    handle=int(row["tensor_identity"])
    metadata=row["complete_native_metadata"]
    body13=bytes.fromhex(metadata["native_query"])
    body96=bytes.fromhex(metadata["native_dtype_query"])
    C.need(len(body13)==128 and len(body96)==32,"full raw public13 and public96 snapshot")
    q=struct.unpack("<16Q",body13)
    code,width,incarnation,leaf=struct.unpack("<4Q",body96)
    widths={0:4,1:1,2:8,4:8,5:2,6:2}
    names={0:"float32",1:"bool",2:"int64",4:"float64",5:"float16",6:"bfloat16"}
    C.need(code in widths and width==widths[code] and q[0]<=4 and leaf in (0,1)
        and row["dtype"]==names[code] and row["shape"]==list(q[3:3+q[0]])
        and row["strides"]==list(q[7:7+q[0]]) and row["numel"]==q[1]
        and row["requires_grad"]==bool(q[2]) and row["leaf"]==bool(leaf)
        and row["storage_identity"]==str(q[11]) and row["version_identity"]==str(q[12])
        and row["version"]==q[13] and q[14]%width==0 and row["offset"]==q[14]//width
        and metadata["incarnation"]==incarnation,
        "all portable metadata and native identity fields derive from original raw replies")
    raw=[];read_count=0;seen13=seen96=0;used=[]
    for ordinal,frame in enumerate(frames[first-1:last],first):
        C.need(frame["status"]==0,"snapshot window consists of successful original frames")
        for command,record in zip(frame["commands"],frame["records"]):
            op=command[0]
            if op in (13,96):
                C.need(command[1]==handle and record["payload"]==(body13 if op==13 else body96)
                    and record["value"]==(handle if op==13 else code),
                    "every repeated complete snapshot metadata reply is identical")
                if op==13:seen13+=1
                else:seen96+=1
            elif op==98:
                C.need(command[1]==handle and command[2]==read_count
                    and record["value"]==command[3] and len(record["payload"])==command[3]*width,
                    "contiguous complete logical native-byte window")
                read_count+=command[3];raw.append(record["payload"])
            else:
                C.need(op in (41,66) and command[1]!=handle and record["value"]==1 and not record["payload"]
                    and (op!=66 or (command[1]>>24)&255==7),
                    "only verified original Tensor/Generator deferred releases precede snapshot queries")
        used.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
    C.need(seen13==seen96 and seen13>=2 and raw and read_count==q[1]
        and b"".join(raw).hex()==row["logical_hex"],"all complete logical bytes and metadata bound to raw wire")
    return dict(owner=root,first_frame=first,last_frame=last,frames=used,
                logical_bytes=sum(len(x) for x in raw),metadata_queries=seen13)



def bind_generator_state(C,row,owners):
    root=row["owner_root"]
    C.need(root in owners,"Generator state belongs to a complete original Owner journal")
    first,last=row["query_first_frame"],row["query_last_frame"]
    frames=owners[root]["rows"]
    handle=int(row["generator_identity"])
    C.need(type(first) is int and type(last) is int and 1<=first<=last<=len(frames)
        and 0<handle<1<<64 and handle>>32 and (handle>>24)&255==7 and handle&0xffffff
        and row["kind"]=="CPU_GENERATOR_BYTES" and row["bytes"]==5056,
        "complete native Generator identity and state query interval")
    values=[];used=[]
    for ordinal,frame in enumerate(frames[first-1:last],first):
        C.need(frame["status"]==0,"Generator observation window is successful")
        for command,record in zip(frame["commands"],frame["records"]):
            if command[0]==63:
                C.need(command[1]==handle and record["value"]==5056
                    and len(record["payload"])==5056,
                    "whole original63 state read belongs to this exact capability")
                values.append(record["payload"])
            else:
                C.need(command[0] in (41,66) and command[1]!=handle
                    and record["value"]==1 and not record["payload"]
                    and (command[0]!=66 or (command[1]>>24)&255==7),
                    "only verified deferred releases accompany the complete state query")
        used.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
    C.need(len(values)==1 and values[0].hex()==row["state_hex"],
           "entire5056-byte Generator state is bound to original response bytes")
    return dict(owner=root,first_frame=first,last_frame=last,frames=used,
                complete_state_identity=C.identity(values[0]),generator_handle=str(handle))


def bind_expected_native_error(C,row,owners,allowed=(5,6)):
    window=row["complete_native_failure_window"]
    C.need(isinstance(window,dict) and window["owner_root"] in owners,
           "actual expected refusal retains its complete original Owner interval")
    first,last=window["first_frame"],window["last_frame"]
    frames=owners[window["owner_root"]]["rows"]
    C.need(type(first) is int and type(last) is int and 1<=first<=last<=len(frames),
           "complete expected-refusal frame interval")
    selected=frames[first-1:last]
    C.need(all(frame["status"]==0 for frame in selected[:-1])
        and selected[-1]["status"]==row["native_status"]
        and row["native_status"] in allowed and not selected[-1]["records"]
        and [command[0] for command in selected[-1]["commands"]]==row["native_opcodes"],
        "original raw refusal status and all opcodes agree with the actual raised error")
    return dict(owner=window["owner_root"],first_frame=first,last_frame=last,
        complete_frame_identities=[dict(request=x["request"],response=x["response"],status=x["status"])
                                   for x in selected],
        native_status=row["native_status"],native_opcodes=row["native_opcodes"])


def read_worker(C,inputs,spec,root,J,W,Q,expected_native,expected_source):
    root=Path(root).resolve(strict=True)
    report=C.decode(inputs.read(root/"report.json"))
    C.need(report["status"]=="PASS_COMPLETE_LINEAR70_NATIVE"
        and report["source"]==expected_source and report["native"]==expected_native
        and [row["id"] for row in report["cases"]]==spec["shared_scenarios"]
        and len(report["case_outputs"])==70 and len(report["complete_Owner_journals"])==2,
        "all27 original Module and17 Linear scenarios and both original Owners")
    for fact,row in zip(report["case_outputs"],report["cases"]):
        C.need(C.decode(inputs.read(fact["path"],fact["identity"]))==row,
               "whole per-case durable result equals full report")
    owners={}
    for saved in report["complete_Owner_journals"]:
        value=read_owner(C,inputs,J,W,saved["root"],expected_native,expected_source)
        C.need(value["runtime"]==saved["runtime"] and value["state"]==saved["terminal"]
            and value["events"]==saved["complete_event_readback"],
            "complete original saved Owner report agrees with independent raw-wire reader")
        owners[value["root"]]=value
    C.need(len(owners)==2,"two distinct actual Owner journal roots")
    bindings=[];generator_bindings=[];refusal_bindings=[]
    def walk(value):
        if isinstance(value,dict):
            if "logical_hex" in value:
                bindings.append(bind_snapshot(C,value,owners))
            elif value.get("kind")=="CPU_GENERATOR_BYTES":
                generator_bindings.append(bind_generator_state(C,value,owners))
            else:
                for child in value.values():walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    for row in report["cases"]:
        original=row["id"] in spec["original_shared_scenarios"]
        expected="PASS_FINITE_ACTUAL_MODULE_SCENARIO" if original else "PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO"
        C.need(row["status"]==expected
            and all(x["passed"] is True for x in row["assertions"]),"every actual source-owned assertion")
        walk(row["facts"])
        if not original:
            for error in row["errors"]:
                allowed = tuple(spec["new_native_refusals"].get(row["id"], (5, 6)))
                refusal_bindings.append(bind_expected_native_error(C,error,owners,allowed))
    for path,fact in report["complete_inputs_after"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,"all native observation physical inputs stable")
    C.need(len(refusal_bindings)==6 and generator_bindings,
           "all six expected native refusals and complete Generator observations bound")
    return report,dict(complete_snapshot_bindings=bindings,
        complete_Generator_bindings=generator_bindings,complete_expected_refusal_bindings=refusal_bindings,
        complete_Owner_frame_counts={k:len(v["rows"]) for k,v in owners.items()},
        actual_module_cases=27,actual_Linear_Generator_cases=43,actual_original_Owners=2,
        full_Module_qualified=False,original_rank5_case_qualified=False)
