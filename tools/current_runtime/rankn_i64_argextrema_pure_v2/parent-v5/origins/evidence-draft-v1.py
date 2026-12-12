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
    if isinstance(result,str):result=json.loads(result)
    need(type(result)is dict and result.get("isError",False)is False,"successful original raw tool envelope")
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
    positions={"stdout":0,"stderr":0};parts={"stdout":[],"stderr":[]};final={}
    for original in output_results:
        page=unpack_raw_tool(original)
        need(page["job_id"]==expected_job_id,"every output page belongs to the actual job")
        for channel in positions:
            row=page[channel];raw=bytes.fromhex(row["bytes_hex"])
            need(type(row["offset"])is type(row["next_offset"])is type(row["size"])is int
                 and row["offset"]==positions[channel] and row["size"]==len(raw)
                 and row["next_offset"]==positions[channel]+len(raw)
                 and row["text"].encode("utf-8")==raw and type(row["eof"])is bool,
                 "full original output byte range, text, and exact pagination")
            positions[channel]=row["next_offset"];parts[channel].append(raw);final[channel]=row
    result={}
    for channel in positions:
        need(state["log_bytes"][channel]==dict(seen=positions[channel],stored=positions[channel])
             and state["log_synced"][channel]is True and state["log_truncated"][channel]is False
             and state["log_errors"][channel]is None and final[channel]["eof"]is True,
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

if __name__=="__main__":
    raise SystemExit("Library only: use the independent pure read_record entry point.")
