#!/usr/bin/env python3
"""Preserve pinned AVX2 Softmax NaN words without changing global arithmetic."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
PARENT="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
PARENT_FUNCTIONS=1235
FUNCTIONS=1241
CHANGED=('softmax_group', 'softmax_forward_group', 'native_softmax_sum_lane', 'native_softmax_sum_avx2')
ADDED=('native_softmax_binary_f32', 'native_softmax_last_profile', 'native_softmax_max_nan', 'native_softmax_exp_nan', 'native_softmax_exp_input', 'native_softmax_normalize_nan')
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value,message):
    if not value:
        raise ValueError(message)

def read(path,pin=None):
    path=Path(path)
    before=path.stat()
    raw=path.read_bytes()
    after=path.stat()
    need(path.is_file() and not path.is_symlink() and before.st_nlink==1,
         "one regular complete source input")
    need((before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         (after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"source unchanged during read")
    need(pin is None or sha(raw)==pin,"full input identity: "+str(path))
    return raw

def bodies(raw):
    entries=list(re.finditer(rb"(?ms)^fn ([A-Za-z_][A-Za-z_0-9]*)\(.*?^end\n",raw))
    need(entries and raw[:entries[0].start()]==ENVELOPE,"complete source envelope")
    result={}
    for i,m in enumerate(entries):
        name=m[1].decode()
        gap=raw[m.end():entries[i+1].start() if i+1<len(entries) else len(raw)]
        need(name not in result and not gap.strip(b"\n"),"unique function with newline-only separation")
        result[name]=m[0]
    need(len(entries)==len(re.findall(rb"(?m)^fn ",raw)),"every function parsed completely")
    return result

def contract():
    value=json.loads(read(HERE/"source-contract.json"))
    need(value["schema"]=="heptatorch.softmax-last-axis-avx2-nan.source.v1"
         and value["parent_source_sha256"]==PARENT
         and value["parent_functions"]==PARENT_FUNCTIONS
         and value["functions"]==FUNCTIONS
         and value["changed_functions"]==list(CHANGED)
         and value["added_functions"]==list(ADDED),"complete declared source domain")
    for role,pin in value["source_files"].items():
        need(".." not in Path(role).parts and not Path(role).is_absolute(),"relative source role")
        read(HERE/role,pin)
    return value

def construct(parent):
    c=contract()
    need(sha(parent)==PARENT,"complete frozen 1235 parent")
    old=bodies(parent)
    need(len(old)==PARENT_FUNCTIONS and not (set(old)&set(ADDED)),"fixed parent function domain")
    result=parent
    for name in CHANGED:
        before=read(HERE/"origin"/(name+".hepta"))
        after=read(HERE/(name+".hepta"))
        need(old[name]==before and result.count(before)==1,"entire original function")
        result=result.replace(before,after,1)
    result+=b"".join(read(HERE/(name+".hepta")) for name in ADDED)
    actual=bodies(result)
    need(len(actual)==FUNCTIONS and list(actual)==list(old)+list(ADDED),"entire new function domain")
    need({n for n in old if old[n]!=actual[n]}==set(CHANGED),"only four original bodies changed")
    all_calls=lambda b:set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',b))
    need(all_calls(result)-actual.keys()==all_calls(parent)-old.keys(),"unchanged support-call domain")
    need(sha(result)==c["source_sha256"],"complete declared candidate identity")
    return result

def recover_parent(candidate):
    c=contract()
    need(sha(candidate)==c["source_sha256"],"entire candidate identity")
    suffix=b"".join(read(HERE/(name+".hepta")) for name in ADDED)
    need(candidate.endswith(suffix),"entire six-helper suffix")
    original=candidate[:-len(suffix)]
    for name in reversed(CHANGED):
        after=read(HERE/(name+".hepta"))
        before=read(HERE/"origin"/(name+".hepta"))
        need(original.count(after)==1,"one complete changed body")
        original=original.replace(after,before,1)
    need(sha(original)==PARENT and construct(original)==candidate,"complete parent inverse and reconstruction")
    return original

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    parent=read(a.parent_source,PARENT)
    candidate=construct(parent)
    need(recover_parent(candidate)==parent,"every original source byte recovered")
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(candidate)
    report=dict(status="PASS_COMPLETE_SOURCE_INVERSE_ONLY",parent_source_sha256=PARENT,
                source_sha256=sha(candidate),functions=FUNCTIONS,original_functions_unchanged=1231,
                native_executed=False,full_pytorch_rewrite_complete=False)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__":
    main()
