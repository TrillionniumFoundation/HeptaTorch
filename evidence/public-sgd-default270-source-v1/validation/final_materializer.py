#!/usr/bin/env python3
"""Create a fresh exact 170-source checkout. No product process is invoked."""
import hashlib
import json
import os
from pathlib import Path
import stat
import traceback

BASE = Path("/dev/shm/heptatorch_native_default270_run_v1")
def need(value, why):
    if not value: raise AssertionError(why)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
def identity(st):
    return [st.st_dev, st.st_ino, st.st_size, st.st_mode, st.st_nlink, st.st_mtime_ns, st.st_ctime_ns]
def stable(path):
    need(path.resolve(strict=True)==path, "canonical " + str(path))
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1, "single regular input")
    with path.open("rb") as f:
        need(identity(os.fstat(f.fileno()))==identity(before), "same descriptor")
        raw=f.read()
        need(identity(os.fstat(f.fileno()))==identity(before), "stable descriptor")
    need(identity(path.lstat())==identity(before) and len(raw)==before.st_size, "whole stable pathname")
    return raw, identity(before)
def put(path,raw,mode):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    try:
        os.fchmod(fd,mode)
        at=0
        while at<len(raw):
            n=os.write(fd,raw[at:]); need(n>0,"full write"); at+=n
        os.fsync(fd)
    finally: os.close(fd)
    check,record=stable(path)
    need(check==raw, "complete physical reread")
    return record
payload=json.loads((BASE/"final-three-input.json").read_bytes())
src,dst=Path(payload["source_repository"]),Path(payload["destination_repository"])
result=dict(schema="heptatorch.default270.final-three-materialization-result.v1",status="RUNNING",source=str(src),destination=str(dst),records={},native_executed=False,Torch_executed=False)
try:
    need(len(payload["before_expected"])==len(payload["after_expected"])==170,"entire 170")
    changed={p for p in payload["before_expected"] if payload["before_expected"][p]!=payload["after_expected"][p]}
    need(changed==set(payload["replacements"]) and len(changed)==3,"exact three identities")
    need(src.resolve(strict=True)==src and not os.path.lexists(dst),"fresh independent checkout")
    dst.mkdir()
    for name,wanted in sorted(payload["before_expected"].items()):
        rel=Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical relative role")
        raw,old=stable(src/rel)
        need(pin(raw)==wanted,"entire original source "+name)
        body=payload["replacements"][name]["text"].encode() if name in changed else raw
        need(pin(body)==payload["after_expected"][name],"entire final source "+name)
        out=dst/rel
        out.parent.mkdir(parents=True,exist_ok=True)
        physical=put(out,body,old[3]&0o7777)
        need(stable(src/rel)==(raw,old),"old source unchanged")
        result["records"][name]=dict(before=pin(raw),after=pin(body),source_physical=old,new_physical=physical,changed=name in changed)
    result["status"]="PASS_FINAL_170_SOURCE_MATERIALIZATION"
except BaseException as exc:
    result.update(status="FAIL_FINAL_SOURCE_MATERIALIZATION",error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()))
finally:
    output=BASE/"materialization-result-v3.json"
    raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    put(output,raw,0o600)
    print(json.dumps(dict(status=result["status"],source_count=len(result["records"]),output=str(output),pin=pin(raw),error=result.get("error"),native_executed=False,Torch_executed=False),sort_keys=True))
raise SystemExit(0 if result["status"].startswith("PASS_") else 1)
