#!/usr/bin/env python3
"""Fill163 SOURCE; historical180 remain bound, own33 diagnostics execute without numerical or compiler runs."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-fill163-complete-source-payload-v1.json")
PAYLOAD_SHA="e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c"  # Complete reviewed source/evidence payload; no product execution.
Q=T/"tensor_where_promotion1487_source_v1"
O=B/"tensor-rankn-fill1493-draft-v1/source-v1"
FILL_Q=T/"tensor_rankn_fill_source_v1"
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
 groups=(O/"original1457-controls",O/"original1467-controls",O/"controls",O/"fill-controls")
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
def bind_completed_parent(payload,pins):
 rows=payload["historical_parent_bindings"]
 required={"report","contract","source_proof","input_inventory","authority","source_intent","partition_record","partition_manifest","parent_binding"}
 need(len(rows)==9 and len({r["path"]for r in rows})==9 and {r["role"]for r in rows}==required,"all nine complete actual1487 parent evidence bodies")
 evidence={};bindings=[]
 for row in rows:
  raw=read(row["path"],row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(Path(row["path"]).lstat().st_mode)==row["mode"],"exact original parent evidence bytes and mode")
  copies={item["name"]:item for item in payload["files"]};copy=copies[row["local_copy"]];copy_raw=copy["text"].encode()
  need(len(copy_raw)==copy["bytes"]and sha(copy_raw)==pins[row["local_copy"]]and copy_raw==raw,"whole historical evidence copy equals original")
  need(row["role"]not in evidence,"unique original evidence role");evidence[row["role"]]=json.loads(raw)
  bindings.append({k:row[k]for k in("role","path","bytes","sha256","mode","local_copy")})
 report=evidence["report"];contract=evidence["contract"];proof=evidence["source_proof"];inventory=evidence["input_inventory"]
 need(report["status"]=="PASS_WHERE1487_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"and report["source_sha256"]==payload["parent_source_sha256"]and report["functions"]==1487,"actual complete original1487 SOURCE result")
 need(contract["source_sha256"]==payload["parent_source_sha256"]and contract["functions"]==1487,"whole original1487 source contract")
 need(report["source_contract_sha256"]==payload["parent_contract_sha256"]and report["source_proof_sha256"]==payload["parent_proof_sha256"],"original report contract and proof binding")
 need(report["new_complete_parser_diagnostic_roundtrips"]==16 and report["historical_complete_parser_diagnostic_roundtrips"]==164 and report["historical_controls_reexecuted"]is False,"all180 historical complete parser diagnostics remain historical")
 expected={"source_variants":15,"source_identity_refusals":30,"new_complete_parser_diagnostic_roundtrips":16,"historical_complete_parser_diagnostic_roundtrips":164}
 need(all(report[k]==v for k,v in expected.items()),"unchanged actual parent control denominators")
 original164={"source_variants":36,"source_identity_refusals":72,"inherited1475_variants":48,"inherited1475_identity_refusals":96,"inherited1467_variants":36,"inherited1467_identity_refusals":72,"inherited1457_variants":40,"inherited1457_identity_refusals":80,"inherited1445_variants":20,"inherited1445_identity_refusals":40,"reference_record_refusals":32}
 need(report["historical_original_control_denominators"]==original164,"all original164 controls and their source denominators retained")
 for key in("native_executed","compiler_executed","reference_executed","HIA_interpreted","native_qualification_transferred","semantic_mutant_kills_claimed","full_upstream_contract_qualified"):
  need(report[key]is False,"parent SOURCE boundary "+key)
 need(len(inventory)==742 and len(proof["inputs"])==583 and report["source_inputs"]==583,"entire actual1487 inventory and source proof denominators")
 for path,row in proof["inputs"].items():
  need(path in inventory and all(inventory[path][k]==row[k]for k in("bytes","sha256")),"all583 proof inputs occur in full historical inventory")
 need(len(contract["local_inputs"])==155 and set(contract["local_inputs"])==set(contract["local_modes"]),"whole155 parent local-source contract")
 for name,pin in contract["local_inputs"].items():
  copy_name="history/parent1487/"+name;copy=copies[copy_name]
  need(copy["sha256"]==pin and copy["mode"]==contract["local_modes"][name]and pins[copy_name]==pin,"all155 full parent sources and original modes in payload")
 authority=evidence["authority"];need(authority["schema"]=="heptatorch.original-H-authority.v1"and authority["job_id"]=="1a26ff69875-10ced-13ff0","exact actual parent job identity")
 need(set(authority)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},"all original authority fields retained")
 intent=evidence["source_intent"];need(authority["request"]==intent["request"],"actual successful original request equals retained intent")
 launch=json.loads(authority["launch_raw"]);terminal=json.loads(authority["terminal_raw"])
 need(launch["job"]["id"]==authority["job_id"]and terminal["job_id"]==authority["job_id"],"launch and terminal same original job")
 need(terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["cancelled"]is False and terminal["timed_out"]is False,"original actual successful durable terminal")
 streams={"stdout":bytearray(),"stderr":bytearray()};eofs={"stdout":False,"stderr":False}
 need(len(authority["output_pages_raw"])==1,"all one complete original H page")
 for raw_page in authority["output_pages_raw"]:
  page=json.loads(raw_page);need(page["job_id"]==authority["job_id"],"original H page identity")
  for name in streams:
   part=page[name];raw=bytes.fromhex(part["bytes_hex"])
   need(raw.hex()==part["bytes_hex"]and raw.decode()==part["text"],"original exact H binary/text")
   need(part["offset"]==len(streams[name])and part["next_offset"]==part["offset"]+len(raw),"original H contiguous full stream")
   need(part["size"]==terminal["log_bytes"][name]["stored"]and(part["eof"]is False or part["next_offset"]==part["size"]),"original H total size and EOF")
   need(not eofs[name]or not raw,"no new bytes after complete EOF")
   streams[name].extend(raw);eofs[name]=part["eof"]
 for name,raw in streams.items():
  need(eofs[name]and terminal["log_bytes"][name]["seen"]==terminal["log_bytes"][name]["stored"]==len(raw),"all original bytes seen and stored")
  need(terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None and terminal["log_synced"][name]is True,"no original stream truncation or error")
 need(len(streams["stdout"])==15939 and not streams["stderr"]and json.loads(streams["stdout"])==report,"complete original H emitted report equals full physical report")
 characterized=proof["parent_original_fixed48_characterization"]
 need(report["original_fixed48_characterization"]==characterized and characterized["cases"]==48 and characterized["successes"]==45 and characterized["rejected"]==3 and characterized["record_controls_reexecuted"]==0,"all original where48 and non-reexecution boundary unchanged")
 manifest=evidence["partition_manifest"];partition=evidence["partition_record"]
 need(report["partition_units"]==len(manifest["units"])==28 and manifest["runtime"]["sha256"]==payload["parent_source_sha256"]and partition["limits"]==report["fixed_limits"],"all actual1487 partition units and original limits")
 need(evidence["parent_binding"]["newly_executed_historical_controls"]==0 and evidence["parent_binding"]["historical_parser_diagnostics"]==164,"whole original parent SOURCE history retained")
 return dict(report=report,contract=contract,proof=proof,inventory=inventory,authority=authority,bindings=bindings,historical_control_denominators=dict(actual1487=expected,original164=original164))

def main():
 global BOUNDED
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();controller=read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["schema"]=="heptatorch.fill1493.complete-source-preparation.v1"and payload["directory"]==str(FILL_Q)and payload["output"]==str(O),"exact new SOURCE namespace")
 need(payload["expected_functions"]==1493 and payload["expected_parent_functions"]==1487 and payload["semantic_reference_frozen"]is False,"exact source and unchanged original reference scope")
 for key in("reference_execution_authorized","compiler_execution_authorized","native_execution_authorized"):
  need(payload[key]is False,"SOURCE only execution boundary")
 need(payload["historical_parent_controls_reexecuted"]is False and payload["new_complete_parser_diagnostic_roundtrips"]==33 and payload["historical_parent_complete_parser_diagnostics"]==180,"new33 diagnostics and historical180 remain distinct")
 derivation_path=B/"continuation-inputs/prepare-runtime-fill163-complete-source-v1-derivation.json"
 derivation=json.loads(read(derivation_path));ancestor_controller=read(B/"continuation-inputs/prepare-scope-where1487-promotion-complete-source-v1.py","5ec9274694ad8e322c0f99a05d8c39b6d0ff08b31a4b9a266155c30d361c682f")
 need(derivation["original_complete_text"].encode()==ancestor_controller and derivation["derived_complete_text"].encode()==controller,"whole old and new controller endpoints")
 controller_inverse=module_inverse(ancestor_controller,controller,derivation,"actual13ff0-to1493-complete-controller")
 planned_pins={row["name"]:row["sha256"]for row in payload["files"]}
 need(len(planned_pins)==len(payload["files"])==payload["preparation_files"]and planned_pins==payload["local_inputs"],"full planned source denominator before directory creation")
 historical=bind_completed_parent(payload,planned_pins)
 previous=load(Q/"project.py",payload["parent_project_sha256"],"fill1493_unchanged_complete_parent_project")
 parent=read(Path(payload["parent_source_path"]),payload["parent_source_sha256"]);parent_proof=previous.verify_source(parent,read)
 need(parent_proof==historical["proof"]and len(parent_proof["inputs"])==583,"all583 unchanged parent inputs before new directory creation")
 fixed=payload["fixed_source_tool_inputs"];need(len(fixed)==4,"exact fixed builder partition rng and Owner units")
 raw_tools={}
 for row in fixed:
  raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE(Path(row["path"]).lstat().st_mode)==row["mode"],"complete fixed tool preflight")
  need(historical["inventory"][row["path"]]=={k:row[k]for k in("bytes","sha256","mode")},"unchanged actual parent tool binding");raw_tools[row["role"]]=raw
 FILL_Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];rel=Path(name)
   need(type(name)is str and name not in names and not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name and name!="source-contract.json","unique exact own source path");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete source payload")
   need(row["mode"]==0o644,"fixed explicit own source mode")
   if name.endswith(".py"):compile(raw,str(FILL_Q/name),"exec",dont_inherit=True,optimize=0)
   write(FILL_Q/name,raw,row["mode"])
  pins={r["name"]:r["sha256"]for r in payload["files"]}
  need(len(names)==payload["preparation_files"]and pins==payload["local_inputs"],"complete own preparation sources")
  need({path.relative_to(FILL_Q).as_posix()for path in FILL_Q.rglob("*")if path.is_file()}==names and all(not path.is_symlink()for path in FILL_Q.rglob("*")),"entire new source census before contract")
  old_contract=json.loads(read(Q/"source-contract.json",payload["parent_contract_sha256"]))
  for name in("bounded_source_evidence.py","bounded_evidence_controls.py"):
   need(read(FILL_Q/name,pins[name])==read(Q/name,old_contract["local_inputs"][name]),"unchanged entire canonical I/O helper")
  BOUNDED=load(FILL_Q/"bounded_source_evidence.py",pins["bounded_source_evidence.py"],"fill1493_unchanged_bounded_evidence")
  BOUNDED.configure(O,READS);BOUNDED.phase("all-own-source-files-installed")
  need(historical["contract"]==old_contract,"whole actual parent contract")
  dump(O/"historical-parent-SOURCE-binding.json",dict(status="PASS_FULL_ORIGINAL13FF0_H_REPORT_CONTRACT_PROOF_AND_INVENTORY_BINDING",original_job_id=historical["authority"]["job_id"],bindings=historical["bindings"],historical_control_denominators=historical["historical_control_denominators"],historical_parser_diagnostics=180,newly_executed_historical_controls=0,large_historical_control_bodies_reread=False,whole_original_root_review_sha256=pins["history/actual1487/root-closure.json"],qualification_transferred=False))
  need(parent_proof==historical["proof"]and len(parent_proof["inputs"])==583,"all583 original source inputs and entire public parent proof unchanged")
  need(previous.recover_parent(parent,read)==read(previous.PARENT,previous.CONFIG["parent_source_sha256"]),"whole original1487 to1486 inverse through unchanged public verifier")
  p=load(FILL_Q/"project.py",pins["project.py"],"fill1493_complete_promotion_project")
  need(p.HERE==FILL_Q and p.PARENT_DIRECTORY==Q and p.PARENT==Path(payload["parent_source_path"]),"exact new source module and frozen parent namespace")
  inputs={FILL_Q/name:read(FILL_Q/name,pin)for name,pin in pins.items()};inputs[p.PARENT]=parent
  candidate=p._construct(inputs)
  need(p._recover(candidate,inputs)==parent and len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"],"whole1493 candidate and exact entire1487 inverse")
  for label,before_name,after_name,derivation_name in(("project","history/parent1487/project.py","project.py","project-derivation.json"),("source_controls","history/parent1487/source_controls_complete.py","source_controls_complete.py","source-controls-derivation.json")):
   before=read(FILL_Q/before_name,pins[before_name]);after=read(FILL_Q/after_name,pins[after_name]);d=json.loads(read(FILL_Q/derivation_name,pins[derivation_name]))
   need(d["original_complete_text"].encode()==before and d["derived_complete_text"].encode()==after,"whole module endpoints retained")
   module_inverse(before,after,d,label)
  toolkit=T/"tensor_rankn_unified1396_v2"
  build=load(toolkit/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","fill1493_fixed_builder")
  part=load(toolkit/"partition_portable.py","ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","fill1493_fixed_partitioner")
  need(raw_tools["builder"]==read(FILL_Q/"history/parent1487/origins/fixed-builder.py",pins["history/parent1487/origins/fixed-builder.py"]),"whole exact frozen parser source")
  need(build.LIMITS==old_contract["unit_limits"]==historical["report"]["fixed_limits"],"all fixed source and partition limits unchanged")
  BOUNDED.phase("before-own-full-parser-partition",release=True)
  parsed=build.parse_source(candidate);need(parsed["functions"]==1493,"complete fixed parser on new candidate")
  units=part.partition(candidate,raw_tools["rng"],raw_tools["owners"],"fill1493")
  need(0<len(units)<=build.LIMITS["objects"],"actual own partition count under unchanged ceiling")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="fill1493",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{key:parsed[key]for key in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1493,"complete fixed SSA/import/unit coverage")
  del checked,checked_units
  maximum=0
  for name,body in p.functions(candidate).items():
   for match in re.finditer(rb"^block \w+\(([^)]*)\)",body,re.M):
    count=0 if not match[1]else len(match[1].split(b","));maximum=max(maximum,count);need(count<=16,"unchanged16 block argument ceiling")
  BOUNDED.phase("own-parser-partition-complete",release=True)
  controls=load(FILL_Q/"source_controls_complete.py",pins["source_controls_complete.py"],"fill1493_thirtytwo_source_identity_controls")
  codec=lambda raw:raw[raw.index(b"def diagnostic_encode("):raw.index(b"def run(")]
  need(codec(read(FILL_Q/"history/parent1487/source_controls_complete.py",pins["history/parent1487/source_controls_complete.py"]))==codec(read(FILL_Q/"source_controls_complete.py",pins["source_controls_complete.py"])),"whole original complete typed diagnostic codec unchanged")
  baseline=controls.complete_diagnostic_roundtrip(parsed)
  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline));del parsed,baseline
  BOUNDED.phase("own-baseline-published",release=True)
  own_report=controls.run(p,inputs,parent_proof,candidate,O/"fill-controls",build,write,dump)
  need(own_report["variants"]==32 and own_report["refusals"]==64 and own_report["positive_controls"]==2 and own_report["mutant_native_execution"]is False and own_report["mutant_HIA_execution"]is False,"all32 complete variants and64 identity refusals; no semantic kills")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in own_report["outcomes"]),"all32 full typed parser diagnostics")
  BOUNDED.copy_report(O/"source-controls.json",O/"fill-controls/report.json",own_report);del own_report,inputs
  BOUNDED.phase("own32-controls-published-and-released",release=True)
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,maximum_block_arguments=maximum,compiler_executed=False,full_HIA_semantics_claimed=False))
  template=json.loads(read(FILL_Q/"source-contract-template.json",pins["source-contract-template.json"]))
  need(template["schema"]=="heptatorch.tensor-rankn-fill163.source-contract.v1"and template["local_inputs"]=={}and template["local_modes"]=={}and template["units_planned"]is None and template["unit_limits"]is None,"exact inactive own contract template")
  need(template["source_sha256"]==sha(candidate)and template["source_bytes"]==len(candidate)and template["functions"]==1493 and template["parent_source_sha256"]==sha(parent),"complete own source contract identities")
  template.update(status="SOURCE_IDENTITIES_FROZEN_COMPLETION_REQUIRES_MATCHING_ACTUAL_REPORT",local_inputs=pins,local_modes={r["name"]:r["mode"]for r in payload["files"]},units_planned=len(units),unit_limits=build.LIMITS,strict_parser_SSA_partition_executed=True,source_controller_sha256=sha(controller),source_controller_derivation_sha256=sha(read(derivation_path)),source_payload_sha256=PAYLOAD_SHA,partition_manifest_sha256=sha(read(partition/"manifest.json")),historical_parent_report_sha256=payload["parent_report_sha256"],historical_parent_authority_sha256=payload["parent_authority_sha256"],historical_parent_root_review_sha256=pins["history/actual1487/root-closure.json"])
  dump(FILL_Q/"source-contract.json",template);dump(O/"source-contract.json",template)
  BOUNDED.phase("before-complete-public-source-proof",release=True)
  proof=p.verify_source(candidate,read)
  need(p.recover_parent(candidate,read)==parent and proof["parent_proof"]==parent_proof,"whole public1487 inverse and exact complete original parent proof")
  need(proof["functions"]==1493 and proof["parent_functions"]==1487 and proof["unchanged_parent_functions"]==1486 and proof["complete_parent_inverse"]is True and proof["complete_public_entry_unchanged"]is True and proof["complete_dispatcher_unchanged"]is False and proof["complete_previous_dispatcher_alias"]is True and proof["semantic_reference_frozen"]is False,"all new source predicates")
  for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
   need(proof[key]is False,"no numerical or compiler qualification transfer")
  dump(O/"source-proof.json",proof)
  dump(O/"parent-proof.json",dict(parent_contract=old_contract,parent_proof=parent_proof,whole_parent_inverse_sha256=sha(parent),historical_complete_SOURCE_report=historical["report"],historical_complete_SOURCE_authority=historical["authority"],historical_control_denominators=historical["historical_control_denominators"],historical_parent_diagnostics=180,newly_reexecuted_parent_controls=0,large_historical_control_bodies_reread=False,all_old_qualifications_transferred=False))
  write(O/"source-controller.py",controller);write(O/"source-controller-derivation.json",read(derivation_path));write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  need({path.relative_to(FILL_Q).as_posix()for path in FILL_Q.rglob("*")if path.is_file()}==names|{"source-contract.json"}and all(not path.is_symlink()for path in FILL_Q.rglob("*")),"complete own production census")
  BOUNDED.phase("before-complete-final-input-recheck",release=True)
  for spelling,row in list(READS.items()):BOUNDED.recheck(spelling,row)
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_FILL1493_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1493,parent_source_sha256=sha(parent),parent_functions=1487,unchanged_parent_functions=1486,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],complete_parent_inverse=True,complete_parent_public_source_proof_equal=True,original_parent_source_inputs=583,project_sha256=pins["project.py"],source_contract_sha256=sha(read(FILL_Q/"source-contract.json")),source_variants=32,source_identity_refusals=64,new_complete_parser_diagnostic_roundtrips=33,historical_complete_parser_diagnostic_roundtrips=180,historical_controls_reexecuted=False,historical_original_control_denominators=historical["historical_control_denominators"],historical_parent_root_review_sha256=pins["history/actual1487/root-closure.json"],historical_parent_report_sha256=payload["parent_report_sha256"],source_inputs=len(proof["inputs"]),production_files=len(names)+1,partition_units=len(units),maximum_block_arguments=maximum,fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),controls_sha256=BOUNDED.digest(O/"source-controls.json"),source_controller_complete_inverse=controller_inverse,original_fixed48_characterization=parent_proof["parent_original_fixed48_characterization"],fill163_fixed48_observations_pending=True,semantic_reference_frozen=False,reference_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False,semantic_mutant_kills_claimed=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-started,bounded_source_evidence=BOUNDED.evidence_summary())
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True,allow_nan=False),flush=True)
 except BaseException:
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False))
  raise
if __name__=="__main__":main()
