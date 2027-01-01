#!/usr/bin/env python3
"""Derive only actual PROFILE/control identity bindings for the fixed af72 source population."""
import hashlib,json,os,sys,types
from pathlib import Path
COMMON={"bytes":11433,"sha256":"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"}
p=Path(__file__).with_name("AF72_CI_COMMON.py");b=p.read_bytes()
if {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}!=COMMON:raise ValueError("whole common source")
C=types.ModuleType("_af72_fixed_common");C.__file__=str(p);exec(compile(b,str(p),"exec"),C.__dict__)
BASE_PROFILE={"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}
def generate(repo,head,package,formal,parent_package):
 repo=C.clean(repo);package=C.clean(package);formal=C.clean(formal);parent_package=C.clean(parent_package)
 baseline,base_row=C.committed(repo,head,C.PREFIX+"/dependencies/LOCAL_AF72_PROFILE.json",BASE_PROFILE);base=C.parse(baseline)
 raw,profile_row=C.read(package/"PROFILE.json");profile=C.parse(raw)
 C.need(len(raw)<=1048576,"original bounded complete profile")
 old=dict(base);new=dict(profile);old_derivation=old.pop("source_derivation");new_derivation=new.pop("source_derivation")
 C.need(C.enc(old)==C.enc(new),"same type-sensitive complete af72 profile except explicit new provenance")
 C.need(profile["original14_limits"]==C.CAPS and profile["source_counts"]=={"functions":4524,"blocks":44594,"instructions":210300,"units_planned":64}and profile["expected_native_sha256"]is None and not profile["runtime_qualified"]and not profile["full_pytorch_rewrite_complete"],"fixed source counts all caps and no inherited qualification")
 parent_raw,parent_row=C.read(parent_package/"PROFILE.json");parent=C.parse(parent_raw)
 reference,_=C.committed(repo,head,C.PREFIX+"/dependencies/LOCAL_C9A_PROFILE.json",{"bytes":41657,"sha256":"e935c9ffcc9f0680a0e271c490641638d90f16eca61ed6bf880210cde6bc4e8b"})
 reference=C.parse(reference);pa=C.parse(C.enc(parent));pr=C.parse(C.enc(reference))
 for key in("generator","complete_source_relation"):
  C.need(type(pa["source_derivation"][key])is dict and type(pr["source_derivation"][key])is dict,"explicit c9a provenance object")
  del pa["source_derivation"][key];del pr["source_derivation"][key]
 C.need(C.enc(pa)==C.enc(pr),"entire actual c9a parent unchanged outside exactly two provenance fields")
 C.need(new_derivation["parent_profile"]=={**C.pin(parent_raw),"git_blob_sha":C.git(parent_raw)} and C.enc(new_derivation["parent_source_derivation"])==C.enc(parent["source_derivation"]),"actual c9a parent PROFILE and complete inherited provenance")
 old_rest=C.parse(C.enc(old_derivation));new_rest=C.parse(C.enc(new_derivation))
 for key in("parent_profile","parent_source_derivation"):del old_rest[key];del new_rest[key]
 C.need(C.enc(old_rest)==C.enc(new_rest),"all remaining final96 source derivation fields type-sensitively identical")
 parent_source,parent_source_row=C.read(parent_package/"source82/tools/current_runtime/source/runtime.hepta",{"bytes":15662283,"sha256":"c9a069aa59f8e35ea53b35b52b5584ee9af95ad9125b4c5c5997bfc195c6ef2b"})
 C.need(new_derivation["parent_runtime"]=={**C.pin(parent_source),"git_blob_sha":C.git(parent_source)},"whole actual c9a parent runtime")
 files=dict(base["files"])
 for role in("builder","stack_inspector"):
  row=base[role];C.need(row["path"]not in files,"unique complete helper");files[row["path"]]=C.ident(row)
 C.need(len(files)==112,"all112 fixed non-profile files")
 expected=set(files)|{"PROFILE.json"}
 actual=set()
 for p in package.rglob("*"):
  C.need(not p.is_symlink(),"no source symlink")
  if p.is_file():actual.add(p.relative_to(package).as_posix())
 C.need(actual==expected,"whole113 membership")
 bindings={}
 for name,row in files.items():
  _,bindings[name]=C.read(package/name,row)
 C.need(C.ident(bindings["source82/tools/current_runtime/source/runtime.hepta"])==C.SOURCE,"entire exact af72 source")
 templates={};template_rows={}
 for name in("ENTRY.py","SUPERVISED65.py","MACHINE64.py","CI.py","CHECK_COMPLETE_ORIGINAL_HEADER.py"):
  source,row=C.committed(repo,head,C.PREFIX+"/"+name);templates[name]=source.decode();template_rows[name]=row
 results={};relations={}
 def transform(name,steps):
  before=templates[name];after=before;edits=[]
  for a,z,count in steps:
   C.need(after.count(a)==count,"unique complete control substitution "+name)
   after=after.replace(a,z);edits.append({"before":a,"after":z,"count":count})
  reverse=after
  for e in reversed(edits):
   C.need(reverse.count(e["after"])==e["count"],"complete inverse count")
   reverse=reverse.replace(e["after"],e["before"])
  C.need(reverse==before,"entire original control inverse")
  results[name]=after.encode();relations[name]={"before":template_rows[name],"after":C.pin(results[name]),"edits":edits,"complete_forward_inverse":True}
  return C.pin(results[name])
 def compact(p):return json.dumps(C.ident(p),separators=(",",":"))
 actual_pin=C.pin(raw)
 ep=transform("ENTRY.py",[('EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}',"EXPECTED_PROFILE = "+compact(actual_pin),1)])
 sp=transform("SUPERVISED65.py",[('EXPECTED_ENTRY = {"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}',"EXPECTED_ENTRY = "+compact(ep),1)])
 mp=transform("MACHINE64.py",[
 ('EXPECTED_ENTRY = {"bytes":11421,"sha256":"a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20"}',"EXPECTED_ENTRY = "+compact(ep),1),
 ('EXPECTED_SUPERVISOR = {"bytes":21943,"sha256":"8d41793fcc77ab5a46cf456c02705509b62242b9975219ed4ee96b44d10aa752"}',"EXPECTED_SUPERVISOR = "+compact(sp),1),
 ('EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}',"EXPECTED_PROFILE = "+compact(actual_pin),1),
 ('profile["source_counts"] == {"functions": 4483, "blocks": 44388, "instructions": 210013, "units_planned": 64}','profile["source_counts"] == {"functions": 4524, "blocks": 44594, "instructions": 210300, "units_planned": 64}',1)])
 def tuple_text(p):return "("+str(p["bytes"])+', "'+p["sha256"]+'")'
 steps=[
 ('ENTRY = "tools/current_runtime/currentaf72_native22_once_v1/ENTRY.py"',"ENTRY = "+json.dumps(str(formal/"ENTRY.py")),1),
 ('PROFILE = "runtime/currentaf72_native22_once_v1/PROFILE.json"',"PROFILE = "+json.dumps(str(package/"PROFILE.json")),1),
 ('MACHINE = "tools/current_runtime/currentaf72_native22_once_v1/MACHINE64.py"',"MACHINE = "+json.dumps(str(formal/"MACHINE64.py")),1),
 ('ENTRY_PIN = (11421, "a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20")',"ENTRY_PIN = "+tuple_text(ep),1),
 ('PROFILE_PIN = (49864, "3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d")',"PROFILE_PIN = "+tuple_text(actual_pin),1),
 ('MACHINE_PIN = (42183, "f34dedd93d664c597364539ec9c86e801167c58e60170641b352c7aae1970afa")',"MACHINE_PIN = "+tuple_text(mp),1)]
 literal='"runtime/currentaf72_native22_once_v1"';steps.append((literal,json.dumps(str(package)),templates["CI.py"].count(literal)))
 cp=transform("CI.py",steps)
 old='(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)'
 extended=old[:-1]+"|native22)"
 text=results["CI.py"].decode();C.need(text.count(old)==1,"one exact original service selector")
 resource_text=text.replace(old,extended)
 C.need(resource_text.replace(extended,old)==text,"entire resource service selector inverse")
 results["CI_NATIVE22_RESOURCES.py"]=resource_text.encode()
 relations["CI_NATIVE22_RESOURCES.py"]={"before_derived_CI":cp,"after":C.pin(results["CI_NATIVE22_RESOURCES.py"]),"edits":[{"before":old,"after":extended,"count":1}],"complete_forward_inverse":True}
 results["CHECK_COMPLETE_ORIGINAL_HEADER.py"]=templates["CHECK_COMPLETE_ORIGINAL_HEADER.py"].encode()
 for row in bindings.values():C.same(row)
 C.same(profile_row);C.same(parent_row);C.same(parent_source_row)
 return results,{"schema":"heptatorch.af72.actual-new-profile-formal-control-derivation.v1","head":head,"package":str(package),"formal":str(formal),"profile":profile_row,"baseline_profile":base_row,"actual_parent_profile":parent_row,"actual_parent_runtime":parent_source_row,"all112_nonprofile_files_fixed":bindings,"only_profile_provenance_changed":True,"old_profile_provenance":old_derivation,"new_profile_provenance":new_derivation,"controls":relations,"all_original14_caps":C.CAPS,"actual_native_executed":False,"qualification_inherited":False}
def materialize(repo,head,package,formal,parent_package):
 results,proof=generate(repo,head,package,formal,parent_package);C.need(not formal.exists(),"new complete formal controls")
 formal.mkdir(parents=True)
 rows={name:C.put(formal/name,b)for name,b in results.items()}
 proof_row=C.dump(formal/"COMPLETE_CONTROL_RELATION.json",proof)
 return {"controls":rows,"relation":proof_row,"profile":proof["profile"],"all112_nonprofile_files_fixed":proof["all112_nonprofile_files_fixed"]}
