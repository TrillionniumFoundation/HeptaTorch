#!/usr/bin/env python3
"""Install the independent156 observer with full133-file155 inverse; execute no Tensor."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_cumsum_qualification_v1";Q=T/"rankn_i64_cumprod_qualification_v1"
REF=B/"rankn-i64-cumprod-fixed-reference-v1";REFQ=T/"rankn_i64_cumprod_reference_v1"
O=B/"rankn-i64-cumprod1437-qualification-preparation-v1"
PAYLOAD=C/"runtime-cumprod156-qualification-inputs-v1.json"
PAYLOAD_SHA=sys.argv[1]
PARENT="1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file "+str(p))
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"one immutable input");WATCH[str(p)]=row
 return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(exist_ok=True,parents=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw,"entire source write")
def module(p,name,pin=None):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated unoptimized observer")
 need(not Q.exists()and not O.exists(),"create-only independent preparation")
 need(len(sys.argv)==4,"mandatory complete payload, derivation and controller pins")
 own=read(Path(__file__),sys.argv[3]);derivation_path=Path(__file__).with_name("prepare-runtime-cumprod156-qualification-v1-derivation.json")
 self_inverse=json.loads(read(derivation_path,sys.argv[2]));prior=read(C/"prepare-scope-cumsum155-qualification-v1.py","b20815b60fcb01ab277bc13e6fe7a568f607c1711fe3c912de124ac6e2a340ed")
 restored=own.decode()
 for edit in reversed(self_inverse["edits"]):
  need(restored.count(edit["after"])==edit["count"],"entire original installer inverse occurrence")
  restored=restored.replace(edit["after"],edit["before"])
 need(restored.encode()==prior and sha(own)==self_inverse["derived_sha256"],"whole original installer inverse")
 data=json.loads(read(PAYLOAD,PAYLOAD_SHA));oldraw=read(P/"source-contract.json",PARENT);old=json.loads(oldraw)
 need(data["parent_root"]==str(P)and data["root"]==str(Q)and data["parent_contract_sha256"]==PARENT,"exact separate source lineage")
 need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(old["local_inputs"])|{"source-contract.json"},"complete preceding source census")
 originals={};modes={}
 for name,row in old["local_inputs"].items():
  raw=read(P/name,row["sha256"]);need(len(raw)==row["bytes"],"whole original source size")
  originals[name]=raw;modes[name]=stat.S_IMODE((P/name).stat().st_mode)
 need(len(originals)+1==133,"complete preceding133 files")
 files=dict(originals);changed={}
 for name,row in data["generated"].items():
  need(name in originals,"changed source belongs to full parent")
  after=row["text"].encode();before=originals[name]
  need(sha(after)==row["sha256"]and len(after)==row["bytes"],"whole generated text")
  edits=row["edits"]if row["edits"]is not None else[dict(before=before.decode(),after=after.decode(),count=1)]
  if row["before"]is not None:need(row["before"].encode()==before and row["original_sha256"]==sha(before),"whole generator predecessor")
  restored=after.decode()
  for e in reversed(edits):
   need(restored.count(e["after"])==e["count"],"complete new-old inverse occurrence "+name)
   restored=restored.replace(e["after"],e["before"])
  need(restored.encode()==before,"entire original155 file recovered "+name)
  forward=before.decode()
  for e in edits:
   need(forward.count(e["before"])==e["count"],"complete old-new occurrence "+name)
   forward=forward.replace(e["before"],e["after"])
  need(forward.encode()==after,"entire new file reproduced "+name)
  files[name]=after;changed[name]=dict(origin="before-156/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=edits)
 # Explicitly extend the entire historical arena file inverses through this new observer.
 ar=json.loads(originals["arena-framework-derivation.json"])
 for name in("gate.py","README.md"):
  row=ar["files"][name];need(row["derived_sha256"]==sha(originals[name]),"actual last historical derivative")
  row["edits"].extend(changed[name]["edits"]);row["derived_sha256"]=sha(files[name])
 after=js(ar);name="arena-framework-derivation.json";before=originals[name];files[name]=after
 changed[name]=dict(origin="before-156/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=[dict(before=before.decode(),after=after.decode(),count=1)])
 refreport=json.loads(read(REF/"report.json","af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d"))
 need(refreport["cases"]==21422 and refreport["counts"]["success"]==14758 and refreport["counts"]["rejected"]==6664,"actual original full reference result")
 h=hashlib.sha256();bytes_seen=0;rows={};seen=0;output_elements=0
 with(REF/"observations.jsonl").open("rb")as f:
  for raw in f:
   h.update(raw);bytes_seen+=len(raw);row=json.loads(raw);spec=row["spec"];g=spec["geometry"]
   need(spec["index"]==seen,"all original observation order");seen+=1
   item=rows.setdefault(g["index"],dict(index=g["index"],rank=g["rank"],cases=0,success=0,rejected=0))
   item["cases"]+=1;item["success"if row["status"]=="SUCCESS"else"rejected"]+=1
   if row["status"]=="SUCCESS":output_elements+=row["output"]["numel"]
 need(seen==21422 and len(rows)==1666 and bytes_seen==124717557 and h.hexdigest()=="6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087","entire original reference stream")
 census_rows=[rows[i]for i in range(1666)]
 for row in census_rows:row.update(conditional_next_index=row["success"]+2,conditional_pages=(row["success"]+1)//256+1)
 census=dict(schema="heptatorch.cumprod1437.fixed-reference-highwater.v1",cases=21422,geometries=1666,reference_sha256=h.hexdigest(),maximum_success=max(x["success"]for x in census_rows),geometries_above254=sum(x["success"]>254 for x in census_rows),conditional_max_pages=max(x["conditional_pages"]for x in census_rows),rows=census_rows)
 name="descriptor-highwater-census.json";after=js(census);before=originals[name];files[name]=after
 changed[name]=dict(origin="before-156/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=[dict(before=before.decode(),after=after.decode(),count=1)])
 for name,row in changed.items():files[row["origin"]]=originals[name];modes[row["origin"]]=modes[name]
 files["before-156/source-contract.json"]=oldraw;modes["before-156/source-contract.json"]=stat.S_IMODE((P/"source-contract.json").stat().st_mode)
 derivation=dict(schema="heptatorch.cumprod156.complete-qualification-inverse.v1",previous_root=str(P),previous_contract_sha256=PARENT,previous_complete_files=133,previous_modes={k:modes[k]for k in originals},files=changed,native_qualification_transferred=False)
 files["cumprod-successor-derivation.json"]=js(derivation)
 scope=dict(schema="heptatorch.cumprod156.source-scope.v1",status="SOURCE_PREPARATION_ONLY",new_complete_reference=dict(cases=21422,geometries=1666,success=14758,rejected=6664,output_elements=output_elements),previous_complete_source_files=133,unchanged_transport_and_arena=True,original73_refusal_categories_required=True,required_axis_replaces_old_optional_axis_controls_explicitly=True,all45_arena_and39_growth_controls_required=True,native_executed=False)
 files["cumprod-source-scope-analysis.json"]=js(scope)
 Q.mkdir();O.mkdir()
 for name,raw in files.items():write(Q/name,raw,modes.get(name,0o644))
 contract=dict(old)
 contract.update(schema="heptatorch.rankn-i64-cumprod1437.native-qualification-contract.v1",candidate=dict(source_sha256="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9",source_contract_sha256="e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468",functions=1437,units=27,build_sha256="d88397db1ade55138e51674bd36032b3af69b247e0dd5d3a1f60be16f94cd70d",native_sha256="7346e758ec26695ebe6f2f25a7b6da536398aa088bad4cef4a0b627067df9d49"),cases=21422,geometries=1666,successful_reference_cases=14758,rejected_reference_cases=6664,protocol_refusals=140,late_failure_transactions=8,reference_exception_to_abi={"IndexError":dict(cases=6664,status=2,domain="explicit out-of-range signed axis")},reference_observations_sha256=h.hexdigest(),previous_qualification_contract_sha256=PARENT,previous_complete_source_files=133,source_scope_analysis_sha256=sha(files["cumprod-source-scope-analysis.json"]),whole_source_functions=1437,opcode=156,required_single_signed_axis=True,full_upstream_contract_qualified=False)
 contract["descriptor_page_growth"]=dict(old["descriptor_page_growth"],reference_census=dict(path=str(Q/"descriptor-highwater-census.json"),bytes=len(files["descriptor-highwater-census.json"]),sha256=sha(files["descriptor-highwater-census.json"])),new156_reference_counts_independently_rechecked_by_SOURCE=True)
 need(contract["historical_prod_provenance_successor_correction"]==old["historical_prod_provenance_successor_correction"]
      and contract["historical_previous_source_independent_review_sha256"]==old["historical_previous_source_independent_review_sha256"],"entire historical provenance correction and previous failures retained")
 review=data["own_source_and_cold_review"]
 need(set(review)=={"path","bytes","sha256"} and len(read(review["path"],review["sha256"]))==review["bytes"],"exact independent own source/cold approval")
 contract["own_source_and_cold_review"]=review
 reference_files={}
 for p in sorted(REF.rglob("*")):
  if p.is_file():
   raw=read(p);reference_files[p.relative_to(REF).as_posix()]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))
 contract["reference_files"]=reference_files
 contract["local_inputs"]={name:dict(bytes=len(raw),sha256=sha(raw))for name,raw in sorted(files.items())}
 contract_raw=js(contract);write(Q/"source-contract.json",contract_raw)
 for name,raw in files.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 # Whole-byte old/current verification and new arena provenance import, not a native execution.
 admit=module(Q/"admit.py","cumprod156_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(sha(contract_raw));need(actual==contract,"complete new local source verifier")
 gate=admit.module(Q/"gate.py","cumprod156_prepare_gate",sha(files["gate.py"]),ledger)
 need(gate.ACTIONS=={"cumprod":1}and len(gate.SNAPSHOT_FIELDS)==17,"new operation and unchanged complete observation fields")
 for p,(raw,mode)in WATCH.items():need(read(p,sha(raw))==raw and stat.S_IMODE(Path(p).stat().st_mode)==mode,"all original bytes/modes unchanged")
 report=dict(status="PASS_COMPLETE_CUMPROD156_PRODUCER_PREPARATION_ONLY",source_contract_sha256=sha(contract_raw),files=len(files)+1,previous_complete_files=133,whole_file_changes=sorted(changed),whole_inverse=True,all_python_compile=True,original_native_capture_unchanged=sha(files["native.py"])=="4e47e48d5704f643752073189650294e2f8e7253b2422e3c6123f4c4faece44b",original_arena_unchanged=sha(files["arena.py"])=="9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",reference_cases=21422,geometries=1666,output_elements=output_elements,protocol_refusals=140,late_transactions=8,source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,preparer_sha256=sha(own),preparer_derivation_sha256=sys.argv[2])
 write(O/"report.json",js(report));write(O/"source-manifest.json",js(contract["local_inputs"]));write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}));write(O/"prepare.py",own);write(O/"prepare-derivation.json",read(derivation_path,sys.argv[2]))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
