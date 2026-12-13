#!/usr/bin/env python3
"""Complete immutable evidence I/O for the independent I64 multi-axis pure reader.

This module launches no process and imports no Torch. The actual capture-schema
adapter is a separate reader; these primitives never confer native qualification.
"""
import hashlib,json,os,stat,struct,zlib
from pathlib import Path
FILES={}

def need(value,message):
    if not value: raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def read(path,expected=None):
    p=Path(path).absolute()
    need(not p.is_symlink(),"symlink refused: "+str(p))
    descriptor=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link evidence: "+str(p))
        parts=[]
        while True:
            block=os.read(descriptor,1<<20)
            if not block:break
            parts.append(block)
        after=os.fstat(descriptor)
    finally:os.close(descriptor)
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
         ==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable complete file read")
    raw=b"".join(parts)
    need(len(raw)==before.st_size and (expected is None or sha(raw)==expected),"complete bytes/SHA: "+str(p))
    record=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode))
    need(str(p) not in FILES or FILES[str(p)]==record,"evidence changed during replay")
    FILES[str(p)]=record
    return raw

def jsonfile(path,expected=None):return json.loads(read(path,expected))

def jsonlines(path):
    raw=read(path)
    need(raw.endswith(b"\n") and b"\n\n" not in raw,"complete nonempty JSONL")
    return [json.loads(line) for line in raw.splitlines()]

def inside(root,value):
    p=Path(value)
    need(not p.is_absolute() and p.parts and all(x not in ("..","") for x in p.parts),"relative evidence path")
    full=root/p
    need(full.resolve()==full.absolute(),"no symlink component in evidence path")
    return full

def frames(raw,tag):
    rows=[];offset=0
    while offset<len(raw):
        need(len(raw)-offset>=16 and raw[offset:offset+8]==tag,"exact native envelope header")
        size=struct.unpack_from("<Q",raw,offset+8)[0];offset+=16
        need(size<=67108864 and size<=len(raw)-offset,"complete bounded native envelope")
        rows.append(raw[offset:offset+size]);offset+=size
    need(offset==len(raw),"both envelope streams consumed through exact EOF")
    return rows


def file_census(root):
    root=Path(root).absolute()
    need(root.resolve(strict=True)==root and root.is_dir(),"ordinary absolute evidence root")
    result=set()
    for p in root.rglob("*"):
        info=p.lstat()
        need(not stat.S_ISLNK(info.st_mode),"no evidence symlink")
        if stat.S_ISREG(info.st_mode):
            need(info.st_nlink==1,"single-link evidence member")
            result.add(str(p.relative_to(root)))
        else:need(stat.S_ISDIR(info.st_mode),"no special evidence member")
    return result

def decode_gzip(path,raw_bytes,raw_sha256,compressed_bytes,compressed_sha256,maximum_bytes):
    need(type(raw_bytes)is int and type(compressed_bytes)is int and type(maximum_bytes)is int
         and 0<=raw_bytes<=maximum_bytes and compressed_bytes>=0,"exact bounded gzip extents")
    packed=read(path,compressed_sha256)
    need(len(packed)==compressed_bytes,"entire compressed Owner bytes")
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
    raw=decoder.decompress(packed,raw_bytes+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and len(raw)==raw_bytes and sha(raw)==raw_sha256,
         "one complete gzip member, full CRC/extent/SHA, no trailing or concatenated stream")
    return raw

def unpack_raw_tool(result):
    # Text is the unmodified H MCP JSON body; parse it only in Python, whose
    # arbitrary-precision ints preserve request_fingerprint uint64 exactly.
    if type(result)is str:
        value=json.loads(result)
    else:
        need(type(result)is dict and result.get("isError",False)is False,
             "successful original raw tool envelope")
        content=result.get("content")
        need(type(content)is list and len(content)==1 and type(content[0])is dict
             and content[0].get("type")=="text" and type(content[0].get("text"))is str,
             "single complete original tool text, not rounded structured copy")
        value=json.loads(content[0]["text"])
    need(type(value)is dict,"original tool JSON object")
    return value

def complete_h_authority(status_result,output_results,expected_job_id):
    state=unpack_raw_tool(status_result)
    need(state["job_id"]==expected_job_id and state["state"]=="succeeded"
         and type(state["exit_code"])is int and state["exit_code"]==0
         and state["output_complete"]is state["output_durable"]is state["terminal_publication_confirmed"]is True
         and state["timed_out"]is state["cancelled"]is False,"actual successful durable H terminal")
    need(type(output_results)is list and output_results,"complete original output page population")
    sizes={}
    for channel in("stdout","stderr"):
        counts=state["log_bytes"][channel]
        need(set(counts)=={"seen","stored"}and type(counts["seen"])is type(counts["stored"])is int
             and counts["seen"]==counts["stored"]and counts["stored"]>=0
             and state["log_synced"][channel]is True and state["log_truncated"][channel]is False
             and state["log_errors"][channel]is None,"complete fixed durable terminal stream sizes")
        sizes[channel]=counts["stored"]
    positions={"stdout":0,"stderr":0};parts={"stdout":[],"stderr":[]};final={}
    for index,original in enumerate(output_results):
        need(index==0 or any(positions[ch]<sizes[ch]for ch in positions),"no extra page after both streams reached EOF")
        page=unpack_raw_tool(original)
        need(page["job_id"]==expected_job_id,"every output page belongs to the actual job")
        progress=0
        for channel in positions:
            row=page[channel];raw=bytes.fromhex(row["bytes_hex"])
            need(type(row["offset"])is type(row["next_offset"])is type(row["size"])is int
                 and row["offset"]==positions[channel]and row["size"]==sizes[channel]
                 and row["next_offset"]==positions[channel]+len(raw)
                 and 0<=row["offset"]<=row["next_offset"]<=row["size"]
                 and row["text"].encode("utf-8")==raw and type(row["eof"])is bool
                 and row["eof"]is(row["next_offset"]==row["size"]),
                 "full original stream size, exact byte range/text, and contiguous pagination")
            positions[channel]=row["next_offset"];parts[channel].append(raw);final[channel]=row;progress+=len(raw)
        need(progress>0 or(index==0 and all(value==0 for value in sizes.values())),
             "every retained output page advances at least one nonempty stream")
    result={}
    for channel in positions:
        need(positions[channel]==sizes[channel]and final[channel]["eof"]is True
             and state["log_bytes"][channel]==dict(seen=positions[channel],stored=positions[channel]),
             "entire durable stdout/stderr seen and stored through EOF")
        result[channel]=b"".join(parts[channel])
    return state,result

def iter_jsonlines(path,expected_sha256,expected_bytes=None,maximum_line_bytes=8<<20):
    p=Path(path).absolute()
    need(type(maximum_line_bytes)is int and maximum_line_bytes>0 and not p.is_symlink(),
         "bounded complete JSONL reader")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    before=os.fstat(fd)
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link JSONL")
    digest=hashlib.sha256();count=0
    with os.fdopen(fd,"rb")as stream:
        while True:
            line=stream.readline(maximum_line_bytes+1)
            if not line:break
            need(len(line)<=maximum_line_bytes and line.endswith(b"\n") and line!=b"\n",
                 "one complete nonempty bounded JSONL record")
            digest.update(line);count+=len(line)
            yield json.loads(line)
        after=os.fstat(stream.fileno())
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
    need(fields(before)==fields(after) and count==before.st_size
         and(expected_bytes is None or count==expected_bytes)
         and digest.hexdigest()==expected_sha256,"complete stable JSONL bytes and full SHA")
    row=dict(bytes=count,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode))
    need(str(p)not in FILES or FILES[str(p)]==row,"JSONL evidence unchanged during replay")
    FILES[str(p)]=row

def file_digest(path,expected=None):
    p=Path(path).absolute()
    need(not p.is_symlink(),"no linked large evidence file")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link whole file")
        h=hashlib.sha256();length=0
        while True:
            data=os.read(fd,1<<20)
            if not data:break
            h.update(data);length+=len(data)
        after=os.fstat(fd)
    finally:os.close(fd)
    ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(ident(before)==ident(after) and length==before.st_size,"complete stable file digest")
    row=dict(bytes=length,sha256=h.hexdigest(),mode=stat.S_IMODE(before.st_mode))
    need(expected is None or row["sha256"]==expected,"whole file expected SHA")
    need(str(p)not in FILES or FILES[str(p)]==row,"all observed file identities stable")
    FILES[str(p)]=row
    return row

def iter_jsonline_records(path,expected_sha256,expected_bytes):
    p=Path(path).absolute();need(not p.is_symlink(),"ordinary complete record stream")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as stream:
        before=os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single-link record stream")
        h=hashlib.sha256();size=0
        while True:
            line=stream.readline((8<<20)+1)
            if not line:break
            need(len(line)<=8<<20 and line.endswith(b"\n") and line!=b"\n","one complete bounded record")
            h.update(line);size+=len(line)
            yield line,json.loads(line)
        after=os.fstat(stream.fileno())
    ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(ident(before)==ident(after) and size==before.st_size==expected_bytes
         and h.hexdigest()==expected_sha256,"complete record population, bytes and SHA")
    row=dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(before.st_mode))
    need(str(p)not in FILES or FILES[str(p)]==row,"record stream unchanged")
    FILES[str(p)]=row

def canonical(value):
    return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()

def json_roundtrip(value):
    return json.loads(json.dumps(value,sort_keys=True,allow_nan=False))

def validate_file_record(row):
    need(type(row)is dict and set(row)=={"bytes","sha256","mode","physical_metadata"},"whole original file record schema")
    need(type(row["bytes"])is int and row["bytes"]>=0 and type(row["mode"])is int
         and 0<=row["mode"]<=0o7777,"file extent and mode")
    need(type(row["sha256"])is str and len(row["sha256"])==64
         and all(c in "0123456789abcdef"for c in row["sha256"]),"file SHA256 schema")
    m=row["physical_metadata"]
    need(type(m)is list and len(m)==7 and all(type(x)is int for x in m)
         and m[2]==row["bytes"] and stat.S_ISREG(m[3]) and stat.S_IMODE(m[3])==row["mode"]
         and m[6]==1,"complete recorded physical file metadata")

def compare_file_record(actual,record):
    validate_file_record(record)
    need(actual=={k:record[k]for k in("bytes","sha256","mode")},"whole evidence bytes, SHA and mode")

def verify_native_request(request,record_directory,producer,contract_sha256,native_sha256):
    need(type(request)is dict and request.get("host")=="ai395" and request.get("timeout_seconds")==7200
         and request.get("executable")==str(producer.parents[3]/"native-activation-oracle-v1/python-base/bin/python3.12")
         and request.get("cwd")==str(producer.parents[2])
         and request.get("env")=={} and request.get("cpu_quota_percent")==100
         and request.get("memory_max_bytes")==8589934592,"original native executable/outer budget/environment")
    expected_args=["-I","-S","-B",str(producer/"qualify.py"),"--expected-contract-sha256",contract_sha256,
                   "--expected-native-sha256",native_sha256,"--output",str(record_directory)]
    need(request.get("args")==expected_args,"exact native qualification argv and record destination")
    return True

def verify_actual_launch(launch_raw,expected_job_id,request):
    launch=unpack_raw_tool(launch_raw);job=launch["job"]
    need(type(job)is dict and job["id"]==expected_job_id and job["host"]==request["host"]
         and job["launch_state"]=="launched" and job["launch_error"]is None
         and job["executable"]==request["executable"] and job["args"]==request["args"]
         and job["cwd"]==request["cwd"] and job["env_keys"]==sorted(request["env"])
         and job["execution_mode"]=="operator","actual nested H launch identity and complete execution argv")
    need(launch["audit_recorded"]is True and launch["local_record_pending"]is False
         and type(launch["reused"])is bool and launch["launch"]["ok"]is True,
         "actual durable successful launcher receipt")
    return dict(job_id=job["id"],request_digest=job["request_digest"],
                request_fingerprint=job["request_fingerprint"])

def verify_finished_native_authority(path,expected_sha256,expected_job_id,record_report,record_directory,producer,contract_sha256,native_sha256):
    value=jsonfile(path,expected_sha256)
    need(type(value)is dict and value.get("schema")in("heptatorch.original-H-authority.v1","heptatorch.argextrema153.native-actual.v1")
         and value.get("job_id")==expected_job_id,"explicit original native authority identity")
    status,streams=complete_h_authority(value["terminal_raw"],value["output_pages_raw"],expected_job_id)
    verify_actual_launch(value["launch_raw"],expected_job_id,value["request"])
    # The request is preserved, never inferred from the successful report.
    verify_native_request(value["request"],record_directory,producer,contract_sha256,native_sha256)
    need(streams["stderr"]==b"" and streams["stdout"].endswith(b"\n"),"complete clean native streams")
    lines=streams["stdout"].splitlines()
    need(lines and json.loads(lines[-1])==record_report,"actual terminal stdout contains this full report")
    return dict(job_id=expected_job_id,authority_sha256=expected_sha256,
                stdout_bytes=len(streams["stdout"]),stdout_sha256=sha(streams["stdout"]),
                stderr_bytes=0,stderr_sha256=sha(b""),exit_code=0,complete_durable_EOF=True)

if __name__=="__main__":
    raise SystemExit("Library only: use the independent pure read_record entry point.")
