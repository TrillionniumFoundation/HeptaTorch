#!/usr/bin/env python3
"""Freeze private candidate profile and identity-only controller derivations."""
import ast,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise AssertionError(m)
def put(n,b):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole source write");return pin(b)
def load(n):return(R/n).read_bytes()
base_raw=load("original/PROFILE.json");base=json.loads(base_raw)
patch_raw=load("SOURCE_PATCH.json");patch=json.loads(patch_raw)
local=json.loads(load("SOURCE_DERIVATION_ACTUAL.json"));checked=json.loads(load("checked-v2/REPORT.json"))
need(local["status"]=="PASS_NEW_V2_COMPLETE_SOURCE_STRUCTURE_ONLY"and checked["status"]=="PASS_NEW_V2_FULL_TYPED_BOUNDARY_CHECK","new candidate actual pure checks")
need(checked["after"]==pin(load("source/FUNCTION.after.hepta"))and checked["concrete_cases"]==4271 and checked["typed_mutants_rejected"]==13,"actual new whole-body proof")
changes=local["source_changes"];files=dict(base["files"])
for e in changes:
 need(files[e["path"]]==e["before"],"whole original file binding");files[e["path"]]=e["after"]
counts={"functions":4470,"blocks":44443,"instructions":210257,"units_planned":64}
index={"schema":"heptatorch.current110.capacity-leaf40.prepared-source.v2","status":"PREPARED_PRIVATE_SOURCE_CANDIDATE_ONLY",
 "baseline_profile":pin(base_raw),"baseline_source_origin_index":base["source_origin_index"],"source_patch":pin(patch_raw),
 "changed_members":changes,"unchanged_member_count":107,"files":files,"source_counts":counts,"external_call_occurrences":26562,
 "original14_limits":base["original14_limits"],"single_function":"u1524_rankn_leaf_state_valid",
 "function_before":pin(load("source/FUNCTION.before.hepta")),"function_after":pin(load("source/FUNCTION.after.hepta")),
 "protected_functions":patch["protected10"],"old_v1_after_identity_recovered":False,"old_v1_validation_inherited":False,
 "qualification":None,"full_SOURCE_admission":None,"native_build":None,"machine_readback":None,"numerical_regression":None}
iraw=enc(index);put("SOURCE_CANDIDATE_INDEX.json",iraw)
p=json.loads(base_raw);p.update(name="isolated-capacity-leaf40-v2-source110",files=files,source_counts=counts,source_origin_index=pin(iraw))
praw=enc(p);put("PROFILE.candidate.json",praw)
def derive(name,edits):
 original=load("original/"+name);current=original;steps=[]
 for label,a,b in edits:
  a=a.encode();b=b.encode();need(current.count(a)==1,"unique complete source edit "+label)
  at=current.index(a);new=current[:at]+b+current[at+len(a):]
  need(new[:at]+a+new[at+len(b):]==current,"whole inverse")
  steps.append({"label":label,"offset":at,"before":a.decode(),"after":b.decode(),"input":pin(current),"output":pin(new)})
  current=new
 old=ast.parse(original);new=ast.parse(current)
 of={n.name:ast.get_source_segment(original.decode(),n)for n in old.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 nf={n.name:ast.get_source_segment(current.decode(),n)for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(of==nf,"all complete original functions/classes unchanged")
 put("derived/"+name,current)
 put("inverses/"+name+".json",enc({"schema":"heptatorch.complete-positioned-source-inverse.v1","name":name,
  "before":{**pin(original),"whole_utf8":original.decode()},"after":{**pin(current),"whole_utf8":current.decode()},
  "steps":steps,"all_forward_and_reverse_checked":True,"all_original_functions_classes_identical":True}))
 return current
def line(name,v):return name+" = "+json.dumps(v)
e=derive("current110.py",[("private profile identity",line("EXPECTED_PROFILE",pin(base_raw)),line("EXPECTED_PROFILE",pin(praw)))])
sup=derive("current110_supervised65.py",[
 ("private entry identity",'EXPECTED_ENTRY=dict(bytes=11424,sha256="8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91")','EXPECTED_ENTRY=dict(bytes=%d,sha256="%s")'%(len(e),pin(e)["sha256"])),
 ("full private source count",'profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64)','profile["source_counts"]==dict(functions=4470,blocks=44443,instructions=210257,units_planned=64)'),
 ("actual rebuilt source census",'J["instructions"]==210404 and J["blocks"]==44441','J["instructions"]==210257 and J["blocks"]==44443')])
m=derive("current110_machine64.py",[
 ("private entry",line("EXPECTED_ENTRY",pin(load("original/current110.py"))),line("EXPECTED_ENTRY",pin(e))),
 ("private supervisor",line("EXPECTED_SUPERVISOR",pin(load("original/current110_supervised65.py"))),line("EXPECTED_SUPERVISOR",pin(sup))),
 ("private profile",line("EXPECTED_PROFILE",pin(base_raw)),line("EXPECTED_PROFILE",pin(praw))),
 ("complete new census",'EXPECTED_COUNTS = {"functions": 4470, "blocks": 44441, "instructions": 210404, "external_calls": 26562, "unit_count": 64}','EXPECTED_COUNTS = {"functions": 4470, "blocks": 44443, "instructions": 210257, "external_calls": 26562, "unit_count": 64}'),
 ("complete source census",'profile["source_counts"] == {"functions": 4470, "blocks": 44441, "instructions": 210404, "units_planned": 64}','profile["source_counts"] == {"functions": 4470, "blocks": 44443, "instructions": 210257, "units_planned": 64}'),
 ("new candidate source index",'profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}','profile["source_origin_index"] == '+json.dumps(pin(iraw)))])
for raw in(e,sup,m):ast.parse(raw)
prefix=load("original/current110_supervised65.py")
for raw in(prefix,sup):
 a=raw.index(b"def fresh_image_stack(");b=raw.index(b"\nassert sys.flags.isolated",a)
 need(pin(raw[a:b])=={"bytes":4475,"sha256":"fa2b8e21b81d1d6d7845a51dcb2e6cb25c1bb8064aba5995f8cae1f91b711259"},"complete original startup computation")
relation={"schema":"heptatorch.capacity-leaf40.profile-relation.v2","before":{**pin(base_raw),"whole_utf8":base_raw.decode()},"after":{**pin(praw),"whole_utf8":praw.decode()},
 "source_changes":changes,"source_counts":{"before":base["source_counts"],"after":counts},"source_origin":{"before":base["source_origin_index"],"after":pin(iraw)},
 "name":{"before":base["name"],"after":p["name"]},"original14_limits_unchanged":True,"original_tool_calls_unchanged":True,"original_supervised_gate_unchanged":True,"qualification":None}
put("PROFILE_WHOLE_RELATION.json",enc(relation))
report={"status":"PASS_EXACT_PRIVATE_IDENTITY_DERIVATION_ONLY","profile":pin(praw),"candidate_index":pin(iraw),"entry":pin(e),"supervisor":pin(sup),"machine":pin(m),
 "whole_source_edit_counts":[1,3,6],"all_original_functions_classes_identical":True,"native_build":None,"machine_execution":None}
put("BINDINGS_ACTUAL.json",enc(report));print(json.dumps(report,sort_keys=True))
