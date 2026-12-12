#!/usr/bin/env python3
"""Finish only the failed SOURCE wrapper installation; preserve the frozen qualifier."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_qualification_v1"
P=Q.with_name("rankn_i64_argextrema_qualification_v1")
O=B/"rankn-i64-prod1425-qualification-preparation-v1";N=O/"completion-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated mode")
 own=Path(__file__).read_bytes();need(sha(own)==a.expected_self_sha256,"whole completion controller")
 data=a.input.read_bytes();need(sha(data)==a.expected_input_sha256,"whole completion input")
 inp=json.loads(data);need(inp["schema"]=="heptatorch.prod154.failed-wrapper-completion-input.v1" and Path(inp["qualifier"])==Q,"independent completion identity")
 pre=inp["original_preparer"];raw=Path(pre["path"]).read_bytes();need(len(raw)==pre["bytes"] and sha(raw)==pre["sha256"],"whole original failed preparer")
 spec=importlib.util.spec_from_file_location("original_create_only_preparer",pre["path"]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(not N.exists(),"new completion output")
 m.read(__file__,a.expected_self_sha256);m.read(a.input,a.expected_input_sha256)
 failure=json.loads(m.read(inp["failure_authority"]["path"],inp["failure_authority"]["sha256"]))
 status=json.loads(failure["terminal_raw"]);need(status["job_id"]=="1a269b353bd-10ced-dff3" and status["state"]=="failed" and status["exit_code"]==1 and status["output_complete"] and status["output_durable"] and not status["timed_out"],"preserved real preparation failure")
 initial=json.loads(m.read(inp["original_input"]["path"],inp["original_input"]["sha256"]))
 qraw=m.read(Q/"source-contract.json",inp["qualifier_contract_sha256"]);q=json.loads(qraw)
 need(q["cases"]==43100 and q["geometries"]==1492 and q["source_negative_controls"]==73 and q["protocol_refusals"]==154 and q["late_failure_transactions"]==8,"frozen exact denominator")
 need(q["reference_exception_to_abi"]=={"IndexError":{"cases":11936,"status":2,"domain":"explicit out-of-range signed axis"},"TypeError":{"cases":1492,"status":7,"domain":"whole input with keepdim=True"}},"frozen two exception classes")
 files={n:m.read(Q/n,r["sha256"]) for n,r in q["local_inputs"].items()}
 need(all(len(files[n])==r["bytes"] for n,r in q["local_inputs"].items()),"whole qualifier byte counts")
 need({p.relative_to(Q).as_posix() for p in Q.rglob("*") if p.is_file()}==set(files)|{"source-contract.json"} and len(files)+1==114,"exact frozen114")
 oldraw=m.read(P/"source-contract.json",initial["previous_contract_sha256"]);old=json.loads(oldraw)
 need(files["before-154/source-contract.json"]==oldraw and len(old["local_inputs"])==100,"whole previous101 contract")
 d=json.loads(files["prod-successor-derivation.json"]);need(len(d["files"])==10,"all ten changed previous files")
 recovered={}
 for name,row in old["local_inputs"].items():
  original=m.read(P/name,row["sha256"]);need(len(original)==row["bytes"],"whole real ancestor bytes")
  if name in d["files"]:
   e=d["files"][name];need(files[e["origin"]]==original and sha(original)==e["original_sha256"] and sha(files[name])==e["derived_sha256"],"whole before and after identities")
   m.inverse(files[name].decode(),e["edits"],original.decode())
  else:need(files[name]==original,"unchanged complete previous module")
  need(stat.S_IMODE((P/name).lstat().st_mode)==d["previous_modes"][name] and stat.S_IMODE((Q/name).lstat().st_mode)==d["previous_modes"][name],"whole source modes preserved")
  recovered[name]=dict(bytes=len(original),sha256=sha(original))
 for name,row in initial["files"].items():
  need(files[name]==row["text"].encode() and sha(files[name])==row["sha256"],"initially installed producer bytes unchanged")
 for name,raw in files.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 reference=json.loads(m.read(O/"reference-file-census.json",inp["reference_census_sha256"]))
 need(reference==q["reference_files"],"entire fixed reference census")
 F=B/"rankn-i64-prod-reference-v1"
 need({p.relative_to(F).as_posix() for p in F.rglob("*") if p.is_file()}==set(reference),"exact fixed reference files")
 for name,row in reference.items():need(m.hashed(F/name)==row,"complete fixed reference byte/mode readback")
 prior=json.loads(m.read(O/"input-census.json",inp["input_census_sha256"]))
 for path,row in prior.items():
  raw=m.read(path,row["sha256"]);need(len(raw)==row["bytes"] and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"all failed preparation inputs unchanged")
 errors=json.loads(m.read(O/"complete-reference-error-domain.json",inp["actual_error_domain_sha256"]))
 need(errors["counts"]=={"IndexError":11936,"TypeError":1492},"actual frozen error census")
 w=inp["wrapper"];wd=inp["wrapper_derivation"];wr=w["text"].encode();dr=wd["text"].encode();der=json.loads(dr)
 need(len(wr)==w["bytes"] and sha(wr)==w["sha256"] and len(dr)==wd["bytes"] and sha(dr)==wd["sha256"],"entire fixed SOURCE wrapper")
 original=m.read(der["original_path"],der["original_sha256"])
 m.inverse(w["text"],der["edits"],original.decode())
 need(der["derived_path"]==w["path"] and der["derived_sha256"]==sha(wr) and der["original_stage_timeout_seconds"]==der["original_outer_timeout_seconds"]==600,"original source budgets and whole inverse")
 compile(wr,w["path"],"exec",dont_inherit=True,optimize=0)
 need(not Path(w["path"]).exists() and not Path(wd["path"]).exists(),"wrapper never previously installed")
 m.write(w["path"],wr);m.write(wd["path"],dr)
 N.mkdir()
 m.write(N/"original-source-wrapper.py",original);m.write(N/"source-wrapper.py",wr);m.write(N/"source-wrapper-derivation.json",dr)
 m.write(N/"whole-previous101-readback.json",js(recovered))
 for name,row in q["local_inputs"].items():need(m.read(Q/name,row["sha256"])==files[name],"all qualifier bytes unchanged")
 need(m.read(Q/"source-contract.json",inp["qualifier_contract_sha256"])==qraw,"contract unchanged")
 report=dict(schema="heptatorch.prod154.wrapper-install-completion.v2",status="PASS_FROZEN114_PREVIOUS101_INVERSE_AND_SOURCE_WRAPPER_ONLY",
  qualifier=str(Q),source_contract_sha256=sha(qraw),production_files=114,complete_previous_files=101,changed_previous_files=10,
  original_preparation_failure_job_id=status["job_id"],original_failure_authority_sha256=inp["failure_authority"]["sha256"],
  source_wrapper=dict(path=w["path"],bytes=len(wr),sha256=sha(wr)),source_wrapper_derivation_sha256=sha(dr),
  original_stage_timeout_seconds=600,original_outer_timeout_seconds=600,cases=43100,geometries=1492,
  exception_to_abi={"IndexError":2,"TypeError":7},exception_counts=errors["counts"],protocol_refusals=154,late_failure_transactions=8,
  all_frozen_qualifier_and_reference_bytes_modes_unchanged=True,qualifier_reinstalled=False,
  native_executed=False,Torch_executed=False,source_controls_executed=False,native_qualification_transferred=False)
 m.write(N/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);main(p.parse_args())
