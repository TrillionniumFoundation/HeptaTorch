#!/usr/bin/env python3
"""Compose exact dc5a with the reviewed Adagrad scalar-step repair and two graph-lease units; no native execution."""
import argparse
import base64
import zlib
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import stat
import time
import types

PARENT_PROFILE={"bytes":50390,"sha256":"541738d638b83827f8eb5f4bd6911e2b9feed6e39662605d0fb5c31816e78613"}
PARENT_ENTRY={"bytes":11421,"sha256":"bb848ac25b9bd73ab1e088cd98162454f40f6840ad31070b50fe2560bfe32e86"}
PARENT_RUNTIME={"bytes":16441535,"sha256":"dc5a9f6b29c0acc4514cd71f981a2ef92757bf8cda1393d7845039089cbd45b9"}
LEASE_CARRIER={"bytes":386425,"sha256":"58b7d50787c966178e1b157be8e517906ff084fde82b21fc359641ed46e2c930"}
LEASE_RELATION={"bytes":2068396,"sha256":"6d5b156a2f218583a61ef1c282906283c9b62f08974b111edc94028b85b1272d"}
STEP_PATCH={"bytes":33976,"sha256":"5b56272a908eafcc2f505390764e20dfecf7685df3788d828b464762e412d054"}
CLIENT_MANIFEST={"bytes":3088,"sha256":"5b90246d60497dd3cbefb0bb86b1d239d0a479d4c471fad2d036272325361191"}
UNIT26="source82/tools/current_runtime/source/units/scan3920v1_26.hepta"
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
MANIFEST="source82/tools/current_runtime/source/manifest.json"
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
        "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
        "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
        "stack_path_bytes":8384512,"stack_reserve_bytes":4096}

def need(v,m):
    if not v: raise AssertionError(m)

def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}

def exact(b,p):
    need(all(pin(b)[k]==p[k] for k in ("bytes","sha256")),"full input identity")

def enc(o):
    return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def write(path,b,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
    os.chmod(path,mode)
    need(path.read_bytes()==b and stat.S_IMODE(path.stat().st_mode)==mode,"write readback")

def module(raw,name,filename):
    m=types.ModuleType(name);m.__file__=str(filename)
    exec(compile(raw,str(filename),"exec"),m.__dict__)
    return m

def body(raw,name):
    pattern=rb"(?m)^fn "+re.escape(name.encode())+rb"\([^\n]*\n"
    matches=list(re.finditer(pattern,raw));need(len(matches)==1,"unique complete definition "+name)
    begin=matches[0].start();end=raw.find(b"\nend\n",matches[0].end())
    need(end>=0,"complete function end")
    return raw[begin:end+5]

def body_inventory(raw):
    result={}
    for m in re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(",raw):
        name=m[1].decode();need(name not in result,"unique aggregate definition")
        end=raw.find(b"\nend\n",m.end());need(end>=0,"whole body")
        result[name]=pin(raw[m.start():end+5])
    return result

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("package","entry","client","output","lease-carrier","step-patch","client-manifest"):
        ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started=time.monotonic();cpu=time.process_time()
    need(not a.output.exists(),"fresh complete source candidate")
    for q in (a.package,a.entry,a.client,a.lease_carrier,a.step_patch,a.client_manifest):
        need(q.exists() and all(not p.is_symlink() for p in (q,*q.parents)),"ordinary fixed input")
    er=a.entry.read_bytes();exact(er,PARENT_ENTRY)
    E=module(er,"_exact_dc5a_parent_entry",a.entry)
    need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact original parent ENTRY binding")
    c=E.load(a.package);p=c["profile"];data=c["data"];B=c["builder"]
    need(len(data)==113 and p["original14_limits"]==LIMITS and B.LIMITS==LIMITS,"complete113 and all original14")
    need(p["source_counts"]=={"functions":4727,"blocks":45815,"instructions":217659,"units_planned":64},"exact dc5a source census")
    source=data[RUNTIME];exact(source,PARENT_RUNTIME)
    lr=a.lease_carrier.read_bytes();exact(lr,LEASE_CARRIER);carrier=json.loads(lr)
    compressed=base64.b64decode(carrier["encoded"]["base64"],validate=True)
    exact(compressed,carrier["encoded"])
    d=zlib.decompressobj();lease_raw=d.decompress(compressed,LEASE_RELATION["bytes"]+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete donor zlib EOF")
    lease_raw+=d.flush();exact(lease_raw,LEASE_RELATION);L=json.loads(lease_raw)
    sr=a.step_patch.read_bytes();exact(sr,STEP_PATCH);S=json.loads(sr)
    need(S["function"]=="adagrad_public_state_bind_v1" and S["new_function_definitions"]==0,"one complete Adagrad body")
    exact(source,S["parent_runtime"])
    old_step=S["complete_before"].encode();new_step=S["complete_after"].encode()
    exact(old_step,S["before"]);exact(new_step,S["after"])
    need(body(source,S["function"])==old_step and body(data[UNIT26],S["function"])==old_step,"exact current complete bind")
    need(len(S["edits"])==1 and old_step.count(S["edits"][0]["before"].encode())==1,"one declared section replacement")
    need(old_step.replace(S["edits"][0]["before"].encode(),S["edits"][0]["after"].encode(),1)==new_step,"complete explicit step forward")
    need(new_step.replace(S["edits"][0]["after"].encode(),S["edits"][0]["before"].encode(),1)==old_step,"complete explicit step inverse")
    exact(body(source,"adam_public_state_tensor_r46_v1"),S["shared_original_validator"])
    cm_raw=a.client_manifest.read_bytes();exact(cm_raw,CLIENT_MANIFEST);cm=json.loads(cm_raw)
    client_paths={x.relative_to(a.client).as_posix() for x in a.client.rglob("*") if x.is_file()}
    need(len(cm)==16 and client_paths==set(cm),"complete exact dc5a client16")
    for name,want in cm.items():
        target=a.client/name;need(not target.is_symlink() and pin(target.read_bytes())==want,"exact client "+name)
    donor_rows={x["path"]:x for x in L["all113"]}
    need(len(donor_rows)==113 and set(donor_rows)==set(data),"complete common113 membership")
    changed_from_common={name for name,b in data.items() if pin(b)!=donor_rows[name]["before"]}
    expected_common_changes={"PROFILE.json",RUNTIME,MANIFEST,
       "source82/tools/current_runtime/source/units/scan3920v1_17.hepta",
       "source82/tools/current_runtime/source/units/scan3920v1_28.hepta",UNIT26}
    need(changed_from_common==expected_common_changes,"only current clear17/28 and Adagrad26 differ from exact common5ef")
    need({u["unit"] for u in L["units"]}=={"scan3920v1_09","scan3920v1_11"},"exact two donor units")
    changes=[];replaced={};unit_relations=[]
    nr=source
    for r in L["runtime"]["changes"]:
        before=r["before"]["text"].encode();after=r["after"]["text"].encode()
        exact(before,r["before"]);exact(after,r["after"])
        need(r["name"]=="halfclone2806_global_dtype_audit" and body(source,r["name"])==before,"one exact graph audit body")
        v=before
        for e in r["edits"]:
            eb=e["before"].encode();ea=e["after"].encode()
            need(v.count(eb)==1,"unique donor body segment");v=v.replace(eb,ea,1)
        need(v==after,"full donor body edit relation")
        need(nr.count(before)==1,"unique graph runtime body");nr=nr.replace(before,after,1)
        changes.append({"name":r["name"],"unit":r["unit"],"before_body":before.decode(),"after_body":after.decode(),"before":pin(before),"after":pin(after)})
    need(len(changes)==1,"one donor original body changed")
    appended=L["runtime"]["appended_helpers"]
    need(set(appended)=={"native_half_graph_lease_counts_r70_v1","native_half_graph_lease_public_state_r70_v1"},"two exact graph helpers")
    added_suffix=b""
    for name in sorted(appended):
        helper=appended[name].encode()
        need(helper.startswith(("fn "+name+"(").encode()) and helper.endswith(b"end\n"),"complete helper body")
        need(not re.search(rb"(?m)^fn "+name.encode()+rb"\(",source),"helper absent from parent")
        added_suffix+=b"\n"+helper
    nr+=added_suffix
    need(nr.count(old_step)==1,"unique current Adagrad runtime body");nr=nr.replace(old_step,new_step,1)
    changes.append({"name":S["function"],"unit":"scan3920v1_26","before_body":old_step.decode(),"after_body":new_step.decode(),"before":pin(old_step),"after":pin(new_step)})
    for u in L["units"]:
        path=u["path"];before=u["before"].encode();after=u["after"].encode()
        need(data[path]==before,"exact complete donor-before unit matches current parent")
        exact(before,u["before_pin"]);exact(after,u["after_pin"])
        replaced[path]=after
    need(data[UNIT26].count(old_step)==1,"one original bind in unit26")
    replaced[UNIT26]=data[UNIT26].replace(old_step,new_step,1)
    after_bodies=body_inventory(nr);before_bodies=body_inventory(source);edited={x["name"]for x in changes}
    after_spans={m[1].decode():(m.start(),nr.find(b"\nend\n",m.end())+5) for m in re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(",nr)}
    need(len(before_bodies)==4727 and len(after_bodies)==4729,"all old4727 plus two graph helpers")
    need(set(after_bodies)-set(before_bodies)==set(appended) and set(before_bodies)<=set(after_bodies),"no original functions removed")
    need({name for name in before_bodies if before_bodies[name]!=after_bodies[name]}==edited,"only two exact original functions changed")
    need(len(edited)==2 and len(before_bodies)-len(edited)==4725,"all4725 other complete original bodies unchanged")
    for name,raw in appended.items():need(body(nr,name)==raw.encode(),"whole aggregate helper body")
    for name in ("gradient_assign","gradient_object_command","adagrad_public_state_command_v1","adam_public_state_tensor_r46_v1"):
        need(body(nr,name)==body(source,name),"preserved prior clear/admission/shared function "+name)
    inv=nr
    for x in reversed(changes):
        need(inv.count(x["after_body"].encode())==1,"unique inverse body")
        inv=inv.replace(x["after_body"].encode(),x["before_body"].encode(),1)
    need(inv.endswith(added_suffix),"exact helper append suffix");inv=inv[:-len(added_suffix)]
    need(inv==source,"complete aggregate byte inverse");del inv
    manifest=json.loads(data[MANIFEST]);counts=dict(p["source_counts"]);census=[];old_imported=0;new_imported=0
    need(len(manifest["units"])==64,"all original64 units")
    for item in manifest["units"]:
        name=item["name"];path="source82/tools/current_runtime/source/units/"+name+".hepta"
        old=data[path];new=replaced.get(path,old);po=B.parse_source(old,unit=True);pn=B.parse_source(new,unit=True) if path in replaced else po
        old_imp=sum(t.decode() in po["imports"] for t in B.CALL.findall(old))
        new_imp=sum(t.decode() in pn["imports"] for t in B.CALL.findall(new))
        old_imported+=old_imp;new_imported+=new_imp
        for k in ("functions","blocks","instructions"):counts[k]+=pn[k]-po[k]
        for fn,sig in po["signatures"].items():need(pn["signatures"].get(fn)==sig,"every original unit ABI "+name+"/"+fn)
        need(set(po["definitions"])<=set(pn["definitions"]),"no original physical definition removed")
        new_names=set(pn["definitions"])-set(po["definitions"])
        need(new_names<=set(appended),"only two fixed helpers added")
        for fn in po["definitions"]:need(pn["definitions"][fn]==po["definitions"][fn] or fn in edited,"only fixed physical body edits")
        if name in B.SUPPORT:
            need(old==new and pin(new)["sha256"]==B.SUPPORT[name],"complete unchanged original support unit pin")
        else:
            for fn,fn_body in pn["definitions"].items():
                need(fn in after_spans,"physical core definition in aggregate");lo,hi=after_spans[fn]
                need(nr[lo:hi]==fn_body,"complete physical core/aggregate body "+fn)
        if path==UNIT26:
            need(po["imports"]==pn["imports"] and po["exports"]==pn["exports"] and po["signatures"]==pn["signatures"],"unit26 full declaration/export/import identity")
            need(len(po["signatures"])==len(pn["signatures"])==256,"unit26 original256 declarations preserved")
        if path in replaced:
            uc={"path":path,"before_utf8":old.decode(),"after_utf8":new.decode(),"before":pin(old),"after":pin(new),
                "before_census":{"declarations":len(po["signatures"]),"definitions":po["functions"],"imports":len(po["imports"]),"blocks":po["blocks"],"instructions":po["instructions"]},
                "after_census":{"declarations":len(pn["signatures"]),"definitions":pn["functions"],"imports":len(pn["imports"]),"blocks":pn["blocks"],"instructions":pn["instructions"]}}
            if path==UNIT26:
                need(new.replace(new_step,old_step,1)==old,"complete unit26 inverse")
                uc["inverse"]="replace exact new bind with complete original bind"
            else:
                donor=next(u for u in L["units"] if u["path"]==path)
                need(new==donor["after"].encode() and old==donor["before"].encode(),"complete exact donor unit inverse")
                uc["inverse"]="complete donor before/after pair in fixed frozen proof"
            unit_relations.append(uc);item["sha256"]=pin(new)["sha256"]
        census.append({"name":name,"before":pin(old),"after":pin(new),"declarations":len(pn["signatures"]),
          "definitions":pn["functions"],"blocks":pn["blocks"],"instructions":pn["instructions"],
          "imported_calls_before":old_imp,"imported_calls_after":new_imp,"changed":old!=new})
    need(old_imported==27976,"full fixed parent imported-call census")
    need(counts["functions"]==4729 and counts["units_planned"]==64,"actual combined source population")
    need(sum(x["changed"] for x in census)==3 and all(x["declarations"]<=256 for x in census),"all61 other units and original declaration cap")
    need(len(unit_relations)==3,"three complete unit inverses")
    name="current4729-adagrad-f64-step-and-graph-lease-v1"
    manifest["name"]=name;manifest["runtime"]["sha256"]=pin(nr)["sha256"]
    for k in ("functions","blocks","instructions"):manifest["runtime"][k]=counts[k]
    mr=enc(manifest);replaced[RUNTIME]=nr;replaced[MANIFEST]=mr
    nprofile=copy.deepcopy(p);nprofile["name"]=name;nprofile["source_counts"]=counts
    for path,raw in replaced.items():nprofile["files"][path]={k:pin(raw)[k]for k in ("bytes","sha256")}
    nprofile["source_derivation"]={"parent_profile":pin(data["PROFILE.json"]),"parent_runtime":pin(source),
      "parent_source_derivation":p["source_derivation"],"generator":pin(Path(__file__).read_bytes()),
      "complete_lease_carrier":pin(lr),"complete_lease_relation":pin(lease_raw),"complete_step_patch":pin(sr),
      "changed_original_functions":sorted(edited),"added_private_functions":sorted(appended),
      "changed_units":[x["name"]for x in census if x["changed"]],"all4725_other_original_bodies_unchanged":True,
      "all61_other_units_unchanged":True,"all_original_ABIs_preserved":True,"unit26_original256_declarations_preserved":True,
      "old_clear17_28_and_Adagrad_command_preserved":True,"current_client16_unchanged":True,
      "new_Adagrad_step_scope":"only slot0 F64 scalar step with F64 parameter rank0..4; old F32 path retained",
      "old_F32_parameter_F64_default_step_not_newly_admitted":True,"native_or_application_qualification_inherited":False}
    pr=enc(nprofile);replaced["PROFILE.json"]=pr
    lines=er.decode().splitlines(keepends=True);ii=[i for i,s in enumerate(lines)if s.startswith("EXPECTED_PROFILE = ")]
    need(len(ii)==1,"one original ENTRY profile constant");idx=ii[0];old_line=lines[idx]
    lines[idx]="EXPECTED_PROFILE = "+json.dumps({k:pin(pr)[k]for k in ("bytes","sha256")},separators=(",",":"))+"\n"
    ne="".join(lines).encode();need(ne.replace(lines[idx].encode(),old_line.encode(),1)==er,"whole ENTRY inverse")
    a.output.mkdir(parents=True);package=a.output/"package";package.mkdir();rows=[]
    for path,before in sorted(data.items()):
        after=replaced.get(path,before);mode=stat.S_IMODE((a.package/path).stat().st_mode)
        write(package/path,after,mode);rows.append({"path":path,"before":pin(before),"after":pin(after),"mode":mode,"changed":after!=before})
    need(len(rows)==113 and sum(x["changed"]for x in rows)==6,"complete113 exactly six member changes")
    write(a.output/"ENTRY.py",ne,stat.S_IMODE(a.entry.stat().st_mode))
    client_rows=[]
    for rel,want in sorted(cm.items()):
        old=(a.client/rel).read_bytes();need(pin(old)==want,"client original reread")
        write(a.output/"client/heptatorch"/rel,old,stat.S_IMODE((a.client/rel).stat().st_mode))
        client_rows.append({"path":rel,"before":pin(old),"after":pin(old),"changed":False})
    relation={"schema":"heptatorch.adagrad-step-graph-lease.complete113-client16-relation.v1",
      "parent_package":str(a.package),"candidate_package":str(package),"all113":rows,"units":unit_relations,
      "runtime":{"before":pin(source),"after":pin(nr),"changes":changes,"appended_helpers":appended,
        "exact_appended_suffix":added_suffix.decode(),"complete_byte_inverse":True,
        "all_prior_body_pins":[{"name":n,"before":before_bodies[n],"after":after_bodies[n]}for n in sorted(before_bodies)]},
      "metadata":[{"path":path,"before_utf8":data[path].decode(),"after_utf8":replaced[path].decode(),
        "before":pin(data[path]),"after":pin(replaced[path])}for path in (MANIFEST,"PROFILE.json")],
      "entry":{"before_utf8":er.decode(),"after_utf8":ne.decode(),"before":pin(er),"after":pin(ne),"edit":{"before":old_line,"after":lines[idx]}},
      "client16":client_rows,"all64_unit_census":census,"source_counts":counts,
      "original14_limits":LIMITS,"toolchain_unchanged":p["toolchain"],"imported_calls_before":old_imported,
      "imported_calls_after":new_imported,"complete_lease_relation":pin(lease_raw),"complete_step_patch":pin(sr),
      "original_common5ef_members_changed_only":sorted(changed_from_common),"native_tools_executed":False,
      "Torch_executed":False,"source_VM_executed":False,"runtime_qualified":False}
    rr=enc(relation);write(a.output/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",rr)
    need(a.lease_carrier.read_bytes()==lr and a.step_patch.read_bytes()==sr and a.client_manifest.read_bytes()==cm_raw,"full fixed auxiliary final reread")
    for rel,want in cm.items():need(pin((a.client/rel).read_bytes())==want,"complete final client pin")
    E.recheck(c)
    report={"schema":"heptatorch.adagrad-step-lease.source-prepare.v1","status":"PASS_COMPLETE113_SOURCE_CONSTRUCTION_ONLY",
       "parent_profile":pin(data["PROFILE.json"]),"profile":pin(pr),"entry":pin(ne),"runtime":pin(nr),
       "complete_relation":pin(rr),"all113":rows,"all64_unit_census":census,"client16":client_rows,
       "source_counts":counts,"imported_calls":new_imported,"original14_limits":LIMITS,
       "changed_original_functions":sorted(edited),"added_private_functions":sorted(appended),
       "all4725_other_original_bodies_unchanged":True,"all61_other_units_unchanged":True,
       "all_original_ABIs_preserved":True,"source_gate_executed":False,
       "source_gate_required":"separate unchanged original ENTRY check under original10/15/256MiB",
       "native_tools_executed":False,"source_VM_executed":False,"Torch_executed":False,"runtime_qualified":False,
       "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
       "limits":{"CPU_seconds":10,"alarm_seconds":15,"AS_bytes":268435456,"nice":os.nice(0)}}
    rb=enc(report);write(a.output/"REPORT.json",rb)
    print(json.dumps({"status":report["status"],"report":pin(rb),"profile":pin(pr),"runtime":pin(nr),"counts":counts,"imported_calls":new_imported},sort_keys=True))
    signal.alarm(0)
if __name__=="__main__":main()
