#!/usr/bin/env python3
"""Construct separate complete113 with the exact lawful rankn held-release fallback."""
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
EXPECTED_COUNTS = {"functions":4543,"blocks":44545,"instructions":210608,"units_planned":64}
FROZEN = {
 "ORIGINAL_ENTRY.py": {
  "bytes": 11422,
  "sha256": "5a0775e21e04c3848ca927d4fd9fbc0b344a65a3b0d9622221da116567cc9043"
 },
 "COMPLETE_BODY_RELATION.json": {
  "bytes": 60628,
  "sha256": "c303a9dd1018b5bfb70cb1dcfe5ebd592d57789e09a9c647ab44ac173aecb312"
 },
 "BEFORE.hepta": {
  "bytes": 3006,
  "sha256": "95198b13d48b4eaaff2842bc42f54d5c1b8eb221011ec3edcc6c13251a3a23a4"
 },
 "AFTER.hepta": {
  "bytes": 4537,
  "sha256": "0bcbcfd0241f67e30685232bfd9326468bbfdb4c835ea6b3024edad31af1f407"
 }
}
RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT = "source82/tools/current_runtime/source/units/scan3920v1_04.hepta"
PROVIDER_UNIT = "source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"
NAME = "scanad3845_previous_tensor_row_release"
PROVIDER = "owned_rankn_adam_plain"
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
    report={"schema":"heptatorch.rmsprop-held-release.complete113-source.v1","status":"FAIL",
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
        E=module(entry_raw,a.frozen/"ORIGINAL_ENTRY.py","_rmsprop_held_release_parent_entry")
        need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact original entry/profile")
        c=E.load(parent)
        report["parent_source_check"]=E.check(c)
        need(len(c["data"])==113 and pin(c["data"][RUNTIME])==PARENT_RUNTIME,"complete fixed parent113")
        relation=E.parse(controls["COMPLETE_BODY_RELATION.json"])
        need(relation["schema"]=="heptatorch.rmsprop.legal-held-plain-release-full-body-inverse.v1"
             and relation["full_forward_and_inverse_equal"] is True
             and relation["old_success_paths_unchanged"] is True
             and relation["new_HIA_function_count"]==0,"fixed exact body relation")
        before=controls["BEFORE.hepta"];after=controls["AFTER.hepta"]
        need(relation["whole_before_utf8"].encode()==before
             and relation["whole_after_utf8"].encode()==after,"both whole frozen body copies")
        for side,body in (("before",before),("after",after)):
            need(pin(body)=={k:relation[side][k] for k in ("bytes","sha256")},"complete function body pin")
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0]
             and before.startswith(("fn "+NAME+"(").encode()),"original public ABI unchanged")
        old_branch=b"  branch v30 yes() bad(r44_hv_s)\n"
        new_branch=b"  branch v30 yes() rms_plain_held(r44_hv_s,r44_hv_node,r44_hv_p)\n"
        suffix_at=after.find(b"block rms_plain_held(")
        need(suffix_at>0 and after.endswith(b"end\n") and before.endswith(b"end\n"),"two-block appended fallback")
        appended=after[suffix_at:-4]
        need(appended.count(b"\nblock ")==1 and appended.count(b" = ")==22
             and before.count(old_branch)==1 and after.count(new_branch)==1,
             "exact two-block/22-op source extension")
        need(before.replace(old_branch,new_branch)[:-4]+appended+b"end\n"==after
             and after[:suffix_at].replace(new_branch,old_branch)+b"end\n"==before,
             "all original instructions and successful edges remain byte exact")
        runtime=replace_once(c["data"][RUNTIME],before,after)
        need(len(runtime)==15891387,"fixed complete candidate aggregate extent")
        unit_base=replace_once(c["data"][UNIT],before,after)
        provider_body=relation["fixed_complete_validation_bodies"][PROVIDER]["whole_utf8"].encode()
        need(provider_body in c["data"][PROVIDER_UNIT] and provider_body in c["data"][RUNTIME],
             "existing provider complete body in aggregate and physical unit")
        need(pin(c["data"][PROVIDER_UNIT])=={k:relation["provider_unit"][k] for k in ("bytes","sha256")},
             "whole existing provider unit unchanged")
        need(pin(c["data"][UNIT])=={k:relation["physical_unit"]["scan3920v1_04.hepta"][k]
             for k in ("bytes","sha256")},"whole exact parent target unit")
        provider_header=provider_body.split(b"\n",1)[0]
        need(provider_header.count(b" entry(")==1,"exact complete provider ABI header")
        external=provider_header.split(b" entry(",1)[0]+b" external()\n"
        need(not re.search(rb"^fn owned_rankn_adam_plain\(",unit_base,re.M),
             "provider has no prior target-unit declaration")
        first_definition=re.search(rb"^fn [^\n]+ entry\([^\n]*\)\n",unit_base,re.M)
        need(first_definition is not None,"existing complete unit definitions")
        declaration_at=first_definition.start()
        insertion=external+b"\n"
        unit=unit_base[:declaration_at]+insertion+unit_base[declaration_at:]
        need(unit.count(insertion)==1 and unit.replace(insertion,b"")==unit_base,
             "unique complete external declaration inverse")
        definition_headers=lambda raw:re.findall(rb"^fn [^\n]+ entry\([^\n]*\)\n",raw,re.M)
        need(definition_headers(unit)==definition_headers(c["data"][UNIT]),
             "all old target-unit definition ABI headers remain identical")
        need(re.findall(rb"^exports\([^\n]+",unit,re.M)==re.findall(rb"^exports\([^\n]+",c["data"][UNIT],re.M),
             "all original target-unit exports unchanged")
        old_externals=re.findall(rb"^fn [^\n]+ external\(\)\n",c["data"][UNIT],re.M)
        new_externals=re.findall(rb"^fn [^\n]+ external\(\)\n",unit,re.M)
        need(new_externals==old_externals+[external],"exactly one existing-provider external ABI added")
        need(runtime.replace(after,before)==c["data"][RUNTIME]
             and unit.replace(insertion,b"").replace(after,before)==c["data"][UNIT],
             "full aggregate and whole target-unit inverse")
        counts={"functions":len(re.findall(rb"^fn ",runtime,re.M)),
                "blocks":len(re.findall(rb"^block ",runtime,re.M)),
                "instructions":runtime.count(b" = "),"units_planned":64}
        need(counts==EXPECTED_COUNTS,"complete new counts")
        manifest=E.parse(c["data"][MANIFEST])
        manifest["name"]="current4543-rmsprop-f32-held-release-v1"
        manifest["runtime"].update({k:counts[k] for k in ("functions","blocks","instructions")})
        manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
        matched=0
        for item in manifest["units"]:
            if item["path"]=="units/scan3920v1_04.hepta":
                item["sha256"]=pin(unit)["sha256"];matched+=1
        need(matched==1 and "expected_native_sha256" not in manifest,"single exact original unit mapping")
        profile=copy.deepcopy(c["profile"])
        profile["name"]=manifest["name"]
        profile["source_counts"]=counts
        profile["source_derivation"]={
            "schema":"heptatorch.rmsprop-lawful-held-plain-release-source.v1",
            "parent_profile":PARENT_PROFILE,"parent_runtime":PARENT_RUNTIME,
            "parent_source_derivation":c["profile"]["source_derivation"],
            "complete_function_relation":pin(controls["COMPLETE_BODY_RELATION.json"]),
            "generator":pin(Path(__file__).read_bytes()),
            "changed_original_functions":[NAME],"new_functions":[],
            "added_external":{"unit":UNIT,"provider_unit":PROVIDER_UNIT,
                              "whole_declaration_utf8":external.decode(),
                              "complete_provider":pin(provider_body)},
            "original14_limits_unchanged":True,"all_other4542_functions_unchanged":True,
            "full_model_validation":"PENDING_SEPARATE_ORIGINAL_SESSION36796_TERMINAL",
            "new_native_executed":False,"whole_Owner_qualification":False,
            "native_qualification_inherited":False,"original_success_paths_preserved":True,
            "new_scope":relation["new_scope"]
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
        N=module(new_entry,out/"ENTRY.py","_rmsprop_held_release_candidate_entry")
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
            "schema":"heptatorch.rmsprop-held-release.complete113-inverses.v1",
            "functions":relation,"unit_before":c["data"][UNIT].decode(),"unit_after":unit.decode(),
            "runtime_before":PARENT_RUNTIME,"runtime_after":pin(runtime),
            "runtime_inverse":{"replace_whole_after_with_before":NAME,"observed_whole_bytes_equal":True},
            "unit_external_inverse":{"remove_exact_utf8":insertion.decode(),"byte_offset":declaration_at,
                                     "provider_unit":PROVIDER_UNIT,"provider_body":provider_body.decode()},
            "manifest_before":c["data"][MANIFEST].decode(),"manifest_after":replacement[MANIFEST].decode(),
            "profile_before":c["data"]["PROFILE.json"].decode(),"profile_after":replacement["PROFILE.json"].decode(),
            "entry_before":entry_raw.decode(),"entry_after":new_entry.decode(),
            "all_original4543_ABI_headers_unchanged":True,"all_other4542_functions_unchanged":True,
            "original_body_changes":1,"new_complete_bodies":0,"unchanged_package_members":unchanged,
            "original_success_paths_preserved":True,"full_model_validation":"PENDING_SEPARATE_SESSION36796",
            "new_model_PASS_claimed":False,"new_native_started":False,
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
