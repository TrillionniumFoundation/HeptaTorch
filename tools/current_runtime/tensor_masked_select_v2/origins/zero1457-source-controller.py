#!/usr/bin/env python3
"""Create-only combined158/159 SOURCE; whole1445 and both1451 inverses, no compiler/native/Torch."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-zero1457-complete-source-payload-v1.json")
PAYLOAD_SHA="c4a16b4de53ca7ea92267cd982018d031c750deeaef92acb554985518ae7b4c6"
Q=T/"rankn_i64_zero_operations1457_v1"
O=B/"rankn-i64-zero-operations1457-draft-v1/source-v1"
READS={}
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
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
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
 original159_controller=read(Q/"origins/nonzero159-source-controller.py",pins["origins/nonzero159-source-controller.py"])
 original159_derivation=json.loads(read(Q/"origins/nonzero159-source-controller-derivation.json",pins["origins/nonzero159-source-controller-derivation.json"]))
 need(original159_derivation["original_complete_text"].encode()==original_controller,"complete original common1445 controller")
 original159_controller_inverse=module_inverse(original_controller,original159_controller,original159_derivation,"whole1445-to159 source controller")
 need(original159_controller_inverse["original_sha256"]=="c3275e3187e868084172ad4f0996d6bb363a56cab6f119ed31208cd0faf58b03"
   and original159_controller_inverse["derived_sha256"]=="33e29c503b09ee97bdaa78f1d559a8f6d12c0eef3d720188c3837c40e1479523","entire actual159 controller lineage")
 inherited=load(Q/"origins/nonzero159-source-controller.py",pins["origins/nonzero159-source-controller.py"],"combined1457_complete_original159_source_controller")
 original159_contract=json.loads(read(inherited.Q/"source-contract.json","f2351adf1dbbc5ecbfa54555fa4b70ff7ab51eec006ff619b021fee146a7cd09"))
 need(original159_contract["functions"]==1451 and original159_contract["source_sha256"]=="8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d","actual complete original159 source")
 old_source_inverses=inherited.local_derivations(original159_contract["local_inputs"],original_controller)
 for path,row in tuple(inherited.READS.items()):
  raw=read(path,row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"all original159 derivation inputs physically bound")
 project_before=read(Q/"origins/nonzero159-project.py",pins["origins/nonzero159-project.py"])
 project_after=read(Q/"project.py",pins["project.py"])
 project_d=json.loads(read(Q/"project-derivation.json",pins["project-derivation.json"]))
 need(project_d["original_complete_text"].encode()==project_before,"whole original159 project")
 project_inverse=module_inverse(project_before,project_after,project_d,"whole159-to1457 project")
 need(project_inverse["original_sha256"]=="e112ee6112077c233fdae31cfa80fab88adbe50c5cec0e2a6e456f2f44537614"
   and project_inverse["derived_sha256"]==project_d["derived"]["sha256"]and project_inverse["edits"]==3,"entire project endpoints")
 controls_before=read(Q/"origins/nonzero159-source-controls.py",pins["origins/nonzero159-source-controls.py"])
 controls_after=read(Q/"source_controls.py",pins["source_controls.py"])
 controls_d=json.loads(read(Q/"source-controls-derivation.json",pins["source-controls-derivation.json"]))
 need(controls_d["original_complete_text"].encode()==controls_before,"whole original159 controls")
 controls_inverse=module_inverse(controls_before,controls_after,controls_d,"whole159-to1457 controls")
 need(controls_inverse["original_sha256"]=="ac5bf2dd1007b361684f2b187af852162d6b81ee190ac950ba111694ec487346"
   and controls_inverse["derived_sha256"]==controls_d["derived"]["sha256"]and controls_inverse["edits"]==7,"complete controls endpoints")
 origins={}
 for label,name,directory,pin in(
   ("158","origins/count158-source-controls.py",T/"rankn_i64_count_nonzero_v2","d45ff35793448ee0bccb9e94a9ce815761bc21d0f106ff908d5af74b2862bbad"),
   ("159","origins/nonzero159-source-controls.py",T/"rankn_i64_nonzero_v1","ac5bf2dd1007b361684f2b187af852162d6b81ee190ac950ba111694ec487346")):
  raw=read(Q/name,pins[name]);need(raw==read(directory/"source_controls.py",pin),"complete actual original component controls "+label)
  origins[label]=load(Q/name,pins[name],"combined1457_original_controls_"+label)
  need(len(origins[label].MUTATIONS)==20,"both complete original twenty-control lists")
 def diagnostic_body(raw):
  begin=raw.index(b"def diagnostic_encode(");end=raw.index(b"def run(",begin);return raw[begin:end]
 need(diagnostic_body(controls_after)==diagnostic_body(controls_before)==diagnostic_body(read(Q/"origins/count158-source-controls.py",pins["origins/count158-source-controls.py"])),"all three complete diagnostic functions unchanged")
 current=load(Q/"source_controls.py",pins["source_controls.py"],"combined1457_source_controls_definitions_only")
 provenance=controls_d["component_mutations"];need(len(provenance)==len(current.MUTATIONS)==40,"forty whole controls")
 expected=[]
 for label in("158","159"):
  for item in origins[label].MUTATIONS:
   derived=dict(item);derived["name"]="operation"+label+"_"+item["name"]
   if label=="158"and item["function"]=="command":
    need(item["name"]=="dispatcher_opcode","one exact integrated158 dispatch adaptation")
    derived["before"]=item["before"].replace("binary_opcode","count_expected")
    derived["after"]=item["after"].replace("binary_opcode","count_expected")
   before=read(Q/derived["path"],pins[derived["path"]]);old=derived["before"].encode();new=derived["after"].encode()
   need(derived["count"]==1 and old!=new and before.count(old)==1,"one complete inherited mutation")
   after=before.replace(old,new,1);need(after.count(new)==1 and after.replace(new,old,1)==before,"whole inherited mutation inverse")
   derived.update(before_bytes=len(before),before_sha256=sha(before),after_bytes=len(after),after_sha256=sha(after))
   ordinal=len(expected);need(provenance[ordinal]==dict(component=label,original=item,derived=derived),"entire original and integrated mutation record")
   expected.append(derived)
 need(current.MUTATIONS==expected,"complete original forty predicates, body identities, and order")
 wrapper=read(Q/"inherited1445_source_controls.py",pins["inherited1445_source_controls.py"])
 need(wrapper==read(inherited.Q/"inherited1445_source_controls.py",original159_contract["local_inputs"]["inherited1445_source_controls.py"]),"entire original1445 control wrapper unchanged")
 return dict(project=project_inverse,new_source_controls=controls_inverse,original159_source_controller=original159_controller_inverse,
   complete_original159_source_inverses=old_source_inverses,complete_original_component_controls=40,identity_refusals_planned=80,
   diagnostic_functions_unchanged=True,all40_mutation_body_inverses_verified=True,
   original_component_controls_executed_here=False,numerical_qualification_transferred=False)
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();controller=read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["schema"]=="heptatorch.zero1457.complete-source-preparation.v1"and payload["directory"]==str(Q)and payload["output"]==str(O)and payload["expected_functions"]==1457 and payload["expected_parent_functions"]==1445,"exact combined source-only scope")
 need(payload["execution_scope"]=="SOURCE_PARSER_SSA_PARTITION_ONLY"and payload["reference_execution_authorized"]is False and payload["compiler_execution_authorized"]is False and payload["native_execution_authorized"]is False,"no numerical or compiler authorization")
 derivation_path=B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1-derivation.json"
 derivation=json.loads(read(derivation_path))
 original159_controller=read(B/"continuation-inputs/prepare-runtime-nonzero159-complete-source-v1.py","33e29c503b09ee97bdaa78f1d559a8f6d12c0eef3d720188c3837c40e1479523")
 need(derivation["original_complete_text"].encode()==original159_controller and derivation["derived"]["sha256"]==sha(controller),"whole original159 controller and exact current endpoint")
 controller_inverse=module_inverse(original159_controller,controller,derivation,"source-controller159-to1457")
 original_controller=read(B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1.py","c3275e3187e868084172ad4f0996d6bb363a56cab6f119ed31208cd0faf58b03")
 original159_d=json.loads(read(B/"continuation-inputs/prepare-runtime-nonzero159-complete-source-v1-derivation.json","0264a7f2f18acda2bc565132c7dbcb2e0521cf6253ce17116a36a3e04e66a069"))
 need(original159_d["original_complete_text"].encode()==original_controller and original159_d["derived"]["sha256"]==sha(original159_controller),"whole actual159 to common1445 controller")
 previous_controller_inverse=module_inverse(original_controller,original159_controller,original159_d,"source-controller1445-to159")
 Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];path=Path(name)
   need(type(name)is str and name not in names and not path.is_absolute()and".."not in path.parts and path.as_posix()==name and name!="source-contract.json","unique exact relative preparation file");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete source payload")
   if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
   need(type(row["mode"])is int and row["mode"]in(0o600,0o644),"fixed source mode");write(Q/name,raw,row["mode"])
  need(len(names)==payload["preparation_files"]and set(names)==set(payload["local_inputs"]),"all complete preparation sources")
  pins={row["name"]:row["sha256"]for row in payload["files"]};need(pins==payload["local_inputs"],"full declared local source identity")
  need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names and all(not path.is_symlink()for path in Q.rglob("*")),"exact new source directory before final contract")
  source_inverses=local_derivations(pins,original_controller)
  p=load(Q/"project.py",pins["project.py"],"nonzero159_fixed_source_project")
  need(p.HERE==Q and p.CONFIG["source_sha256"]==payload["expected_source_sha256"]and p.CONFIG["source_bytes"]==payload["expected_source_bytes"],"complete composer source identity")
  parent_contract_raw=read(p.PARENT_DIRECTORY/"source-contract.json",p.CONFIG["parent_contract_sha256"]);parent_contract=json.loads(parent_contract_raw)
  need(parent_contract["source_sha256"]==p.CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==p.CONFIG["parent_source_bytes"]and parent_contract["functions"]==1445,"actual whole1445 contract")
  for name,pin in parent_contract["local_inputs"].items():read(p.PARENT_DIRECTORY/name,pin)
  previous=load(p.PARENT_DIRECTORY/"project.py",p.CONFIG["parent_project_sha256"],"nonzero159_original1445_project")
  previous_inputs=previous.verify_inputs(read);parent=read(p.PARENT,p.CONFIG["parent_source_sha256"])
  need(len(parent)==p.CONFIG["parent_source_bytes"]and sha(parent)==payload["expected_parent_sha256"],"complete actual parent extent")
  parent_proof=previous.verify_source(parent,read)
  need(parent_proof["functions"]==1445 and parent_proof["source_sha256"]==sha(parent)and parent_proof["complete_parent_inverse"]is True and parent_proof["complete_original1433_projection"]is True and parent_proof["complete_original1411_projection"]is True,"original complete1445 verifier and both original component projections")
  need(parent_proof["all155_156_157_dispatch_and_kernel_bodies_unchanged"]is True and parent_proof["all_shared1409_math_allocation_ownership_bodies_unchanged"]is True and parent_proof["native_executed"]is False and parent_proof["compiler_executed"]is False and parent_proof["native_qualification_transferred"]is False,"complete inherited source predicates; no transfer")
  old_controller_derivation_path=B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1-derivation.json"
  old_controller_derivation_raw=read(old_controller_derivation_path,parent_contract["source_controller_derivation_sha256"]);old_controller_derivation=json.loads(old_controller_derivation_raw)
  restored=original_controller
  for edit in reversed(old_controller_derivation["edits"]):
   old=edit["before"].encode();new=edit["after"].encode();need(type(edit["count"])is int and edit["count"]>0 and restored.count(new)==edit["count"],"original1445-to1433 whole inverse occurrence");restored=restored.replace(new,old)
  original1433=read(p.PARENT_DIRECTORY/"origins/component1433-source-controller.py","4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7")
  need(restored==original1433 and old_controller_derivation["original_complete_text"].encode()==restored,"entire original1433 source controller recovered")
  forward=restored
  for edit in old_controller_derivation["edits"]:
   old=edit["before"].encode();new=edit["after"].encode();need(forward.count(old)==edit["count"],"original1445 whole forward occurrence");forward=forward.replace(old,new)
  need(forward==original_controller,"entire original1445 controller restored forward")
  inputs={Q/name:read(Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent
  for label,row in p.CONFIG["components"].items():
   component_contract=json.loads(read(Path(row["directory"])/"source-contract.json",row["contract_sha256"]))
   need(component_contract["source_sha256"]==row["source_sha256"]and component_contract["source_bytes"]==row["source_bytes"]and component_contract["functions"]==1451,"fixed actual complete independent component "+label)
   inputs[Path(row["source_path"])]=read(Path(row["source_path"]),row["source_sha256"])
   need(len(inputs[Path(row["source_path"])])==row["source_bytes"],"whole component physical source extent")
  candidate=p._construct(inputs);need(p._recover(candidate,inputs)==parent,"whole1457-to1445 and both1451 inverses before parser")
  recovered_components=p._recover_components(parent,inputs)
  need(set(recovered_components)=={"158","159"}and all(recovered_components[k]==inputs[Path(v["source_path"])]for k,v in p.CONFIG["components"].items()),"all three actual whole source inverses")
  need(len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"]and len(p.functions(candidate))==1457,"exact complete integrated candidate")
  inherited_controls=load(Q/"inherited1445_source_controls.py",pins["inherited1445_source_controls.py"],"nonzero159_unchanged_parent_source_controls")
  inherited_directory=O/"original1445-source-controls";inherited_directory.mkdir()
  inherited_report=inherited_controls.run(previous,p.PARENT_DIRECTORY,inherited_directory,read(previous.PARENT,previous.CONFIG["parent_source_sha256"]),parent,read,dump,need,sha)
  need(len(inherited_report["controls"])==20 and inherited_report["refusals"]==40 and inherited_report["inherited_refusal_constructions"]==12 and inherited_report["new_combined_core_constructions"]==8 and inherited_report["semantic_or_native_execution"]is False,"all original20/40 parent controls executed unchanged")
  toolkit=T/"tensor_rankn_unified1396_v2";build_path=toolkit/"build_portable.py";part_path=toolkit/"partition_portable.py"
  build=load(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","nonzero159_original_fixed_builder")
  part=load(part_path,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","nonzero159_original_fixed_partitioner")
  read(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
  rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  need(build.LIMITS==parent_contract["unit_limits"],"all original compiler and partition limits unchanged")
  parsed=build.parse_source(candidate);need(parsed["functions"]==1457,"entire original strict parser")
  units=part.partition(candidate,rng,owners,"rankn_zero1457")
  need(0<len(units)<=build.LIMITS["objects"],"actual complete partition count under unchanged original object limit")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="rankn_zero1457",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{key:parsed[key]for key in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1457,"fixed parser/import-signature/unit coverage")
  maximum=0
  for name,body in p.functions(candidate).items():
   for match in re.finditer(rb"^block \w+\(([^)]*)\)",body,re.M):
    count=0 if not match[1]else len(match[1].split(b","));maximum=max(maximum,count);need(count<=16,"fixed16 block parameter ceiling")
  controls=load(Q/"source_controls.py",pins["source_controls.py"],"nonzero159_twenty_source_variants")
  baseline_diagnostic=controls.complete_diagnostic_roundtrip(parsed)
  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))
  control_report=controls.run(p,inputs,parent_proof,candidate,O/"controls",build,write,dump)
  need(control_report["variants"]==40 and control_report["refusals"]==80 and control_report["positive_controls"]==2 and control_report["mutant_native_execution"]is False and control_report["mutant_HIA_execution"]is False,"all original forty component whole-function variants and eighty identity refusals")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in control_report["outcomes"]),"all forty complete typed parser diagnostics")
  dump(O/"source-controls.json",control_report);dump(O/"complete-source-module-inverses.json",source_inverses)
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,maximum_block_arguments=maximum,compiler_executed=False,full_HIA_semantics_claimed=False))
  template_raw=read(Q/"source-contract-template.json",pins["source-contract-template.json"]);contract=json.loads(template_raw)
  need(contract["schema"]=="heptatorch.rankn-i64-zero-operations1457.source-contract.v1"and contract["source_sha256"]==sha(candidate)and contract["source_bytes"]==len(candidate)and contract["functions"]==1457 and contract["parent_source_sha256"]==sha(parent),"complete integrated draft contract identity")
  need(contract["local_inputs"]=={}and contract["local_modes"]=={}and contract["reference_executed"]is False and contract["native_executed"]is False and contract["compiler_executed"]is False and contract["combined_runtime_qualified"]is False,"explicit no combined numerical or build qualification")
  need(contract["component_source_sha256"]=={k:v["source_sha256"]for k,v in p.CONFIG["components"].items()}and contract["component_contract_sha256"]=={k:v["contract_sha256"]for k,v in p.CONFIG["components"].items()},"both complete independent components fixed")
  contract.update(status="SOURCE_IDENTITIES_FROZEN_COMPLETION_REQUIRES_MATCHING_ACTUAL_REPORT",local_inputs=pins,local_modes={row["name"]:row["mode"]for row in payload["files"]},units_planned=len(units),unit_limits=build.LIMITS,strict_parser_SSA_partition_executed=True,source_only_controls=40,source_identity_refusals=80,inherited1445_source_controls=20,inherited1445_identity_refusals=40,complete_parser_diagnostic_roundtrips=41,diagnostic_encoding="typed-python-diagnostic.v1",source_controller_sha256=sha(controller),source_controller_derivation_sha256=sha(read(derivation_path)),source_payload_sha256=PAYLOAD_SHA,partition_manifest_sha256=sha(read(partition/"manifest.json")),full_upstream_contract_qualified=False,full_HIA_semantics_claimed=False)
  dump(Q/"source-contract.json",contract);dump(O/"source-contract.json",contract)
  proof=p.verify_source(candidate,read);need(p.recover_parent(candidate,read)==parent,"public complete source verifier after immutable final contract creation")
  need(proof["complete_parent_inverse"]is True and proof["complete_component158_inverse"]is True and proof["complete_component159_inverse"]is True and proof["both_previous_command_aliases_complete"]is True and proof["all12_component_bodies_unchanged"]is True and proof["complete_public_entry_unchanged"]is True and proof["functions"]==1457 and proof["parent_functions"]==1445 and proof["unchanged_parent_functions"]==1444,"complete1457 and two1451 identities, every1445 function")
  need(proof["parent_proof"]==parent_proof and proof["native_executed"]is False and proof["compiler_executed"]is False and proof["reference_executed"]is False and proof["HIA_interpreted"]is False and proof["native_qualification_transferred"]is False,"all original parent predicates and explicit source-only boundary")
  need(set(proof["component_proofs"])=={"158","159"}and proof["combined_runtime_qualified"]is False,"both complete original component verifiers; no runtime qualification transfer")
  for label,row in p.CONFIG["components"].items():
   need(p.recover_component(candidate,label,read)==recovered_components[label]and proof["component_proofs"][label]["source_sha256"]==row["source_sha256"],"public complete component inverse "+label)
  dump(O/"source-proof.json",proof);dump(O/"component-proofs.json",proof["component_proofs"])
  write(O/"source-controller.py",controller);write(O/"source-controller-origin159.py",original159_controller);write(O/"source-controller-origin1445.py",original_controller);write(O/"source-controller-origin1433.py",original1433)
  dump(O/"source-controller-previous159-derivation.json",original159_d)
  write(O/"source-controller-derivation.json",read(derivation_path));write(O/"source-controller-original1445-derivation.json",old_controller_derivation_raw);write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  dump(O/"parent-proof.json",dict(parent_contract=parent_contract,parent_proof=parent_proof,whole_parent_inverse_sha256=sha(parent),actual_original1445_source_controls=inherited_report,all_old_qualifications_transferred=False))
  need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in Q.rglob("*")),"every final production file and only the immutable contract")
  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all physical inputs unchanged")
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_COMBINED158_159_COMPLETE_SOURCE_THREE_WHOLE_INVERSES_STRICT_PARSER_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1457,parent_source_sha256=sha(parent),parent_functions=1445,project_sha256=pins["project.py"],source_contract_sha256=sha(read(Q/"source-contract.json")),whole1445_inverse=True,whole158_inverse=True,whole159_inverse=True,component_source_sha256=contract["component_source_sha256"],unchanged_parent_functions=1444,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],all12_component_bodies_unchanged=True,public_entry_unchanged=True,source_variants=40,source_identity_refusals=80,inherited1445_variants=20,inherited1445_identity_refusals=40,inherited1445_original_refusal_constructions=12,inherited1445_combined_core_constructions=8,complete_parser_diagnostic_roundtrips=41,source_inputs=len(proof["inputs"]),production_files=len(names)+1,partition_units=len(units),maximum_block_arguments=maximum,fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),controls_sha256=sha(read(O/"source-controls.json")),inherited_controls_sha256=sha(read(inherited_directory/"source-controls.json")),source_controller_complete_inverse=controller_inverse,source_controller_previous159_complete_inverse=previous_controller_inverse,reference_executed=False,combined_output_layout_or_version_qualified=False,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False,combined_runtime_qualified=False,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
 except BaseException:
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False))
  raise
if __name__=="__main__":main()
