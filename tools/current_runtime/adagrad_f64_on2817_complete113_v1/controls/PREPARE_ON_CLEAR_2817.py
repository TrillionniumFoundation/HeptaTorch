#!/usr/bin/env python3
"""Compose F64 rank-0..4 Adagrad on exact2817 clear source and current client16; no native execution."""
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

PARENT_PROFILE={"bytes":46556,"sha256":"0054265ddddb7e8ac5df0c09b9606f53afb2b3e90a30ad3f9ba9faced56877c8"}
PARENT_ENTRY={"bytes":11421,"sha256":"e82ad1978d66d4213d3bdf8107d7065138274df20df3500235ecdd9d6c13458a"}
PARENT_RUNTIME={"bytes":16440907,"sha256":"2817d43678dee729796250d7e655ed88564d9450bfcccbbe7c8b80473ce40c33"}
CLIENT={"bytes":78633,"sha256":"5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8"}
UNIT="source82/tools/current_runtime/source/units/scan3920v1_26.hepta"
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
MANIFEST="source82/tools/current_runtime/source/manifest.json"
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
        "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
        "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
        "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
EDITS=[
 {"function":"adagrad_public_state_command_v1","block":"scope",
  "before":'  ada_public_v56:bool = compare.eq(ada_public_v54,ada_public_v55)\n',
  "after":'  ada64_scope_f32:bool = compare.eq(ada_public_v54,ada_public_v55)\n'
          '  ada64_scope_four:u64 = const() {"value":4}\n'
          '  ada64_scope_dtype:bool = compare.eq(ada_public_v54,ada64_scope_four)\n'
          '  ada64_scope_rank:bool = compare.le(ada_public_v51,ada64_scope_four)\n'
          '  ada64_scope_wide:bool = bool.and(ada64_scope_dtype,ada64_scope_rank)\n'
          '  ada_public_v56:bool = bool.or(ada64_scope_f32,ada64_scope_wide)\n'},
 {"function":"adagrad_public_state_bind_v1","block":"mask",
  "before":'  mask_type_ok:bool = compare.eq(mask_dtype,mask_zero)\n',
  "after":'  ada64_bind_f32:bool = compare.eq(mask_dtype,mask_zero)\n'
          '  ada64_bind_four:u64 = const() {"value":4}\n'
          '  ada64_bind_dtype:bool = compare.eq(mask_dtype,ada64_bind_four)\n'
          '  ada64_bind_rank:bool = compare.le(mask_rank,ada64_bind_four)\n'
          '  ada64_bind_wide:bool = bool.and(ada64_bind_dtype,ada64_bind_rank)\n'
          '  mask_type_ok:bool = bool.or(ada64_bind_f32,ada64_bind_wide)\n'}
]
CLIENT_EDITS=[
 ('    """Native CPU F32 Adagrad with eager public step/sum state.\n\n'
  '    All tensor arithmetic runs in HIA. Ordinary rank-0..64 dense parameters,\n'
  '    scalar hyperparameters, zero_grad and checkpoint state are supported.\n',
  '    """Native CPU F32/F64 Adagrad with eager public step/sum state.\n\n'
  '    All tensor arithmetic runs in HIA. The public parameter domain is F32\n'
  '    rank-0..64 and F64 rank-0..4. Scalar hyperparameters, zero_grad and\n'
  '    checkpoint state use the existing native optimizer paths.\n'),
 ('        if metadata.dtype is not float32:\n'
  '            raise NotImplementedError("native Adagrad currently exposes F32 parameters")\n',
  '        if metadata.dtype is not float32:\n'
  '            if metadata.dtype is not float64 or len(metadata.shape) > 4:\n'
  '                raise NotImplementedError("native Adagrad exposes F32 rank-0..64 or F64 rank-0..4 parameters")\n')
]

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
    for k in ("package","entry","client","output","clear-carrier","client-manifest"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started=time.monotonic();cpu=time.process_time()
    need(not a.output.exists(),"fresh candidate output")
    for q in (a.package,a.entry,a.client):
        need(q.exists() and all(not p.is_symlink() for p in (q,*q.parents)),"ordinary parent path")
    er=a.entry.read_bytes();exact(er,PARENT_ENTRY)
    E=module(er,"_fixed_parent_entry",a.entry);need(E.EXPECTED_PROFILE==PARENT_PROFILE,"exact parent entry binding")
    c=E.load(a.package);p=c["profile"];data=c["data"];B=c["builder"]
    need(len(data)==113 and p["original14_limits"]==LIMITS,"all113 and original14")
    need(p["source_counts"]=={"functions":4727,"blocks":45815,"instructions":217649,"units_planned":64},"fixed original source census")
    exact(data[RUNTIME],PARENT_RUNTIME)
    carrier_raw=a.clear_carrier.read_bytes();exact(carrier_raw,{"bytes":492077,"sha256":"93d482d4d038941d36a317e5338596a90f3f5fe934bfccec2f8a655989f6c8aa"})
    carrier=json.loads(carrier_raw);compressed=base64.b64decode(carrier["data_base64"],validate=True)
    exact(compressed,{"bytes":368322,"sha256":"ae36154c35183ee1141dbb4564681d52ced0c783ee4195f426225a6f07190a71"})
    dec=zlib.decompressobj();clear_raw=dec.decompress(compressed,2101631)
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,"complete fixed clear inverse zlib EOF")
    clear_raw+=dec.flush();exact(clear_raw,{"bytes":2101630,"sha256":"c459748b37a29db1b54495798bf791981f8d13f81fa4aa357748aef3495d0230"})
    clear=json.loads(clear_raw)
    need(clear["profile_after"].encode()==data["PROFILE.json"] and clear["entry_after"].encode()==er and clear["manifest_after"].encode()==data[MANIFEST],"complete current clear profile/entry/manifest")
    clear_changes=clear["assembly_relation"]["patch"]["changed"]
    need({r["name"] for r in clear_changes}=={"gradient_object_command","gradient_assign"},"exact two independent clear changes")
    for unit_name,u in clear["assembly_relation"]["unit_relation"].items():
        name="source82/tools/current_runtime/source/units/"+unit_name+".hepta"
        need(unit_name in ("scan3920v1_17","scan3920v1_28") and data[name]==u["after"].encode(),"complete clear unit physically preserved")
        exact(data[name],u["after_content"])
    need(len(clear["assembly_relation"]["unit_relation"])==2 and UNIT in clear["unchanged_complete_members"],"no collision with Adagrad unit26")
    exact(data[UNIT],{"bytes":435029,"sha256":"4fd8d808245a07c658caa7fed3085f9b4011d0c93bc37e3901551ce6b151c7fc"})
    common_parent=data[RUNTIME]
    for r in reversed(clear_changes):
        new=r["after"].encode();old=r["before"].encode()
        need(body(common_parent,r["name"])==new and common_parent.count(new)==1,"complete clear body at actual current source")
        common_parent=common_parent.replace(new,old,1)
    exact(common_parent,{"bytes":16436242,"sha256":"5ef112b32379cd9759ae1600349c73cae79a4a74c411e75e2d8bfec1a54a8ee6"})
    del common_parent
    cm_raw=a.client_manifest.read_bytes();exact(cm_raw,{"bytes":3088,"sha256":"c83b17da24e2add394783be0719157b5e2bec066805a05c9528b14515e668bc6"})
    cm=json.loads(cm_raw);actual_client={x.relative_to(a.client).as_posix()for x in a.client.rglob("*")if x.is_file()}
    need(actual_client==set(cm) and len(cm)==16,"whole current client16 population")
    for name,want in cm.items():
        target=a.client/name;need(not target.is_symlink(),"regular current client file");need(pin(target.read_bytes())==want,"whole current client pin "+name)
    clear_preservation={"complete_clear_carrier":pin(carrier_raw),"complete_clear_inverse":pin(clear_raw),
        "common_5ef_runtime":{"bytes":16436242,"sha256":"5ef112b32379cd9759ae1600349c73cae79a4a74c411e75e2d8bfec1a54a8ee6"},
        "independent_clear_changed_functions":[r["name"]for r in clear_changes],
        "preserved_clear_units":{n:u["after_content"]for n,u in clear["assembly_relation"]["unit_relation"].items()},
        "whole_current_client_manifest":pin(cm_raw),"clear_vs_adagrad_functions_disjoint":True,
        "source_no_native_qualification_inherited":True}
    source=data[RUNTIME];unit=data[UNIT];unit_before=B.parse_source(unit,unit=True)
    replacements=[];nu=unit;nr=source
    for change in EDITS:
        old=body(unit,change["function"]);old_runtime=body(source,change["function"])
        need(old==old_runtime,"physical unit/aggregate complete-body equality")
        before=change["before"].encode();after=change["after"].encode()
        need(old.count(before)==1 and after not in old,"one explicit predicate edit")
        new=old.replace(before,after,1)
        need(new.replace(after,before,1)==old and new.count(after)==1,"whole function inverse")
        for prefix in ("ada64_scope_","ada64_bind_"):
            need(prefix.encode() not in old,"new SSA namespace")
        need(nu.count(old)==1 and nr.count(old)==1,"unique complete source replacement")
        nu=nu.replace(old,new,1);nr=nr.replace(old,new,1)
        replacements.append({**change,"before_body":old.decode(),"after_body":new.decode(),
                             "before_pin":pin(old),"after_pin":pin(new)})
    invu=nu;invr=nr
    for r in reversed(replacements):
        invu=invu.replace(r["after_body"].encode(),r["before_body"].encode(),1)
        invr=invr.replace(r["after_body"].encode(),r["before_body"].encode(),1)
    need(invu==unit and invr==source,"whole unit and aggregate inverse")
    del invu,invr
    unit_after=B.parse_source(nu,unit=True)
    for k in ("imports","signatures","exports","calls"):
        need(unit_before[k]==unit_after[k],"complete unit ABI/callee inventory unchanged: "+k)
    need(set(unit_before["definitions"])==set(unit_after["definitions"]),"no new/deleted definition")
    edited={r["function"] for r in replacements}
    need({n for n in unit_before["definitions"] if unit_before["definitions"][n]!=unit_after["definitions"][n]}==edited,"only two unit definitions changed")
    before_bodies=body_inventory(source);after_bodies=body_inventory(nr)
    need(len(before_bodies)==len(after_bodies)==4727 and set(before_bodies)==set(after_bodies),"all4727 bodies")
    need({n for n in before_bodies if before_bodies[n]!=after_bodies[n]}==edited,"all4725 other aggregate bodies unchanged")
    client_old=(a.client/"optim/__init__.py").read_bytes();exact(client_old,CLIENT)
    old_text=client_old.decode();new_text=old_text
    for old,new in CLIENT_EDITS:
        need(new_text.count(old)==1,"one complete client source edit")
        new_text=new_text.replace(old,new,1)
    client_new=new_text.encode();undo=new_text
    for old,new in reversed(CLIENT_EDITS):undo=undo.replace(new,old,1)
    need(undo==old_text,"complete optimizer client inverse")
    ast.parse(client_new)
    old_ast=ast.parse(client_old);new_ast=ast.parse(client_new)
    old_class=next(x for x in old_ast.body if isinstance(x,ast.ClassDef) and x.name=="Adagrad")
    new_class=next(x for x in new_ast.body if isinstance(x,ast.ClassDef) and x.name=="Adagrad")
    om={x.name:ast.dump(x,include_attributes=False) for x in old_class.body if isinstance(x,ast.FunctionDef)}
    nm={x.name:ast.dump(x,include_attributes=False) for x in new_class.body if isinstance(x,ast.FunctionDef)}
    need(set(om)==set(nm) and {n for n in om if om[n]!=nm[n]}=={"_parameter"},"only Adagrad parameter method changes")
    oa=copy.deepcopy(old_ast);na=copy.deepcopy(new_ast)
    oa.body=[x for x in oa.body if not (isinstance(x,ast.ClassDef) and x.name=="Adagrad")]
    na.body=[x for x in na.body if not (isinstance(x,ast.ClassDef) and x.name=="Adagrad")]
    need(ast.dump(oa,include_attributes=False)==ast.dump(na,include_attributes=False),"all other optimizer AST unchanged")
    counts=dict(p["source_counts"])
    counts["instructions"]+=unit_after["instructions"]-unit_before["instructions"]
    need(unit_after["blocks"]==unit_before["blocks"] and counts["instructions"]==217659,"exact two five-operation increments")
    name="current4727-adagrad-f64-rank0-4-on2817-v1"
    manifest=json.loads(data[MANIFEST]);manifest["name"]=name
    manifest["runtime"].update({"sha256":pin(nr)["sha256"],**{k:counts[k] for k in ("functions","blocks","instructions")}})
    entries=[x for x in manifest["units"] if x["name"]=="scan3920v1_26"]
    need(len(entries)==1,"exact unit26 manifest")
    entries[0]["sha256"]=pin(nu)["sha256"];mr=enc(manifest)
    patch={"schema":"heptatorch.adagrad.f64-rank0-4.complete-function-patch.v1",
           "parent_runtime":pin(source),"parent_unit":pin(unit),"new_runtime":pin(nr),"new_unit":pin(nu),
           "edits":replacements,"new_functions":[],"removed_functions":[],
           "original_ordered_calls_preserved":True,"new_operations":["const","compare.eq","compare.le","bool.and","bool.or"],
           "all_old_ABI_imports_exports_preserved":True,"client_edits":[{"before":x,"after":y} for x,y in CLIENT_EDITS],
           "client_before":pin(client_old),"client_after":pin(client_new),
           "runtime_qualified":False,"native_or_reference_executed":False}
    patch_raw=enc(patch);nprofile=copy.deepcopy(p);nprofile["name"]=name;nprofile["source_counts"]=counts
    replaced={UNIT:nu,RUNTIME:nr,MANIFEST:mr}
    for path,raw in replaced.items():nprofile["files"][path]={k:pin(raw)[k] for k in ("bytes","sha256")}
    nprofile["source_derivation"]={"parent_profile":pin(data["PROFILE.json"]),"parent_runtime":pin(source),
       "parent_source_derivation":p["source_derivation"],"generator":pin(Path(__file__).read_bytes()),
       "preserved_clear_composition":clear_preservation,
       "complete_function_patch":pin(patch_raw),"changed_original_functions":sorted(edited),
       "changed_units":["scan3920v1_26"],"added_private_functions":[],
       "all4725_other_original_bodies_unchanged":True,"all63_other_units_unchanged":True,
       "all_prior_ABI_imports_exports_unchanged":True,"original14_limits_unchanged":True,
       "new_public_domain":"F64 Adagrad rank0..4; old F32 rank0..64 unchanged",
       "reference_executed":False,"native_qualification_inherited":False}
    pr=enc(nprofile);replaced["PROFILE.json"]=pr
    lines=er.decode().splitlines(keepends=True);indices=[i for i,s in enumerate(lines) if s.startswith("EXPECTED_PROFILE = ")]
    need(len(indices)==1,"one entry profile constant")
    old_entry_line=lines[indices[0]]
    lines[indices[0]]="EXPECTED_PROFILE = "+json.dumps({k:pin(pr)[k] for k in ("bytes","sha256")},separators=(",",":"))+"\n"
    ne="".join(lines).encode()
    need(ne.replace(lines[indices[0]].encode(),old_entry_line.encode(),1)==er,"entry complete inverse")
    a.output.mkdir(parents=True)
    package=a.output/"package";package.mkdir()
    allrows=[]
    for path,before in sorted(data.items()):
        after=replaced.get(path,before);mode=stat.S_IMODE((a.package/path).stat().st_mode)
        write(package/path,after,mode)
        allrows.append({"path":path,"before":pin(before),"after":pin(after),"mode":mode,"changed":after!=before})
    need(sum(row["changed"] for row in allrows)==4,"only four package members changed")
    write(a.output/"ENTRY.py",ne,stat.S_IMODE(a.entry.stat().st_mode))
    write(a.output/"PATCH.json",patch_raw)
    client_rows=[]
    for path in sorted(a.client.rglob("*")):
        if path.is_dir():continue
        need(path.is_file() and not path.is_symlink() and path.suffix==".py","exact source client members")
        rel=path.relative_to(a.client).as_posix();old=path.read_bytes();new=client_new if rel=="optim/__init__.py" else old
        write(a.output/"client/heptatorch"/rel,new,stat.S_IMODE(path.stat().st_mode))
        client_rows.append({"path":rel,"before":pin(old),"after":pin(new),"changed":old!=new})
    need(len(client_rows)==16 and sum(r["changed"] for r in client_rows)==1,"complete16 client with one change")
    relation={"schema":"heptatorch.adagrad.f64.complete113-client16-relation.v1",
      "parent_package":str(a.package),"candidate_package":str(package),
      "all113":allrows,"runtime":{"before":pin(source),"after":pin(nr),"edits":replacements,
       "complete_forward_and_inverse":True,"all4727_body_pins":[{"name":n,"before":before_bodies[n],"after":after_bodies[n]} for n in sorted(before_bodies)]},
      "unit":{"path":UNIT,"before_utf8":unit.decode(),"after_utf8":nu.decode(),"before":pin(unit),"after":pin(nu),
       "before_census":{"declarations":len(unit_before["signatures"]),"definitions":len(unit_before["definitions"]),
        "imports":len(unit_before["imports"]),"blocks":unit_before["blocks"],"instructions":unit_before["instructions"]},
       "after_census":{"declarations":len(unit_after["signatures"]),"definitions":len(unit_after["definitions"]),
        "imports":len(unit_after["imports"]),"blocks":unit_after["blocks"],"instructions":unit_after["instructions"]}},
      "metadata":[{"path":path,"before_utf8":data[path].decode(),"after_utf8":replaced[path].decode(),
        "before":pin(data[path]),"after":pin(replaced[path])} for path in (MANIFEST,"PROFILE.json")],
      "entry":{"before_utf8":er.decode(),"after_utf8":ne.decode(),"before":pin(er),"after":pin(ne),
        "edit":{"before":old_entry_line,"after":lines[indices[0]]}},
      "client":{"all16":client_rows,"before_utf8":client_old.decode(),"after_utf8":client_new.decode(),
        "edits":patch["client_edits"],"only_changed_method":"Adagrad._parameter","other_methods_unchanged":sorted(set(om)-{"_parameter"})},
      "original14_limits":LIMITS,"toolchain_unchanged":p["toolchain"],"source_counts":counts,
      "native_tools_executed":False,"reference_executed":False,"runtime_qualified":False,
      "preserved_clear_composition":clear_preservation}
    rr=enc(relation);write(a.output/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",rr)
    for r in clear_changes:need(body(nr,r["name"])==r["after"].encode(),"complete prior clear function unchanged by composition")
    need({r["name"] for r in clear_changes}.isdisjoint(edited),"four original changes have disjoint names")
    for n,want in cm.items():need(pin((a.client/n).read_bytes())==want,"current client after complete reread")
    need(a.clear_carrier.read_bytes()==carrier_raw and a.client_manifest.read_bytes()==cm_raw,"complete composition dependency final reread")
    E.recheck(c)
    report={"schema":"heptatorch.adagrad.f64.prepare.v1","status":"PASS_COMPLETE113_SOURCE_CONSTRUCTION_ONLY",
      "parent_profile":pin(data["PROFILE.json"]),"profile":pin(pr),"entry":pin(ne),"runtime":pin(nr),
      "complete_relation":pin(rr),"complete_patch":pin(patch_raw),"all113":allrows,"client16":client_rows,
      "source_counts":counts,"unit26":relation["unit"]["after_census"],"all63_other_units_unchanged":True,
      "preserved_clear_composition":clear_preservation,
      "all4725_other_original_bodies_unchanged":True,"all_old_ABI_imports_exports_and_ordered_calls_unchanged":True,
      "original14_limits":LIMITS,"source_gate_executed":False,"source_gate_required":"original unchanged ENTRY.py check in a separate bounded process",
      "native_tools_executed":False,"reference_executed":False,"runtime_qualified":False,
      "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
      "limits":{"CPU_seconds":10,"alarm_seconds":15,"AS_bytes":268435456,"nice":os.nice(0)}}
    out=enc(report);write(a.output/"REPORT.json",out)
    print(json.dumps({"status":report["status"],"report":pin(out),"profile":pin(pr),"runtime":pin(nr),"counts":counts},sort_keys=True))
    signal.alarm(0)
if __name__=="__main__":main()
