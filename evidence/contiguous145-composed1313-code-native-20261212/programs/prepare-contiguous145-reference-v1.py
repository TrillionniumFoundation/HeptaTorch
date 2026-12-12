#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";Q=B/"HeptaTorch/tools/current_runtime/tensor_memory_format_contiguous";O=B/"tensor-contiguous-memory-format-draft-v1/reference-preparation-v1"
PIN="40d068104ebd69cbf83e8867aeca0e626fd1d8fa9f7d5f933d03f0cc96f4cc7c"
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def js(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated premeasurement source preparation")
 path=C/"contiguous145-reference-draft-v1.json";raw=path.read_bytes();need(sha(raw)==PIN,"whole premeasurement bundle");b=json.loads(raw);need(b["target_directory"]==str(Q),"one independent module")
 need(not Q.exists()and not O.exists(),"create-only reference source");Q.mkdir();O.mkdir(parents=True)
 files=b["files"];origins={}
 for key in("cases","reference"):
  row=json.loads(files["reference-derivation.json"])[key];old=Path(row["origin"]).read_bytes();new=files["cases.py"if key=="cases"else"reference.py"].encode()
  need(sha(old)==row["original_sha256"]and sha(new)==row["derived_sha256"],"whole source identities");back=new.decode()
  for e in reversed(row["edits"]):need(back.count(e["after"])==e["count"],"inverse edit");back=back.replace(e["after"],e["before"])
  need(back.encode()==old,"whole original source inverse");forward=old.decode()
  for e in row["edits"]:need(forward.count(e["before"])==e["count"],"forward edit");forward=forward.replace(e["before"],e["after"])
  need(forward.encode()==new,"whole derived source inverse");origins["reference-original/"+key+".py"]=old
 for name,text in files.items():
  if name.endswith(".py"):compile(text,str(Q/name),"exec",dont_inherit=True,optimize=0)
 for name,body in origins.items():files[name]=body.decode()
 namespace={"__name__":"premeasurement_cases"};exec(compile(files["cases.py"],str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),namespace);rows=namespace["rows"]();need(len(rows)==1428 and len(namespace["GEOMETRIES"])==34,"complete independent premeasurement geometry")
 for name,text in files.items():write(Q/name,text.encode())
 contract=dict(schema="heptatorch.tensor-contiguous-memory-format.reference-inputs.v1",cases=len(rows),cases_sha256=namespace["digest"](rows),local_inputs={n:sha(t.encode())for n,t in files.items()},target_upstream_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",target_schema="Tensor.contiguous(*, memory_format=contiguous_format) -> Tensor",supported_public_dtypes=namespace["DTYPES"],input_rank_domain=[0,1,2,3,4],formats=["omitted","contiguous","preserve","channels_last","channels_last_3d","explicit_None"],wire_format={"omitted":0,"contiguous":0,"preserve":1,"channels_last":2,"channels_last_3d":3,"explicit_None":4},original_clone_results_transferred=False,candidate_or_model_expected_generation=False,reference_is_frozen_before_execution=True)
 write(Q/"reference-contract.json",js(contract));write(O/"frozen-cases.json",js(rows));report=dict(status="PASS_CONTIGUOUS145_REFERENCE_SOURCES_FROZEN_ONLY",cases=len(rows),geometry_count=34,cases_sha256=contract["cases_sha256"],source_contract_sha256=sha(js(contract)),local_inputs=contract["local_inputs"],whole_original_sources_inverses_verified=True,Torch_executed=False,native_executed=False)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
