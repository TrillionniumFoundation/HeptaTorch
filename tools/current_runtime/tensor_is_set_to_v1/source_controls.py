#!/usr/bin/env python3
"""Whole-framework inverse and strict source/authority rejection controls; no native."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main(a):
 a.output.mkdir(parents=True,exist_ok=False);cr=(HERE/"input-contract.json").read_bytes();need(sha(cr)==a.contract_sha256,"whole qualification contract")
 c=json.loads(cr);raw=(HERE/"qualify.py").read_bytes();need(sha(raw)==c["qualifier_sha256"],"whole code")
 need(sha(Path(__file__).read_bytes())==c["source_controls_sha256"],"whole controls")
 tree=ast.parse(raw);compile(tree,str(HERE/"qualify.py"),"exec",dont_inherit=True,optimize=0)
 m=type(sys)("is_set_to_source_controls_qualifier");m.__file__=str(HERE/"qualify.py");sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 proof=json.loads((m.S/"report.json").read_bytes())["proof"];m.binding(c);m.combined_proof(proof)
 derivation=json.loads((HERE/"framework-derivation.json").read_bytes());restored=raw
 for edit in reversed(derivation["edits"]):
  before=bytes.fromhex(edit["before_hex"]);after=bytes.fromhex(edit["after_hex"]);need(restored.count(after)==1,"unique inverse "+edit["label"]);restored=restored.replace(after,before)
 original=Path(derivation["original_path"]).read_bytes();need(sha(original)==derivation["original_sha256"]and restored==original,"entire original producer/pure inverse")
 failures=[]
 def reject(label,fn,value):
  try:fn(value)
  except(AssertionError,ValueError,KeyError,TypeError)as e:failures.append(dict(label=label,error_type=type(e).__name__));return
  raise AssertionError("accepted semantic/schema damage "+label)
 for key,value in (("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),("functions",1313),("functions",True),("source_cases",4716),("query_calls",18867),("reference_parts",[4717]),("parent_native_qualification_transferred",True),("parent_native_qualification_transferred",0),("original_session_timeout_seconds",121),("outer_actual_timeout_seconds",7201),("pure_replay_native_launch",True)):
  x=copy.deepcopy(c);x[key]=value;reject("contract-"+key+"-"+str(value),m.binding,x)
 for key,value in (("source_sha256","0"*64),("functions",1313),("source_contract_sha256","0"*64),("previous_functions",1300),("changed_previous_functions",[]),("all1312_other_previous_functions_unchanged",False),("whole_previous_parent_byte_inverse",False),("whole_original_parent_byte_inverse",False),("whole_typed_parent_byte_inverse",False),("native_qualification_transferred",True),("full_upstream_contract_qualified",True),("changed",["command"])):
  x=copy.deepcopy(proof);x[key]=value;reject("proof-"+key,m.combined_proof,x)
 x=copy.deepcopy(proof);x["all_three_independent_candidates_reconstructed"][0]["sha256"]="0"*64;reject("whole-component-inverse",m.combined_proof,x)
 actual=(m.S/"actual-authority-raw-v1.json").read_bytes();m.wrapped_authority(actual,"1a267dcd191-10ced-b52b")
 def damage_authority(field,value):
  x=json.loads(actual);st=json.loads(x["status"]["content"][0]["text"]);st[field]=value;x["status"]["content"][0]["text"]=json.dumps(st);return enc(x)
 for field,value in (("state","running"),("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),("timed_out",True),("cancelled",True)):
  reject("authority-"+field+"-"+str(value),lambda x:m.wrapped_authority(x,"1a267dcd191-10ced-b52b"),damage_authority(field,value))
 x=json.loads(actual);output=json.loads(x["output"]["content"][0]["text"]);output["stdout"]["eof"]=False;x["output"]["content"][0]["text"]=json.dumps(output);reject("authority-missing-complete-stdout",lambda v:m.wrapped_authority(v,"1a267dcd191-10ced-b52b"),enc(x))
 need(len(failures)==34,"all34 actual schema/authority rejections")
 # New pair observation derives every post-query field from the actual full captured Owner.
 # Original owner capture, native Session, Replay, whole result equality, and physical census remain active.
 report=dict(status="PASS_IS_SET_TO1317_QUALIFICATION_SOURCE_CONTROLS_ONLY",qualifier_sha256=sha(raw),contract_sha256=a.contract_sha256,whole_original_framework_inverse=True,original_qualifier_sha256=sha(original),source_refusals=len(failures),controls=failures,candidate_executed=False,native_executed=False,Torch_executed=False)
 (a.output/"report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--contract-sha256",required=True);main(p.parse_args())
