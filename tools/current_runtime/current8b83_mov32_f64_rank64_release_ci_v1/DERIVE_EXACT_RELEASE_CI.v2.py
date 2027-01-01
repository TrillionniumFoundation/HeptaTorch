#!/usr/bin/env python3
"""Derive one exact8b83 release CI; never execute compiled code or trigger a workflow."""
from pathlib import Path
import ast,copy,hashlib,json,re,stat,sys,time
OLD=Path("/workspace/library-files/heptatorch-execution-cp175/source/current38b5-mov32-release-actions-v1")
REL=Path("/workspace/library-files/heptatorch-execution-cp175/precision/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1")
OUT=Path("/workspace/library-files/heptatorch-execution-cp175/source/current8b83-mov32-f64-rank64-release-actions-v1")
PREFIX="tools/current_runtime/current8b83_mov32_f64_rank64_release_ci_v1"
RELEASE="runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1"
WORKFLOW="heptatorch-current8b83-mov32-f64-rank64-release-four-stage-once-v1.yml"
SOURCE={"bytes":15869210,"sha256":"8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"}
PROFILE={"bytes":129472,"sha256":"6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"}
IMAGE={"bytes":16445440,"sha256":"663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"}
COUNTS={"functions":4540,"blocks":44506,"instructions":210363,"units_planned":64}
CAPS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(x):return json.dumps(x,separators=(",",":"),allow_nan=False)
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
READ={}
def read(p,want=None):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"no symlink")
 a=p.lstat();need(stat.S_ISREG(a.st_mode),"ordinary input");b=p.read_bytes();need(fields(a)==fields(p.lstat()),"stable input")
 if want:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole fixed input "+str(p))
 READ[str(p)]={"path":str(p),**pin(b),"git_blob_sha":git(b),"physical_fields":fields(a)}
 return b
WRITTEN={}
def put(name,b):
 p=OUT/name;need(not p.exists(),"new output "+name);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write")
 need(p.read_bytes()==b,"whole write readback");WRITTEN[name]={"path":name,**pin(b),"git_blob_sha":git(b)};return b
def edits(before,items):
 v=before;rows=[]
 for x,y in items:
  x=x.encode()if isinstance(x,str)else x;y=y.encode()if isinstance(y,str)else y
  if x==y:continue
  n=v.count(x);need(n>0,"present exact edit "+repr(x[:120]));v=v.replace(x,y);need(v.count(y)==n,"unique reverse edit "+repr(y[:120]))
  rows.append({"before":x.decode(),"after":y.decode(),"count":n})
 reverse=v
 for e in reversed(rows):
  x=e["before"].encode();y=e["after"].encode();need(reverse.count(y)==e["count"],"entire reverse occurrences");reverse=reverse.replace(y,x)
 need(reverse==before,"entire reverse")
 return v,{"before":pin(before),"after":pin(v),"before_utf8":before.decode(),"after_utf8":v.decode(),"edits":rows,"whole_forward_and_inverse":True}
start=time.monotonic()
oldledger=json.loads(read(OLD/"COMPLETE_DELIVERY.json",{"bytes":73331,"sha256":"a7230df0fe4a25ac33abcc53479368259cd8065941e23c1f337abda92d898502"}))
known={r["name"]:r for r in oldledger["files"]}
def old(n):return read(OLD/n,known[n])
manifest=json.loads(read(REL/"release-v1/MANIFEST.json",{"bytes":60512,"sha256":"26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac"}))
need(manifest["file_count"]==130 and manifest["source_file_count"]==113 and manifest["client_file_count"]==14 and manifest["source_profile"]==PROFILE and manifest["source_runtime"]==SOURCE and manifest["image"]==IMAGE and manifest["source_counts"]==COUNTS and manifest["original14_limits"]==CAPS,"exact full release population")
candidate=read(REL/"installed-v1/package/PROFILE.json",PROFILE);p=json.loads(candidate);need(enc(p)==candidate,"canonical complete fixed profile")
newbuilder=read(REL/"installed-v1/package"/p["builder"]["path"],p["builder"])
before_builder=old("frozen/ORIGINAL_BUILD.py");need(newbuilder==old("frozen/MOV32_BUILD.py"),"unchanged actual MOV32 builder")
need(p["toolchain"]["compiler"]=={"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"},"same actual measured compiler")
reference=copy.deepcopy(p);reference["toolchain"]["compiler"]={"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"};reference["builder"]["sha256"]=pin(before_builder)["sha256"];reference=enc(reference)
origin={"kind":"explicit-counterfactual-two-field-source-reference","actual_fixed_after_profile":PROFILE,"before_profile_was_executed":False,"before_profile_historical_observation_claimed":False,"only_projected_fields":["toolchain.compiler","builder.sha256"],"source_package_bytes_changed":False,"old_new_builder_full_inverse":"exact fixed compiler constant only; source82-to-executed relation still retains both linker and compiler replacements"}
reference_relation={"schema":"heptatorch.current8b83.exact-two-field-reference-profile-and-builder.v1","before_profile_complete_utf8":reference.decode(),"after_profile_complete_utf8":candidate.decode(),"before_builder_complete_utf8":before_builder.decode(),"after_builder_complete_utf8":newbuilder.decode(),"before_profile":pin(reference),"after_profile":PROFILE,"before_builder":pin(before_builder),"after_builder":pin(newbuilder),"reference_origin":origin,"runtime_qualified":False,"full_SOURCE_admission":None}
frozen={}
for n in sorted((OLD/"frozen").iterdir()):
 if not n.is_file():continue
 name=n.name
 if name in("ORIGINAL_PROFILE.json","ROOT_PREPARATION_RELATION.json"):continue
 frozen[name]=old("frozen/"+name)
frozen["PREVIOUS_ENTRY.py"]=frozen["ENTRY.py"];frozen["PREVIOUS_SUPERVISED65.py"]=frozen["SUPERVISED65.py"];frozen["PREVIOUS_MACHINE64.py"]=frozen["MACHINE64.py"];frozen["PREVIOUS_CI.template.py"]=frozen["CI.template.py"];frozen["PREVIOUS_ADMIT_CURRENT_CI.py"]=frozen["ADMIT_CURRENT_CI.py"]
frozen["PREVIOUS_CONTROL_SOURCE_RELATIONS.json"]=frozen["CONTROL_SOURCE_RELATIONS.json"]
frozen["PREVIOUS_MOV32_CI.py"]=old("RELEASE_CI.py")
frozen["REFERENCE_PREMOV32_PROFILE.json"]=reference;frozen["MOV32_PROFILE.json"]=candidate;frozen["MOV32_BUILD.py"]=newbuilder
frozen["REFERENCE_PROFILE_BUILDER_RELATION.json"]=enc(reference_relation)
rels={}
e0=frozen["ENTRY.py"];e,rels["ENTRY.py"]=edits(e0,[('{"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}',compact(PROFILE))]);frozen["ENTRY.py"]=e
s0=frozen["SUPERVISED65.py"];s,rels["SUPERVISED65.py"]=edits(s0,[(compact(pin(e0)),compact(pin(e))),("44504","44506"),("210332","210363")]);frozen["SUPERVISED65.py"]=s
m0=frozen["MACHINE64.py"];m,rels["MACHINE64.py"]=edits(m0,[(compact(pin(e0)),compact(pin(e))),(compact(pin(s0)),compact(pin(s))),('{"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}',compact(PROFILE)),("44504","44506"),("210332","210363"),("26768","26770")]);frozen["MACHINE64.py"]=m
tuplepin=lambda b:'('+str(len(b))+', "'+pin(b)["sha256"]+'")'
ci,rels["CI.template.py"]=edits(frozen["CI.template.py"],[(tuplepin(e0),tuplepin(e)),(tuplepin(m0),tuplepin(m)),('(118015, "9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3")','('+str(PROFILE["bytes"])+', "'+PROFILE["sha256"]+'")')]);frozen["CI.template.py"]=ci
a,rels["ADMIT_CURRENT_CI.py"]=edits(frozen["ADMIT_CURRENT_CI.py"],[('{"bytes":15866790,"sha256":"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}',compact(SOURCE)),('{"bytes":16441344,"sha256":"0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d"}',compact(IMAGE)),("44504","44506"),("210332","210363"),("exact38b5","exact8b83"),("complete38b5","complete8b83")]);frozen["ADMIT_CURRENT_CI.py"]=a
frozen["CONTROL_SOURCE_RELATIONS.json"]=enc(rels)
for n,b in frozen.items():
 if n.endswith(".py"):ast.parse(b);compile(b,n,"exec",dont_inherit=True,optimize=0)
 put("frozen/"+n,b)
driver0=old("RELEASE_CI.py")
driver,dr=edits(driver0,[
 ("current38b5_mov32_release_ci_v1","current8b83_mov32_f64_rank64_release_ci_v1"),
 ("runtime/current38b5_mov32_release_v1",RELEASE),
 ("current38b5-mov32","current8b83-mov32-f64-rank64"),
 ("exact38b5","exact8b83"),("published38b5","published8b83"),
 ('PARENT_PROFILE={"bytes":118015,"sha256":"e36b3a17e0f6aab92e1bf447cb21d31fc664f621c8777a9d40e6b276397160e0"}',"PARENT_PROFILE="+compact(pin(reference))),
 ('NEW_PROFILE={"bytes":118015,"sha256":"9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3"}',"NEW_PROFILE="+compact(PROFILE)),
 ('IMAGE={"bytes":16441344,"sha256":"0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d"}',"IMAGE="+compact(IMAGE)),
 ('SOURCE={"bytes":15866790,"sha256":"38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac"}',"SOURCE="+compact(SOURCE)),
 ("44504","44506"),("210332","210363"),
 ("ORIGINAL_PROFILE.json","REFERENCE_PREMOV32_PROFILE.json"),("ROOT_PREPARATION_RELATION.json","REFERENCE_PROFILE_BUILDER_RELATION.json"),
 ("entire retained historical before profile","entire declared two-field reference profile; never a historical execution"),
 ("complete original published compiler-binding inverse","complete explicit reference profile and actual builder inverse"),
 ('"retained_historical_before_profile":C.pin(prior)','"explicit_unexecuted_reference_before_profile":C.pin(prior),"reference_profile_historical_execution_claimed":False'),
 ('"original_published_compiler_binding_relation"','"explicit_reference_profile_builder_relation"')
])
ast.parse(driver);put("RELEASE_CI.py",driver);put("COMPLETE_DRIVER_DERIVATION.json",enc(dr))
pre0=old("CHECK_RELEASE_CI_PREFLIGHT.py")
driver_old=compact(pin(driver0));driver_new=compact(pin(driver))
pre,pr=edits(pre0,[(driver_old,driver_new),('"ADMIT_CURRENT_CI.py":"ORIGINAL_COMMON.py"','"ADMIT_CURRENT_CI.py":"PREVIOUS_ADMIT_CURRENT_CI.py"'),("ORIGINAL_PROFILE.json","REFERENCE_PREMOV32_PROFILE.json"),("ROOT_PREPARATION_RELATION.json","REFERENCE_PROFILE_BUILDER_RELATION.json"),("complete retained original38b5 compiler-binding bodies","complete explicit unexecuted reference and actual8b83 compiler-binding bodies")])
ast.parse(pre);put("CHECK_RELEASE_CI_PREFLIGHT.py",pre);put("COMPLETE_PREFLIGHT_DERIVATION.json",enc(pr))
oldmanifest=json.loads(old("CONTROL_INPUTS.json"));newmanifest=copy.deepcopy(oldmanifest)
newmanifest.update(schema="heptatorch.current8b83-mov32-f64-rank64.release-ci.complete-inputs.v1",source=SOURCE,profile=PROFILE,image=IMAGE,source_counts=COUNTS,source_reference_profile_origin=origin)
rows=[]
for r in oldmanifest["files"]:
 if r["path"].startswith("tools/current_runtime/current38b5_mov32_release_ci_v1/")or r["path"].startswith("runtime/current38b5_mov32_release_v1/"):continue
 rows.append(r)
for r in manifest["parts"]:
 b=read(REL/"release-v1"/r["path"],r);rows.append({"path":RELEASE+"/"+r["path"],**pin(b),"git_blob_sha":git(b)})
for name in("MANIFEST.json","INSTALL.py","ENTRY.py"):
 b=read(REL/"release-v1"/name);rows.append({"path":RELEASE+"/"+name,**pin(b),"git_blob_sha":git(b)})
for n in sorted(frozen):rows.append({"path":PREFIX+"/frozen/"+n,**pin(frozen[n]),"git_blob_sha":git(frozen[n])})
for n in("RELEASE_CI.py","CHECK_RELEASE_CI_PREFLIGHT.py","COMPLETE_DRIVER_DERIVATION.json"):
 b=(OUT/n).read_bytes();rows.append({"path":PREFIX+"/"+n,**pin(b),"git_blob_sha":git(b)})
need(len({r["path"]for r in rows})==len(rows),"unique full manifest paths")
newmanifest["files"]=rows;newmanifest["source_release_parts"]=[RELEASE+"/"+r["path"]for r in manifest["parts"]];mb=put("CONTROL_INPUTS.json",enc(newmanifest))
w0=read(OLD/"heptatorch-current38b5-mov32-release-four-stage-once-v1.yml",known[".github/workflows/heptatorch-current38b5-mov32-release-four-stage-once-v1.yml"])
w,wr=edits(w0,[("current38b5_mov32_release_ci_v1","current8b83_mov32_f64_rank64_release_ci_v1"),("runtime/current38b5_mov32_release_v1",RELEASE),("current38b5-mov32","current8b83-mov32-f64-rank64"),("Exact38b5 MOV32","Exact8b83 MOV32 F64 rank64"),("--manifest-bytes 28209 --manifest-sha256 c519c977795b959c4ec890244a154cd622559c328731df88b61af72a0a6e7650","--manifest-bytes "+str(len(mb))+" --manifest-sha256 "+pin(mb)["sha256"])])
need(json.loads(w)["on"]=={"push":{"branches":["main"],"paths":[PREFIX+"/TRIGGER.v1.json"]}},"only new explicit trigger")
put(WORKFLOW,w);put("COMPLETE_WORKFLOW_RELATION.json",enc(wr))
trigger=json.loads(old("TRIGGER.v1.json"));trigger.update(schema="heptatorch.current8b83-mov32-f64-rank64.release-four-original-stages.once-trigger.v1",identity="current8b83-mov32-f64-rank64-release-four-original-stages-v1",release=RELEASE,source=SOURCE,profile=PROFILE,image=IMAGE,prior_successful_exact_release_CI=53174234280,source_reference_profile_origin=origin)
del trigger["original_local_native_session"]
trigger["new_target_has_distinct_source_and_image_identity"]=True
put("TRIGGER.v1.json",enc(trigger))
# Keep precisely the complete common header and four original computational blocks.
def funcs(b):
 t=b.decode();tree=ast.parse(b);lines=t.splitlines(keepends=True)
 return {n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
need(frozen["CHECK_COMPLETE_ORIGINAL_HEADER.py"]==old("frozen/CHECK_COMPLETE_ORIGINAL_HEADER.py"),"whole original header checker")
for name in("MACHINE64.py","SUPERVISED65.py"):
 before=funcs(old("frozen/"+name));after=funcs(frozen[name])
 for fn in before:
  if fn=="main":continue
  need(after[fn]==before[fn],"unchanged full computational function "+name+":"+fn)
need(funcs(driver)["binding_relation"]==funcs(driver0)["binding_relation"]and funcs(driver)["whole_installed_image"]==funcs(driver0)["whole_installed_image"],"original binding and image-equality algorithms")
for path,row in READ.items():
 pth=Path(path);need(fields(pth.lstat())==row["physical_fields"]and pin(pth.read_bytes())=={k:row[k]for k in("bytes","sha256")},"full final input recheck")
report={"schema":"heptatorch.exact8b83-release-ci.complete-fixed-derivation.v1","status":"PASS_PREPARED_EXPLICIT_SOURCE_IMAGE_RELEASE_BINDINGS_ONLY","inputs":READ,"outputs":WRITTEN,"reference_profile_origin":origin,"complete_five_control_inverses":True,"all_nonmain_machine_and_supervisor_functions_unchanged":True,"header_whole_unchanged":True,"binding_relation_and_whole_image_algorithm_unchanged":True,"fulltwo_builder_constant_relation_unchanged":True,"source":SOURCE,"profile":PROFILE,"image":IMAGE,"source_counts":COUNTS,"original14_limits":CAPS,"workflow_dispatched":False,"native_compiler_or_HIA_model_started":False,"all_inputs_rechecked":True,"elapsed_seconds":time.monotonic()-start}
put("DERIVATION_REPORT.json",enc(report));print(json.dumps({"status":report["status"],"outputs":len(WRITTEN),"manifest":pin(mb),"driver":pin(driver),"preflight":pin(pre),"workflow":pin(w),"reference_profile":pin(reference)},sort_keys=True))


