"""Pure complete unified training outputs and original Owner frames; never execute a producer."""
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
                         complete_request_body=request,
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




def bind_full_snapshot(C,row,owners):
    binding = bind_snapshot(C,row,owners)
    metadata = row["complete_native_metadata"]
    q = struct.unpack("<16Q",bytes.fromhex(metadata["native_query"]))
    code,width,incarnation,leaf = struct.unpack("<4Q",bytes.fromhex(metadata["native_dtype_query"]))
    count = 1
    for size in q[3:3+q[0]]:
        count *= size
    C.need(count == q[1] and q[14] % width == q[15] % width == 0
        and incarnation > 0 and q[11] >> 32 and q[12] >> 32
        and (q[11] >> 24) & 255 == 2 and (q[12] >> 24) & 255 == 3,
        "complete logical shape and original typed Storage/Version capabilities")
    expected = dict(dtype_code=code, dtype_width=width,
        dtype_provenance="original native public96 dtype and incarnation",
        shape=list(q[3:3+q[0]]), strides=list(q[7:7+q[0]]), numel=q[1],
        storage_offset=q[14]//width, storage_numel=q[15]//width,
        storage=q[11], version_handle=q[12], version=q[13], requires_grad=q[2],
        incarnation=incarnation,is_leaf=bool(leaf),native_query_opcode=13,
        native_query=metadata["native_query"],native_dtype_query=metadata["native_dtype_query"])
    C.need(C.encode(expected)==C.encode(metadata),
           "every complete typed metadata field is reconstructed from both actual replies")
    return dict(binding,complete_metadata_identity=C.identity(C.encode(expected)))


def bind_scalar_default(C,case,owners):
    p = case["default_dtype_policy"]
    C.need(set(p)=={"required","before","configured","restored","native_windows","restoration_failure"}
        and p["required"]==p["configured"]=="float32"
        and p["before"] in ("float32","float64") and p["restored"]==p["before"]
        and p["restoration_failure"] is None
        and set(p["native_windows"])=={"observe","configure","restore"},
        "complete case-local scalar policy and exact restoration")
    proofs = {}
    codes = {"float32":0,"float64":4}
    for label,expected in (
            ("observe",[(60081,codes[p["before"]])]),
            ("configure",[(60080,0),(60081,0)]),
            ("restore",[(60080,codes[p["before"]]),(60081,codes[p["before"]])])):
        window = p["native_windows"][label]
        root,first,last = window["owner_root"],window["first"],window["last"]
        C.need(root in owners and type(first) is int and type(last) is int
            and 1<=first<=last<=len(owners[root]["rows"]),
            "whole scalar-default native frame interval")
        values=[];used=[]
        for ordinal,frame in enumerate(owners[root]["rows"][first-1:last],first):
            C.need(frame["status"]==0,"scalar-default frames all succeeded")
            for cmd,record in zip(frame["commands"],frame["records"]):
                if cmd[0] in (41,66):
                    C.need(cmd[1]>0 and cmd[2:]==(0,0,0,0,0,0)
                        and record["value"]==1 and not record["payload"]
                        and (cmd[0]!=66 or (cmd[1]>>24)&255==7),
                        "only complete deferred Tensor/Generator releases accompany default queries")
                elif cmd[0]==60080:
                    C.need(cmd[1] in (0,4) and cmd[2:]==(0,0,0,0,0,0)
                        and record["value"]==1 and not record["payload"],
                        "complete native60080 setter acknowledgement")
                    values.append((60080,cmd[1]))
                else:
                    C.need(cmd==(60081,0,0,0,0,0,0,0)
                        and record["value"] in (0,4) and not record["payload"],
                        "complete native60081 getter acknowledgement")
                    values.append((60081,record["value"]))
            used.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
        C.need(values==expected,"all and only actual source-specified default commands "+label)
        proofs[label]=dict(owner=root,first=first,last=last,complete_frames=used)
    cw=case["native_only"]["case_window"]
    C.need(proofs["observe"]["owner"]==proofs["configure"]["owner"]==
        proofs["restore"]["owner"]==cw["owner_root"]
        and proofs["observe"]["last"]+1==proofs["configure"]["first"]
        and proofs["configure"]["last"]+1==cw["first"]
        and cw["last"]+1==proofs["restore"]["first"],
        "per-case configure/action/restore order is exact on one Owner")
    C.need(case["facts"]["scalar_default_policy"]==
        dict(required="float32",configured="float32",restored_to_before=True),
        "portable scalar-default policy derives from the whole original wire")
    return proofs


def bind_clone(C,rows,first,last):
    calls=[i for i in range(first-1,last) if any(cmd[0]==18 for cmd in rows[i]["commands"])]
    C.need(len(calls)==1,"one public18 clone in the complete shared view/clone case")
    at=calls[0]
    C.need(at>0 and at+2<len(rows),"whole before/clone/after/source metadata interval")
    before,clone,after,source_after=rows[at-1:at+3]
    C.need(all(frame["status"]==0 for frame in (before,clone,after,source_after))
        and len(clone["commands"])==len(clone["records"])==1,
        "successful complete single native18 request")
    cmd,record=clone["commands"][0],clone["records"][0]
    source,result=cmd[1],record["value"]
    C.need(cmd==(18,source,0,0,0,0,0,0) and source!=result and result>0
        and not record["payload"],"independent original public clone result")
    def metadata(frame,handle):
        C.need(frame["commands"]==[(13,handle,0,0,0,0,0,0),(96,handle,0,0,0,0,0,0)]
            and len(frame["records"])==2,"full exact public13/public96 query around clone")
        a,b=frame["records"]
        C.need(a["value"]==handle and len(a["payload"])==128 and len(b["payload"])==32,
               "whole clone metadata reply extents")
        q=struct.unpack("<16Q",a["payload"]);typed=struct.unpack("<4Q",b["payload"])
        C.need(b["value"]==typed[0] and typed[0] in (0,4) and typed[1]==(4 if typed[0]==0 else 8),
               "clone F32/F64 dtype/width is genuine")
        return q,typed
    a,ta=metadata(before,source);b,tb=metadata(after,result);c,tc=metadata(source_after,source)
    C.need(before["records"]==source_after["records"] and a==c and ta==tc,
           "all original source metadata and Version remain unchanged")
    C.need(a[:11]==b[:11] and ta[:2]==tb[:2] and a[0]<=4
        and a[11]!=b[11] and a[12]!=b[12] and b[13]==0 and b[14]==0
        and b[15]==b[1]*tb[1],"independent Storage/Version and complete output layout")
    expected=[];stride=1
    for size in reversed(a[3:3+a[0]]):
        expected.append(stride);stride*=max(size,1)
    C.need(list(a[7:7+a[0]])==list(reversed(expected)),
           "actual default clone stayed inside the canonical contiguous source scope")
    return dict(source_handle=str(source),clone_handle=str(result),
        complete_frames=[dict(frame=i+1,request=rows[i]["request"],response=rows[i]["response"])
                         for i in range(at-1,at+3)])


def bind_training_case(C,row,owners,expected_source,expected_native):
    C.need(row["status"]=="PASS_FINITE_ACTUAL_SHARED_TRAINING_SCENARIO"
        and all(x["passed"] is True for x in row["assertions"]) and row["complete_warnings"]==[],
        "complete actual source-owned shared training observations")
    only=row["native_only"];image=only["same_image"];window=only["case_window"]
    root=image["owner_root"]
    C.need(len(owners)==1 and root in owners and image["source"]==expected_source
        and image["native"]==expected_native and image["config_opcode"]==60201
        and image["state_import_opcode"]==60202 and image["parameters"]
        and len(set(image["parameters"]))==len(image["parameters"])
        and window["owner_root"]==root,"all Parameters and state use the exact one admitted image and Owner")
    first,last=window["first"],window["last"];frames=owners[root]["rows"]
    C.need(type(first) is int and type(last) is int and 1<=first<=last<=len(frames),
           "entire finite training action frame interval")
    wanted={
        "training-f32-cumsum-sgd":(15,193,57,71,72,60201),
        "training-f64-linear-adamw":(15,57,71,72,60201,60202,60200),
        "training-mixed-module-state":(15,57,71,72,60201,60202,60200),
        "training-saved-version":(15,57,71,72),
        "training-f64-view-clone":(17,18,15,57,71,72)}
    C.need(row["id"] in wanted,"fixed actual shared training case")
    actual={cmd[0] for frame in frames[first-1:last] for cmd in frame["commands"]}
    C.need(set(wanted[row["id"]]).issubset(actual),
           "source-specified public training operations are present in actual original requests")
    nonzero=[i+1 for i,frame in enumerate(frames[first-1:last],first-1) if frame["status"]]
    refusal=None
    if row["id"]=="training-saved-version":
        C.need(set(only)=={"same_image","case_window","refusal_window"}
            and len(row["errors"])==1 and row["errors"][0]["native_status"]==6
            and row["errors"][0]["native_opcodes"]==[57],
            "one actual Saved-Version native refusal")
        w=only["refusal_window"];error=dict(row["errors"][0],
            complete_native_failure_window=dict(owner_root=w["owner_root"],first_frame=w["first"],last_frame=w["last"]))
        refusal=bind_expected_native_error(C,error,owners,(6,))
        C.need(w["owner_root"]==root and nonzero==[w["last"]]
            and first<=w["first"]<=w["last"]<=last,
            "the only failure belongs to the exact stale Saved backward")
    else:
        C.need(set(only)=={"same_image","case_window"} and not row["errors"] and not nonzero,
               "all ordinary case actions succeeded without hidden native refusal")
    defaults=bind_scalar_default(C,row,owners)
    clone=bind_clone(C,frames,first,last) if row["id"]=="training-f64-view-clone" else None
    return dict(case=row["id"],owner=root,first_frame=first,last_frame=last,
        complete_scalar_default=defaults,complete_expected_refusal=refusal,complete_clone=clone,
        required_public_opcodes=list(wanted[row["id"]]),actual_public_opcodes=sorted(actual),
        internal_HIA_callsite_coverage_claimed=False)


def semantic_snapshots(C,observed,spec):
    out=[observed["forward"][k] for k in ("input","seed","output")]
    for cycle in observed["cycles"]:
        out.append(cycle["input_gradient"])
        names=["first"]
        if spec["mode"]=="nested":names=["y"] if spec["release_intermediate"] else ["first","y"]
        elif spec["mode"]=="branch":names=["first","second"]
        C.need(set(cycle["retained"])==set(names),"entire explicitly retained population")
        out.extend(cycle["retained"][name] for name in names)
        if cycle["index"]==0:out.extend(observed["held_after_clear"])
    out.append(observed["input_after"])
    return out



def bind_cumsum_controls(C,worker,main,foreign,last_case_frame):
    names=["bool-axis","string-axis","axis-overflow-positive","axis-overflow-negative","closed-source","foreign-Owner-seed"]
    rows=worker["host_controls"];extent=worker["host_control_frames"]
    C.need(len(rows)==len(names) and [r["name"] for r in rows]==names
           and worker["host_control_cleanup_errors"]==[] and "host_control_failure" not in worker,
           "all complete actual host refusals and cleanup")
    C.need(extent["main_first"]==last_case_frame
           and extent["foreign_first"]==1
           and extent["main_last"]<=len(main["rows"]) and extent["foreign_last"]<=len(foreign["rows"]),
           "exact host-control frame boundaries before each original Owner EOF")
    errors=["TypeError","TypeError","OverflowError","OverflowError","RuntimeError","ValueError"]
    for name,kind,row in zip(names,errors,rows):
        C.need(row["name"]==name and row["status"]=="OBSERVED_EXACT_HOST_REFUSAL"
               and type(row["first_frame"]) is type(row["last_frame"]) is int
               and extent["main_first"]<=row["first_frame"]==row["last_frame"]<=extent["main_last"]
               and row["native_requests"]==0 and row["exception"]["type"]==kind
               and type(row["exception"]["message"]) is str
               and type(row["exception"]["traceback"]) is str and row["exception"]["traceback"],
               "real typed host error, complete traceback, and zero extra native frames")
    cmds=[cmd for frame in main["rows"][extent["main_first"]:extent["main_last"]]
          for cmd in frame["commands"]]
    others=[cmd for frame in foreign["rows"][extent["foreign_first"]:extent["foreign_last"]]
            for cmd in frame["commands"]]
    C.need(sum(c[0]==1 for c in cmds)==2 and sum(c[0]==193 for c in cmds)==1
           and all(c[0] in (1,13,96,41,193) for c in cmds)
           and sum(c[0]==1 for c in others)==1 and all(c[0] in (1,13,96,41) for c in others),
           "all and only actual source/closed/source-result and foreign-Owner setup")
    return dict(complete_refusals=rows,complete_frame_extent=extent)



def bind_cumsum_case(C,actual,frames,owners,owner_root,O):
    spec=actual["spec"];observed=actual["complete_observed"]
    C.need(actual["status"]=="OBSERVED"
        and observed["status"]=="PASS_OBSERVED_COMPLETE_CUMSUM_AD_ACTIONS"
        and observed["warnings"]==[] and observed["cleanup_errors"]==[],
        "entire original cumulative action program returned without warning or cleanup error")
    first,last=actual["first_frame"],actual["last_frame"]
    C.need(type(first) is int and type(last) is int and 0<=first<last<=len(frames)
        and all(row["status"]==0 for row in frames[first:last]),
        "complete case interval consists only of successful actual frames")
    snapshots=actual["complete_snapshots"];values=[];bound=[]
    for row in snapshots:
        typed=row["complete_typed_snapshot"]
        C.need(typed["owner_root"]==owner_root and int(typed["tensor_identity"])==row["handle"]
            and typed["query_first_frame"]==row["first_frame"]+1
            and typed["query_last_frame"]==row["last_frame"]
            and typed["complete_native_metadata"]==row["metadata"]
            and typed["complete_native_metadata"]["native_dtype_query"]==row["typed_metadata"]
            and first<=row["first_frame"]<row["last_frame"]<=last,
            "each full original cumsum snapshot belongs to this exact typed Owner interval")
        bound.append(bind_full_snapshot(C,typed,owners))
        value=O.legacy_cumsum_value(typed)
        C.need(C.encode(value)==C.encode(row["value"]),
               "original legacy observation is an exact projection of complete typed metadata and bytes")
        values.append(value)
    C.need(C.encode(values)==C.encode(semantic_snapshots(C,observed,spec)),
           "all and only complete original cumulative snapshots are present")
    calls=[(cmd,record,frame["complete_request_body"]) for frame in frames[first:last]
           for cmd,record in zip(frame["commands"],frame["records"])]
    created=[(cmd,record,req) for cmd,record,req in calls if cmd[0]==1]
    C.need(len(created)==2,"exact original source and explicit seed constructors")
    for (cmd,record,req),words,tracked in zip(created,
            (spec["input_words"],spec["seed_words"]),(spec["tracked"],False)):
        C.need(cmd[1]==len(spec["shape"]) and cmd[2]==int(tracked)
            and list(cmd[3:3+cmd[1]])==spec["shape"]
            and all(x==0 for x in cmd[3+cmd[1]:7])
            and cmd[7]==96 and req[cmd[7]:].hex()=="".join(words)
            and record["value"]>0 and record["payload"]==b"",
            "complete original binary32 input and seed words, shape and requires_grad reach HIA")
    cumulative=[(cmd,record) for cmd,record,req in calls if cmd[0]==193]
    C.need(len(cumulative)==(2 if spec["mode"] in ("nested","branch") else 1),
           "entire original cumulative call count")
    for i,(cmd,record) in enumerate(cumulative):
        input_handle=(cumulative[0][1]["value"] if i==1 and spec["mode"]=="nested"
                      else created[0][1]["value"])
        C.need(cmd[1:3]==(1,1) and cmd[3]==input_handle
            and cmd[4]==(spec["dim"]&((1<<64)-1)) and cmd[5:]==(0,0,0)
            and record["value"]>0 and record["payload"]==b"",
            "exact native193 flags, source, signed axis and whole returned handle")
    backwards=[cmd for cmd,record,req in calls if cmd[0]==57]
    output_handle=snapshots[2]["handle"]
    C.need(len(backwards)==(3 if spec["tracked"] else 0)
        and all(cmd[1]==output_handle and cmd[2]==created[1][1]["value"]
            and cmd[3]==int(i<2) and cmd[4:]==(0,0,0,0)
            for i,cmd in enumerate(backwards)),
        "all original explicit seeds and retained/final backward flags")
    clears=[cmd for cmd,record,req in calls if cmd[0]==92]
    C.need(len(clears)==int(spec["tracked"])
        and all(cmd[1]==created[0][1]["value"] and cmd[2:]==(0,0,0,0,0,0) for cmd in clears),
        "exact original public clear-gradient operation")
    return dict(index=spec["index"],complete_snapshot_bindings=bound,
        actual_cumsum_calls=len(cumulative),actual_backward_calls=len(backwards),
        complete_frames=last-first,whole_reference_comparison_still_required=True)


def saved_cases(C,inputs,spec,root,report,population,O,modules):
    expected=O.names(population,modules)
    C.need(expected==spec["populations"][population]["names"]
        and len(expected)==spec["populations"][population]["count"]==O.COUNTS[population]
        and len(report["cases"])==len(report["case_outputs"])==len(expected)
        and [row["id"] for row in report["cases"]]==expected,
        "whole exact original or new population, count and case order")
    progress=report["complete_population_observation"]
    rows=progress["complete_original_cases"]
    C.need(progress["population"]==population and progress["cases"]==len(expected)
        and len(rows)==len(expected) and rows==report["complete_population_progress"],
        "complete durable case progression without hidden continuation")
    for ordinal,(name,row,fact,step) in enumerate(zip(expected,report["cases"],report["case_outputs"],rows)):
        path=root/"cases"/(str(ordinal).zfill(2)+"-"+name+".json")
        C.need(Path(fact["path"]).resolve(strict=True)==path.resolve(strict=True)
            and fact["path"]==str(path)
            and C.whole(path,fact["identity"])[1]==fact
            and C.encode(C.decode(inputs.read(path,fact["identity"])))==C.encode(row),
            "full per-case byte identity and all seven physical readback fields")
        C.need(step==dict(ordinal=ordinal,id=name,status="COMPLETE_CASE_SAVED",
            complete_result=row,complete_durable_case_receipt=fact),
            "every complete original case was durably confirmed before its successor")
    return expected


def read_worker(C,inputs,spec,root,J,W,modules,expected_native,expected_source,population,side):
    root=Path(root).resolve(strict=True)
    report=C.decode(inputs.read(root/"report.json"))
    O=modules["observer"]
    C.need(report["schema"]=="heptatorch.training-unified.actual-observations.v1"
        and report["status"]=="PASS_COMPLETE_UNIFIED_"+population.upper()+"_NATIVE"
        and report["population"]==population and report["backend"]=="native" and report["side"]==side
        and report["source"]==expected_source and report["native"]==expected_native
        and report["actual_source_profile"]==spec["runtime_source_profile"]
        and report["actual_native_executed"] is True and report["actual_Torch_executed"] is False
        and report["old_image_qualification_transferred"] is False,
        "complete same-image native worker identity and execution domain")
    saved_cases(C,inputs,spec,root,report,population,O,modules)
    C.need(report["complete_population_observation"]["actual_native"] is True
        and report["complete_population_observation"]["actual_Torch"] is False
        and len(report["complete_Owner_journals"])==O.OWNER_COUNTS[population],
        "all and only original source-owned actual Owners")
    owners={}
    for ordinal,saved in enumerate(report["complete_Owner_journals"]):
        expected_root=(root/"native"/("owner-"+str(ordinal))).resolve(strict=True)
        C.need(Path(saved["root"]).resolve(strict=True)==expected_root,
               "each Owner is the exact worker-owned sequential journal directory")
        value=read_owner(C,inputs,J,W,saved["root"],expected_native,expected_source)
        C.need(value["runtime"]==saved["runtime"] and value["state"]==saved["terminal"]
            and value["events"]==saved["complete_event_readback"]
            and value["root"] not in owners,
            "whole saved Owner report agrees with its independent raw-wire reader")
        owners[value["root"]]=value
    C.need(len(owners)==O.OWNER_COUNTS[population]
        and len({value["transport"]["pid"] for value in owners.values()})==len(owners),
        "all required Owner processes and journal roots are distinct")
    bindings=[];generator_bindings=[];refusal_bindings=[];purity=[];training=[];cumulative=[]
    def walk(value):
        if isinstance(value,dict):
            if "logical_hex" in value:
                C.need("complete_native_metadata" in value,"a native logical snapshot retains both whole metadata replies")
                bindings.append(bind_full_snapshot(C,value,owners))
            elif value.get("kind")=="CPU_GENERATOR_BYTES":
                generator_bindings.append(bind_generator_state(C,value,owners))
            else:
                for child in value.values():
                    walk(child)
        elif isinstance(value,list):
            for child in value:
                walk(child)
    if population in ("optimizer","linear","training"):
        for row in report["cases"]:
            C.need(all(x["passed"] is True for x in row["assertions"]),"all complete actual source-owned assertions")
            walk(row["facts"])
    if population=="optimizer":
        for row in report["cases"]:
            C.need(row["status"]=="PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO",
                   "all original15 and typed15 optimizer cases")
            only=row["native_only"]
            if row["id"] in ("state-read-does-not-sync-config","typed-f64-scheduler-retains-state"):
                interval=only["state_read_interval"];owner=interval["owner_root"]
                C.need(owner in owners and interval["forbidden_opcodes"]==[71,72,73,79,60201,60202],
                       "exact original state-read no-config/update declaration")
                first,last=interval["first"],interval["last"];rows=owners[owner]["rows"]
                C.need(type(first) is int and type(last) is int and 1<=first<=last+1 and 0<=last<=len(rows),
                       "full possibly empty state-read frame extent")
                used=[]
                for ordinal,frame in enumerate(rows[first-1:last],first):
                    C.need(frame["status"]==0 and all(cmd[0] not in interval["forbidden_opcodes"]
                        for cmd in frame["commands"]),
                        "state observation does not synchronize configuration or update/import state")
                    used.append(dict(frame=ordinal,request=frame["request"],response=frame["response"]))
                purity.append(dict(case=row["id"],owner=owner,first=first,last=last,complete_frames=used))
            else:
                C.need(only=={},"no unbound original optimizer native-only observation")
        C.need(len(purity)==2,"both complete original state-read observations")
    elif population=="linear":
        original=modules["module_cases"].CASE_NAMES
        for row in report["cases"]:
            is_original=row["id"] in original
            C.need(row["status"]==("PASS_FINITE_ACTUAL_MODULE_SCENARIO" if is_original
                else "PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO"),
                "all27 original Module and43 Linear/Generator cases")
            if not is_original:
                for error in row["errors"]:
                    allowed=tuple(spec["linear_native_refusals"].get(row["id"],(5,6)))
                    refusal_bindings.append(bind_expected_native_error(C,error,owners,allowed))
        G=report["complete_original_linear_regression"]
        C.need(len(refusal_bindings)==6 and generator_bindings and G["backend"]=="native"
            and G["native_source"]==expected_source and len(G["complete_cases"])==70
            and [x["complete_result"] for x in G["complete_cases"]]==report["cases"]
            and G["complete_durable_case_receipts"]==report["case_outputs"],
            "complete original Linear adapter, all six native refusals and Generator bytes")
    elif population=="training":
        for row in report["cases"]:
            training.append(bind_training_case(C,row,owners,expected_source,expected_native))
        C.need(len(training)==5,"all five complete new same-Owner training scenarios")
    else:
        P=modules["cumsum_population"];specs=P.cases()
        C.need(len(specs)==30 and report["complete_original_cumsum_census"]==P.validate(specs),
               "unchanged original complete cumsum population")
        main=owners[str((root/"native/owner-0").resolve(strict=True))]
        foreign=owners[str((root/"native/owner-1").resolve(strict=True))]
        last=1
        for source,row in zip(specs,report["cases"]):
            C.need(C.encode(row["spec"])==C.encode(source) and row["first_frame"]==last,
                   "whole original specification and contiguous complete case intervals")
            cumulative.append(bind_cumsum_case(C,row,main["rows"],owners,main["root"],O))
            last=row["last_frame"]
        extra=bind_cumsum_controls(C,report,main,foreign,last)
        opcounts={}
        for frame in main["rows"]:
            for cmd in frame["commands"]:
                opcounts[cmd[0]]=opcounts.get(cmd[0],0)+1
        C.need(sum(x["actual_cumsum_calls"] for x in cumulative)==32
            and sum(x["actual_backward_calls"] for x in cumulative)==87
            and opcounts.get(193)==33 and opcounts.get(57)==87
            and not any(cmd[0]==193 for frame in foreign["rows"] for cmd in frame["commands"]),
            "whole original cumulative, backward and separate foreign-Owner control census")
    for path,fact in report["complete_inputs_after"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,"all native worker physical inputs remain unchanged")
    return report,dict(population=population,cases=len(report["cases"]),
        complete_snapshot_bindings=bindings,complete_Generator_bindings=generator_bindings,
        complete_expected_refusal_bindings=refusal_bindings,complete_state_read_purity=purity,
        complete_training_bindings=training,complete_cumsum_bindings=cumulative,
        complete_cumsum_controls=extra if population=="cumsum" else None,
        complete_Owner_frame_counts={key:len(value["rows"]) for key,value in owners.items()},
        actual_Original_Owners=len(owners),full_training_qualification=False,
        old_image_qualification_transferred=False)


def read_reference(C,inputs,spec,root,modules,population):
    root=Path(root).resolve(strict=True)
    report=C.decode(inputs.read(root/"report.json"))
    O=modules["observer"]
    C.need(report["schema"]=="heptatorch.training-unified.actual-observations.v1"
        and report["status"]=="PASS_COMPLETE_UNIFIED_"+population.upper()+"_FIXED_REFERENCE"
        and report["population"]==population and report["backend"]=="reference" and report["side"]=="a"
        and report["actual_source_profile"]==spec["runtime_source_profile"]
        and report["actual_native_executed"] is False and report["actual_Torch_executed"] is True
        and report["complete_Owner_journals"]==[]
        and report["old_image_qualification_transferred"] is False,
        "complete independent fixed-reference worker and no native Owner")
    saved_cases(C,inputs,spec,root,report,population,O,modules)
    C.need(report["complete_population_observation"]["actual_native"] is False
        and report["complete_population_observation"]["actual_Torch"] is True
        and report["oracle_provenance"]["status"]=="PASS"
        and len(report["oracle_provenance"]["checks"])==11
        and all(type(x) is bool and x for x in report["oracle_provenance"]["checks"].values()),
        "all original actual reference provenance conditions")
    sources=report["complete_original_Torch_optimizer_sources"]
    C.need(len(sources)==len(spec["pinned_Torch_source_files"])==4,
           "all four complete fixed Torch optimizer source files")
    for actual,pin in zip(sources,spec["pinned_Torch_source_files"]):
        C.need(actual["source_tag"]==spec["pinned_Torch_source_tag"]=="v2.15.0"
            and actual["original_repository"]=="pytorch/pytorch"
            and actual["original_path"]==pin["path"]
            and actual["whole_identity"]==dict(bytes=pin["bytes"],sha256=pin["sha256"])
            and C.identity(actual["complete_source_utf8"].encode("utf-8"))==actual["whole_identity"],
            "whole imported official optimizer source equals the exact fixed original bytes")
    if population in ("optimizer","linear","training"):
        original_names=modules["module_cases"].CASE_NAMES
        for row in report["cases"]:
            expected_status=("PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO" if population=="optimizer"
                else "PASS_FINITE_ACTUAL_SHARED_TRAINING_SCENARIO" if population=="training"
                else "PASS_FINITE_ACTUAL_MODULE_SCENARIO" if row["id"] in original_names
                else "PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO")
            C.need(row["backend"]=="pinned-Torch" and row["status"]==expected_status
                and type(row["assertions"]) is list and row["assertions"]
                and all(item["passed"] is True for item in row["assertions"]),
                "every original reference scenario and all of its actual assertions passed")
    if population=="training":
        for row in report["cases"]:
            policy=row["default_dtype_policy"]
            C.need(row["status"]=="PASS_FINITE_ACTUAL_SHARED_TRAINING_SCENARIO"
                and all(x["passed"] is True for x in row["assertions"])
                and row["complete_warnings"]==[] and row["native_only"]=={}
                and set(policy)=={"required","before","configured","restored","native_windows","restoration_failure"}
                and policy["required"]==policy["configured"]=="float32"
                and policy["before"] in ("float32","float64") and policy["restored"]==policy["before"]
                and policy["native_windows"]=={} and policy["restoration_failure"] is None
                and row["facts"]["scalar_default_policy"]==
                    dict(required="float32",configured="float32",restored_to_before=True),
                "each actual Torch case records exact F32 default and restores its own original default")
    elif population=="cumsum":
        specs=modules["cumsum_population"].cases()
        C.need(report["complete_original_cumsum_census"]==modules["cumsum_population"].validate(specs),
               "whole original reference cumsum census")
        for row,expected in zip(report["cases"],specs):
            C.need(row["status"]=="OBSERVED" and C.encode(row["spec"])==C.encode(expected)
                and row["first_frame"] is None and row["last_frame"] is None
                and row["complete_snapshots"]==[]
                and row["complete_observed"]["status"]=="PASS_OBSERVED_COMPLETE_CUMSUM_AD_ACTIONS"
                and row["complete_observed"]["warnings"]==[] and row["complete_observed"]["cleanup_errors"]==[],
                "reference retains the complete unchanged cumsum program without native frames")
    for path,fact in report["complete_inputs_after"].items():
        C.need(C.whole(path,fact["identity"])[1]==fact,"all reference worker physical inputs remain unchanged")
    return report


def compare_population(C,population,native,reference,modules):
    expected=modules["observer"].names(population,modules)
    C.need(native["population"]==reference["population"]==population
        and [row["id"] for row in native["cases"]]==expected
        and [row["id"] for row in reference["cases"]]==expected
        and len(native["cases"])==len(reference["cases"])==len(expected),
        "complete source-owned comparison population and exact order")
    if population=="linear":
        return modules["linear_regression"].compare_observations(
            native["complete_original_linear_regression"],
            reference["complete_original_linear_regression"],
            modules["module_cases"],modules["linear_cases"])
    complete=[]
    for a,b in zip(native["cases"],reference["cases"]):
        if population=="cumsum":
            C.need(C.encode(a["spec"])==C.encode(b["spec"]),
                   "both complete cumulative observations use the exact original inputs")
            left,right=a["complete_observed"],b["complete_observed"]
        else:
            Q=modules[population+"_cases"]
            left,right=Q.comparison_view(a),Q.comparison_view(b)
        C.need(C.encode(left)==C.encode(right),
               "complete exact native and original Torch comparison "+population+"/"+a["id"])
        complete.append(dict(case=a["id"],complete_native=a,complete_reference=b,
            complete_compared_view=left,exact=True))
    C.need(len(complete)==len(expected),"no omitted or duplicate native/reference comparison")
    return complete


