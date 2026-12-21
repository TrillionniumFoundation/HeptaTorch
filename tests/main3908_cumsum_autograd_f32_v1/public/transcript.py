"""Pure whole-frame/metadata/Owner readback; never create a Runtime or execute a child."""
from pathlib import Path
import struct
import common as C

def outer(raw,magic):
    at=0;rows=[]
    while at<len(raw):
        C.need(at+16<=len(raw),"complete Owner frame header")
        got,size=struct.unpack_from("<8sQ",raw,at);at+=16
        C.need(got==magic and 32<=size<=1<<20 and at+size<=len(raw),"original Owner protocol/cap")
        rows.append(raw[at:at+size]);at+=size
    C.need(at==len(raw),"entire Owner stream through EOF")
    return rows

def commands(raw):
    C.need(len(raw)>=32,"complete original request")
    magic,count,size,reserved=struct.unpack_from("<8s3Q",raw)
    C.need(magic==b"HTORCH03" and size==len(raw) and reserved==0
           and 32+64*count<=len(raw),"complete original request header")
    return [struct.unpack_from("<8Q",raw,32+64*i) for i in range(count)]

def responses(raw):
    C.need(len(raw)>=32,"complete original response")
    magic,version,count,status=struct.unpack_from("<8s3Q",raw);at=32;rows=[]
    C.need(magic==b"HTORSP03" and version==3,"original response version")
    if status:
        C.need(count==0 and len(raw)==32,"refused frame publishes no record");return status,rows
    for _ in range(count):
        C.need(at+32<=len(raw),"complete response record")
        op,error,value,size=struct.unpack_from("<4Q",raw,at);at+=32
        C.need(error==0 and at+size<=len(raw),"complete record payload")
        rows.append(dict(opcode=op,value=value,payload=raw[at:at+size]));at+=size
    C.need(at==len(raw),"no unaccounted response tail")
    return 0,rows

def metadata(payload):
    C.need(len(payload)==128,"all sixteen original public13 words")
    w=struct.unpack("<16Q",payload);rank=w[0]
    C.need(rank<=4 and w[2] in (0,1) and w[14]%4==w[15]%4==0
           and w[11]>>32 and w[12]>>32
           and (w[11]>>24)&255==2 and (w[12]>>24)&255==3,
           "complete original rank/F32/Storage/Version metadata")
    shape=list(w[3:3+rank]);strides=list(w[7:7+rank]);count=1
    for size in shape:count*=size
    C.need(count==w[1],"entire shape/count")
    return dict(dtype_code=0,dtype_provenance="source-owned F32 operation domain",
        shape=shape,strides=strides,numel=count,storage_offset=w[14]//4,
        storage_numel=w[15]//4,storage=w[11],version_handle=w[12],version=w[13],
        requires_grad=w[2],native_query_opcode=13,native_query=payload.hex())

def dtype_lifetime(env,directory,pid):
    raw=env["inputs"].bind(directory/"dtype.public-loader.json");ad=C.decode(raw)
    C.need(ad["schema"]=="heptatorch.public.dtype-load.v1"
           and ad["status"]=="LOADED_SOURCE_OWNED_NATIVE_DTYPE_PROFILE"
           and ad["profile"]=="public_dtype_object_v1"
           and ad["process"]["pid"]==pid and ad["actual_native_library_loaded"] is True
           and ad["original_bridge_unchanged"] is True and ad["caller_hashes_accepted"] is False,
           "actual original dtype namespace in this same worker process")
    for fact in ad["complete_inputs"]:
        got=env["G"].read(Path(fact["path"]),fact["identity"])[1]
        C.need(C.canonical(got)==C.canonical(fact),"all original dtype source/library physical fields")
        env["inputs"].bind(Path(fact["path"]),fact["identity"])
    close=C.decode(env["inputs"].bind(directory/"dtype/native-close.json"))
    args=env["inputs"].bind(directory/"dtype/native-calls.raw")
    objects=env["inputs"].bind(directory/"dtype/object-calls.raw")
    C.need(close["schema"]=="heptatorch.public-dtype-object.native-lifetime.v1"
           and close["status"]=="CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE"
           and close["actual_dlopen_calls"]==close["actual_dlclose_calls"]==1
           and close["actual_dlsym_export_calls"]==7
           and close["library_sha256"]==ad["binary_roles"]["library"]["identity"]["sha256"]
           and close["library"]==ad["binary_roles"]["library"]["path"]
           and close["argument_trace"]==str(directory/"dtype/native-calls.raw")
           and close["object_trace"]==str(directory/"dtype/object-calls.raw")
           and len(args)==88*close["actual_native_calls"]
           and len(objects)==56*close["actual_object_native_calls"],
           "entire original native dtype traces and actual dlclose")
    counts=[0]*5
    for i in range(len(args)//88):
        row=struct.unpack_from("<11Q",args,88*i)
        C.need(row[1]==i and 0<=row[2]<5,"all ordered original argument trace rows")
        counts[row[2]]+=1
    C.need(close["by_export"]==dict(zip(("heptatorch_can_cast","heptatorch_promote_types",
        "heptatorch_dtype_bind","heptatorch_dtype_keyword","heptatorch_dtype_finish"),counts)),
        "complete argument counter join")
    counts=[0,0]
    for i in range(len(objects)//56):
        row=struct.unpack_from("<7Q",objects,56*i)
        C.need(row[1]==i and row[2] in (0,1),"all ordered original object trace rows")
        counts[row[2]]+=1
    C.need(close["object_by_export"]==dict(zip(("heptatorch_dtype_property","heptatorch_dtype_object"),counts)),
           "complete object counter join")
    return dict(admission=C.identity(raw),complete_close=close,
                argument_trace=C.identity(args),object_trace=C.identity(objects))

def read(env,directory,side,bound,worker_pid):
    directory=Path(directory)
    runtime_raw=env["inputs"].bind(directory/"runtime.json");runtime=C.decode(runtime_raw)
    request_raw=env["inputs"].bind(directory/"session/requests.frames.bin")
    response_raw=env["inputs"].bind(directory/"session/responses.frames.bin")
    for raw in (runtime_raw,request_raw,response_raw):
        C.need(len(raw)<=env["config"]["member_raw_limit"],"unchanged complete-file byte cap")
    requests=outer(request_raw,b"HTOWNR01");replies=outer(response_raw,b"HTOWNS01")
    transport=C.decode(env["inputs"].bind(directory/"session/transport.json"))
    journal_pin=env["config"]["installed_original_files"]["heptatorch/_tensor_journal.py"]
    installed_root=Path(env["installed_root"])
    journal=env["G"].module(installed_root/"heptatorch/_tensor_journal.py",
        "cumsum_complete_original_saved_event_log",journal_pin)
    history=journal.read_event_log(directory/"request-events.jsonl",require_terminal=True)
    env["inputs"].bind(directory/"request-events.jsonl",history["identity"])
    events=history["complete_request_events"]
    C.need(runtime["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
           and runtime["profile"]=="main3908-cumsum-autograd-f32-v1"
           and runtime["source"]==C.SOURCE and runtime["native"]==bound["native"]
           and runtime["side"]==side and runtime["public_process"]==worker_pid
           and type(runtime["child_pid"]) is int and runtime["child_pid"]>0
           and runtime["child_pid"]!=worker_pid and runtime["native_exit_code"]==0
           and runtime["closed"] is True and runtime["broken_transport"] is False
           and runtime["errors"]==[] and runtime["pending_release_count"]==0
           and runtime["tracked_public_handles"]==[]
           and runtime["complete_request_events"]==events
           and len(events)==len(requests)==len(replies)==runtime["native_frames"]
           and history["finished"]==history["started"]==len(events)
           and history["open_ordinal"] is None,"all original public Owner requests complete and closed")
    C.need(C.canonical(runtime["complete_original_build_readback"])==
           C.canonical(bound["complete_candidate_admission"]),"same actual source/tool/ELF/stack admission")
    for fact in runtime["complete_source_and_image_inputs"]:
        got=env["G"].read(Path(fact["path"]),fact["identity"])[1]
        C.need(C.canonical(got)==C.canonical(fact),"every original Runtime source/image physical field")
        env["inputs"].bind(Path(fact["path"]),fact["identity"])
    C.need(transport==dict(pid=runtime["child_pid"],frames=len(events),
        executable_sha256=bound["native"]["sha256"],
        rows=[dict(frame=i+1,pid=runtime["child_pid"],response_bytes=len(body),stdin_open=True)
              for i,body in enumerate(replies)],exit_code=0,responses_before_stdin_eof=True),
        "every original response arrived before stdin EOF and exit zero")
    rows=[];known_meta={};pending={};counts={}
    for i,(req,resp,event) in enumerate(zip(requests,replies,events)):
        cmds=commands(req);status,records=responses(resp)
        C.need(status==0 and event["status"]=="SUCCESS"
               and event["ordinal"]==i and event["opcodes"]==[r[0] for r in cmds]
               and event["native_frame"]==i+1 and event["response"]==C.identity(resp)
               and event["native_status"]==status and event["response_records"]==len(records)
               and len(records)==len(cmds)
               and [r["opcode"] for r in records]==[r[0] for r in cmds],
               "every full native frame and terminal public event agrees")
        for cmd,record in zip(cmds,records):
            op=cmd[0];counts[op]=counts.get(op,0)+1
            if op==193:
                C.need(cmd[1:3]==(1,1) and cmd[5:]==(0,0,0) and cmd[3] in known_meta
                       and record["value"] and record["payload"]==b""
                       and record["value"]!=cmd[3],"real public193, explicit tracked semantics and fresh result")
                pending[record["value"]]=known_meta[cmd[3]]
            if op==13:
                C.need(cmd[1]==record["value"],"public13 refers to exact requested handle")
                fact=metadata(record["payload"]);known_meta[cmd[1]]=fact
                if cmd[1] in pending:
                    old=pending.pop(cmd[1])
                    C.need(fact["shape"]==old["shape"] and fact["numel"]==old["numel"]
                           and fact["requires_grad"]==old["requires_grad"]
                           and fact["storage_offset"]==0 and fact["storage_numel"]==fact["numel"]
                           and fact["storage"]!=old["storage"]
                           and fact["version_handle"]!=old["version_handle"],
                           "all cumsum results keep requires_grad and distinct Storage/Version")
        rows.append(dict(commands=cmds,records=records,request=req))
    C.need(not pending,"every cumsum result independently queried before closure")
    return dict(rows=rows,opcode_counts=counts,complete_runtime=runtime,
        proof=dict(runtime=C.identity(runtime_raw),requests=C.identity(request_raw),responses=C.identity(response_raw),
                   complete_history=history,complete_transport=transport,
                   complete_dtype=dtype_lifetime(env,directory,worker_pid)))

def snapshot(row,frames):
    first,last,handle=row["first_frame"],row["last_frame"],row["handle"]
    C.need(type(first) is type(last) is int and 0<=first<last<=len(frames),"whole actual snapshot frame extent")
    metas=[];typed=[];chunks=[]
    for frame in frames[first:last]:
        for cmd,record in zip(frame["commands"],frame["records"]):
            C.need(cmd[0] in (13,96,39) and cmd[1]==handle,"snapshot uses only actual complete public queries")
            if cmd[0]==13:
                C.need(record["value"]==handle,"same actual snapshot handle")
                metas.append(metadata(record["payload"]))
            elif cmd[0]==96:
                C.need(record["value"]==0 and len(record["payload"])==32,"whole typed metadata")
                typed.append(record["payload"])
            else:
                C.need(cmd[3]==record["value"] and len(record["payload"])==4*cmd[3],
                       "all original logical F32 words in each full read")
                chunks.append((cmd[2],cmd[3],record["payload"]))
    C.need(metas and all(C.canonical(m)==C.canonical(row["metadata"]) for m in metas)
           and len(typed)==1 and typed[0].hex()==row["typed_metadata"],"complete repeated metadata and type query")
    meta=metas[0];dtype,width,incarnation,leaf=struct.unpack("<4Q",typed[0])
    C.need(dtype==0 and width==4 and incarnation>0 and leaf in (0,1),"real source-owned F32 leaf metadata")
    at=0;data=b""
    for offset,count,raw in chunks:
        C.need(offset==at and count>0,"all logical ranges consecutive and nonoverlapping")
        at+=count;data+=raw
    C.need(at==meta["numel"],"whole logical array through EOF including empty")
    expected=dict(dtype=0,element_size=4,shape=meta["shape"],strides=meta["strides"],numel=meta["numel"],
        storage_offset=meta["storage_offset"],storage_bytes=4*meta["storage_numel"],version=meta["version"],
        requires_grad=bool(meta["requires_grad"]),is_leaf=bool(leaf),logical_hex=data.hex())
    C.need(C.canonical(row["value"])==C.canonical(expected),"every emitted public observation rederived from all actual raw bytes")
    return expected

def semantic_snapshots(observed,spec):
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

def case(actual,reference,frames):
    spec=actual["spec"];observed=actual["complete_observed"]
    C.need(actual["status"]==reference["status"]=="OBSERVED" and reference["spec"]==spec
           and C.canonical(observed)==C.canonical(reference["complete_observed"]) and observed["warnings"]==[]
           and observed["cleanup_errors"]==[],
           "whole fixed-Torch comparison: every binary32 word including signed zero, all metadata/grad/canonical facts")
    first,last=actual["first_frame"],actual["last_frame"]
    C.need(type(first) is type(last) is int and 0<=first<last<=len(frames),"complete case frame interval")
    snapshots=actual["complete_snapshots"]
    C.need(C.canonical([snapshot(row,frames) for row in snapshots])==
           C.canonical(semantic_snapshots(observed,spec)),
           "all and only full observed logical snapshots")
    C.need(all(first<=r["first_frame"]<r["last_frame"]<=last for r in snapshots),
           "each full snapshot belongs to this case")
    calls=[(cmd,record,frame["request"]) for frame in frames[first:last]
           for cmd,record in zip(frame["commands"],frame["records"])]
    created=[(cmd,record,req) for cmd,record,req in calls if cmd[0]==1]
    C.need(len(created)==2,"exact original source and explicit seed constructors")
    for (cmd,record,req),words,tracked in zip(created,
            (spec["input_words"],spec["seed_words"]),(spec["tracked"],False)):
        C.need(cmd[1]==len(spec["shape"]) and cmd[2]==int(tracked)
               and list(cmd[3:3+cmd[1]])==spec["shape"]
               and all(x==0 for x in cmd[3+cmd[1]:7])
               and cmd[7]==96 and req[cmd[7]:].hex()=="".join(words)
               and record["value"] and record["payload"]==b"",
               "exact full population payload, shape and public requires_grad enter real HIA")
    cumsums=[cmd for cmd,_,_ in calls if cmd[0]==193]
    C.need(len(cumsums)==(2 if spec["mode"] in ("nested","branch") else 1)
           and all(cmd[4]==spec["dim"]&((1<<64)-1) for cmd in cumsums),
           "every actual cumulative operation uses the exact signed axis")
    backward=[cmd for cmd,_,_ in calls if cmd[0]==57]
    C.need(len(backward)==(3 if spec["tracked"] else 0)
           and all(cmd[2]!=0 and cmd[3]==int(i<2) for i,cmd in enumerate(backward)),
           "all actual explicit seeds and retained/final backward flags")
    C.need(sum(cmd[0]==92 for cmd,_,_ in calls)==int(spec["tracked"]),
           "actual original public clear-gradient operation")
    return dict(index=spec["index"],complete_snapshots=len(snapshots),
                actual_cumsum_calls=len(cumsums),actual_backward_calls=len(backward),
                exact_full_reference=True,complete_frames=last-first)
