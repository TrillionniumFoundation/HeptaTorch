#!/usr/bin/env python3
"""Invoke the same complete premeasurement predicate with narrow corruptions."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(name):
 p=HERE/(name+".py");s=importlib.util.spec_from_file_location("softmin_reference_control_"+name,p);m=importlib.util.module_from_spec(s)
 sys.modules[s.name]=m;exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def controls():
 protocol=load("reference_protocol");cases=load("reference_cases");common=load("common")
 value=json.loads((HERE/"reference-input-contract.json").read_bytes());raw={n:(HERE/n).read_bytes()for n in protocol.INPUTS}
 def check(v,files=raw):
  return protocol.verify(v,lambda n:files[n],common.FIXED,cases.summary(),cases.digest(cases.specifications()),cases.digest(cases.lifecycle_specifications()))
 assert check(value)
 rows=[]
 def refuse(label,changed,files=raw):
  try:check(changed,files)
  except(AssertionError,KeyError,TypeError,ValueError):rows.append(dict(label=label,refused=True));return
  raise AssertionError("actual production reference admission accepted "+label)
 for key in sorted(protocol.KEYS):
  v=copy.deepcopy(value);del v[key];refuse("missing/"+key,v)
 v=copy.deepcopy(value);v["unknown"]=True;refuse("unknown-key",v)
 for key in("cases_sha256","lifecycle_sha256","parent_source_sha256","oracle_git_commit","target_git_commit"):
  v=copy.deepcopy(value);v[key]="0"*len(v[key]);refuse("wrong/"+key,v)
 for key in("cases","successful_forwards","forward_dimension_refusals","direct_backwards","lifecycle_cases"):
  v=copy.deepcopy(value);v["matrix"][key]+=1;refuse("matrix/"+key,v)
 for key,new in(("wire",65562),("graph_chain",[84]),("reserved_graph_used",True),("dtype_override",True),("implicit_dimension",True)):
  v=copy.deepcopy(value);v["signature"][key]=new;refuse("signature/"+key,v)
 for name in sorted(raw):
  files=dict(raw);files[name]=raw[name]+b"\n";refuse("full-source/"+name,value,files)
 v=copy.deepcopy(value);v["shared_sources"]=dict(v["shared_sources"]);v["shared_sources"]["tests/pinned_reference_custody.py"]="0"*64
 refuse("custody-source",v)
 current=(HERE/"common.py").read_text();proof=json.loads((HERE/"framework-derivation.json").read_bytes())
 for before,after in reversed(proof["replacements"]):current=current.replace(after,before)
 assert current.encode()==(HERE/"framework-original/common.py").read_bytes()==proof["whole_original_utf8"].encode()
 assert hashlib.sha256(current.encode()).hexdigest()==proof["original_sha256"]
 assert hashlib.sha256((HERE/"tensor_reference_helpers.py").read_bytes()).hexdigest()==proof["helper_sha256"]
 return dict(status="PASS_SOFTMIN_PREMEASUREMENT_SOURCE_CONTROLS_ONLY",production_refusals=len(rows),rows=rows,
  complete_original_common_inverse=True,physical_helper_bytes_unchanged=True,matrix=cases.summary(),
  native_executed=False,Torch_executed=False)
if __name__=="__main__":
 assert sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);args=a.parse_args();v=controls()
 with args.output.open("x")as out:json.dump(v,out,sort_keys=True,indent=2);out.write("\n")
 print(json.dumps({k:v[k]for k in("status","production_refusals","matrix")},sort_keys=True),flush=True)
