#!/usr/bin/env python3
"""Create a new exact D7 package changing only the compiler binding and its executed-builder constant."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,sys,time
sys.dont_write_bytecode=True
OLD_COMPILER="4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"
NEW_COMPILER="77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"
LINKER="9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"
PARENT_PROFILE=(86249,"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314")
COUNTS={"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def functions(text):
 return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 start=time.monotonic();cpu=time.process_time()
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent","entry","native-template","compiler","linker","bootstrap-report","output"):a.add_argument("--"+n,type=Path,required=True)
 x=a.parse_args();out=x.output.absolute();assert not out.exists();out.mkdir(parents=True)
 source_reader=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1/controls/RECOVER_ORIGINAL_ABI3_COMPILER_SOURCE.py")
 rr=source_reader.read_bytes();assert pin(rr)["bytes"]==8947 and pin(rr)["sha256"]=="58b9cc2f545a7cbb2989acd67fe340df1c2932a79dbe1676e2cffc8d10fda48b"
 R=importlib.util.module_from_spec(importlib.util.spec_from_loader("unchanged_whole_physical_reader",loader=None));R.__file__=str(source_reader);exec(compile(rr,str(source_reader),"exec",dont_inherit=True),R.__dict__)
 watched={}
 def read(p,want=None):
  raw,row=R.read(p,want);watched[str(p)]=row;return raw,row
 def write(p,raw,mode=0o644):
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:assert f.write(raw)==len(raw)
  p.chmod(mode);actual,row=R.read(p);assert actual==raw;return row
 ownraw,own=read(Path(__file__).resolve())
 pb,parent_fact=read(x.parent/"PROFILE.json",PARENT_PROFILE);profile=json.loads(pb);assert enc(profile)==pb
 assert profile["source_counts"]==COUNTS and len(profile["original14_limits"])==14
 assert profile["toolchain"]["compiler"]=={"bytes":704512,"sha256":OLD_COMPILER}
 assert profile["toolchain"]["linker"]=={"bytes":450560,"sha256":LINKER}
 assert profile["builder"]=={"path":"tools/current_runtime/build.py","bytes":18797,"sha256":"e918a00a34f8c20adb8fad2756ec825d3c7264d35f6bd06b0561c2af5488be59"}
 assert profile["expected_native_sha256"] is None and profile["runtime_qualified"] is False and profile["full_pytorch_rewrite_complete"] is False
 assert profile["original_supervised_gate"]=={"timeout_seconds":600,"memory_max_bytes":4294967296}
 assert profile["original_tool_calls"]=={"compiler":64,"linker":1,"per_call_timeout_seconds":120}
 members=dict(profile["files"])
 for role in ("builder","stack_inspector"):
  p=profile[role];assert p["path"]not in members;members[p["path"]]={"bytes":p["bytes"],"sha256":p["sha256"]}
 assert len(members)==112 and {p.relative_to(x.parent).as_posix() for p in x.parent.rglob("*")if p.is_file()}==set(members)|{"PROFILE.json"}
 package=out/"package";package.mkdir()
 rows=[];old_builder=None;new_builder=None
 for name,want in sorted(members.items()):
  rel=Path(name);assert not rel.is_absolute() and ".."not in rel.parts
  body,source=read(x.parent/rel,(want["bytes"],want["sha256"]));new=body
  if name==profile["builder"]["path"]:
   old_builder=body;before=('COMPILER = "'+OLD_COMPILER+'"').encode();after=('COMPILER = "'+NEW_COMPILER+'"').encode()
   assert body.count(before)==1;new=body.replace(before,after);assert new.replace(after,before)==body and len(new)==len(body)
   new_builder=new
  dest=write(package/rel,new);rows.append({"name":name,"original":source,"new":dest,"whole_bytes_equal":new==body})
 assert old_builder is not None and sum(not r["whole_bytes_equal"] for r in rows)==1
 source_raw,source_fact=read(x.parent/"source82/tools/current_runtime/source/runtime.hepta",(16237479,"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"))
 newprofile=json.loads(pb);newprofile["toolchain"]["compiler"]={"bytes":729088,"sha256":NEW_COMPILER};newprofile["builder"]["sha256"]=pin(new_builder)["sha256"]
 restored=json.loads(enc(newprofile));restored["toolchain"]["compiler"]=profile["toolchain"]["compiler"];restored["builder"]=profile["builder"];assert enc(restored)==pb
 np=enc(newprofile);new_profile_fact=write(package/"PROFILE.json",np)
 entry,entry_fact=read(x.entry,(11421,"5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f"))
 old_entry=entry.decode();old_marker='EXPECTED_PROFILE = {"bytes":86249,"sha256":"'+PARENT_PROFILE[1]+'"}'
 new_marker='EXPECTED_PROFILE = {"bytes":'+str(len(np))+',"sha256":"'+pin(np)["sha256"]+'"}'
 assert old_entry.count(old_marker)==1;new_entry=old_entry.replace(old_marker,new_marker)
 assert new_entry.replace(new_marker,old_marker)==old_entry and functions(old_entry)==functions(new_entry)
 entry_new=write(out/"ENTRY.py",new_entry.encode())
 bootstrap_raw,bootstrap_fact=read(x.bootstrap_report,(52349,"5204f96155c2ecd38c4c3f6d82d81600e5f19c8d8bd1dfe71a6aed9fc4a049e7"))
 bootstrap=json.loads(bootstrap_raw);assert bootstrap["status"]=="PASS_NATIVE_REL8_BOOTSTRAP_COMPONENT" and bootstrap["actual_native_processes"]==17 and bootstrap["self_hosted_generation1_equals_generation2"]is True
 compiler,compiler_fact=read(x.compiler,(729088,NEW_COMPILER));assert compiler_fact==bootstrap["new_compiler"]
 linker,linker_fact=read(x.linker,(450560,LINKER))
 tools=out/"toolchain";tools.mkdir();ct=write(tools/"stack-module-compiler",compiler,0o500);lt=write(tools/"stack-linker-session",linker,0o500)
 native,nt=read(x.native_template,(12203,"e0f8d060dd831b7c2e7f87939d43b26ceb9babd40cf93a976c239113f984caf2"))
 native_before=native.decode();native_after=native_before;edits=[]
 def edit(a,b):
  nonlocal native_after
  assert native_after.count(a)==1 and a!=b
  native_after=native_after.replace(a,b);edits.append({"before":a,"after":b,"occurrences":1})
 edit('PACKAGE=Path("/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/package")','PACKAGE=Path('+json.dumps(str(package))+')')
 edit('TOOLS=Path("/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain")','TOOLS=Path('+json.dumps(str(tools))+')')
 edit('OUT=Path("/tmp/heptatorch-root-integrated-runtime-v7/native65")','OUT=Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/runtime65-v1")')
 edit('EXPECTED_PROFILE={"bytes":86249,"sha256":"'+PARENT_PROFILE[1]+'"}','EXPECTED_PROFILE={"bytes":'+str(len(np))+',"sha256":"'+pin(np)["sha256"]+'"}')
 old_schema="heptatorch.integrated240d4341-sum-mean-constant.new-local-original65-diagnostic.v1"
 new_schema="heptatorch.rel8v2-exact240d4341.new-local-original65-diagnostic.v1";edit(old_schema,new_schema)
 inverse=native_after
 for e in reversed(edits):assert inverse.count(e["after"])==1;inverse=inverse.replace(e["after"],e["before"])
 assert inverse==native_before and functions(native_after.replace(new_schema,old_schema))==functions(native_before)
 ast.parse(native_after);compile(native_after,str(out/"RUN_NATIVE65.v1.py"),"exec",dont_inherit=True)
 native_new=write(out/"RUN_NATIVE65.v1.py",native_after.encode())
 assert {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(members)|{"PROFILE.json"}
 for path,fact in watched.items():assert R.read(Path(path))[1]==fact,path
 complete={"schema":"heptatorch.rel8.exact-D7-compiler-binding-complete-inverse.v2","original_profile_complete":pb.decode(),"new_profile_complete":np.decode(),
  "profile_fields_changed":["toolchain.compiler","builder.sha256"],"original_builder_complete":old_builder.decode(),"new_builder_complete":new_builder.decode(),
  "builder_edit":{"before":'COMPILER = "'+OLD_COMPILER+'"',"after":'COMPILER = "'+NEW_COMPILER+'"',"occurrences":1},
  "all112_file_relations":rows,"unchanged111_files":True,"complete_runtime_unchanged":source_fact,"source_counts":COUNTS,
  "original_entry_complete":old_entry,"new_entry_complete":new_entry,"entry_exact_edit":{"before":old_marker,"after":new_marker},
  "native_controller_before_complete":native_before,"native_controller_after_complete":native_after,"native_controller_edits":edits,
  "native_all_functions_equal_except_identity_schema":True,"complete_all_forward_and_inverse_equal":True,"original14_limits":profile["original14_limits"],
  "new_compiler_original17_report":bootstrap_fact,"new_compiler":compiler_fact,"linker_unchanged":linker_fact,
  "no_previous_physical_identity_or_native_qualification_inherited":True,"native_executed":False,"new_source_entry_gate_executed":False}
 cp=R.write_json(out/"COMPLETE_COMPILER_BINDING_RELATION.json",complete)
 report={"schema":"heptatorch.rel8.exact-D7-compiler-binding-construction.v2","status":"PASS_CONSTRUCTION_AND_WHOLE_INVERSE_ONLY","controller":own,"input_bindings_before_after":watched,
  "parent_profile":parent_fact,"new_profile":new_profile_fact,"new_entry":entry_new,"new_native_controller":native_new,"new_toolchain":{"compiler":ct,"linker":lt},
  "complete_relation":cp,"package_members":113,"unchanged111_files":True,"source":source_fact,"source_counts":COUNTS,"original14_limits":profile["original14_limits"],
  "native_executed":False,"source_entry_gate_executed":False,"new_runtime_qualified":False,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu}
 rp=R.write_json(out/"REPORT.json",report)
 print(json.dumps({"status":report["status"],"report":rp,"profile":pin(np),"native_controller":pin(native_after.encode()),"entry":pin(new_entry.encode()),"native_executed":False},sort_keys=True))
if __name__=="__main__":main()
