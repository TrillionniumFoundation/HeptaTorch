#!/usr/bin/env python3
"""Construct separate complete113 with one RMSprop F32 fixed-MKL square-root call change."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import sys
import time
import types

PARENT_PROFILE = {"bytes":134921,"sha256":"a375e7359eaa3af694ba0c9383d970cfecb887746a300d60d6a365e47a8f3e09"}
PARENT_RUNTIME = {"bytes":15889836,"sha256":"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"}
EXPECTED_COUNTS = {"functions":4543,"blocks":44543,"instructions":210586,"units_planned":64}
FROZEN = {
 "ORIGINAL_ENTRY.py": {
  "bytes": 11422,
  "sha256": "ee404c0bbbaa0725d417dfaf6d7b88f68b42941b814caf5badb3efb80bf2648b"
 },
 "COMPLETE_DENOMINATOR_RELATION.json": {
  "bytes": 2452,
  "sha256": "fdac071dbd8386b9998c7e8bc2511dfb54ab31f1c72449404615819c4bbf6263"
 },
 "COMPONENT_REPORT.json": {
  "bytes": 20481,
  "sha256": "0e6940e7e52be8325c92ee28cdca283e5ba6fe14cabbc5e64835c2811313d2f6"
 }
}
RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT = "source82/tools/current_runtime/source/units/integration3941_partition_r40_v1.hepta"
MANIFEST = "source82/tools/current_runtime/source/manifest.json"

def need(x,m):
    if not x:
        raise ValueError(m)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def js(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def version(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(path,expected):
    path=Path(os.path.abspath(path))
    need(all(not x.is_symlink() for x in (path,*path.parents)),"symlink input")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        before=os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_size==expected["bytes"],"regular fixed input "+str(path))
        parts=[];n=0
        while n<=expected["bytes"]:
            q=os.read(fd,min(65536,expected["bytes"]-n+1))
            if not q: break
            parts.append(q);n+=len(q)
        raw=b"".join(parts);after=os.fstat(fd)
        need(version(before)==version(after)==version(path.lstat()),"input physical version changed")
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"input content changed "+str(path))
        return raw,version(after)
    finally:
        os.close(fd)

def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    observed,v=read(path,pin(raw))
    need(observed==raw,"complete output readback")
    return {**pin(raw),"physical":v}

def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m

def replace_once(raw,before,after):
    need(raw.count(before)==1,"single whole-function source prerequisite")
    out=raw.replace(before,after)
    need(out.count(after)==1 and out.replace(after,before)==raw,"whole-function inverse")
    return out

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("package","frozen","output"):
        ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    started=time.monotonic();cpu0=time.process_time()
    out=Path(os.path.abspath(a.output));parent=Path(os.path.abspath(a.package))
    need(not out.exists() and parent!=out and parent not in out.parents and out not in parent.parents,"fresh separate output")
    out.mkdir(parents=True)
    report={"schema":"heptatorch.rmsprop-f32-mkl-denominator.complete113-source.v1","status":"FAIL",
            "limits":{"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"address_space_bytes":268435456,"nice":19},
            "native_executed":False,"model_executed":False,"Torch_executed":False,
            "runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    controls={};control_versions={}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10))
        resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        import signal
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original15wall")))
        signal.alarm(15)
        need(os.getpriority(os.PRIO_PROCESS,0)>=19,"original nice19 required from bounded launcher")
        for n,p in FROZEN.items():
            controls[n],control_versions[n]=read(a.frozen/n,p)
        entry_raw=controls["ORIGINAL_ENTRY.py"]
        E=module(entry_raw,a.frozen/"ORIGINAL_ENTRY.py","_rmsprop_parent_entry")
        need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact original entry/profile")
        c=E.load(parent)
        report["parent_source_check"]=E.check(c)
        need(len(c["data"])==113 and pin(c["data"][RUNTIME])==PARENT_RUNTIME,"complete fixed parent113")
        relation=E.parse(controls["COMPLETE_DENOMINATOR_RELATION.json"])
        observed=E.parse(controls["COMPONENT_REPORT.json"])
        need(observed["status"]=="PASS_ALL34_SIX_INTERMEDIATES_EXACT_FIXED_TORCH"
             and observed["all34_and204_bits_equal"] is True,"fixed complete candidate source component")
        need(relation["parent_runtime"]==PARENT_RUNTIME and relation["name"]=="rmsprop_math_denominator","exact single function role")
        before=relation["before"].encode();after=relation["after"].encode()
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"original public ABI unchanged")
        for side,body in (("before",before),("after",after)):
            need(pin(body)=={k:relation[side+"_pin"][k]for k in ("bytes","sha256")},"complete function body pin")
        need(before.replace(b'{"function":"sqrtf"}',b'{"function":"adam_f32_sqrt_exha_r46_v1"}')==after,"one call substitution only")
        runtime=replace_once(c["data"][RUNTIME],before,after)
        need(pin(runtime)=={k:observed["whole_source_binding"]["candidate"][k]for k in ("bytes","sha256")},"fixed complete model candidate source")
        unit=replace_once(c["data"][UNIT],before,after)
        original_headers=re.findall(rb"^fn [^\n]+",c["data"][UNIT],re.M)
        need(re.findall(rb"^fn [^\n]+",unit,re.M)==original_headers,"all full original unit signatures and imports")
        need(re.findall(rb"^exports\([^\n]+",unit,re.M)==re.findall(rb"^exports\([^\n]+",c["data"][UNIT],re.M),"original exports")
        need(re.search(rb"^fn adam_f32_sqrt_exha_r46_v1\([^\n]+ entry\(",unit,re.M) is not None,"same-unit existing complete provider")
        counts={"functions":len(re.findall(rb"^fn ",runtime,re.M)),
                "blocks":len(re.findall(rb"^block ",runtime,re.M)),
                "instructions":runtime.count(b" = "),"units_planned":64}
        need(counts==EXPECTED_COUNTS,"complete new counts")
        manifest=E.parse(c["data"][MANIFEST])
        manifest["name"]="current4543-rmsprop-f32-mkl-denominator-v1"
        manifest["runtime"].update({k:counts[k] for k in ("functions","blocks","instructions")})
        manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
        matched=0
        for item in manifest["units"]:
            if item["path"]=="units/integration3941_partition_r40_v1.hepta":
                item["sha256"]=pin(unit)["sha256"];matched+=1
        need(matched==1 and "expected_native_sha256" not in manifest,"single exact original unit mapping")
        profile=copy.deepcopy(c["profile"])
        profile["name"]=manifest["name"]
        profile["source_counts"]=counts
        profile["source_derivation"]={
            "schema":"heptatorch.rmsprop-f32-fixed-MKL-denominator-source.v1",
            "parent_profile":PARENT_PROFILE,"parent_runtime":PARENT_RUNTIME,
            "parent_source_derivation":c["profile"]["source_derivation"],
            "complete_function_relation":pin(controls["COMPLETE_DENOMINATOR_RELATION.json"]),
            "complete_observed_component":pin(controls["COMPONENT_REPORT.json"]),
            "generator":pin(Path(__file__).read_bytes()),
            "changed_original_functions":["rmsprop_math_denominator"],"new_functions":[],
            "parameter_dtype":"F32","rank_range":[0,64],"scalar_step_dtype":"F32",
            "original14_limits_unchanged":True,"all_other4542_functions_unchanged":True,
            "global_sqrtf_unchanged":True,"existing_Adam_sqrt_provider_unchanged":True,
            "whole_Owner_qualification":False,"native_qualification_inherited":False
        }
        replacement={RUNTIME:runtime,UNIT:unit,MANIFEST:js(manifest)}
        for name,raw in replacement.items(): profile["files"][name]=pin(raw)
        replacement["PROFILE.json"]=js(profile)
        target=out/"package"
        copied={}
        for name,raw in sorted(c["data"].items()):
            copied[name]=put(target/name,replacement.get(name,raw))
        need(len(copied)==113,"complete new physical113")
        old_line=("EXPECTED_PROFILE = "+json.dumps(PARENT_PROFILE,separators=(",",":"))+"\n").encode()
        new_pin=pin(replacement["PROFILE.json"])
        new_line=("EXPECTED_PROFILE = "+json.dumps(new_pin,separators=(",",":"))+"\n").encode()
        new_entry=replace_once(entry_raw,old_line,new_line)
        entry_output=put(out/"ENTRY.py",new_entry)
        N=module(new_entry,out/"ENTRY.py","_rmsprop_candidate_entry")
        nc=N.load(target)
        report["candidate_source_check"]=N.check(nc)
        need(nc["profile"]["original14_limits"]==c["profile"]["original14_limits"],"all14 caps exact")
        unchanged=[n for n in c["data"] if n not in replacement]
        need(len(unchanged)==109 and all(nc["data"][n]==c["data"][n] for n in unchanged),"other109 complete bodies unchanged")
        need(all(nc["data"][n]==raw for n,raw in replacement.items()),"all4 propagated exact outputs")
        E.recheck(c);N.recheck(nc)
        for n,p in FROZEN.items():
            raw,v=read(a.frozen/n,p)
            need(raw==controls[n] and v==control_versions[n],"control final physical read")
        full_relation={
            "schema":"heptatorch.rmsprop-f32-mkl-denominator.complete113-inverses.v1",
            "functions":relation,"unit_before":c["data"][UNIT].decode(),"unit_after":unit.decode(),
            "runtime_before":PARENT_RUNTIME,"runtime_after":pin(runtime),
            "runtime_inverse":{"replace_whole_after_with_before":"rmsprop_math_denominator","observed_whole_bytes_equal":True},
            "manifest_before":c["data"][MANIFEST].decode(),"manifest_after":replacement[MANIFEST].decode(),
            "profile_before":c["data"]["PROFILE.json"].decode(),"profile_after":replacement["PROFILE.json"].decode(),
            "entry_before":entry_raw.decode(),"entry_after":new_entry.decode(),
            "all_original4543_ABI_headers_unchanged":True,"all_other4542_functions_unchanged":True,
            "original_body_changes":1,"new_complete_bodies":0,"unchanged_package_members":unchanged,
            "new_profile":new_pin,"original14_limits":profile["original14_limits"]
        }
        relation_output=put(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",js(full_relation))
        cpu=time.process_time()-cpu0;wall=time.monotonic()-started
        need(cpu<=10 and wall<=15,"original source preparation CPU/wall bound")
        report.update(status="PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY",
            runtime=pin(runtime),unit=pin(unit),profile=new_pin,source_counts=counts,
            output_entry=entry_output,complete_relation=relation_output,
            parent_input_versions=c["versions"],candidate_input_versions=nc["versions"],
            all113_original_and_candidate_final_reads=True,unchanged_files=109,
            control_versions=control_versions,observed_CPU_seconds=cpu,observed_wall_seconds=wall,
            original14_limits=profile["original14_limits"],all_qualified_runtime_counts_unchanged=True)
        signal.alarm(0)
    except BaseException as ex:
        report.update(error_type=type(ex).__name__,error=str(ex),
            observed_CPU_seconds=time.process_time()-cpu0,observed_wall_seconds=time.monotonic()-started)
        raise
    finally:
        put(out/"REPORT.json",js(report))
        print(json.dumps({"status":report["status"],"output":str(out),"report":pin(js(report))},sort_keys=True))

if __name__=="__main__":
    main()
