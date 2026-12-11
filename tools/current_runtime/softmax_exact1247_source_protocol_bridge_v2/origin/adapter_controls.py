#!/usr/bin/env python3
"""Reject proof-key corruption using the actual full800 source proof."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--actual-proof",type=Path,required=True);a.add_argument("--expected-proof-sha256",required=True);a.add_argument("--expected-project-sha256",required=True);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 raw=(HERE/"project.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=args.expected_project_sha256:raise ValueError("whole explicit bridge implementation")
 sp=importlib.util.spec_from_file_location("common1217_actual_proof_controls",HERE/"project.py");p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 observed=p.read(args.actual_proof.resolve(strict=True),args.expected_proof_sha256);actual=json.loads(observed);original=p.original_proof(actual)
 p.need(p.adapt_proof(original)==actual,"exact actual full800 proof alias inverse")
 variants=[("not-dictionary",list(original.items()))]
 for key in ("source_sha256","functions","whole_actual_to_original800_source_chain_verified","complete_parent_byte_inverse","native_qualification_transferred","native_execution_performed","canonical800_source_sha256"):
  x=copy.deepcopy(original);del x[key];variants.append(("missing-"+key,x))
 for name,key,value in (("wrong-source","source_sha256","0"*64),("wrong-count","functions",1218),("boolean-count","functions",True),("false-whole-inverse","whole_actual_to_original800_source_chain_verified",False),("false-parent-inverse","complete_parent_byte_inverse",False),("native-credit-true","native_qualification_transferred",True),("native-credit-integer","native_qualification_transferred",0),("native-executed","native_execution_performed",True),("wrong-canonical","canonical800_source_sha256","0"*64),("existing-false-alias","numerical_qualification_transferred",False),("existing-true-alias","numerical_qualification_transferred",True)):
  x=copy.deepcopy(original);x[key]=value;variants.append((name,x))
 refusals=[]
 for name,bad in variants:
  failure=None
  try:p.adapt_proof(bad)
  except (ValueError,AssertionError,TypeError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))
  p.need(failure is not None,"reject corrupted or double-adapted actual proof "+name);refusals.append(dict(name=name,refusal=failure))
 p.need(len(refusals)==19,"all19 explicit actual-proof refusals")
 extra=copy.deepcopy(original);extra["bridge-preservation-control"]={"nested":[1,False,None],"bytes_role":"opaque-unmodified"}
 out=p.adapt_proof(extra);p.need(out["bridge-preservation-control"] is extra["bridge-preservation-control"] and p.original_proof(out)==extra,"unrecognized additional original proof fields preserved")
 p.need(p.read(args.actual_proof.resolve(strict=True),args.expected_proof_sha256)==observed,"actual original sealer proof unchanged")
 result=dict(status="PASS_ACTUAL_PROOF_KEY_BRIDGE_AND_19_REFUSALS_ONLY",source_sha256=p.SOURCE,actual_sealer_proof_sha256=args.expected_proof_sha256,bridge_project_sha256=args.expected_project_sha256,refusals=refusals,all_original_fields_preserved=True,whole_proof_inverse=True,canonical_source_reexecuted=False,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open("x")as f:json.dump(result,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
 print(json.dumps({k:result[k]for k in ("status","source_sha256","bridge_project_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
