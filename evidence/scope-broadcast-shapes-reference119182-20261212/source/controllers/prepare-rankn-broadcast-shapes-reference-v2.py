#!/usr/bin/env python3
"""Create-only frozen whole-corpus fixed-Torch reference; no Torch/native execution."""
from pathlib import Path
import argparse,ast,copy,hashlib,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
M=B/"continuation-inputs/prepare-rankn-broadcast-shapes-reference-v1-material.json"
M_SHA="5e494df850784b7070958b69dbbf542ecd0141697ace3809d864aacc5e4d84b0"
O=B/"rankn-broadcast-shapes-reference-source-preparation-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input "+str(p));b=p.read_bytes()
 if h:need(sha(b)==h,"whole source "+str(p))
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def validate(m):
 need(m["schema"]=="rankn-broadcast-shapes-reference-material.v1","schema")
 need(m["expected_cases"]==119182 and m["policy"]["no_case_filtering"]is True and m["policy"]["no_expected_output_from_HIA"]is True,"unchanged complete domain")
 need(set(m["sources"])==set(m["source_pins"]),"exact local source membership")
 for p,text in m["sources"].items():
  raw=text.encode();need(len(raw)==m["source_pins"][p]["bytes"]and sha(raw)==m["source_pins"][p]["sha256"],"complete local source "+p)
  if p.endswith(".py"):compile(raw,p,"exec",dont_inherit=True,optimize=0)
 need(sha(m["sources"]["original-reference.py"].encode())==m["parent"]["sha256"],"original whole reference")
 need(sha(m["sources"]["source_cases_model.py"].encode())==m["model"]["sha256"],"original whole case model")
 need(sha(m["sources"]["rankn_checked_broadcast_shape.hepta"].encode())==m["hia"]["sha256"],"original whole shape function")
 f=m["sources"]["original-reference.py"]
 for op in m["reference_operations"]:
  need(f.count(op["before"])==1,"unique complete forward operation");f=f.replace(op["before"],op["after"])
 need(f==m["sources"]["reference.py"],"full forward reference")
 for op in reversed(m["reference_operations"]):
  need(f.count(op["after"])==1,"unique complete inverse operation");f=f.replace(op["after"],op["before"])
 need(f==m["sources"]["original-reference.py"],"full original reference inverse")
 return True
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed pure source preparation")
 raw=read(M,M_SHA);m=json.loads(raw);validate(m)
 for key in("parent","model","hia"):need(read(Path(m[key]["path"]),m[key]["sha256"])==m["sources"][dict(parent="original-reference.py",model="source_cases_model.py",hia="rankn_checked_broadcast_shape.hepta")[key]].encode(),"original source exact")
 for item in m["entrypoint_sources"].values():need(len(read(Path(item["path"]),item["sha256"]))==item["bytes"],"whole installed entrypoint")
 controls=[]
 def reject(label,change):
  x=copy.deepcopy(m);change(x)
  try:validate(x)
  except(AssertionError,SyntaxError,KeyError,TypeError,ValueError)as e:controls.append(dict(label=label,exception=type(e).__name__,reason=str(e)));return
  raise AssertionError("accepted source mutant "+label)
 reject("truncated-corpus",lambda x:x.update(expected_cases=119181))
 reject("domain-filter-enabled",lambda x:x["policy"].update(no_case_filtering=False))
 reject("candidate-expected-results-enabled",lambda x:x["policy"].update(no_expected_output_from_HIA=False))
 reject("changed-reference",lambda x:x["sources"].update({"reference.py":x["sources"]["reference.py"]+"# changed\n"}))
 reject("changed-original-cases",lambda x:x["sources"].update({"source_cases_model.py":x["sources"]["source_cases_model.py"].replace("range(5)","range(4)",1)}))
 reject("missing-local-source",lambda x:x["sources"].pop("original-reference.py"))
 reject("wrong-parent-pin",lambda x:x["parent"].update(sha256="0"*64))
 reject("wrong-model-pin",lambda x:x["model"].update(sha256="0"*64))
 reject("inverse-op-removed",lambda x:x["reference_operations"].pop())
 reject("inverse-op-changed",lambda x:x["reference_operations"][0].update(after="changed"))
 Q=Path(m["target"]);need(not Q.exists()and not O.exists(),"create-only source and report roots");Q.mkdir();O.mkdir()
 for name,text in m["sources"].items():write(Q/name,text.encode())
 ns=dict(__file__=str(Q/"cases.py"),__name__="broadcast_shape_case_freeze")
 exec(compile(m["sources"]["cases.py"],str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),ns)
 rows=ns["rows"]();original=ns["original_rows"]()
 need(len(rows)==len(original)==119182,"entire original119182")
 reconstructed=[(tuple(s["left_shape"]),tuple(s["right_shape"]),s["left_rank_word"],s["right_rank_word"])for s in rows]
 need(reconstructed==original and [s["index"]for s in rows]==list(range(119182)),"complete ordered original tuple inverse")
 build=next(n for n in ast.parse(m["sources"]["source_cases_model.py"]).body if isinstance(n,ast.FunctionDef)and n.name=="build_cases")
 segment=ast.get_source_segment(m["sources"]["source_cases_model.py"],build);write(Q/"complete-build-cases.py",segment.encode()+b"\n")
 cases_raw=b"".join((json.dumps(s,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()for s in rows)
 write(O/"cases.jsonl",cases_raw)
 derivation=dict(schema="whole-reference-framework-inverse.v1",parent=m["parent"],after=m["source_pins"]["reference.py"],operations=m["reference_operations"],
  complete_before=m["sources"]["original-reference.py"],complete_after=m["sources"]["reference.py"],forward_and_inverse_exact=True,
  exact_case_function_ast_sha256=sha(ast.dump(build,include_attributes=False).encode()),exact_original_model=m["model"],
  function_executed_alone=True,model_engine_or_host_expected_results_executed=False)
 write(Q/"reference-derivation.json",js(derivation))
 for label,item in m["entrypoint_sources"].items():write(Q/"upstream"/(label+".py"),read(Path(item["path"]),item["sha256"]))
 policy=dict(m["policy"],extra_rank_word_policy="Both words are preserved, but torch.broadcast_shapes accepts supplied shape arrays, not ABI rank words. Mismatch/out-of-range words remain separately labelled.",
  unsigned_shape_policy="Pass original Python positive integers unchanged and record actual public Torch return or exception; never cast or omit.",
  Tensor_capacity_policy="Exact Python output numel and declared Tensor limits are metadata only; no Tensor is allocated and no full Tensor qualification is inferred.")
 write(Q/"reference-policy.json",js(policy))
 local={str(p.relative_to(Q)):sha(read(p))for p in sorted(Q.rglob("*"))if p.is_file()}
 absolute={m[k]["path"]:m[k]["sha256"]for k in("parent","model","hia")}
 absolute.update({item["path"]:item["sha256"]for item in m["entrypoint_sources"].values()})
 contract=dict(schema="fixed-torch-complete-broadcast-shapes-reference.v1",cases=len(rows),cases_sha256=ns["digest"](rows),original_tuple_cases_sha256=ns["digest"](original),
  complete_case_file=dict(path=str(O/"cases.jsonl"),bytes=len(cases_raw),sha256=sha(cases_raw)),local_inputs=local,absolute_inputs=absolute,entrypoint_sources=m["entrypoint_sources"],
  no_candidate_executed=True,no_case_filtering=True,no_expected_output_from_HIA=True,reference_policy=policy,original_outer_budget_seconds=1800)
 write(Q/"reference-contract.json",js(contract))
 census=dict(declared_rank_mismatch=sum(s["left_rank_word"]!=len(s["left_shape"])or s["right_rank_word"]!=len(s["right_shape"])for s in rows),
  declared_rank_outside64=sum(s["left_rank_word"]>64 or s["right_rank_word"]>64 for s in rows),
  dimensions_outside_signed64=sum(any(x>(1<<63)-1 for x in s["left_shape"]+s["right_shape"])for s in rows),
  ranks=sorted({len(s[k])for s in rows for k in("left_shape","right_shape")}))
 need(census["declared_rank_mismatch"]==2 and census["declared_rank_outside64"]==4 and 64 in census["ranks"]and 65 in census["ranks"],"preserved explicit domains")
 write(O/"source-controls.json",js(controls))
 inventory={str(p):dict(bytes=p.stat().st_size,sha256=sha(read(p)),mode=stat.S_IMODE(p.stat().st_mode))for p in sorted(Q.rglob("*"))if p.is_file()}
 write(O/"input-inventory.json",js(inventory))
 report=dict(status="PASS_SOURCE_ONLY_FIXED_REFERENCE_FRAMEWORK",source_directory=str(Q),cases=len(rows),cases_sha256=contract["cases_sha256"],original_tuple_cases_sha256=contract["original_tuple_cases_sha256"],
  whole_original_reference_inverse=True,whole_original_case_model_sha256=m["model"]["sha256"],build_cases_ast_sha256=derivation["exact_case_function_ast_sha256"],
  source_contract_sha256=sha((Q/"reference-contract.json").read_bytes()),reference_sha256=sha((Q/"reference.py").read_bytes()),source_controls=len(controls),domain_census=census,
  Torch_executed=False,native_executed=False,case_file=contract["complete_case_file"],complete_installed_entrypoints_bound=True)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
