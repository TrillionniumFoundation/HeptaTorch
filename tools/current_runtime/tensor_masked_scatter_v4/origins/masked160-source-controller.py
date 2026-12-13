#!/usr/bin/env python3
"""Create-only masked_select160 SOURCE; complete1457/1445/158/159 inverses, no compiler/native/Torch."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-masked-select1467-complete-source-payload-v2.json")
PAYLOAD_SHA="1fc17d3386c7760e300592e042e4aef2e2b88cd0195aad9d9185a52ffa8d48ce"
Q=T/"tensor_masked_select_v2"
O=B/"tensor-masked-select1467-draft-v1/source-v2"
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
 original1457_controller=read(Q/"origins/zero1457-source-controller.py",pins["origins/zero1457-source-controller.py"])
 need(original1457_controller==original_controller and sha(original_controller)=="5e6a7f66dd1d280a83176e785068c97ed22fa28b471f42450dc5115365956bf9","entire frozen1457 controller")
 inherited=load(Q/"origins/zero1457-source-controller.py",pins["origins/zero1457-source-controller.py"],"masked160_complete_original1457_source_controller")
 original1457_contract=json.loads(read(inherited.Q/"source-contract.json","9c1198b77467f24695904fd4d6d301838148d5e9f3730501c2d9fb58eaf458e7"))
 need(original1457_contract["functions"]==1457 and original1457_contract["source_sha256"]=="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5","actual complete original1457 source")
 original1445=read(B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1.py","c3275e3187e868084172ad4f0996d6bb363a56cab6f119ed31208cd0faf58b03")
 old_source_inverses=inherited.local_derivations(original1457_contract["local_inputs"],original1445)
 for path,row in tuple(inherited.READS.items()):
  raw=read(path,row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"all original1457 complete derivation inputs physically bound")
 outcomes={}
 for label,before_name,after_name,derivation_name,old_sha,count in(
   ("project","origins/zero1457-project.py","project.py","project-derivation.json","27a28cf2207734877a3f118349d21c7dbd13113b27aee3168a98f22bd6ec1de4",7),
   ("source_controls","origins/zero1457-source-controls.py","source_controls.py","source-controls-derivation.json","9558e1abc0f888a5fbfc965d828811bbaf127681b0f05731b496d91e95b310a6",3)):
  before=read(Q/before_name,pins[before_name]);after=read(Q/after_name,pins[after_name]);derivation=json.loads(read(Q/derivation_name,pins[derivation_name]))
  need(before==read(inherited.Q/after_name,old_sha),"entire original1457 module physically unchanged: "+label)
  need(derivation["original_complete_text"].encode()==before,"complete module origin retained")
  result=module_inverse(before,after,derivation,"whole1457-to160 "+label)
  need(result["original_sha256"]==old_sha and result["derived_sha256"]==derivation["derived"]["sha256"]and result["edits"]==count,"complete module derivation endpoints/count")
  outcomes[label]=result
 template_before=read(Q/"origins/zero1457-source-contract-template.json",pins["origins/zero1457-source-contract-template.json"])
 template_after=read(Q/"source-contract-template.json",pins["source-contract-template.json"])
 template_d=json.loads(read(Q/"contract-template-derivation.json",pins["contract-template-derivation.json"]))
 need(template_before==read(inherited.Q/"source-contract-template.json",original1457_contract["local_inputs"]["source-contract-template.json"]),"whole original1457 draft template")
 need(template_d["original_complete_text"].encode()==template_before and template_d["derived_complete_text"].encode()==template_after and template_d["original"]["sha256"]==sha(template_before)and template_d["derived"]["sha256"]==sha(template_after)and template_d["whole_source_contract_replacement"]is True and template_d["qualification_transferred"]is False,"entire explicit new contract template with complete original inverse")
 outcomes["contract_template"]=dict(original_bytes=len(template_before),original_sha256=sha(template_before),derived_bytes=len(template_after),derived_sha256=sha(template_after),whole_original_retained=True,whole_derived_retained=True)
 before_controls=read(Q/"origins/zero1457-source-controls.py",pins["origins/zero1457-source-controls.py"])
 after_controls=read(Q/"source_controls.py",pins["source_controls.py"])
 def diagnostic_body(raw):
  begin=raw.index(b"def diagnostic_encode(");end=raw.index(b"def run(",begin);return raw[begin:end]
 need(diagnostic_body(after_controls)==diagnostic_body(before_controls),"all original typed diagnostic functions unchanged")
 wrapper=read(Q/"inherited1445_source_controls.py",pins["inherited1445_source_controls.py"])
 need(wrapper==read(inherited.Q/"inherited1445_source_controls.py",original1457_contract["local_inputs"]["inherited1445_source_controls.py"]),"entire original1445 control wrapper unchanged")
 own=load(Q/"source_controls.py",pins["source_controls.py"],"masked160_own_control_definitions_only")
 previous=load(Q/"origins/zero1457-source-controls.py",pins["origins/zero1457-source-controls.py"],"masked160_original1457_control_definitions_only")
 need(len(own.MUTATIONS)==36 and len(previous.MUTATIONS)==40,"complete own36 and original40 source controls")
 for item in own.MUTATIONS:
  before=read(Q/item["path"],pins[item["path"]]);old=item["before"].encode();new=item["after"].encode()
  need(item["count"]==1 and old!=new and before.count(old)==1 and len(before)==item["before_bytes"]and sha(before)==item["before_sha256"],"one own full-body source edit")
  after=before.replace(old,new,1)
  need(after.count(new)==1 and after.replace(new,old,1)==before and len(after)==item["after_bytes"]and sha(after)==item["after_sha256"],"entire own mutated body and inverse")
 return dict(own_modules=outcomes,complete_original1457_source_inverses=old_source_inverses,own_source_variants=36,own_identity_refusals_planned=72,original1457_source_variants=40,original1457_identity_refusals_planned=80,original1445_source_variants=20,original1445_identity_refusals_planned=40,diagnostic_functions_unchanged=True,all36_own_mutation_body_inverses_verified=True,numerical_qualification_transferred=False,semantic_or_native_execution=False)
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();controller=read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["schema"]=="heptatorch.masked-select160.complete-source-preparation.v1"and payload["directory"]==str(Q)and payload["output"]==str(O)and payload["expected_functions"]==1467 and payload["expected_parent_functions"]==1457,"exact masked_select source-only scope")
 need(payload["execution_scope"]=="SOURCE_PARSER_SSA_PARTITION_ONLY"and payload["reference_execution_authorized"]is False and payload["compiler_execution_authorized"]is False and payload["native_execution_authorized"]is False,"no numerical or compiler authorization")
 derivation_path=B/"continuation-inputs/prepare-scope-masked-select1467-complete-source-v2-derivation.json"
 derivation=json.loads(read(derivation_path))
 original1457_controller=read(B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1.py","5e6a7f66dd1d280a83176e785068c97ed22fa28b471f42450dc5115365956bf9")
 need(derivation["original_complete_text"].encode()==original1457_controller and derivation["derived"]["sha256"]==sha(controller),"whole original1457 controller and exact own endpoint")
 controller_inverse=module_inverse(original1457_controller,controller,derivation,"source-controller1457-to1467")
 Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];path=Path(name)
   need(type(name)is str and name not in names and not path.is_absolute()and".."not in path.parts and path.as_posix()==name and name!="source-contract.json","unique exact relative preparation file");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete source payload")
   if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
   need(type(row["mode"])is int and row["mode"]in(0o600,0o644),"fixed source mode");write(Q/name,raw,row["mode"])
  need(len(names)==payload["preparation_files"]and names==set(payload["local_inputs"]),"all complete preparation sources")
  pins={row["name"]:row["sha256"]for row in payload["files"]};need(pins==payload["local_inputs"],"full declared local source identity")
  need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names and all(not path.is_symlink()for path in Q.rglob("*")),"exact new source directory before final contract")
  source_inverses=local_derivations(pins,original1457_controller)
  p=load(Q/"project.py",pins["project.py"],"masked160_fixed_source_project")
  need(p.HERE==Q and p.CONFIG["source_sha256"]==payload["expected_source_sha256"]and p.CONFIG["source_bytes"]==payload["expected_source_bytes"],"complete own source identity")
  parent_contract_raw=read(p.PARENT_DIRECTORY/"source-contract.json",p.CONFIG["parent_contract_sha256"]);parent_contract=json.loads(parent_contract_raw)
  need(parent_contract["source_sha256"]==p.CONFIG["parent_source_sha256"]and parent_contract["source_bytes"]==p.CONFIG["parent_source_bytes"]and parent_contract["functions"]==1457,"actual whole1457 contract")
  for name,pin in parent_contract["local_inputs"].items():
   read(p.PARENT_DIRECTORY/name,pin);need(stat.S_IMODE((p.PARENT_DIRECTORY/name).lstat().st_mode)==parent_contract["local_modes"][name],"all exact parent physical modes")
  previous=load(p.PARENT_DIRECTORY/"project.py",p.CONFIG["parent_project_sha256"],"masked160_original1457_project")
  previous_inputs=previous.verify_inputs(read);parent=read(p.PARENT,p.CONFIG["parent_source_sha256"])
  need(len(parent)==p.CONFIG["parent_source_bytes"]and sha(parent)==payload["expected_parent_sha256"],"complete actual1457 parent extent")
  parent_proof=previous.verify_source(parent,read)
  need(parent_proof["functions"]==1457 and parent_proof["source_sha256"]==sha(parent)and parent_proof["source_bytes"]==len(parent),"complete unchanged1457 verifier identity")
  for key in("complete_parent_inverse","complete_component158_inverse","complete_component159_inverse","all12_component_bodies_unchanged","complete_public_entry_unchanged","both_previous_command_aliases_complete"):
   need(parent_proof[key]is True,"all inherited1457 semantic source predicates: "+key)
  for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","combined_runtime_qualified"):
   need(parent_proof[key]is False,"all inherited explicit qualification boundaries: "+key)
  need(parent_proof["parent_functions"]==1445 and parent_proof["unchanged_parent_functions"]==1444 and set(parent_proof["component_proofs"])=={"158","159"},"all old source and component denominators")
  original1457_d=json.loads(read(B/"continuation-inputs/prepare-runtime-zero1457-complete-source-v1-derivation.json",parent_contract["source_controller_derivation_sha256"]))
  original159_controller=read(B/"continuation-inputs/prepare-runtime-nonzero159-complete-source-v1.py","33e29c503b09ee97bdaa78f1d559a8f6d12c0eef3d720188c3837c40e1479523")
  need(original1457_d["original_complete_text"].encode()==original159_controller and original1457_d["derived"]["sha256"]==sha(original1457_controller),"whole actual parent controller ancestry")
  previous_controller_inverse=module_inverse(original159_controller,original1457_controller,original1457_d,"source-controller159-to1457 unchanged")
  common1445_contract=json.loads(read(previous.PARENT_DIRECTORY/"source-contract.json",previous.CONFIG["parent_contract_sha256"]))
  common1445=load(previous.PARENT_DIRECTORY/"project.py",previous.CONFIG["parent_project_sha256"],"masked160_original1445_project")
  common1445_source=previous.recover_parent(parent,read)
  need(common1445_source==read(previous.PARENT,previous.CONFIG["parent_source_sha256"])and len(common1445.functions(common1445_source))==1445,"whole physically bound common1445 recovery")
  ancestor_sources={"1445":common1445_source}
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
  inputs={Q/name:read(Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent
  candidate=p._construct(inputs);need(p._recover(candidate,inputs)==parent,"whole1467-to1457 inverse before parser")
  need(len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"]and len(p.functions(candidate))==1467,"exact complete own candidate")
  inherited_controls=load(Q/"inherited1445_source_controls.py",pins["inherited1445_source_controls.py"],"masked160_unchanged_original1445_source_controls")
  inherited_directory=O/"original1445-source-controls";inherited_directory.mkdir()
  inherited_report=inherited_controls.run(common1445,previous.PARENT_DIRECTORY,inherited_directory,read(common1445.PARENT,common1445.CONFIG["parent_source_sha256"]),common1445_source,read,dump,need,sha)
  need(len(inherited_report["controls"])==20 and inherited_report["refusals"]==40 and inherited_report["inherited_refusal_constructions"]==12 and inherited_report["new_combined_core_constructions"]==8 and inherited_report["semantic_or_native_execution"]is False,"all original20/40 common1445 controls executed unchanged")
  toolkit=T/"tensor_rankn_unified1396_v2";build_path=toolkit/"build_portable.py";part_path=toolkit/"partition_portable.py"
  build=load(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","masked160_original_fixed_builder")
  part=load(part_path,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","masked160_original_fixed_partitioner")
  read(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
  rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  need(build.LIMITS==parent_contract["unit_limits"]==common1445_contract["unit_limits"],"all original compiler and partition limits unchanged")
  parsed=build.parse_source(candidate);need(parsed["functions"]==1467,"entire original strict parser")
  units=part.partition(candidate,rng,owners,"masked_select1467")
  need(0<len(units)<=build.LIMITS["objects"],"actual complete partition count under unchanged original object limit")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="masked_select1467",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{key:parsed[key]for key in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1467,"fixed parser/import-signature/unit coverage")
  maximum=0
  for name,body in p.functions(candidate).items():
   for match in re.finditer(rb"^block \w+\(([^)]*)\)",body,re.M):
    count=0 if not match[1]else len(match[1].split(b","));maximum=max(maximum,count);need(count<=16,"fixed16 block parameter ceiling")
  old_controls=load(Q/"origins/zero1457-source-controls.py",pins["origins/zero1457-source-controls.py"],"masked160_original_forty_source_variants")
  parsed_parent=build.parse_source(parent);need(parsed_parent["functions"]==1457,"actual full unchanged parent parser")
  old_baseline=old_controls.complete_diagnostic_roundtrip(parsed_parent)
  dump(O/"original1457-complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=old_baseline))
  original_control_report=old_controls.run(previous,previous_inputs,parent_proof["parent_proof"],parent,O/"original1457-controls",build,write,dump)
  need(original_control_report["variants"]==40 and original_control_report["refusals"]==80 and original_control_report["positive_controls"]==2 and original_control_report["mutant_native_execution"]is False and original_control_report["mutant_HIA_execution"]is False,"all unchanged1457 forty variants/eighty refusals")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in original_control_report["outcomes"]),"all40 original full typed diagnostics")
  dump(O/"original1457-source-controls.json",original_control_report)
  controls=load(Q/"source_controls.py",pins["source_controls.py"],"masked160_own_thirty_six_source_variants")
  baseline_diagnostic=controls.complete_diagnostic_roundtrip(parsed)
  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))
  control_report=controls.run(p,inputs,parent_proof,candidate,O/"controls",build,write,dump)
  need(control_report["variants"]==36 and control_report["refusals"]==72 and control_report["positive_controls"]==2 and control_report["mutant_native_execution"]is False and control_report["mutant_HIA_execution"]is False,"all own36 whole-function variants/72 identity refusals")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in control_report["outcomes"]),"all36 own complete typed parser diagnostics")
  dump(O/"source-controls.json",control_report);dump(O/"complete-source-module-inverses.json",source_inverses)
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,maximum_block_arguments=maximum,compiler_executed=False,full_HIA_semantics_claimed=False))
  template_raw=read(Q/"source-contract-template.json",pins["source-contract-template.json"]);contract=json.loads(template_raw)
  need(contract["schema"]=="heptatorch.tensor-masked-select160.source-contract.v1"and contract["source_sha256"]==sha(candidate)and contract["source_bytes"]==len(candidate)and contract["functions"]==1467 and contract["parent_source_sha256"]==sha(parent),"entire own draft contract identity")
  need(contract["local_inputs"]=={}and contract["local_modes"]=={}and contract["changed_parent_functions"]==p.CONFIG["changed"]and contract["added_functions"]==p.CONFIG["added"],"entire exact declared candidate change set")
  for key in("reference_executed","native_executed","compiler_executed","HIA_interpreted","full_upstream_contract_qualified","native_qualification_transferred"):
   need(contract[key]is False,"explicit no numerical or build qualification: "+key)
  contract.update(status="SOURCE_IDENTITIES_FROZEN_COMPLETION_REQUIRES_MATCHING_ACTUAL_REPORT",local_inputs=pins,local_modes={row["name"]:row["mode"]for row in payload["files"]},units_planned=len(units),unit_limits=build.LIMITS,strict_parser_SSA_partition_executed=True,source_only_controls=36,source_identity_refusals=72,inherited1457_source_controls=40,inherited1457_identity_refusals=80,inherited1445_source_controls=20,inherited1445_identity_refusals=40,own_complete_parser_diagnostic_roundtrips=37,inherited1457_complete_parser_diagnostic_roundtrips=41,complete_parser_diagnostic_roundtrips=78,diagnostic_encoding="typed-python-diagnostic.v1",source_controller_sha256=sha(controller),source_controller_derivation_sha256=sha(read(derivation_path)),source_payload_sha256=PAYLOAD_SHA,partition_manifest_sha256=sha(read(partition/"manifest.json")),full_HIA_semantics_claimed=False)
  dump(Q/"source-contract.json",contract);dump(O/"source-contract.json",contract)
  proof=p.verify_source(candidate,read);need(p.recover_parent(candidate,read)==parent,"public complete source verifier after final immutable contract")
  need(proof["complete_parent_inverse"]is True and proof["complete_public_entry_unchanged"]is True and proof["complete_previous_dispatcher_alias"]is True and proof["complete_response_emitter_inverse"]is True and proof["functions"]==1467 and proof["parent_functions"]==1457 and proof["unchanged_parent_functions"]==1456,"all complete own source inverse predicates")
  need(proof["parent_proof"]==parent_proof and proof["native_executed"]is False and proof["compiler_executed"]is False and proof["reference_executed"]is False and proof["HIA_interpreted"]is False and proof["native_qualification_transferred"]is False,"entire unchanged parent proof and source-only boundary")
  for label,ancestor in ancestor_sources.items():need(p.recover_component(candidate,label,read)==ancestor,"public entire ancestor source recovery "+label)
  dump(O/"source-proof.json",proof);dump(O/"ancestor-proofs.json",dict(whole1457=parent_proof,whole1445=parent_proof["parent_proof"],components=parent_proof["component_proofs"]))
  write(O/"source-controller.py",controller);write(O/"source-controller-origin1457.py",original1457_controller);write(O/"source-controller-origin159.py",original159_controller);write(O/"source-controller-origin1445.py",original1445_controller);write(O/"source-controller-origin1433.py",original1433)
  dump(O/"source-controller-parent1457-derivation.json",original1457_d);write(O/"source-controller-derivation.json",read(derivation_path));write(O/"source-controller-original1445-derivation.json",original1445_d_raw);write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  dump(O/"parent-proof.json",dict(parent_contract=parent_contract,parent_proof=parent_proof,whole_parent_inverse_sha256=sha(parent),actual_original1457_source_controls=original_control_report,actual_original1445_source_controls=inherited_report,all_old_qualifications_transferred=False))
  need({path.relative_to(Q).as_posix()for path in Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in Q.rglob("*")),"every final production file and only the immutable contract")
  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all physical inputs unchanged")
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_MASKED_SELECT160_COMPLETE_SOURCE_ANCESTOR_INVERSES_STRICT_PARSER_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1467,parent_source_sha256=sha(parent),parent_functions=1457,project_sha256=pins["project.py"],source_contract_sha256=sha(read(Q/"source-contract.json")),whole1457_inverse=True,whole1445_inverse=True,whole158_inverse=True,whole159_inverse=True,unchanged_parent_functions=1456,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],public_entry_unchanged=True,source_variants=36,source_identity_refusals=72,inherited1457_variants=40,inherited1457_identity_refusals=80,inherited1445_variants=20,inherited1445_identity_refusals=40,inherited1445_original_refusal_constructions=12,inherited1445_combined_core_constructions=8,own_complete_parser_diagnostic_roundtrips=37,inherited1457_complete_parser_diagnostic_roundtrips=41,complete_parser_diagnostic_roundtrips=78,source_inputs=len(proof["inputs"]),production_files=len(names)+1,partition_units=len(units),maximum_block_arguments=maximum,fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),controls_sha256=sha(read(O/"source-controls.json")),inherited1457_controls_sha256=sha(read(O/"original1457-source-controls.json")),inherited1445_controls_sha256=sha(read(inherited_directory/"source-controls.json")),source_controller_complete_inverse=controller_inverse,source_controller_parent1457_complete_inverse=previous_controller_inverse,reference_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
 except BaseException:
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False))
  raise
if __name__=="__main__":main()
