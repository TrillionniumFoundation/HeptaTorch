#!/usr/bin/env python3
"""Actual source-admission refusals and complete-Owner predicate controls."""
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def check(output):
 output=Path(output);output.mkdir(parents=True,exist_ok=False)
 p=load(HERE/"project.py","getter_controls_production_project");p.python()
 raw=p.read(HERE/"source-contract.json");own=p.contract(p.sha(raw))
 originals={name:p.read(HERE/name,pin) for name,pin in own["inputs"].items()}
 gate=load(HERE/"gate.py","getter_controls_whole_owner_predicates")
 need=p.need
 need(gate.EXPECTED==p.EXPECTED,"declared full native denominators")
 hpath=p.ROOT/"tools/current_runtime/integrated_activation1177_gradfn_mode/history_model.py"
 h=p.load(hpath,"getter_controls_original_owner_decoder",p.DEPENDENCIES[str(hpath.relative_to(p.ROOT))])
 diagpath=hpath.parent/"diagnosis.json";diag=json.loads(p.read(diagpath,"9fb09556b11ac15955bfdd3d120bf4d3d728ec1304e936ba00da76a23fa20578"))
 fixture=diag["fixtures"][0];case=json.loads(p.read(Path(fixture["case_report"]),fixture["case_report_sha256"]))
 snap=next(x for x in case["snapshots"] if x["label"].endswith("/after"))
 packed=p.read(Path(snap["owner_path"]),snap["compressed_sha256"]);decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
 body=decoder.decompress(packed,max_length=snap["owner_bytes"]+1)
 need(decoder.eof and not decoder.unused_data and len(body)==snap["owner_bytes"] and p.sha(body)==snap["owner_sha256"],"complete unchanged actual original Owner bytes")
 wrapper=dict(pointer=1,length=len(body),live=1,bytes=body)
 need(gate.same_contents(wrapper,dict(wrapper)),"complete Owner equality positive")
 moved=dict(wrapper,pointer=2)
 need(gate.same_contents(wrapper,moved),"successful transport pointer relocation is not Owner mutation")
 m=h.Memory(body);n=next(iter(snap["nodes"].values()))["node"];handle=m.node(n)[24]
 class Snapshot:
  def owner(self):return wrapper
 got,_=gate.physical(dict(history_memory=h.Memory),Snapshot(),handle)
 need(got["node_id"]==n and got["node"]==m.node(n),"whole actual public-table and private-descriptor decode")
 predicate_rows=[]
 for at in sorted({0,len(body)-1,m.physical(m.dp(n)+656)}):
  changed=bytearray(body);changed[at]^=1
  need(not gate.same_contents(wrapper,dict(wrapper,bytes=bytes(changed))),"single changed Owner byte cannot be hidden")
  predicate_rows.append(dict(label="changed-raw-owner-byte",offset=at,rejected=True))
 for label,other in (
  ("boolean-pointer",dict(wrapper,pointer=True)),("zero-pointer",dict(wrapper,pointer=0)),
  ("dead-owner",dict(wrapper,live=0)),("wrong-extent",dict(wrapper,length=len(body)-1)),
  ("mutable-payload",dict(wrapper,bytes=bytearray(body))),("extra-field",dict(wrapper,extra=1))):
  refused=False
  try:gate.owner_receipt(other)
  except AssertionError:refused=True
  need(refused,"malformed complete Owner descriptor rejected: "+label)
  predicate_rows.append(dict(label=label,rejected=True))
 class RejectedPacket:
  def __init__(self,after):self.current=wrapper;self.after=after;self.frames=0;self.phase="source-control"
  def owner(self):return self.current
  def error(self,commands,status):self.current=self.after;self.frames+=1
 records=[];gate.reject(RejectedPacket(dict(wrapper)),[(13,handle,2)],4,"control-only",records)
 need(len(records)==1,"unchanged complete rejected Owner predicate positive")
 refused=False
 try:gate.reject(RejectedPacket(moved),[(13,handle,2)],4,"control-only",[])
 except AssertionError:refused=True
 need(refused,"invalid packet also requires actual transport pointer identity")
 predicate_rows.append(dict(label="invalid-packet-pointer-relocation",rejected=True))
 mutations=[
 ("metadata-raw-bytes-omitted","gate.py",'and before["bytes"]==after["bytes"]','and len(before["bytes"])==len(after["bytes"])'),
 ("invalid-pointer-omitted","gate.py",'need(before==after,"every Owner byte and transport identity restored on "+label)','need(before["bytes"]==after["bytes"],"every Owner byte and transport identity restored on "+label)'),
 ("invalid-mode-expects-success","gate.py",'[(13,view,mode)],4,"gradfn-"+name+"-invalid-mode-','[(13,view,mode)],0,"gradfn-"+name+"-invalid-mode-'),
 ("FE-negative-made-valid","gate.py",'prefix+[(13,wire.reference(1),2)],4','prefix+[(13,wire.reference(1),1)],4'),
 ("fewer-stale-reads","gate.py",'for index in range(3):\n   read_mode(state,native,view,0,"gradfn-"+name+"-stale-metadata-','for index in range(2):\n   read_mode(state,native,view,0,"gradfn-"+name+"-stale-metadata-'),
 ("history-fields-omitted","gate.py",'need(all(saved[k]==before["node"][k] for k in SNAPSHOT_FIELDS)','need(True or all(saved[k]==before["node"][k] for k in SNAPSHOT_FIELDS)'),
 ("denominator-changed","gate.py",'EXPECTED=dict(geometries=3,reads=33,refusals=81)','EXPECTED=dict(geometries=3,reads=30,refusals=81)'),
 ("pure-result-not-compared","read_record.py",'json.loads(json.dumps(result,sort_keys=True,allow_nan=False))==actual','(0 == 0 and True)'),
 ("pure-refusals-not-counted","read_record.py",'and replay.refusals==81','and replay.refusals>=0'),
 ("pure-unused-Owner-accepted","read_record.py",'need(owners.observed==set(owners.rows),','need(owners.observed<=set(owners.rows),'),
 ("native-counts-not-checked","qualify.py",'p.need({k:result[k] for k in p.EXPECTED}==p.EXPECTED,','p.need(True,'),
 ("false-producer-claim","qualify.py",'all_invalid_packets_complete_Owner_including_pointer_unchanged=True','all_invalid_packets_complete_Owner_including_pointer_unchanged=False'),
 ]
 refusals=[]
 def reject_source(label,files,contract_value):
  target=output/label;target.mkdir()
  for name,blob in files.items():
   with (target/name).open("xb") as f:f.write(blob)
  cdata=p.data(contract_value)
  with (target/"source-contract.json").open("xb") as f:f.write(cdata)
  actual=load(target/"project.py","getter_damaged_source_"+label.replace("-","_"))
  actual.ROOT=p.ROOT
  rejected=False;message=""
  try:actual.contract(p.sha(cdata))
  except AssertionError as error:
   message=str(error);rejected="whole predeclared actual source contract" in message
  need(rejected,"actual complete production contract must refuse: "+label)
  refusals.append(dict(label=label,source_contract_sha256=p.sha(cdata),message=message,
   complete_files={name:dict(bytes=len(blob),sha256=p.sha(blob)) for name,blob in files.items()},
   complete_original_files_retained=True))
 for label,name,before,after in mutations:
  original=originals[name];before=before.encode();after=after.encode()
  need(original.count(before)==1 and after not in original,"one precise semantic mutation: "+label)
  damaged=original.replace(before,after,1)
  compile(damaged,name,"exec",dont_inherit=True,optimize=0)
  files=dict(originals);files[name]=damaged;reject_source(label,files,own)
 contract_mutants=[]
 for key,value in (
  ("candidate_source_sha256","0"*64),("candidate_project_sha256","0"*64),
  ("candidate_contract_sha256","0"*64),("functions",1176),("metadata_mode",1),
  ("grad_fn_mode",0),("invalid_mode_status",0),("numerical_qualification_claimed",True),
  ("original76_and_original804_separate_required",False)):
  changed=copy.deepcopy(own);changed[key]=value;contract_mutants.append(("contract-"+key,changed))
 changed=copy.deepcopy(own);changed["expected"]["refusals"]=0;contract_mutants.append(("contract-refusal-count",changed))
 changed=copy.deepcopy(own);changed["unknown_field"]=True;contract_mutants.append(("contract-unknown-field",changed))
 for label,changed in contract_mutants:reject_source(label,originals,changed)
 need(len(mutations)==12 and len(contract_mutants)==11 and len(refusals)==23,"all complete source and contract negative controls")
 need(p.contract(p.sha(raw))==own,"original complete source contract still admitted")
 for name,blob in originals.items():need(p.read(HERE/name)==blob,"original frozen source unchanged")
 result=dict(status="PASS_COMPLETE_SOURCE_REFUSALS_AND_RAW_OWNER_PREDICATES_ONLY",
  native_source_sha256=p.sha(originals["gate.py"]),source_contract_sha256=p.sha(raw),
  source_mutants=12,contract_mutants=11,actual_production_refusals=len(refusals),
  original_actual_Owner_sha256=p.sha(body),original_actual_Owner_bytes=len(body),
  synthetic_pointer_wrapper_used_only_in_predicate_controls=True,
  malformed_or_changed_Owner_controls=len(predicate_rows),predicate_rows=predicate_rows,
  refusal_rows=refusals,physical_native_execution=False,physical_replay_execution=False,
  Torch_executed=False,compiler_executed=False,old_failed_runs_modified=False)
 p.dump(output/"report.json",result)
 return result
