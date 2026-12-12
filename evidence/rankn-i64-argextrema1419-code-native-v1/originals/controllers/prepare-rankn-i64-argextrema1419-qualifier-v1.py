#!/usr/bin/env python3
"""Freeze an independent opcode153 qualifier; no HIA/native/Torch execution."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def meta(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular source "+str(path))
 raw=path.read_bytes();b=path.lstat();need(meta(a)==meta(b)and len(raw)==a.st_size,"whole stable source")
 need(pin is None or sha(raw)==pin,"source SHA "+str(path));return raw
def identify(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular evidence")
 h=hashlib.sha256();size=0
 with path.open("rb")as f:
  for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk);size+=len(chunk)
 need(meta(a)==meta(path.lstat())and size==a.st_size,"stable complete evidence")
 return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode))
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 payload=json.loads(read(a.payload,a.expected_payload_sha256));P=Path(payload["previous_root"]);Q=Path(payload["output"])
 need(not Q.exists()and not a.output.exists(),"new independent preparation/output only")
 previous_raw=read(P/"source-contract.json",payload["previous_contract_sha256"]);previous=json.loads(previous_raw)
 need(len(previous["local_inputs"])==86 and previous["cases"]==135318,"complete original Q3 source contract")
 actual={p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}
 need(actual==set(previous["local_inputs"])|{"source-contract.json"},"all original87 source files")
 originals={};modes={}
 for name,row in previous["local_inputs"].items():
  data=read(P/name,row["sha256"]);need(len(data)==row["bytes"],"whole original source length")
  originals[name]=data;modes[name]=stat.S_IMODE((P/name).stat().st_mode)
 prepared=dict(originals);derivations={}
 for name,row in payload["files"].items():
  need(name in originals and sha(originals[name])==row["origin_sha256"],"actual predecessor file")
  data=row["text"].encode();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"derived whole file identity")
  forward=originals[name].decode()
  for edit in row["edits"]:
   need(forward.count(edit["before"])==edit["count"],"whole forward literal occurrence")
   forward=forward.replace(edit["before"],edit["after"])
  need(forward.encode()==data,"entire forward derivation")
  backward=data.decode()
  for edit in reversed(row["edits"]):
   need(backward.count(edit["after"])==edit["count"],"whole inverse literal occurrence")
   backward=backward.replace(edit["after"],edit["before"])
  need(backward.encode()==originals[name],"entire original module restored")
  oldname="before-153/"+name;prepared[oldname]=originals[name];modes[oldname]=modes[name]
  prepared[name]=data
  derivations[name]=dict(origin=oldname,original_sha256=row["origin_sha256"],derived_sha256=row["sha256"],edits=row["edits"])
 prepared["before-153/source-contract.json"]=previous_raw
 modes["before-153/source-contract.json"]=stat.S_IMODE((P/"source-contract.json").stat().st_mode)
 derivation=dict(schema="heptatorch.argextrema153.complete-qualification-inverse.v1",
   previous_root=str(P),previous_contract_sha256=payload["previous_contract_sha256"],previous_files=87,
   previous_modes={n:modes[n]for n in originals},files=derivations,
   old_runtime_and_refusals_preserved=True,new_153_results_transferred=False)
 prepared["successor-derivation.json"]=encoded(derivation)
 review=payload["independent_review"];prepared["independent-source-review.json"]=read(review["path"],review["sha256"])
 need(len(prepared["independent-source-review.json"])==review["bytes"],"complete independent HIA review")
 REF=Path(payload["reference"]);ref_before={p.relative_to(REF).as_posix():identify(p)for p in sorted(REF.rglob("*"))if p.is_file()}
 need(ref_before["observations.jsonl"]["bytes"]==payload["reference_bytes"]
      and ref_before["observations.jsonl"]["sha256"]==payload["reference_sha256"],"fixed complete observed reference")
 # No expected value is generated here; only actual observed outcomes are counted.
 rows=[];count=0;h=hashlib.sha256();size=0;current=None
 observation=REF/"observations.jsonl";before=meta(observation.lstat())
 with observation.open("rb")as f:
  for raw in f:
   h.update(raw);size+=len(raw);need(raw.endswith(b"\n"),"complete fixed record")
   r=json.loads(raw);spec=r["spec"];g=spec["geometry"];i=g["index"]
   need(spec["index"]==count and r["status"]in("SUCCESS","REJECTED"),"exact original record order/status")
   if current is None or current["index"]!=i:
    need(i==len(rows),"all complete consecutive geometries")
    current=dict(index=i,rank=g["rank"],cases=0,success=0,rejected=0);rows.append(current)
   need(current["rank"]==g["rank"],"one fixed rank per geometry")
   current["cases"]+=1;current["success"if r["status"]=="SUCCESS"else"rejected"]+=1;count+=1
 for row in rows:
  row["conditional_next_index"]=row["success"]+2
  row["conditional_pages"]=(row["success"]+1)//256+1
 need(count==85072 and len(rows)==1462 and sum(r["success"]for r in rows)==56076
      and sum(r["rejected"]for r in rows)==28996,"all actual reference populations")
 need(size==payload["reference_bytes"]and h.hexdigest()==payload["reference_sha256"]
      and before==meta(observation.lstat()),"complete original reference bytes")
 census=dict(schema="heptatorch.argextrema153.fixed-reference-descriptor-highwater.v1",
   cases=count,geometries=len(rows),rows=rows,reference_sha256=h.hexdigest(),reference_bytes=size,
   maximum_success=max(r["success"]for r in rows),geometries_above254=sum(r["success"]>254 for r in rows),
   conditional_max_pages=max(r["conditional_pages"]for r in rows),actual_native_allocator_execution=False,
   assumption="one input descriptor then one result descriptor per successful153 call; failures rollback; no result reuse assumed")
 prepared["descriptor-highwater-census.json"]=encoded(census)
 for name,data in prepared.items():
  if name.endswith(".py"):compile(data,str(Q/name),"exec",dont_inherit=True,optimize=0)
 Q.mkdir(parents=True)
 for name,data in sorted(prepared.items()):
  p=Q/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(data)
  p.chmod(modes.get(name,0o644));need(read(p,sha(data))==data,"complete written source")
 contract=json.loads(previous_raw)
 contract.update(schema="heptatorch.rankn-i64-argextrema1419.native-qualification-contract.v1",
   candidate=dict(source_sha256="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910",
    functions=1419,units=27,source_contract_sha256="56729644ae598253e8fe5ea7b438c88a91c03e395fc0316d396c13a1ddac184a",
    build_sha256="b41c6b42a76c0a0846445b0e7f569aa32fbe3118fa7b7485ad0c7c186c6cd5d9",
    native_sha256="0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e"),
   cases=85072,geometries=1462,successful_reference_cases=56076,rejected_reference_cases=28996,
   source_negative_controls=65,protocol_refusals=150,late_failure_transactions=8,
   reference_files=ref_before,reference_observations_sha256=payload["reference_sha256"],
   previous_qualification_contract_sha256=payload["previous_contract_sha256"],
   previous_complete_source_files=87,complete_previous_framework_inverse=True,
   source_independent_review_sha256=review["sha256"],new_native_executed=False,
   raw_H_authority_saved_outside_native_record_directory=True)
 growth=contract["descriptor_page_growth"]
 growth["reference_census"]=dict(path=str(Q/"descriptor-highwater-census.json"),
   bytes=len(prepared["descriptor-highwater-census.json"]),sha256=sha(prepared["descriptor-highwater-census.json"]))
 growth["previous_reference_census_authority"]=growth.pop("reference_census_authority")
 growth["source_control_counts"]["original"]=65
 growth["new_153_reference_counts_independently_rechecked_by_SOURCE"]=True
 contract["local_inputs"]={n:dict(bytes=len(data),sha256=sha(data))for n,data in sorted(prepared.items())}
 raw=encoded(contract)
 with(Q/"source-contract.json").open("xb")as f:f.write(raw)
 (Q/"source-contract.json").chmod(stat.S_IMODE((P/"source-contract.json").stat().st_mode))
 for name,data in originals.items():need(read(P/name,sha(data))==data,"original parent source untouched")
 need(read(P/"source-contract.json",payload["previous_contract_sha256"])==previous_raw,"original contract untouched")
 actual_ref={p.relative_to(REF).as_posix():identify(p)for p in sorted(REF.rglob("*"))if p.is_file()}
 need(actual_ref==ref_before,"all fixed reference bytes/modes/census unchanged")
 spec=importlib.util.spec_from_file_location("argextrema_prepared_admit",Q/"admit.py")
 m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 checked,ledger=m.verify_local(sha(raw));need(checked==contract,"complete new contract and whole87 predecessor inverse")
 a.output.mkdir(parents=True)
 result=dict(schema="heptatorch.argextrema153.qualifier-preparation.v1",
  status="PASS_COMPLETE_153_QUALIFIER_SOURCE_INSTALLATION_AND_PREVIOUS87_INVERSE_ONLY",
  qualifier=str(Q),source_contract_sha256=sha(raw),source_files=len(prepared)+1,
  previous_source_files=87,changed_files=len(derivations),unchanged_original_files=86-len(derivations),
  cases=85072,geometries=1462,success=56076,rejected=28996,
  descriptor_max_success=census["maximum_success"],conditional_descriptor_pages=census["conditional_max_pages"],
  all_original_parent_sources_unchanged=True,all_reference_files_unchanged=True,
  source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,HIA_interpreted=False,
  payload_sha256=a.expected_payload_sha256,local_inputs=contract["local_inputs"])
 (a.output/"report.json").write_bytes(encoded(result))
 print(json.dumps({k:v for k,v in result.items()if k!="local_inputs"},sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--payload",type=Path,required=True)
 p.add_argument("--expected-payload-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 main(p.parse_args())
