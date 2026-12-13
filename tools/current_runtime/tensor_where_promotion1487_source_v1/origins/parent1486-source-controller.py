#!/usr/bin/env python3
"""Source-only where162 with retained actual48; all127 ancestor diagnostics and own37 intact."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-where1486-complete-source-payload-v1.json")
PAYLOAD_SHA="1f8ac2bb02a1b5d58a619a5acbd9b2074faa669aeee92ae7dc7a6c3f53a0b806"  # Complete reviewed source/evidence payload; no product execution.
Q=T/"tensor_masked_scatter_v4"
O=B/"tensor-where1486-draft-v1/source-v1"
WHERE_Q=T/"tensor_where_source_v1"
READS={}
BOUNDED=None
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"complete stable input")
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 meta=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in READS or READS[str(path)]==meta,"stable input identity");READS[str(path)]=meta;return raw
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path,sha(raw))==raw and stat.S_IMODE(path.stat().st_mode)==mode,"published bytes and explicit mode")
def dump(path,value):
 if BOUNDED is None:
  write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode());return
 path=Path(path)
 groups=(O/"original1457-controls",O/"original1467-controls",O/"controls",O/"where-controls")
 group=path.parent if path.parent in groups else path.parent.parent
 tracked=path.name=="report.json"and group in groups
 label=(group.name+"-"+("aggregate"if path.parent==group else path.parent.name))if tracked else None
 if tracked:BOUNDED.phase("before-"+label)
 BOUNDED.dump(path,value)
 if tracked:BOUNDED.phase("after-"+label)
def load(path,pin,name):
 raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","resource.prlimit","resource.setrlimit"):raise RuntimeError("source-only refuses execution or resource change")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("source-only refuses Torch")
def module_inverse(before,after,derivation,label):
 need(type(before)is bytes and type(after)is bytes,"whole module byte operands")
 forward=before
 for edit in derivation["edits"]:
  old=edit["before"].encode();new=edit["after"].encode()
  need(type(edit["count"])is int and edit["count"]==1 and old!=new and forward.count(old)==1,label+" exact forward occurrence")
  forward=forward.replace(old,new,1)
 need(forward==after,label+" complete forward reconstruction")
 reverse=after
 for edit in reversed(derivation["edits"]):
  old=edit["before"].encode();new=edit["after"].encode()
  need(reverse.count(new)==1,label+" exact inverse occurrence");reverse=reverse.replace(new,old,1)
 need(reverse==before,label+" whole original restored")
 return dict(original_bytes=len(before),original_sha256=sha(before),derived_bytes=len(after),derived_sha256=sha(after),edits=len(derivation["edits"]),complete_forward=True,complete_inverse=True)
def local_derivations(pins,original_controller):
 origin=read(Q/"origins/masked160-source-controller.py",pins["origins/masked160-source-controller.py"])
 need(origin==original_controller and sha(origin)=="198af5ded4f276cddc45b3a9cbc4867b94e40b4666abda6dddc6abe028bca310","entire frozen1467 controller")
 inherited=load(Q/"origins/masked160-source-controller.py",pins["origins/masked160-source-controller.py"],"masked161_complete_original1467_controller")
 old_contract=json.loads(read(inherited.Q/"source-contract.json","d6a8ca20df4d71aa2bae8da9c906ddce154d2d0df1ec92ab769fa3675d5c8efe"))
 need(old_contract["functions"]==1467 and old_contract["source_sha256"]=="3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b","actual whole original1467 source")
 original1457=read(B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1.py","5e6a7f66dd1d280a83176e785068c97ed22fa28b471f42450dc5115365956bf9")
 old_inverses=inherited.local_derivations(old_contract["local_inputs"],original1457)
 for path,row in tuple(inherited.READS.items()):
  raw=read(path,row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"all original1467 derivation inputs physically bound")
 outcomes={}
 for label,before_name,after_name,derivation_name,old_sha,count in(
  ("project","origins/masked160-project.py","project.py","project-derivation.json","159c74c94f8ed6151666e65685796cfc09581e556f2c2f9f3d8f4dc1734cabcc",19),
  ("source_controls","origins/masked160-source-controls.py","source_controls.py","source-controls-derivation.json","b56c4057f18cd56daf0f216f8071709b3beb2da671f133ba03ee74f3c6bb233f",14)):
  before=read(Q/before_name,pins[before_name]);after=read(Q/after_name,pins[after_name]);d=json.loads(read(Q/derivation_name,pins[derivation_name]))
  need(before==read(inherited.Q/after_name,old_sha)and d["original_complete_text"].encode()==before,"whole original module physically and textually bound")
  need(d["derived_complete_text"].encode()==after,"whole new module retained")
  result=module_inverse(before,after,d,"whole1467-to161 "+label)
  need(result["original_sha256"]==old_sha and result["derived_sha256"]==d["derived"]["sha256"]and result["edits"]==count,"full module endpoints and complete edit count")
  intermediate=before
  for edit in d["edits"][:8]:
   old=edit["before"].encode();new=edit["after"].encode()
   need(edit["count"]==1 and intermediate.count(old)==1,"original inactive161 exact edit occurrence");intermediate=intermediate.replace(old,new,1)
  expected_intermediate={"project":(14521,"032ca829927fc0adc45b436fbb53809231c1780f372fe71931b9a8719621788b"),"source_controls":(27911,"f380d495e7ce35e3dde69a8645bf1b7eae024f5a96189d2e7daf8f65748ca220")}[label]
  need((len(intermediate),sha(intermediate))==expected_intermediate and d["inactive_intermediate"]["edits_from_parent"]==8 and d["inactive_intermediate"]["bytes"]==len(intermediate)and d["inactive_intermediate"]["sha256"]==sha(intermediate),"entire previously reviewed inactive161 intermediate unchanged")
  result["inactive_intermediate"]=dict(bytes=len(intermediate),sha256=sha(intermediate),original_edits=8,semantic_revision_edits=5)
  failed=before
  for item in d["edits"][:13]:
   old=item["before"].encode();new=item["after"].encode();need(item["count"]==1 and failed.count(old)==1,"failed-v2 module exact reconstruction");failed=failed.replace(old,new,1)
  expected_failed={"project":(25234,"a836dbd291cad3e63f7ee8863e37eebd6cf80cf31a88c82f490fd0976216207d"),"source_controls":(31388,"78ae2c4dd18b5e75226cf6694c3c418a5500eaec9760f34833e4e318a4d3bc92")}[label]
  need((len(failed),sha(failed))==expected_failed and d["failed_source_v2_intermediate"]["complete_text"].encode()==failed and d["failed_source_v2_intermediate"]["edits_from_parent"]==13,"whole actual failed-v2 module retained")
  need(read(T/"tensor_masked_scatter_v2"/after_name,expected_failed[1])==failed and stat.S_IMODE((T/"tensor_masked_scatter_v2"/after_name).lstat().st_mode)==0o644,"old failed-v2 module physical bytes and mode unchanged")
  result["failed_source_v2_intermediate"]=dict(bytes=len(failed),sha256=sha(failed),original_edits=13,separator_revision_edits=5 if label=="project"else 1,bounded_namespace_edits=1 if label=="project"else 0,actual_SOURCE_status="FAILED1")
  cancelled=before
  prefix=18 if label=="project"else 14
  for item in d["edits"][:prefix]:
   old=item["before"].encode();new=item["after"].encode();need(item["count"]==1 and cancelled.count(old)==1,"cancelled-v3 exact whole module reconstruction");cancelled=cancelled.replace(old,new,1)
  expected_cancelled={"project":(26835,"4fd157a28e478099669463b5545d7e1ba3dac264d114bf0defb42f8a4af938fb"),"source_controls":(31388,"3f997e78436021c0fa47020450cdcb88e27f250f1c583627888f20b1a08685ce")}[label]
  need((len(cancelled),sha(cancelled))==expected_cancelled and cancelled==read(T/"tensor_masked_scatter_v3"/after_name,expected_cancelled[1]),"complete cancelled-v3 module physical bytes")
  if label=="project":need(cancelled==read(Q/"history/cancelled-v3/project.py",pins["history/cancelled-v3/project.py"])and d["cancelled_source_v3_intermediate"]["complete_text"].encode()==cancelled,"entire cancelled-v3 project retained")
  else:need(cancelled==after,"own source controls completely unchanged from cancelled-v3")
  result["cancelled_source_v3_intermediate"]=dict(bytes=len(cancelled),sha256=sha(cancelled),original_edits=prefix,actual_state="cancelled",exit_code=-9,cause="UNKNOWN",qualification_transferred=False)
  outcomes[label]=result
 before=read(Q/"origins/masked160-source-contract-template.json",pins["origins/masked160-source-contract-template.json"])
 after=read(Q/"source-contract-template.json",pins["source-contract-template.json"])
 d=json.loads(read(Q/"contract-template-derivation.json",pins["contract-template-derivation.json"]))
 need(before==read(inherited.Q/"source-contract-template.json",old_contract["local_inputs"]["source-contract-template.json"]),"entire original1467 contract template")
 need(d["original_complete_text"].encode()==before and d["derived_complete_text"].encode()==after and d["original"]["sha256"]==sha(before)and d["derived"]["sha256"]==sha(after)and d["whole_source_contract_replacement"]is True and d["qualification_transferred"]is False,"complete contract before/after inverse")
 old_template=d["inactive_intermediate"]["complete_text"].encode()
 need(len(old_template)==3497 and sha(old_template)=="900db6533d5721dc660feae136ae9f7f07ce01a1c8c369158053781a79a9925a","entire original false-contract template retained")
 outcomes["contract_template"]=dict(original_bytes=len(before),original_sha256=sha(before),derived_bytes=len(after),derived_sha256=sha(after),whole_original_retained=True,whole_derived_retained=True,inactive_intermediate_bytes=len(old_template),inactive_intermediate_sha256=sha(old_template))
 failed_template=d["failed_source_v2_intermediate"]["complete_text"].encode()
 need(len(failed_template)==8675 and sha(failed_template)=="b4f73547f9606317a8efbe13f78e9420db8faff4cedbc535fb3ee46d7eb48cc9"and failed_template==read(Q/"history/failed-v2/source-contract-template.json",pins["history/failed-v2/source-contract-template.json"])and failed_template==read(T/"tensor_masked_scatter_v2/source-contract-template.json",sha(failed_template)),"entire actual failed-v2 source template unchanged")
 outcomes["contract_template"]["failed_source_v2_intermediate"]=dict(bytes=len(failed_template),sha256=sha(failed_template),actual_SOURCE_status="FAILED1")
 def diagnostic_body(raw):
  begin=raw.index(b"def diagnostic_encode(");end=raw.index(b"def run(",begin);return raw[begin:end]
 need(diagnostic_body(read(Q/"source_controls.py",pins["source_controls.py"]))==diagnostic_body(read(Q/"origins/masked160-source-controls.py",pins["origins/masked160-source-controls.py"])),"all original typed diagnostics unchanged")
 own=load(Q/"source_controls.py",pins["source_controls.py"],"masked161_own_controls_definitions_only")
 parent=load(Q/"origins/masked160-source-controls.py",pins["origins/masked160-source-controls.py"],"masked161_original1467_controls_definitions_only")
 need(len(own.MUTATIONS)==48 and len(parent.MUTATIONS)==36,"all complete new48 and original36 control definitions")
 for item in own.MUTATIONS:
  before=read(Q/item["path"],pins[item["path"]]);old=item["before"].encode();new=item["after"].encode()
  need(item["count"]==1 and old!=new and before.count(old)==1 and len(before)==item["before_bytes"]and sha(before)==item["before_sha256"],"one complete source mutation")
  after=before.replace(old,new,1)
  need(after.count(new)==1 and after.replace(new,old,1)==before and len(after)==item["after_bytes"]and sha(after)==item["after_sha256"],"whole mutated body and complete inverse")
 return dict(own_modules=outcomes,complete_original1467_source_inverses=old_inverses,own_source_variants=48,own_identity_refusals_planned=96,original1467_source_variants=36,original1467_identity_refusals_planned=72,original1457_source_variants=40,original1457_identity_refusals_planned=80,original1445_source_variants=20,original1445_identity_refusals_planned=40,diagnostic_functions_unchanged=True,all48_own_mutation_body_inverses_verified=True,numerical_qualification_transferred=False,semantic_or_native_execution=False)
def cancelled_v3_custody(pins):
 old_payload_path=B/"continuation-inputs/scope-masked-scatter1475-complete-source-payload-v3.json"
 old_payload=json.loads(read(old_payload_path,"b3079513caa7f9820c7017f80b870a3e8794dde06c48a889aa36ef274e9c135a"))
 oldQ=T/"tensor_masked_scatter_v3"
 need(old_payload["directory"]==str(oldQ)and old_payload["preparation_files"]==63,"complete original63 cancelled-v3 source")
 original_names=set();unchanged=0
 changed={"README.md","project.py","project-derivation.json","source-contract-template.json","contract-template-derivation.json","generation/project.js"}
 for row in old_payload["files"]:
  name=row["name"];need(name not in original_names and not Path(name).is_absolute()and".."not in Path(name).parts,"original unique source path");original_names.add(name)
  raw=read(oldQ/name,row["sha256"]);need(raw==row["text"].encode()and len(raw)==row["bytes"]and stat.S_IMODE((oldQ/name).lstat().st_mode)==row["mode"],"all original63 complete bytes and modes")
  if name not in changed:
   need(raw==read(Q/name,pins[name])and stat.S_IMODE((Q/name).lstat().st_mode)==row["mode"],"every unchanged prior source byte and mode");unchanged+=1
  else:
   need(raw==read(Q/"history/cancelled-v3"/name,pins["history/cancelled-v3/"+name]),"complete changed prior module retained")
 need(len(original_names)==63 and unchanged==57 and set(old_payload["local_inputs"])==original_names,"all63 prior source files accounted")
 need({p.relative_to(oldQ).as_posix()for p in oldQ.rglob("*")if p.is_file()}==original_names|{"source-contract.json"}and all(not p.is_symlink()for p in oldQ.rglob("*")),"exact cancelled original source directory")
 old_contract=json.loads(read(oldQ/"source-contract.json","72ee998c7ecbdd6bfe432bb4e353ae911e5f0813a24352a4fdec21aa73311199"))
 need(old_contract["local_inputs"]==old_payload["local_inputs"]and old_contract["local_modes"]=={r["name"]:r["mode"]for r in old_payload["files"]}and old_contract["functions"]==1475 and old_contract["source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a","cancelled physical contract identity only, not completion")
 for name,path,pin in(
  ("source-controller.py",B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3.py","dbf48e016f30a559af056ff08af8958c0cb82576cc638cca439310302417f2df"),
  ("source-controller-derivation.json",B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3-derivation.json","033cdbdc927112aa519c7dc68e5592b2f9f09411e96115c3b20e31f2e1d01cfb")):
  need(read(path,pin)==read(Q/"history/cancelled-v3"/name,pins["history/cancelled-v3/"+name]),"original cancelled controller full physical bytes unchanged")
 return dict(job_id="1a26de3705a-10ced-11a01",state="cancelled",exit_code=-9,cause="UNKNOWN",original_files=63,whole_unchanged_files=57,complete_changed_histories=6,all_original_files_physically_rechecked=True,SOURCE_success_transferred=False)
def complete_ancestor_controls():
 # Q is the immutable existing1475 directory. This function never installs it.
 controller=read(B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v4.py","5882b87e4fe54a179352a6716edf04af4aa708f47465a333647fa29a2ad2bb94")
 payload=json.loads(read(B/"continuation-inputs/scope-masked-scatter1475-complete-source-payload-v4.json","52a33c9e3ca46ae7f24c29470b9595f4cb95419018e1ef939447f05712a6f597"))
 need(payload["directory"]==str(Q)and payload["expected_functions"]==1475 and payload["expected_parent_functions"]==1467 and payload["semantic_reference_frozen"]is True,"unchanged actual1475 payload identity")
 derivation_path=B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v4-derivation.json"
 derivation=json.loads(read(derivation_path))
 original1467_controller=read(B/"continuation-inputs/prepare-scope-masked-select1467-complete-source-v2.py","198af5ded4f276cddc45b3a9cbc4867b94e40b4666abda6dddc6abe028bca310")
 need(derivation["original_complete_text"].encode()==original1467_controller and derivation["derived"]["sha256"]==sha(controller),"whole original1467 controller and exact own endpoint")
 controller_inverse=module_inverse(original1467_controller,controller,derivation,"source-controller1467-to1475")
 inactive_controller=original1467_controller
 for edit in derivation["edits"][:32]:
  old=edit["before"].encode();new=edit["after"].encode()
  need(edit["count"]==1 and inactive_controller.count(old)==1,"original inactive161 controller forward occurrence");inactive_controller=inactive_controller.replace(old,new,1)
 need(len(inactive_controller)==33330 and sha(inactive_controller)=="0d5311f5b9b2ff4d2d7a46ad624577e10b2f0adac0fe903e00cf4c7aa1c49239","entire old inactive161 controller recovered before new revision")
 need(derivation["inactive_intermediate"]["sha256"]==sha(inactive_controller)and derivation["inactive_intermediate"]["edits_from_parent"]==32,"complete controller provenance intermediate")
 controller_inverse["inactive_intermediate"]=dict(bytes=len(inactive_controller),sha256=sha(inactive_controller),original_edits=32)
 failed_controller=original1467_controller
 for edit in derivation["edits"][:48]:
  old=edit["before"].encode();new=edit["after"].encode();need(edit["count"]==1 and failed_controller.count(old)==1,"whole failed-v2 controller reconstruction");failed_controller=failed_controller.replace(old,new,1)
 need(len(failed_controller)==36225 and sha(failed_controller)=="97de682bc9e6c598a6dc002eb7fc708905d8c60bc4a918bf839a768816714efa"and derivation["failed_source_v2_intermediate"]["complete_text"].encode()==failed_controller and derivation["failed_source_v2_intermediate"]["edits_from_parent"]==48,"entire actual failed-v2 controller retained")
 need(failed_controller==read(B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v2.py",sha(failed_controller)),"old failed controller physical bytes unchanged")
 controller_inverse["failed_source_v2_intermediate"]=dict(bytes=len(failed_controller),sha256=sha(failed_controller),original_edits=48,actual_SOURCE_status="FAILED1")
 cancelled_controller=original1467_controller
 for edit in derivation["edits"][:57]:
  old=edit["before"].encode();new=edit["after"].encode();need(edit["count"]==1 and cancelled_controller.count(old)==1,"cancelled-v3 controller full reconstruction");cancelled_controller=cancelled_controller.replace(old,new,1)
 need(len(cancelled_controller)==39277 and sha(cancelled_controller)=="dbf48e016f30a559af056ff08af8958c0cb82576cc638cca439310302417f2df"and derivation["cancelled_source_v3_intermediate"]["complete_text"].encode()==cancelled_controller and derivation["cancelled_source_v3_intermediate"]["edits_from_parent"]==57,"entire actual cancelled-v3 controller retained")
 need(cancelled_controller==read(B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v3.py",sha(cancelled_controller)),"old cancelled-v3 controller physical bytes unchanged")
 controller_inverse["cancelled_source_v3_intermediate"]=dict(bytes=len(cancelled_controller),sha256=sha(cancelled_controller),original_edits=57,actual_state="cancelled",exit_code=-9,cause="UNKNOWN",qualification_transferred=False)

 original1457_controller=read(B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1.py","5e6a7f66dd1d280a83176e785068c97ed22fa28b471f42450dc5115365956bf9")
 parent1475_contract_raw=read(Q/"source-contract.json","53855b6c0b12280248de7cd6c3cfe094287bdcecd671467f756b54a6a783880f")
 parent1475_contract=json.loads(parent1475_contract_raw)
 pins=parent1475_contract["local_inputs"];names=set(pins)
 need(pins==payload["local_inputs"]and parent1475_contract["local_modes"]=={r["name"]:r["mode"]for r in payload["files"]},"all original79 files plus actual contract")
 for row in payload["files"]:
  name=row["name"];raw=read(Q/name,pins[name])
  need(raw==row["text"].encode()and len(raw)==row["bytes"]and stat.S_IMODE((Q/name).lstat().st_mode)==row["mode"],"complete actual parent source and mode")
 need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in Q.rglob("*")),"all original80 source files and no additions")
 cancelled_custody=cancelled_v3_custody(pins)
 BOUNDED.phase("cancelled-v3-original63-custody-complete",release=True)
 source_inverses=local_derivations(pins,original1467_controller)
 BOUNDED.phase("complete-source-module-inverses")
 p=load(Q/"project.py",pins["project.py"],"masked161_fixed_source_project")
 need(p.HERE==Q and p.CONFIG["source_sha256"]==payload["expected_source_sha256"]and p.CONFIG["source_bytes"]==payload["expected_source_bytes"],"complete own source identity")
 parent1467_contract_raw=read(p.PARENT_DIRECTORY/"source-contract.json",p.CONFIG["parent_contract_sha256"]);parent1467_contract=json.loads(parent1467_contract_raw)
 need(parent1467_contract["source_sha256"]==p.CONFIG["parent_source_sha256"]and parent1467_contract["source_bytes"]==p.CONFIG["parent_source_bytes"]and parent1467_contract["functions"]==1467,"actual whole1467 contract")
 for name,pin in parent1467_contract["local_inputs"].items():
  read(p.PARENT_DIRECTORY/name,pin);need(stat.S_IMODE((p.PARENT_DIRECTORY/name).lstat().st_mode)==parent1467_contract["local_modes"][name],"all exact1467 parent physical modes")
 previous1467=load(p.PARENT_DIRECTORY/"project.py",p.CONFIG["parent_project_sha256"],"masked161_original1467_project")
 previous1467_inputs=previous1467.verify_inputs(read);parent1467=read(p.PARENT,p.CONFIG["parent_source_sha256"])
 need(len(parent1467)==p.CONFIG["parent_source_bytes"]and sha(parent1467)==payload["expected_parent_sha256"],"complete actual1467 parent extent")
 parent1467_proof=previous1467.verify_source(parent1467,read)
 need(parent1467_proof["functions"]==1467 and parent1467_proof["source_sha256"]==sha(parent1467)and parent1467_proof["source_bytes"]==len(parent1467),"complete unchanged1467 verifier identity")
 for key in("complete_parent_inverse","complete_public_entry_unchanged","complete_previous_dispatcher_alias","complete_response_emitter_inverse"):
  need(parent1467_proof[key]is True,"all inherited1467 semantic source predicates: "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(parent1467_proof[key]is False,"all inherited1467 explicit qualification boundaries: "+key)
 need(parent1467_proof["parent_functions"]==1457 and parent1467_proof["unchanged_parent_functions"]==1456,"all original1467 source denominators")
 parent_contract_raw=read(previous1467.PARENT_DIRECTORY/"source-contract.json",previous1467.CONFIG["parent_contract_sha256"]);parent_contract=json.loads(parent_contract_raw)
 need(parent_contract["source_sha256"]==previous1467.CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==previous1467.CONFIG["parent_source_bytes"]and parent_contract["functions"]==1457,"actual whole1457 contract")
 for name,pin in parent_contract["local_inputs"].items():
  read(previous1467.PARENT_DIRECTORY/name,pin);need(stat.S_IMODE((previous1467.PARENT_DIRECTORY/name).lstat().st_mode)==parent_contract["local_modes"][name],"all exact parent physical modes")
 previous=load(previous1467.PARENT_DIRECTORY/"project.py",previous1467.CONFIG["parent_project_sha256"],"masked160_original1457_project")
 previous_inputs=previous.verify_inputs(read);parent=read(previous1467.PARENT,previous1467.CONFIG["parent_source_sha256"])
 need(len(parent)==previous1467.CONFIG["parent_source_bytes"]and sha(parent)==previous1467.CONFIG["parent_source_sha256"],"complete actual1457 parent extent")
 parent_proof=previous.verify_source(parent,read)
 need(parent_proof["functions"]==1457 and parent_proof["source_sha256"]==sha(parent)and parent_proof["source_bytes"]==len(parent),"complete unchanged1457 verifier identity")
 for key in("complete_parent_inverse","complete_component158_inverse","complete_component159_inverse","all12_component_bodies_unchanged","complete_public_entry_unchanged","both_previous_command_aliases_complete"):
  need(parent_proof[key]is True,"all inherited1457 semantic source predicates: "+key)
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","combined_runtime_qualified"):
  need(parent_proof[key]is False,"all inherited explicit qualification boundaries: "+key)
 need(parent_proof["parent_functions"]==1445 and parent_proof["unchanged_parent_functions"]==1444 and set(parent_proof["component_proofs"])=={"158","159"},"all old source and component denominators")
 need(parent1467_proof["parent_proof"]==parent_proof and previous1467.recover_parent(parent1467,read)==parent,"entire original1467-to1457 proof and inverse unchanged")
 original1467_d_raw=read(B/"continuation-inputs/prepare-scope-masked-select1467-complete-source-v2-derivation.json",parent1467_contract["source_controller_derivation_sha256"]);original1467_d=json.loads(original1467_d_raw)
 original1467_controller_inverse=module_inverse(original1457_controller,original1467_controller,original1467_d,"source-controller1457-to1467 unchanged")
 original1457_d=json.loads(read(B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1-derivation.json",parent_contract["source_controller_derivation_sha256"]))
 original159_controller=read(B/"continuation-inputs/prepare-runtime-nonzero159-complete-source-v1.py","33e29c503b09ee97bdaa78f1d559a8f6d12c0eef3d720188c3837c40e1479523")
 need(original1457_d["original_complete_text"].encode()==original159_controller and original1457_d["derived"]["sha256"]==sha(original1457_controller),"whole actual parent controller ancestry")
 previous_controller_inverse=module_inverse(original159_controller,original1457_controller,original1457_d,"source-controller159-to1457 unchanged")
 common1445_contract=json.loads(read(previous.PARENT_DIRECTORY/"source-contract.json",previous.CONFIG["parent_contract_sha256"]))
 common1445=load(previous.PARENT_DIRECTORY/"project.py",previous.CONFIG["parent_project_sha256"],"masked160_original1445_project")
 common1445_source=previous.recover_parent(parent,read)
 need(common1445_source==read(previous.PARENT,previous.CONFIG["parent_source_sha256"])and len(common1445.functions(common1445_source))==1445,"whole physically bound common1445 recovery")
 ancestor_sources={"1457":parent,"1445":common1445_source}
 for label,row in previous.CONFIG["components"].items():
  recovered=previous.recover_component(parent,label,read);need(recovered==read(Path(row["source_path"]),row["source_sha256"])and len(recovered)==row["source_bytes"],"whole physically bound original component "+label);ancestor_sources[label]=recovered
 original1445_controller=read(B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1.py","c3275e3187e868084172ad4f0996d6bb363a56cab6f119ed31208cd0faf58b03")
 original1445_d_raw=read(B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1-derivation.json",common1445_contract["source_controller_derivation_sha256"]);original1445_d=json.loads(original1445_d_raw)
 restored=original1445_controller
 for edit in reversed(original1445_d["edits"]):
  old=edit["before"].encode();new=edit["after"].encode();need(type(edit["count"])is int and edit["count"]>0 and restored.count(new)==edit["count"],"original1445-to1433 whole inverse occurrence");restored=restored.replace(new,old)
 original1433=read(previous.PARENT_DIRECTORY/"origins/component1433-source-controller.py","4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7")
 need(restored==original1433 and original1445_d["original_complete_text"].encode()==restored,"entire original1433 source controller recovered")
 forward=restored
 for edit in original1445_d["edits"]:
  old=edit["before"].encode();new=edit["after"].encode();need(forward.count(old)==edit["count"],"original1445 whole forward occurrence");forward=forward.replace(old,new)
 need(forward==original1445_controller,"entire original1445 controller restored forward")
 BOUNDED.phase("complete-original-ancestor-proofs",release=True)
 inputs={Q/name:read(Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent1467
 candidate=p._construct(inputs);need(p._recover(candidate,inputs)==parent1467,"whole1475-to1467 inverse before parser")
 need(len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"]and len(p.functions(candidate))==1475,"exact complete own candidate")
 inherited_controls=load(previous1467.HERE/"inherited1445_source_controls.py",parent1467_contract["local_inputs"]["inherited1445_source_controls.py"],"masked161_unchanged_original1445_source_controls")
 inherited_directory=O/"original1445-source-controls";inherited_directory.mkdir()
 BOUNDED.phase("before-original1445-controls")
 inherited_report=inherited_controls.run(common1445,previous.PARENT_DIRECTORY,inherited_directory,read(common1445.PARENT,common1445.CONFIG["parent_source_sha256"]),common1445_source,read,dump,need,sha)
 need(len(inherited_report["controls"])==20 and inherited_report["refusals"]==40 and inherited_report["inherited_refusal_constructions"]==12 and inherited_report["new_combined_core_constructions"]==8 and inherited_report["semantic_or_native_execution"]is False,"all original20/40 common1445 controls executed unchanged")
 toolkit=T/"tensor_rankn_unified1396_v2";build_path=toolkit/"build_portable.py";part_path=toolkit/"partition_portable.py"
 build=load(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","masked160_original_fixed_builder")
 part=load(part_path,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","masked160_original_fixed_partitioner")
 read(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
 rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 need(build.LIMITS==parent1467_contract["unit_limits"]==parent_contract["unit_limits"]==common1445_contract["unit_limits"],"all original compiler and partition limits unchanged")
 parsed=build.parse_source(candidate);need(parsed["functions"]==1475,"entire unchanged1475 parser for original baseline")
 BOUNDED.phase("unchanged1475-baseline-parsed",release=True)
 old_controls=load(previous1467.HERE/"origins/zero1457-source-controls.py",parent1467_contract["local_inputs"]["origins/zero1457-source-controls.py"],"masked161_original_forty_source_variants")
 parsed_parent=build.parse_source(parent);need(parsed_parent["functions"]==1457,"actual full unchanged parent parser")
 old_baseline=old_controls.complete_diagnostic_roundtrip(parsed_parent)
 dump(O/"original1457-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=old_baseline))
 del parsed_parent,old_baseline
 BOUNDED.phase("original1457-baseline-published",release=True)
 original_control_report=old_controls.run(previous,previous_inputs,parent_proof["parent_proof"],parent,O/"original1457-controls",build,write,dump)
 need(original_control_report["variants"]==40 and original_control_report["refusals"]==80 and original_control_report["positive_controls"]==2 and original_control_report["mutant_native_execution"]is False and original_control_report["mutant_HIA_execution"]is False,"all unchanged1457 forty variants/eighty refusals")
 need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in original_control_report["outcomes"]),"all40 original full typed diagnostics")
 original_control_fragment=BOUNDED.copy_report(O/"original1457-source-controls.json",O/"original1457-controls/report.json",original_control_report)
 del original_control_report,previous_inputs
 BOUNDED.phase("original1457-controls-published-and-released",release=True)
 parent1467_controls=load(Q/"origins/masked160-source-controls.py",pins["origins/masked160-source-controls.py"],"masked161_original_thirty_six_source_variants")
 parsed1467=build.parse_source(parent1467);need(parsed1467["functions"]==1467,"actual full unchanged1467 parser")
 parent1467_baseline=parent1467_controls.complete_diagnostic_roundtrip(parsed1467)
 dump(O/"original1467-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=parent1467_baseline))
 del parsed1467,parent1467_baseline
 BOUNDED.phase("original1467-baseline-published",release=True)
 original1467_control_report=parent1467_controls.run(previous1467,previous1467_inputs,parent_proof,parent1467,O/"original1467-controls",build,write,dump)
 need(original1467_control_report["variants"]==36 and original1467_control_report["refusals"]==72 and original1467_control_report["positive_controls"]==2 and original1467_control_report["mutant_native_execution"]is False and original1467_control_report["mutant_HIA_execution"]is False,"all unchanged1467 thirty-six variants/seventy-two refusals")
 need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in original1467_control_report["outcomes"]),"all36 original1467 full typed diagnostics")
 original1467_control_fragment=BOUNDED.copy_report(O/"original1467-source-controls.json",O/"original1467-controls/report.json",original1467_control_report)
 del original1467_control_report,previous1467_inputs
 BOUNDED.phase("original1467-controls-published-and-released",release=True)
 controls=load(Q/"source_controls.py",pins["source_controls.py"],"masked161_own_forty_eight_source_variants")
 baseline_diagnostic=controls.complete_diagnostic_roundtrip(parsed)
 dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))
 del parsed,baseline_diagnostic
 BOUNDED.phase("own-baseline-published",release=True)
 control_report=controls.run(p,inputs,parent1467_proof,candidate,O/"controls",build,write,dump)
 need(control_report["variants"]==48 and control_report["refusals"]==96 and control_report["positive_controls"]==2 and control_report["mutant_native_execution"]is False and control_report["mutant_HIA_execution"]is False,"all own48 whole-function variants/96 identity refusals")
 need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in control_report["outcomes"]),"all48 own complete typed parser diagnostics")
 original1475_fragment=BOUNDED.copy_report(O/"source-controls.json",O/"controls/report.json",control_report)
 del control_report,inputs
 BOUNDED.phase("own48-controls-published-and-released",release=True)
 dump(O/"complete-source-module-inverses.json",source_inverses)
 BOUNDED.phase("before-public-source-proof",release=True)
 proof=p.verify_source(candidate,read);need(p.recover_parent(candidate,read)==parent1467,"public complete source verifier after final immutable contract")
 need(proof["complete_parent_inverse"]is True and proof["complete_public_entry_unchanged"]is True and proof["complete_previous_dispatcher_alias"]is True and proof["complete_response_emitter_inverse"]is True and proof["functions"]==1475 and proof["parent_functions"]==1467 and proof["unchanged_parent_functions"]==1466,"all complete own source inverse predicates")
 need(proof["parent_proof"]==parent1467_proof and proof["native_executed"]is False and proof["compiler_executed"]is False and proof["reference_executed"]is False and proof["HIA_interpreted"]is False and proof["native_qualification_transferred"]is False,"entire unchanged parent proof and source-only boundary")
 need(proof["complete_inactive161_inverse"]is True and proof["semantic_revision_changed_functions"]==["rankn_masked_scatter_fill","rankn_masked_scatter_tensor"],"exact whole inactive161 inverse and only two changed bodies")
 need(proof["complete_failed_source_v2_inverse"]is True and proof["separator_removed_bytes"]==8 and proof["all1475_complete_bodies_unchanged_by_separator_revision"]is True,"all1475 full bodies unchanged and complete failed-v2 inverse")
 observed=proof["bounded_fixed48_characterization"]
 need(observed["job_id"]=="1a26da76b16-10ced-1150a"and observed["cases"]==48 and observed["successes"]==40 and observed["rejected"]==8 and observed["initial_output_Version"]==0 and observed["raw_Bool65_cases"]==8 and observed["full_matrix_qualified"]is False and observed["outer_gap_Bool_unobserved"]is True,"exact bounded real48 observations without full-domain qualification")

 for label,ancestor in ancestor_sources.items():need(p.recover_component(candidate,label,read)==ancestor,"public entire ancestor source recovery "+label)
 del ancestor_sources,ancestor,common1445_source,recovered,parent
 BOUNDED.phase("all-public-ancestor-inverses-complete",release=True)
 dump(O/"frozen1475-source-proof.json",proof);dump(O/"frozen1467-parent-proof.json",parent1467_proof);dump(O/"ancestor-proofs.json",dict(whole1457=parent_proof,whole1445=parent_proof["parent_proof"],components=parent_proof["component_proofs"]))
 write(O/"source-controller-origin1475.py",controller);write(O/"source-controller-origin1467.py",original1467_controller);write(O/"source-controller-origin1457.py",original1457_controller);write(O/"source-controller-origin159.py",original159_controller);write(O/"source-controller-origin1445.py",original1445_controller);write(O/"source-controller-origin1433.py",original1433)
 write(O/"source-controller-parent1467-derivation.json",original1467_d_raw);dump(O/"source-controller-parent1457-derivation.json",original1457_d);write(O/"source-controller-parent1475-derivation.json",read(derivation_path));write(O/"source-controller-original1445-derivation.json",original1445_d_raw);write(O/"source-payload-original1475.json",read(B/"continuation-inputs/scope-masked-scatter1475-complete-source-payload-v4.json","52a33c9e3ca46ae7f24c29470b9595f4cb95419018e1ef939447f05712a6f597"))
 BOUNDED.phase("before-complete-parent-proof-publication",release=True)
 BOUNDED.dump_object(O/"ancestor1475-parent-proof.json",dict(parent_contract=parent1467_contract,parent_proof=parent1467_proof,whole_parent_inverse_sha256=sha(parent1467),actual_original1467_source_controls=original1467_control_fragment,actual_original1457_source_controls=original_control_fragment,actual_original1445_source_controls=inherited_report,all_old_qualifications_transferred=False))
 del original1467_control_fragment,original_control_fragment
 BOUNDED.phase("after-complete-parent-proof-publication",release=True)
 need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in Q.rglob("*")),"all original80 remain unchanged")
 need(read(Q/"source-contract.json","53855b6c0b12280248de7cd6c3cfe094287bdcecd671467f756b54a6a783880f")==parent1475_contract_raw,"old1475 contract never overwritten")
 return dict(candidate=candidate,project=p,proof=proof,contract=parent1475_contract,build=build,partitioner=part,rng=rng,owners=owners,source_inverses=source_inverses,controller_inverse=controller_inverse,original1467_controller_inverse=original1467_controller_inverse,previous_controller_inverse=previous_controller_inverse,cancelled_custody=cancelled_custody,control_fragment=original1475_fragment,parent_report_fragment=BOUNDED.frozen(O/"ancestor1475-parent-proof.json"),all_original127_complete_diagnostics_retained=True,original1445_controls=20,original1445_refusals=40)

def bind_where_reference(payload):
 rows=payload["files"]
 need(type(rows)is list and all(type(row)is dict for row in rows),"complete source payload rows")
 files={row["name"]:row for row in rows};need(len(files)==len(rows),"unique entire source payload")
 needed=["reference/record_checker.py","reference/record_analysis.json","reference/original-H-authority.json","reference/original-intent.json","reference/frozen-recipes.py","reference/original-observer.py","reference/original-inputs.json","reference/original-observer-derivation.json"]
 need("reference_binding.py"in files and set(needed)<=set(files),"whole retained evidence files")
 item=files["reference_binding.py"];raw=item["text"].encode()
 need(len(raw)==14811 and sha(raw)=="06d762003da44ecb75c73298eb696523f80ad926d4f16e2f96659afc78765886"and item["bytes"]==len(raw)and item["sha256"]==sha(raw),"exact complete record-binding module")
 location=WHERE_Q/"reference_binding.py"
 reference=importlib.util.module_from_spec(importlib.util.spec_from_file_location("where162_actual48_preinstallation_binding",location))
 exec(compile(raw,str(location),"exec",dont_inherit=True,optimize=0),reference.__dict__)
 captured={}
 for name in needed:
  row=files[name];value=row["text"].encode()
  need(len(value)==row["bytes"]and sha(value)==row["sha256"],"whole preinstallation retained evidence")
  captured[name]=value
 observed=reference.verify(read,file_bytes=captured,run_record_controls=True)
 need(observed["record_controls_reexecuted"]==32 and payload["reference_record_refusals"]==32,"all32 retained-record negative controls")
 without_controls=dict(observed);without_controls["record_controls_reexecuted"]=0
 need(without_controls==payload["bounded_fixed48_characterization"],"whole finite48 characterization and explicit no-full-matrix boundary")
 return observed

def inactive_where_source_projection(pins):
 original_raw=read(WHERE_Q/"origins/inactive-where162-source-contract.json","aeee9ee0d4d3a9e4b49f31bf487e06ebe2bb31efd2708c09006a50ac10f3baf5")
 original=json.loads(original_raw)
 need(original["semantic_reference_frozen"]is False and original["status"]=="INACTIVE_SOURCE_DRAFT_NOT_FORMAL_SOURCE"and original["functions"]==1486,"entire inactive source contract retained as history")
 plan=json.loads(read(WHERE_Q/"inactive-source-projection.json",pins["inactive-source-projection.json"]))
 rows=plan["files"];need(len(rows)==plan["original_files"]==49 and {row["original_path"]for row in rows}==set(original["local_inputs"])|{"source-contract.json"},"all original49 source files, no name dropped")
 need(len({row["current_path"]for row in rows})==49,"one exact retained file per original source")
 for row in rows:
  name=row["original_path"];target=row["current_path"]
  expected=sha(original_raw)if name=="source-contract.json"else original["local_inputs"][name]
  mode=0o600 if name=="source-contract.json"else original["local_modes"][name]
  need(target in pins and pins[target]==row["sha256"]==expected and row["mode"]==mode,"all original source identities and modes")
  raw=read(WHERE_Q/target,expected)
  need(len(raw)==row["bytes"]and stat.S_IMODE((WHERE_Q/target).lstat().st_mode)==mode,"whole retained source bytes and exact mode")
  need(hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==row["git_blob_sha1"],"whole retained source Git identity")
 need(plan["all_whole_bytes_preserved"]is True and plan["HIA_source_unchanged"]is True,"whole original candidate text preserved")
 return dict(original_files=49,original_contract_sha256=sha(original_raw),whole_original_source_preserved=True,all_declared_original_modes_preserved=True,original_inactive_modes_were_planned=True,HIA_body_changed=False)

def main():
 global BOUNDED
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();controller=read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["schema"]=="heptatorch.where162.complete-source-preparation.v1"and payload["directory"]==str(WHERE_Q)and payload["output"]==str(O)and payload["expected_functions"]==1486 and payload["expected_parent_functions"]==1475,"exact new source-only scope")
 need(payload["semantic_reference_frozen"]is True,"inactive reference semantics are not source qualification")
 for key in("reference_execution_authorized","compiler_execution_authorized","native_execution_authorized"):
  need(payload[key]is False,"no other execution authorization")
 observed=bind_where_reference(payload)
 derivation_path=B/"continuation-inputs/prepare-scope-where1486-complete-source-v1-derivation.json"
 derivation=json.loads(read(derivation_path))
 ancestor_controller=read(B/"continuation-inputs/prepare-scope-masked-scatter1475-complete-source-v4.py","5882b87e4fe54a179352a6716edf04af4aa708f47465a333647fa29a2ad2bb94")
 need(derivation["original_complete_text"].encode()==ancestor_controller and derivation["derived"]["sha256"]==sha(controller),"whole original1475 and exact current controller")
 controller_inverse=module_inverse(ancestor_controller,controller,derivation,"whole-source-controller1475-to1486")
 WHERE_Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];rel=Path(name)
   need(type(name)is str and name not in names and not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name and name!="source-contract.json","unique exact new source path");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete own source payload")
   need(type(row["mode"])is int and row["mode"]in(0o600,0o644),"exact planned mode")
   if name.endswith(".py"):compile(raw,str(WHERE_Q/name),"exec",dont_inherit=True,optimize=0)
   write(WHERE_Q/name,raw,row["mode"])
  pins={r["name"]:r["sha256"]for r in payload["files"]}
  need(len(names)==payload["preparation_files"]and pins==payload["local_inputs"],"all complete own preparation sources")
  need({path.relative_to(WHERE_Q).as_posix()for path in WHERE_Q.rglob("*")if path.is_file()}==names and all(not path.is_symlink()for path in WHERE_Q.rglob("*")),"entire new source census before contract")
  old_contract=json.loads(read(Q/"source-contract.json","53855b6c0b12280248de7cd6c3cfe094287bdcecd671467f756b54a6a783880f"))
  for name in("bounded_source_evidence.py","bounded_evidence_controls.py"):
   need(read(WHERE_Q/name,pins[name])==read(Q/name,old_contract["local_inputs"][name]),"unchanged whole bounded I/O module")
  BOUNDED=load(WHERE_Q/"bounded_source_evidence.py",pins["bounded_source_evidence.py"],"where162_unchanged_bounded_evidence")
  BOUNDED.configure(O,READS);BOUNDED.phase("all-own-source-files-installed")
  inactive_projection=inactive_where_source_projection(pins)
  dump(O/"original-inactive49-source-projection.json",inactive_projection)
  dump(O/"fixed48-reference-binding.json",observed)
  BOUNDED.phase("fixed48-and-inactive49-bindings-complete",release=True)
  bounded_controls=load(WHERE_Q/"bounded_evidence_controls.py",pins["bounded_evidence_controls.py"],"where162_unchanged_bounded_controls")
  bounded_control_report=bounded_controls.run(read(WHERE_Q/"bounded_source_evidence.py",pins["bounded_source_evidence.py"]),WHERE_Q/"bounded_source_evidence.py",O/"bounded-evidence-controls")
  need(bounded_control_report["positive_cases"]==27 and bounded_control_report["refused_cases"]==21 and bounded_control_report["semantic_serialization_mutants"]==6 and bounded_control_report["all_original_json_options"]is True and bounded_control_report["whole_parent_fragment_bytes_preserved"]is True,"all unchanged canonical I/O controls")
  read(O/"bounded-evidence-controls/report.json",sha((json.dumps(bounded_control_report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()))
  BOUNDED.phase("canonical-io-controls-complete",release=True)
  ancestor=complete_ancestor_controls()
  need(ancestor["all_original127_complete_diagnostics_retained"]is True,"all127 original full diagnostic records")
  p=load(WHERE_Q/"project.py",pins["project.py"],"where162_complete_source_project")
  need(p.HERE==WHERE_Q and p.PARENT_DIRECTORY==Q and p.CONFIG["parent_source_sha256"]==sha(ancestor["candidate"]),"exact own namespace and entire unchanged1475")
  inputs={WHERE_Q/name:read(WHERE_Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=ancestor["candidate"]
  candidate=p._construct(inputs)
  need(p._recover(candidate,inputs)==ancestor["candidate"]and len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"]and len(p.functions(candidate))==1486,"entire own source and whole1475 inverse")
  build=ancestor["build"];part=ancestor["partitioner"]
  need(build.LIMITS==ancestor["contract"]["unit_limits"],"unchanged actual compiler and partition ceilings")
  BOUNDED.phase("before-own-full-parser-partition",release=True)
  parsed=build.parse_source(candidate);need(parsed["functions"]==1486,"entire original strict parser on own candidate")
  units=part.partition(candidate,ancestor["rng"],ancestor["owners"],"where1486")
  need(0<len(units)<=build.LIMITS["objects"],"actual own partition count under original ceiling")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="where1486",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{key:parsed[key]for key in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1486,"full fixed parser/import-signature/unit coverage")
  del checked,checked_units
  maximum=0
  for name,body in p.functions(candidate).items():
   for match in re.finditer(rb"^block \w+\(([^)]*)\)",body,re.M):
    count=0 if not match[1]else len(match[1].split(b","));maximum=max(maximum,count);need(count<=16,"fixed16 block parameter ceiling")
  BOUNDED.phase("own-parser-partition-complete",release=True)
  controls=load(WHERE_Q/"source_controls_complete.py",pins["source_controls_complete.py"],"where162_complete_thirty_six_controls")
  parent_controls=read(Q/"source_controls.py",old_contract["local_inputs"]["source_controls.py"])
  complete_controls=read(WHERE_Q/"source_controls_complete.py",pins["source_controls_complete.py"])
  codec=lambda raw:raw[raw.index(b"def diagnostic_encode("):raw.index(b"def run(")]
  need(codec(parent_controls)==codec(complete_controls),"all nested typed diagnostic encoding/decoding whole unchanged")
  for label,before_name,after_name,derivation_name in(
   ("complete_controls","origins/masked-scatter1475-source-controls.py","source_controls_complete.py","source-controls-complete-derivation.json"),
   ("captured_project","origins/inactive-where162-project.py","project.py","project-captured-controls-derivation.json")):
   before=read(WHERE_Q/before_name,pins[before_name]);after=read(WHERE_Q/after_name,pins[after_name]);d=json.loads(read(WHERE_Q/derivation_name,pins[derivation_name]))
   need(d["original_complete_text"].encode()==before and d["derived_complete_text"].encode()==after,"full own module endpoints")
   module_inverse(before,after,d,label)
  baseline=controls.complete_diagnostic_roundtrip(parsed)
  dump(O/"where162-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline))
  del parsed,baseline
  BOUNDED.phase("own-baseline-published",release=True)
  own_report=controls.run(p,inputs,ancestor["proof"],candidate,O/"where-controls",build,write,dump)
  need(own_report["variants"]==36 and own_report["refusals"]==72 and own_report["positive_controls"]==2 and own_report["mutant_native_execution"]is False and own_report["mutant_HIA_execution"]is False,"all36 full variants and72 identity refusals; no semantic kill claim")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in own_report["outcomes"]),"all36 complete own typed diagnostics")
  BOUNDED.copy_report(O/"where162-source-controls.json",O/"where-controls/report.json",own_report)
  del own_report,inputs
  BOUNDED.phase("own36-controls-published-and-released",release=True)
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,maximum_block_arguments=maximum,compiler_executed=False,full_HIA_semantics_claimed=False))
  template=json.loads(read(WHERE_Q/"source-contract-template.json",pins["source-contract-template.json"]))
  need(template["schema"]=="heptatorch.tensor-where162.source-contract.v1"and template["local_inputs"]=={}and template["local_modes"]=={}and template["semantic_reference_frozen"]is True,"complete own bound source-contract template")
  need(template["bounded_fixed48_characterization"]==payload["bounded_fixed48_characterization"],"whole fixed reference contract agrees with all actual records")
  need(template["source_sha256"]==sha(candidate)and template["source_bytes"]==len(candidate)and template["functions"]==1486 and template["parent_source_sha256"]==sha(ancestor["candidate"]),"exact full own contract identity")
  template.update(status="SOURCE_IDENTITIES_FROZEN_COMPLETION_REQUIRES_MATCHING_ACTUAL_REPORT",local_inputs=pins,local_modes={r["name"]:r["mode"]for r in payload["files"]},units_planned=len(units),unit_limits=build.LIMITS,strict_parser_SSA_partition_executed=True,source_only_controls=36,source_identity_refusals=72,inherited1475_source_controls=48,inherited1475_identity_refusals=96,inherited1467_source_controls=36,inherited1467_identity_refusals=72,inherited1457_source_controls=40,inherited1457_identity_refusals=80,inherited1445_source_controls=20,inherited1445_identity_refusals=40,own_complete_parser_diagnostic_roundtrips=37,inherited_complete_parser_diagnostic_roundtrips=127,complete_parser_diagnostic_roundtrips=164,diagnostic_encoding="typed-python-diagnostic.v1",source_controller_sha256=sha(controller),source_controller_derivation_sha256=sha(read(derivation_path)),source_payload_sha256=PAYLOAD_SHA,partition_manifest_sha256=sha(read(partition/"manifest.json")),full_HIA_semantics_claimed=False)
  dump(WHERE_Q/"source-contract.json",template);dump(O/"source-contract.json",template)
  BOUNDED.phase("before-own-public-source-proof",release=True)
  proof=p.verify_source(candidate,read)
  need(p.recover_parent(candidate,read)==ancestor["candidate"]and proof["parent_proof"]==ancestor["proof"],"entire public1475 inverse and unchanged full parent proof")
  need(proof["functions"]==1486 and proof["parent_functions"]==1475 and proof["unchanged_parent_functions"]==1474 and proof["complete_parent_inverse"]is True and proof["complete_public_entry_unchanged"]is True and proof["complete_previous_dispatcher_alias"]is True,"all exact own source predicates")
  need(proof["bounded_fixed48_characterization"]==payload["bounded_fixed48_characterization"],"public source proof revalidates entire retained fixed48 evidence")
  for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
   need(proof[key]is False,"no transferred or newly run numerical qualification")
  dump(O/"source-proof.json",proof)
  BOUNDED.dump_object(O/"parent-proof.json",dict(parent_contract=ancestor["contract"],parent_proof=ancestor["proof"],whole_parent_inverse_sha256=sha(ancestor["candidate"]),actual_original1475_source_controls=ancestor["control_fragment"],complete_original1475_parent_proof=ancestor["parent_report_fragment"],all_old_qualifications_transferred=False))
  write(O/"source-controller.py",controller);write(O/"source-controller-derivation.json",read(derivation_path));write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  need({path.relative_to(WHERE_Q).as_posix()for path in WHERE_Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in WHERE_Q.rglob("*")),"complete own production census")
  BOUNDED.phase("before-all-input-recheck",release=True)
  for spelling,row in list(READS.items()):BOUNDED.recheck(spelling,row)
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_WHERE162_COMPLETE_SOURCE_ANCESTOR_INVERSES_STRICT_PARSER_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1486,parent_source_sha256=sha(ancestor["candidate"]),parent_functions=1475,unchanged_parent_functions=1474,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],whole1475_inverse=True,whole1467_and1457_and1445_and_components_via_unchanged_parent=True,project_sha256=pins["project.py"],source_contract_sha256=sha(read(WHERE_Q/"source-contract.json")),source_variants=36,source_identity_refusals=72,inherited1475_variants=48,inherited1475_identity_refusals=96,inherited1467_variants=36,inherited1467_identity_refusals=72,inherited1457_variants=40,inherited1457_identity_refusals=80,inherited1445_variants=20,inherited1445_identity_refusals=40,own_complete_parser_diagnostic_roundtrips=37,all_original127_complete_diagnostics_retained=True,complete_parser_diagnostic_roundtrips=164,source_inputs=len(proof["inputs"]),production_files=len(names)+1,partition_units=len(units),maximum_block_arguments=maximum,fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),controls_sha256=BOUNDED.digest(O/"where162-source-controls.json"),inherited1475_controls_sha256=BOUNDED.digest(O/"source-controls.json"),inherited1467_controls_sha256=BOUNDED.digest(O/"original1467-source-controls.json"),inherited1457_controls_sha256=BOUNDED.digest(O/"original1457-source-controls.json"),inherited1445_controls_sha256=sha(read(O/"original1445-source-controls/source-controls.json")),source_controller_complete_inverse=controller_inverse,unchanged_original1475_controller_inverse=ancestor["controller_inverse"],reference_observations_binding=observed,original_inactive49_source_projection=inactive_projection,reference_record_refusals=32,reference_binding_report_sha256=sha(read(O/"fixed48-reference-binding.json")),reference_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False,semantic_mutant_kills_claimed=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-started,bounded_source_evidence=BOUNDED.evidence_summary(),bounded_canonical_IO_controls=bounded_control_report,cancelled_v3_original_source_custody=ancestor["cancelled_custody"],all_original_controls_modules_unchanged=True,all_original_aggregate_duplicate_files_retained=True,complete_parent_report_contents_retained=True)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
 except BaseException:
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False))
  raise
if __name__=="__main__":main()
