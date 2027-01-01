#!/usr/bin/env python3
"""Construct a separate complete113 F32 Adagrad public-state source candidate."""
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

PARENT_PROFILE = {"bytes":140349,"sha256":"d53dc65879f5fa74d082d18713328515264522bf0f235f42487f869e41b89334"}
PARENT_RUNTIME = {"bytes":15889856,"sha256":"de372dbbb3ab0b1cb195887f28742aab4cc7d2abb6d928b070be6505c4090edd"}
EXPECTED_COUNTS = {"functions":4547,"blocks":44589,"instructions":210846,"units_planned":64}
FROZEN = {
  "ORIGINAL_ENTRY.py": {
    "bytes": 11422,
    "sha256": "5a0775e21e04c3848ca927d4fd9fbc0b344a65a3b0d9622221da116567cc9043"
  },
  "COMPLETE_SOURCE_RELATION.json": {
    "bytes": 30773,
    "sha256": "9e11dd19645478210047e9ebb8503fae819e5f0c7ec6a818e7181880b690d824"
  },
  "COMPLETE_UNIT_INPUT.json": {
    "bytes": 526692,
    "sha256": "43a984ee2d825991705f65cc8ff08853759643ca7c7735c86bb73a6453dc32f8"
  },
  "scan3920v1_26.hepta": {
    "bytes": 499523,
    "sha256": "d719feaa54c3cd50e01918d2b1d96c0b09686e27badcc47265ee742419b5ea4b"
  }
}
RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT = "source82/tools/current_runtime/source/units/scan3920v1_26.hepta"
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

def unit_from_recipe(recipe):
    original=recipe["before"].encode()
    out=replace_once(original,recipe["route_before"].encode(),recipe["route_after"].encode())
    names=[re.match(r"fn (\w+)\(",x)[1] for x in recipe["additions"]]
    match=re.search(rb"^exports\(([^)]*)\)\n",out,re.M)
    need(match is not None,"original exports")
    old_exports=match[1].decode().split(",")
    need(all(n not in old_exports for n in names),"new export names")
    exports=("exports("+",".join(old_exports+names)+")\n").encode()
    out=replace_once(out,match[0],exports)
    headers=[]
    for item in recipe["imports"]:
        need(not re.search(rb"^fn "+item["name"].encode()+rb"\(",original,re.M),"new import absent")
        header=re.sub(r" entry\(\w+\)$"," external()",item["header"])
        headers.append((header+"\n").encode())
    imports=b"".join(headers)
    first=re.search(rb"^fn[^\n]* entry\(\w+\)\n",out,re.M)
    need(first is not None,"first original complete definition")
    out=out[:first.start()]+imports+out[first.start():]
    tail="".join(recipe["additions"]).encode()
    need(out.endswith(b"end\n") and tail.endswith(b"end\n"),"canonical HIA top-level LF")
    out+=tail
    inv=out[:-len(tail)]
    need(inv.count(imports)==1,"single complete new-import range")
    inv=inv.replace(imports,b"")
    inv=replace_once(inv,exports,match[0])
    inv=replace_once(inv,recipe["route_after"].encode(),recipe["route_before"].encode())
    need(inv==original,"complete unit inverse")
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
    report={"schema":"heptatorch.adagrad-public-f32.complete113-source.v1","status":"FAIL",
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
        E=module(entry_raw,a.frozen/"ORIGINAL_ENTRY.py","_adagrad_parent_entry")
        need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact original entry/profile")
        c=E.load(parent)
        report["parent_source_check"]=E.check(c)
        need(len(c["data"])==113 and pin(c["data"][RUNTIME])==PARENT_RUNTIME,"complete fixed parent113")
        relation=E.parse(controls["COMPLETE_SOURCE_RELATION.json"])
        recipe=E.parse(controls["COMPLETE_UNIT_INPUT.json"])
        need(relation["parent_runtime"]==PARENT_RUNTIME and len(relation["replacements"])==1 and len(relation["additions"])==4,"exact source recipe scope")
        change=relation["replacements"][0]
        need(change["name"]=="adam_scalar64_previous_owned_optimizer_command","one old route")
        before=change["before"]["source"].encode();after=change["after"]["source"].encode()
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"old public ABI unchanged")
        for side,raw in (("before",before),("after",after)):
            need(pin(raw)=={k:change[side][k] for k in ("bytes","sha256")},"whole route body pin")
        need(recipe["before"].encode()==c["data"][UNIT] and recipe["route_before"].encode()==before and recipe["route_after"].encode()==after,"original unit/route recipe bind")
        additions=[]
        for x in relation["additions"]:
            raw=x["source"].encode()
            need(pin(raw)=={k:x[k] for k in ("bytes","sha256")},"full added body")
            need(not re.search(rb"^fn "+x["name"].encode()+rb"\(",c["data"][RUNTIME],re.M),"new body absent in complete runtime")
            additions.append(raw)
        need(recipe["additions"]==[x["source"] for x in relation["additions"]],"exact new definition order")
        runtime=replace_once(c["data"][RUNTIME],before,after)+b"".join(additions)
        inv=replace_once(runtime[:-sum(map(len,additions))],after,before)
        need(inv==c["data"][RUNTIME],"whole runtime inverse")
        unit=unit_from_recipe(recipe)
        need(unit==controls["scan3920v1_26.hepta"],"independent full unit reconstruction")
        counts={"functions":len(re.findall(rb"^fn ",runtime,re.M)),
                "blocks":len(re.findall(rb"^block ",runtime,re.M)),
                "instructions":runtime.count(b" = "),"units_planned":64}
        need(counts==EXPECTED_COUNTS,"complete new counts")
        manifest=E.parse(c["data"][MANIFEST])
        manifest["name"]="current4547-adagrad-public-f32-v1"
        manifest["runtime"].update({k:counts[k] for k in ("functions","blocks","instructions")})
        manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
        matched=0
        for item in manifest["units"]:
            if item["path"]=="units/scan3920v1_26.hepta":
                item["sha256"]=pin(unit)["sha256"];matched+=1
        need(matched==1 and "expected_native_sha256" not in manifest,"single exact original unit mapping")
        profile=copy.deepcopy(c["profile"])
        profile["name"]=manifest["name"]
        profile["source_counts"]=counts
        profile["source_derivation"]={
            "schema":"heptatorch.adagrad-public-f32.state-bridge-source.v1",
            "parent_profile":PARENT_PROFILE,"parent_runtime":PARENT_RUNTIME,
            "parent_source_derivation":c["profile"]["source_derivation"],
            "complete_function_relation":pin(controls["COMPLETE_SOURCE_RELATION.json"]),
            "complete_unit_recipe":pin(controls["COMPLETE_UNIT_INPUT.json"]),
            "generator":pin(Path(__file__).read_bytes()),
            "changed_original_functions":[change["name"]],
            "new_functions":[x["name"] for x in relation["additions"]],
            "parameter_dtype":"F32","rank_range":[0,64],"scalar_step_dtype":"F32",
            "original14_limits_unchanged":True,"all_existing_arithmetic_unchanged":True,
            "all_Adam_arithmetic_and_state_functions_unchanged":True,"whole_unit25_unchanged":True,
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
        N=module(new_entry,out/"ENTRY.py","_adagrad_candidate_entry")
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
            "schema":"heptatorch.adagrad-public-f32.complete113-inverses.v1",
            "functions":relation,"unit_recipe":recipe,"unit_after":unit.decode(),
            "runtime_before":PARENT_RUNTIME,"runtime_after":pin(runtime),
            "runtime_inverse":{"replace_whole_after_with_before":change["name"],"remove_exact_appended_bodies":[x["name"] for x in relation["additions"]],"observed_whole_bytes_equal":True},
            "manifest_before":c["data"][MANIFEST].decode(),"manifest_after":replacement[MANIFEST].decode(),
            "profile_before":c["data"]["PROFILE.json"].decode(),"profile_after":replacement["PROFILE.json"].decode(),
            "entry_before":entry_raw.decode(),"entry_after":new_entry.decode(),
            "all_original4543_ABI_headers_unchanged":True,
            "original_body_changes":1,"new_complete_bodies":4,"unchanged_package_members":unchanged,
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
