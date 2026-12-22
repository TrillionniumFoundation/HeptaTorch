#!/usr/bin/env python3
"""Apply the single owned-gradient getter change to the pinned F64/DAG source."""
import argparse, hashlib, json, os, re, stat, sys, types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE_MANIFEST="a2bb4bd269e3169a0a85f394683a6fc44ca4309eebffdef42664affd3158155f"
BASE_RUNTIME="0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581"
BUILDER="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
OLD="21ae48434222d4e34bc4c739122ad13a6c066b2a40f1081b1ae60d772663329c"
NEW="d46815347e5695bcbe33ffae531d24a3071ff37f5f65c4767e8a321d0ef95590"
FUNCTION="ranknmmad3128_previous_gradient_get_public"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def digest(b): return hashlib.sha256(b).hexdigest()
def encode(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    p=Path(p)
    for q in (p,*p.parents):
        if q.is_symlink(): raise ValueError("symlink path: "+str(q))
    s=p.stat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1: raise ValueError("not a single-link regular file: "+str(p))
    return {k:str(getattr(s,k)) for k in FIELDS}
def write_new(p,b):
    p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as f:
        if f.write(b)!=len(b): raise IOError("short write")
        f.flush();os.fsync(f.fileno())
    if p.read_bytes()!=b: raise IOError("output readback mismatch")
def apply(base,output):
    if sys.flags.optimize: raise ValueError("optimized Python is not supported")
    base=Path(base).absolute();output=Path(output).absolute()
    if output.exists() or output.is_symlink(): raise ValueError("output must be absent")
    for q in (output.parent,*output.parent.parents):
        if q.is_symlink(): raise ValueError("symlink output parent")
    if not output.parent.is_dir(): raise ValueError("output parent must exist")
    records={}
    def bind(p,h=None):
        p=Path(p);s=physical(p);b=p.read_bytes()
        if physical(p)!=s: raise ValueError("input changed while read")
        if h is not None and digest(b)!=h: raise ValueError("input digest mismatch: "+str(p))
        if p in records and records[p]!=(s,b): raise ValueError("input changed between reads")
        records[p]=(s,b)
        return b
    bp=base/"tools/current_runtime/build.py"
    br=bind(bp,BUILDER);B=types.ModuleType("owned_gradient_pinned_builder");B.__file__=str(bp)
    exec(compile(br,str(bp),"exec"),B.__dict__)
    assert B.LIMITS==LIMITS and len(B.LIMITS)==14
    inspector=bind(base/"tools/stack_budget/inspect_stack.py",INSPECTOR)
    sr=base/"tools/current_runtime/source";mr=bind(sr/"manifest.json",BASE_MANIFEST)
    manifest=json.loads(mr);runtime,units,summary=B.check_sources(manifest,sr,bind)
    assert digest(runtime)==BASE_RUNTIME and len(units)==34
    assert summary["complete_core_bodies_matched"]==3878
    old=bind(ROOT/"old-function.hepta",OLD);new=bind(ROOT/"new-function.hepta",NEW)
    defs=B.parse_source(runtime)["definitions"]
    assert defs[FUNCTION]==old and runtime.count(old)==1
    parsed_new=B.parse_source(runtime[:runtime.index(b"\n")+1]+new)["definitions"]
    assert list(parsed_new)==[FUNCTION] and parsed_new[FUNCTION]==new
    merged=runtime.replace(old,new,1);after_defs=B.parse_source(merged)["definitions"]
    assert set(after_defs)==set(defs)
    assert [f for f in defs if after_defs[f]!=defs[f]]==[FUNCTION]
    assert merged.replace(new,old,1)==runtime
    next_manifest=json.loads(mr)
    next_manifest["name"]+="-gradient-getter-owned-reference-v1"
    for key,pattern in (("functions",rb"^fn "),("blocks",rb"^block "),("instructions",rb"^  [^\n]* = ")):
        next_manifest["runtime"][key]=len(re.findall(pattern,merged,re.M))
    assert next_manifest["runtime"]["functions"]==3878
    assert next_manifest["runtime"]["blocks"]==39759
    assert next_manifest["runtime"]["instructions"]==177997
    next_manifest["runtime"]["sha256"]=digest(merged)
    files={"tools/current_runtime/build.py":br,"tools/stack_budget/inspect_stack.py":inspector,
           "tools/current_runtime/source/runtime.hepta":merged}
    changed=[];units_before={e["name"]:(e,b,p) for e,b,p in units}
    for entry in next_manifest["units"]:
        oe,raw,p=units_before[entry["name"]]
        if FUNCTION in p["definitions"]:
            assert entry["name"]=="scan3920v1_14" and raw.count(old)==1
            out=raw.replace(old,new,1)
            assert out.replace(new,old,1)==raw
            changed.append(entry["name"]);entry["sha256"]=digest(out)
        else: out=raw
        files["tools/current_runtime/source/"+entry["path"]]=out
    assert changed==["scan3920v1_14"]
    manifest_out=encode(next_manifest);files["tools/current_runtime/source/manifest.json"]=manifest_out
    def memory(p,h=None):
        b=files["tools/current_runtime/source/"+Path(p).relative_to(sr).as_posix()]
        if h is not None: assert digest(b)==h
        return b
    checked,new_units,new_summary=B.check_sources(next_manifest,sr,memory)
    assert checked==merged and new_summary["complete_core_bodies_matched"]==3878
    assert len(new_units)==34 and len(files)==38
    for entry,raw,p in new_units:
        before=units_before[entry["name"]][1]
        recovered=raw.replace(new,old,1) if FUNCTION in p["definitions"] else raw
        assert recovered==before,entry["name"]
    def calls(items):
        return sum(1 for e,b,p in items for body in p["definitions"].values()
                   for c in B.CALL.findall(body) if c.decode() in p["imports"])
    before_calls=calls(units);after_calls=calls(new_units)
    assert before_calls==32626 and after_calls<32768
    for p,(s,b) in records.items():
        assert physical(p)==s and p.read_bytes()==b,str(p)
    output.mkdir(mode=0o700,exist_ok=False)
    for name,b in files.items():write_new(output/name,b)
    for p,(s,b) in records.items():
        assert physical(p)==s and p.read_bytes()==b,str(p)
    report={"schema":"heptatorch.owned-gradient-f64-dag-source.r39.v1","status":"PASS_EXACT_SOURCE_REPLAY_NATIVE_NOT_RUN",
      "base_manifest_sha256":digest(mr),"base_runtime_sha256":digest(runtime),
      "manifest_sha256":digest(manifest_out),"runtime_sha256":digest(merged),
      "functions":3878,"blocks":39759,"instructions":177997,"units":34,
      "changed_function":FUNCTION,"old_function_sha256":digest(old),"new_function_sha256":digest(new),
      "all_other_3877_function_bodies_unchanged":True,"all_34_parent_units_and_runtime_recovered_byte_for_byte":True,
      "changed_units":changed,"all14_limits_unchanged":True,"limits":LIMITS,
      "source_external_calls_before":before_calls,"source_external_calls_after":after_calls,
      "source_call_headroom":32768-after_calls,"complete_input_count":len(records),
      "all_input_current9_and_bytes_unchanged":True,"native_execution":False,"frontend_qualified":False,
      "all17_global_gates":"HOLD","full_rewrite_complete":False,
      "input_evidence":[{"path":str(p),"bytes":len(b),"sha256":digest(b),"physical9":s}for p,(s,b)in sorted(records.items(),key=lambda x:str(x[0]))],
      "output_files":[{"path":p,"bytes":len(b),"sha256":digest(b)}for p,b in sorted(files.items())]}
    write_new(output/"source-replay-report.json",encode(report))
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",required=True,type=Path);p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();r=apply(a.base,a.output)
    print(json.dumps({k:v for k,v in r.items() if k not in ("input_evidence","output_files")},sort_keys=True))
if __name__=="__main__": main()
