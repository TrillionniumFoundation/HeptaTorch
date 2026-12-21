"""Complete saved own3924 optimizer results and original Owner wire; no producer execution."""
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



def optimizer_payloads(C,request,commands,magic,reserved):
    count=len(commands);record_end=32+64*count
    if magic==b"HTOPT067":
        C.need(reserved==1 and count==1 and commands[0][0] in (71,72,79),
               "one exact original HTOPT067 create/step/add optimizer record")
    else:
        C.need(magic==b"HTORCH03" and reserved==0,
               "all other commands retain original v3 header")
    result=[]
    for ordinal,words in enumerate(commands):
        if words[0]==60201:
            handle,algorithm,groups,offset=words[1:5]
            width=6 if algorithm==0 else 8
            C.need(magic==b"HTORCH03" and handle>0 and algorithm in (0,2)
                and 1<=groups<=1024 and words[5:]==(0,0,0)
                and offset%8==0 and record_end<=offset
                and offset+8*(width+1)*groups<=len(request),
                "whole native60201 algorithm/count/reserved and config extent")
            raw=request[offset:offset+8*(width+1)*groups]
            configs=[]
            for group in range(groups):
                row=struct.unpack_from("<"+"Q"*(width+1),raw,group*(width+1)*8)
                C.need(row[0]==group,"full ordered60201 group selector")
                configs.append(row)
            result.append(dict(ordinal=ordinal,opcode=60201,algorithm=algorithm,
                offset=offset,complete_payload_hex=raw.hex(),complete_configurations=configs))
        elif words[0]==60202:
            handle,algorithm,group,occurrence,mask,offset,reserved_word=words[1:]
            C.need(magic==b"HTORCH03" and handle>0 and algorithm in (0,2)
                and group==0 and reserved_word==0
                and mask in ((0,1) if algorithm==0 else (0,14,30))
                and offset%8==0 and record_end<=offset and offset+32<=len(request),
                "whole native60202 group/occurrence/mask/reserved and state extent")
            raw=request[offset:offset+32];handles=struct.unpack("<4Q",raw)
            if algorithm==0:
                C.need(handles[1:]==(0,0,0) and bool(handles[0])==bool(mask&1),
                       "SGD complete momentum slot and three absent slots")
            else:
                C.need(all(bool(handles[i])==bool(mask&(1<<(i+1))) for i in range(4)),
                       "AdamW complete step/moment/max slots and exact native mask")
            nonzero=[handle for handle in handles if handle]
            C.need(len(set(nonzero))==len(nonzero),
                   "native imported state fields use distinct live public handles")
            result.append(dict(ordinal=ordinal,opcode=60202,algorithm=algorithm,
                group=group,occurrence=occurrence,mask=mask,offset=offset,
                complete_payload_hex=raw.hex(),complete_state_handles=handles))
    return result


def decode_request(C,request,*,frame_index=None,response=None):
    C.need(type(request) is bytes and 32<=len(request)<=1<<20,
           "complete original bounded request body")
    magic,count,size,reserved=struct.unpack_from("<8s3Q",request)
    initial_empty=(magic==b"HTORCH03" and count==0 and size==32 and reserved==0
        and type(frame_index) is int and frame_index==0
        and response==struct.pack("<8s3Q",b"HTORSP03",3,0,0))
    C.need(magic in (b"HTORCH03",b"HTOPT067") and size==len(request)
        and (0<count<=16383 or initial_empty) and 32+64*count<=size,
        "complete original or optimizer records, or exact initial empty bootstrap")
    commands=[struct.unpack_from("<8Q",request,32+64*i) for i in range(count)]
    payloads=optimizer_payloads(C,request,commands,magic,reserved)
    return commands,payloads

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
        commands,payloads=decode_request(C,request,frame_index=index,response=response)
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
            C.need(event["status"]=="SUCCESS" and len(records)==len(commands)
                and [r["opcode"] for r in records]==event["opcodes"],
                "whole ordered successful response records")
        rows.append(dict(commands=commands,records=records,status=status,
                         request=C.identity(request),response=C.identity(response),
                         complete_optimizer_payloads=payloads))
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
                C.need(op==41,"only original deferred capability releases precede snapshot queries")
        used.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
    C.need(seen13==seen96 and seen13>=2 and raw and read_count==q[1]
        and b"".join(raw).hex()==row["logical_hex"],"all complete logical bytes and metadata bound to raw wire")
    return dict(owner=root,first_frame=first,last_frame=last,frames=used,
                logical_bytes=sum(len(x) for x in raw),metadata_queries=seen13)


def read_worker(C,inputs,spec,root,J,W,Q,expected_native,expected_source):
    root=Path(root).resolve(strict=True)
    report=C.decode(inputs.read(root/"report.json"))
    C.need(report["status"]=="PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_NATIVE"
        and report["source"]==expected_source and report["native"]==expected_native
        and [row["id"] for row in report["cases"]]==spec["shared_scenarios"]
        and len(report["case_outputs"])==len(report["cases"])==30 and len(report["complete_Owner_journals"])==4,
        "complete original15 plus typed15 native cases and four exact Owners")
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
    C.need(len(owners)==4,"four distinct actual Owner journal roots")
    bindings=[]
    def walk(value):
        if isinstance(value,dict):
            if "logical_hex" in value:
                bindings.append(bind_snapshot(C,value,owners))
            else:
                for child in value.values():walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    for row in report["cases"]:
        C.need(row["status"]=="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"
            and all(x["passed"] is True for x in row["assertions"]),"every actual source-owned assertion")
        walk(row["facts"])
    purity=[]
    for row in report["cases"]:
        native_only=row["native_only"]
        if row["id"] in ("state-read-does-not-sync-config","typed-f64-scheduler-retains-state"):
            interval=native_only["state_read_interval"]
            root=interval["owner_root"]
            C.need(root in owners and interval["forbidden_opcodes"]==[71,72,73,79,60201,60202],
                   "exact native pure-state-read declaration")
            first,last=interval["first"],interval["last"]
            owner_rows=owners[root]["rows"]
            C.need(type(first) is int and type(last) is int
                and 1<=first<=last+1 and 0<=last<=len(owner_rows),
                   "full possibly-empty actual state-read frame interval")
            inspected=[]
            for ordinal,frame in enumerate(owner_rows[first-1:last],first):
                C.need(frame["status"]==0 and all(command[0] not in interval["forbidden_opcodes"]
                    for command in frame["commands"]),
                    "state/state_dict observation performs no config/update/import/create command")
                inspected.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
            purity.append(dict(case=row["id"],owner=root,first_frame=first,last_frame=last,
                               complete_frame_bindings=inspected))
        else:
            C.need(native_only=={},"no unbound native-only observation")
    C.need(len(purity)==2,"two complete raw-wire state-read purity observations")
    for path,fact in report["complete_inputs_after"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,"all native observation physical inputs stable")
    return report,dict(complete_snapshot_bindings=bindings,
        complete_Owner_frame_counts={k:len(v["rows"]) for k,v in owners.items()},
        actual_joint_Module_optimizer_cases=30,actual_original_Owners=4,
        complete_state_read_purity=purity,full_Optimizer_qualified=False,
        full_Module_qualified=False,original_rank5_case_qualified=False)
