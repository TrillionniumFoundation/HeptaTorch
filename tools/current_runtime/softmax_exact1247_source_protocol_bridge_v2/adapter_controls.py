#!/usr/bin/env python3
"""Reject source-proof and fixed-contract mutations; retain the original tuple11 verbatim."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def check(p,canonical,adapted):
 original=p.original_proof(adapted);contract=p.parent_contract()
 p.need(p.adapt_proof(original,contract)==adapted,"whole actual proof inverse")
 variants=[("not-dictionary",list(original.items()))]
 required=("status","source_sha256","functions","whole_actual_to_original800_source_chain_verified","complete_parent_byte_inverse","complete_intermediate_normalization_inverse","native_execution_performed","canonical800_source_sha256","numerical_bodies_changed")
 for key in required:
  x=copy.deepcopy(original);del x[key];variants.append(("missing-"+key,x))
 replacements=(("wrong-status","status","PASS"),("wrong-source","source_sha256","0"*64),("wrong-count","functions",1248),("boolean-count","functions",True),("false-parent-inverse","complete_parent_byte_inverse",False),("false-normalization-inverse","complete_intermediate_normalization_inverse",False),("false-whole-inverse","whole_actual_to_original800_source_chain_verified",False),("wrong-canonical","canonical800_source_sha256","0"*64),("native-executed","native_execution_performed",True),("native-integer-zero","native_execution_performed",0),("native-null","native_execution_performed",None),("concealed-math-change","numerical_bodies_changed",False))
 for label,key,value in replacements:
  x=copy.deepcopy(original);x[key]=value;variants.append((label,x))
 for key in p.ALIASES:
  for value in (False,True):
   x=copy.deepcopy(original);x[key]=value;variants.append(("preexisting-"+key+"-"+str(value),x))
 p.need(len(variants)==26 and len({n for n,_ in variants})==26,"exact26 proof mutation roles")
 refused=[]
 for name,bad in variants:
  try:p.adapt_proof(bad,contract)
  except(ValueError,AssertionError,KeyError,TypeError)as e:refused.append(dict(name=name,error_type=type(e).__name__,message=str(e)))
  else:raise AssertionError("damaged actual proof accepted: "+name)
 bad_contracts=[]
 for key in ("native_execution_performed","native_qualification_transferred","source_sha256","functions"):
  x=copy.deepcopy(contract);del x[key];bad_contracts.append(("missing-contract-"+key,x))
 for name,key,value in (("native-executed","native_execution_performed",True),("native-integer","native_execution_performed",0),("credit-true","native_qualification_transferred",True),("credit-integer","native_qualification_transferred",0),("credit-null","native_qualification_transferred",None),("credit-text","native_qualification_transferred","false"),("source","source_sha256","0"*64),("functions","functions",1248),("boolean-functions","functions",True)):
  x=copy.deepcopy(contract);x[key]=value;bad_contracts.append(("contract-"+name,x))
 x=copy.deepcopy(contract);x["undeclared-extra-contract-field"]=False;bad_contracts.append(("unknown-contract-field",x))
 p.need(len(bad_contracts)==14 and len({n for n,_ in bad_contracts})==14,"exact14 whole contract mutation roles")
 for name,bad in bad_contracts:
  try:p.adapt_proof(original,bad)
  except(ValueError,AssertionError,KeyError,TypeError)as e:refused.append(dict(name=name,error_type=type(e).__name__,message=str(e)))
  else:raise AssertionError("damaged complete contract accepted: "+name)
 extra=copy.deepcopy(original);extra["opaque-field-preservation-positive"]={"values":[1,False,None]}
 out=p.adapt_proof(extra,contract)
 p.need(out["opaque-field-preservation-positive"] is extra["opaque-field-preservation-positive"] and p.original_proof(out)==extra,"every unknown original proof field preserved")
 protocol=p.module(p.RUNTIME/"rrelu_f32_qualification_v1/source_protocol.py",p.PROTOCOL,"exact1247_unchanged_tuple_protocol")
 result=(canonical,adapted);p.need(protocol.validate(result,p.SOURCE,p.FUNCTIONS) is result,"original tuple validator returns the exact same tuple")
 tuple_controls=protocol.refusal_controls(result,p.SOURCE,p.FUNCTIONS)
 p.need(len(tuple_controls["refusals"])==11 and len(refused)==40,"all original11 plus40 real source mutations")
 return dict(status="PASS_EXPLICIT1247_PROOF_CONTRACT40_AND_ORIGINAL_TUPLE11_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,proof_refusals=26,contract_refusals=14,refusals=refused,original_tuple_controls=tuple_controls,whole_original_proof_inverse=True,all_original_fields_preserved=True,only_two_false_aliases_added=True,canonical800_source_sha256=p.sha(canonical),native_executed=False,numerical_qualification_transferred=False)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--actual-proof",type=Path,required=True);ap.add_argument("--expected-proof-sha256",required=True);ap.add_argument("--canonical-source",type=Path,required=True);ap.add_argument("--expected-project-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 raw=(HERE/"project.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=a.expected_project_sha256:raise ValueError("whole explicit bridge producer")
 sp=importlib.util.spec_from_file_location("exact1247_actual_proof_controls",HERE/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 observed=p.read(a.actual_proof.resolve(strict=True),a.expected_proof_sha256);canonical=p.read(a.canonical_source.resolve(strict=True),p.CANONICAL)
 report=check(p,canonical,json.loads(observed));report.update(actual_proof_sha256=a.expected_proof_sha256,bridge_project_sha256=a.expected_project_sha256)
 p.need(p.read(a.actual_proof.resolve(strict=True),a.expected_proof_sha256)==observed,"entire actual proof unchanged")
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open("xb")as f:f.write(p.encoded(report))
 print(json.dumps({k:report[k]for k in("status","source_sha256","proof_refusals","contract_refusals")},sort_keys=True))
if __name__=="__main__":main()
