#!/usr/bin/env python3
"""Actual source/refusal controls; no full800, native process or Torch execution."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(name):
 p=HERE/(name+".py");spec=importlib.util.spec_from_file_location("axis36_source_"+name,p)
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def inverse(raw,row):
 need(sha(raw)==row["derived_sha256"],"whole derived framework identity")
 text=raw.decode()
 for edit in reversed(row["edits"]):
  need(text.count(edit["after"])==edit["count"],"exact inverse site count")
  text=text.replace(edit["after"],edit["before"],edit["count"])
 original=Path(row["origin"]).read_bytes()
 need(sha(original)==row["original_sha256"] and text.encode()==original,"entire original framework recovered")
 return original
def verify(contract,read):
 for name,pin in contract["local_inputs"].items():need(sha(read(HERE/name))==pin,"whole fixed supplement source "+name)
 for spelling,row in contract["reference_inputs"].items():
  raw=read(Path(spelling))
  need(sha(raw)==row["sha256"] and len(raw)==row["bytes"],"whole fixed reference input "+spelling)
 proof=json.loads(read(HERE/"derivation.json"))
 for name,row in proof["whole_file_changes"].items():inverse(read(HERE/name),row)
 parent=HERE.parent/"softmin_f32_qualification_exact1247_v1"
 parent_raw=read(parent/"source-contract.json")
 need(sha(parent_raw)==contract["parent_contract_sha256"],"entire original17 frozen contract")
 for name,pin in json.loads(parent_raw)["local_inputs"].items():need(sha(read(parent/name))==pin,"entire original17 input unchanged")
 for name in("common.py","native_session.py"):
  need(read(HERE/name)==read(parent/name),"entire inherited byte/Owner predicate source unchanged")
 model=ast.parse(read(HERE/"framework-original/axis-model.py"));gate=ast.parse(read(HERE/"gate.py"))
 old=next(n for n in ast.walk(model)if isinstance(n,ast.FunctionDef)and n.name=="graph")
 new=next(n for n in gate.body if isinstance(n,ast.FunctionDef)and n.name=="graph")
 need(ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False),"entire original physical graph predicate unchanged")
 prior_gate=ast.parse(read(HERE/"framework-original/gate.py"))
 old=next(n for n in prior_gate.body if isinstance(n,ast.FunctionDef)and n.name=="physical_fingerprint")
 new=next(n for n in gate.body if isinstance(n,ast.FunctionDef)and n.name=="physical_fingerprint")
 need(ast.dump(old,include_attributes=False)==ast.dump(new,include_attributes=False),"entire original input Storage fingerprint predicate unchanged")
 for name in contract["local_inputs"]:
  if name.endswith(".py"):compile(read(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 return True
def run(args):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
  "pure unoptimized source controls")
 args.output.mkdir(parents=True,exist_ok=False)
 contract=json.loads((HERE/"source-contract.json").read_bytes())
 need(sha((HERE/"source-contract.json").read_bytes())==args.expected_contract_sha256,"external complete supplement contract")
 read=lambda p:Path(p).read_bytes()
 verify(contract,read)
 gate=load("gate");reference=load("reference")
 def bound(path,pin=None):
  raw=read(path);need(pin is None or sha(raw)==pin,"actual reference full-byte production binding")
  return raw
 rows=reference.read(bound,contract,gate)
 refusals=[]
 def refused(label,call):
  try:call()
  except(AssertionError,KeyError,ValueError,TypeError)as e:
   refusals.append(dict(name=label,error_type=type(e).__name__,message=str(e)));return
  raise AssertionError("corruption was accepted: "+label)
 for name in contract["local_inputs"]:
  path=HERE/name;original=read(path);bad=original+b" "
  refused("source:"+name,lambda path=path,bad=bad:verify(contract,lambda p:bad if Path(p)==path else read(p)))
 for role in("rank","axis","inner","last","index","input_after","unknown","missing"):
  bad=copy.deepcopy(rows[4])
  if role=="rank":bad["effective_rank"]+=1
  elif role=="axis":bad["normalized_axis"]=0
  elif role=="inner":bad["inner_size"]+=1
  elif role=="last":bad["last_axis"]=True
  elif role=="index":bad["specification"]["index"]=5
  elif role=="input_after":bad["input_after"]["words"][0]^=1
  elif role=="unknown":bad["ignored_unknown_field"]=0
  else:del bad["graph"]
  refused("semantic:"+role,lambda bad=bad:gate.validate(bad,4))
 obs=reference.ORIGINAL/"observations.json"
 for role in("value","field","order"):
  bad=copy.deepcopy(rows)
  if role=="value":bad[4]["output"]["words"][1]^=1
  elif role=="field":del bad[4]["output"]["metadata"]["version"]
  else:bad[4],bad[5]=bad[5],bad[4]
  encoded=(json.dumps(bad,sort_keys=True,indent=2)+"\n").encode()
  def altered(path,pin=None,encoded=encoded):
   raw=encoded if Path(path)==obs else read(path)
   need(pin is None or sha(raw)==pin,"actual reference full-byte production binding")
   return raw
  refused("entire-reference:"+role,lambda altered=altered:reference.read(altered,contract,gate))
 proof=json.loads((HERE/"derivation.json").read_bytes())
 for name,row in proof["whole_file_changes"].items():
  refused("framework-inverse:"+name,lambda name=name,row=row:inverse(read(HERE/name)+b" ",row))
 need(len({r["name"]for r in refusals})==len(refusals),"distinct actual refusal controls")
 for index,row in enumerate(rows):gate.validate(row,index)
 verify(contract,read)
 report=dict(status="PASS_AXIS36_SOURCE_AND_FIXED_REFERENCE_CONTROLS_ONLY",
  source_sha256=contract["candidate_source_sha256"],functions=1247,source_contract_sha256=args.expected_contract_sha256,
  local_inputs=len(contract["local_inputs"]),complete_reference_files=len(contract["reference_inputs"]),
  original36_cases=36,original_reference_job_id="1a264f5d2ec-10ced-8db8",
  actual_source_refusals=len(refusals),controls=refusals,whole_parent_framework_inverse=True,
  original17_sources_and_all1576_40_110_inputs_unchanged=True,
  original_graph_predicate_AST_unchanged=True,original_native_Session_entire_bytes_unchanged=True,
  numerical_reference_recomputed=False,full800_recomputed=False,native_executed=False,Torch_executed=False)
 (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k]for k in("status","source_contract_sha256","local_inputs","complete_reference_files","actual_source_refusals")}),flush=True)
 return report
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
 p.add_argument("--expected-contract-sha256",required=True);run(p.parse_args())
