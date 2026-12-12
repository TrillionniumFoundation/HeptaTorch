#!/usr/bin/env python3
"""Install the independent157 paired observer with full147-file156 inverse; execute no Tensor."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
P=T/"rankn_i64_cumprod_qualification_v1";Q=T/"rankn_i64_cumextrema_qualification_v2"
REF=B/"rankn-i64-cumextrema-fixed-reference-v1";REFQ=T/"rankn_i64_cumextrema_reference_v1"
O=B/"rankn-i64-cumextrema1443-qualification-preparation-v2"
PAYLOAD=C/"runtime-cumextrema157-qualification-inputs-v2.json"
PAYLOAD_SHA=sys.argv[1]
PARENT="e13c364409c8be62dfc7445bf02bc4419af805f16eb7dd0f370ded15bc428f4d"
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
 own=read(Path(__file__),sys.argv[3]);derivation_path=Path(__file__).with_name("prepare-runtime-cumextrema157-qualification-v2-derivation.json")
 self_inverse=json.loads(read(derivation_path,sys.argv[2]));prior=read(C/"prepare-runtime-cumprod156-qualification-v1.py","00a1c9c388ad1b2b3eaa5ada925b4c4a1556523829ebd35f290145d94fc57724")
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
 need(len(originals)+1==147,"complete preceding147 files")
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
  need(restored.encode()==before,"entire original156 file recovered "+name)
  forward=before.decode()
  for e in edits:
   need(forward.count(e["before"])==e["count"],"complete old-new occurrence "+name)
   forward=forward.replace(e["before"],e["after"])
  need(forward.encode()==after,"entire new file reproduced "+name)
  files[name]=after;changed[name]=dict(origin="before-157/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=edits)
 # Explicitly extend the entire historical arena file inverses through this new observer.
 ar=json.loads(originals["arena-framework-derivation.json"])
 for name in("gate.py","README.md"):
  row=ar["files"][name];need(row["derived_sha256"]==sha(originals[name]),"actual last historical derivative")
  row["edits"].extend(changed[name]["edits"]);row["derived_sha256"]=sha(files[name])
 after=js(ar);name="arena-framework-derivation.json";before=originals[name];files[name]=after
 changed[name]=dict(origin="before-157/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=[dict(before=before.decode(),after=after.decode(),count=1)])
 refreport=json.loads(read(REF/"report.json","46dfb0d7bd924d800b50738fe46a0bec9c7d60df39d4232383f368424dd6611e"))
 need(refreport["cases"]==43264 and refreport["counts"]["success"]==29736 and refreport["counts"]["rejected"]==13528,"actual original full reference result")
 h=hashlib.sha256();bytes_seen=0;rows={};seen=0;output_elements=0;case_statuses={}
 with(REF/"observations.jsonl").open("rb")as f:
  for raw in f:
   h.update(raw);bytes_seen+=len(raw);row=json.loads(raw);spec=row["spec"];g=spec["geometry"]
   need(raw.endswith(b"\n")and spec["index"]==seen,"all original complete observation order");seen+=1
   item=rows.setdefault(g["index"],dict(index=g["index"],rank=g["rank"],cases=0,success=0,rejected=0))
   need(row["status"]in("SUCCESS","REJECTED"),"fixed observed status")
   item["cases"]+=1;item["success"if row["status"]=="SUCCESS"else"rejected"]+=1
   case_statuses.setdefault(g["index"],[]).append((spec["index"],row["status"]))
   if row["status"]=="SUCCESS":
    need(set(row)=={"spec","before","status","values","indices","input_after","same_tensor","same_storage","version_independence"},
         "complete actual paired reference record")
    need(row["values"]["version"]==row["indices"]["version"]==0,"actual independent initial Versions")
    output_elements+=row["values"]["numel"]+row["indices"]["numel"]
 need(seen==43264 and len(rows)==1691 and bytes_seen==348216564 and h.hexdigest()=="f977fa76d901fcee0ae171d1fd71fd0e2b7a90d24953501b947baa46b09ab883","entire original reference stream")
 census_rows=[rows[i]for i in range(1691)];success_batches=0
 for row in census_rows:
  pending=[];events=[]
  def flush():
   nonlocal success_batches
   if not pending:return
   success_batches+=1
   for index in pending:
    for name in("values","indices"):events.append(["result",index,name])
   for index in pending:
    for name in("values","indices"):events.append(["temporary-version-alias",index,name])
   pending.clear()
  for index,status in case_statuses[row["index"]]:
   if status=="SUCCESS":
    pending.append(index)
    if len(pending)==12:flush()
   else:flush()
  flush()
  need(len(events)==4*row["success"],"two result and two temporary alias descriptor events")
  event_sha=sha(json.dumps(events,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
  row.update(result_descriptors=2*row["success"],temporary_alias_descriptors=2*row["success"],
   descriptor_creation_events=len(events),descriptor_event_order_sha256=event_sha,
   conditional_next_index=4*row["success"]+2,conditional_pages=(4*row["success"]+1)//256+1)
 census=dict(schema="heptatorch.cumextrema1443.fixed-reference-highwater.v1",cases=43264,geometries=1691,
  reference_sha256=h.hexdigest(),maximum_success=max(x["success"]for x in census_rows),
  geometries_requiring_second_page=sum(4*x["success"]>254 for x in census_rows),
  conditional_max_pages=max(x["conditional_pages"]for x in census_rows),successful_batches=success_batches,
  result_tensors_per_success=2,temporary_version_aliases_per_success=2,rows=census_rows)
 name="descriptor-highwater-census.json";after=js(census);before=originals[name];files[name]=after
 changed[name]=dict(origin="before-157/"+name,original_sha256=sha(before),derived_sha256=sha(after),edits=[dict(before=before.decode(),after=after.decode(),count=1)])
 for name,row in changed.items():files[row["origin"]]=originals[name];modes[row["origin"]]=modes[name]
 files["before-157/source-contract.json"]=oldraw;modes["before-157/source-contract.json"]=stat.S_IMODE((P/"source-contract.json").stat().st_mode)
 derivation=dict(schema="heptatorch.cumextrema157.complete-qualification-inverse.v1",previous_root=str(P),previous_contract_sha256=PARENT,previous_complete_files=147,previous_modes={k:modes[k]for k in originals},files=changed,native_qualification_transferred=False)
 files["cumextrema-successor-derivation.json"]=js(derivation)
 scope=dict(schema="heptatorch.cumextrema157.source-scope.v1",status="SOURCE_PREPARATION_ONLY",
  new_complete_reference=dict(cases=43264,geometries=1691,success=29736,rejected=13528,output_elements=output_elements),
  previous_complete_source_files=147,transport_CapturedRun_and_arena_unchanged=True,
  original_Run_complete_inverse_required=True,only_native_query_change_is_actual_recorded_version=True,
  original73_refusal_categories_required=True,new40_paired_source_refusals_and5_positives_required=True,
  all45_arena_and39_growth_controls_required=True,result_tensors_per_success=2,temporary_version_aliases_per_success=2,
  successful_batches=success_batches,per_geometry_descriptor_event_order_bound=True,
  two_allocation_failure_points_individually_qualified=False,native_executed=False)
 files["cumextrema-source-scope-analysis.json"]=js(scope)
 Q.mkdir();O.mkdir()
 for name,raw in files.items():write(Q/name,raw,modes.get(name,0o644))
 contract=dict(old)
 contract.update(schema="heptatorch.rankn-i64-cumextrema1443.native-qualification-contract.v1",
  candidate=dict(source_sha256="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0",
   source_contract_sha256="ba0ba59cf1d2afdadb3dbdbd372cc30a438987b90cff54033f741454adf7af5f",functions=1443,units=28,
   build_sha256="d7d6385f224b960bc688590f0c4f29fb0cb3f7b5c4ee790bcf35a385f4a29476",
   native_sha256="bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830"),
  cases=43264,geometries=1691,successful_reference_cases=29736,rejected_reference_cases=13528,
  protocol_refusals=139,late_failure_transactions=8,
  reference_exception_to_abi={"IndexError":dict(cases=13528,status=2,domain="explicit out-of-range signed axis")},
  reference_observations_sha256=h.hexdigest(),previous_qualification_contract_sha256=PARENT,
  previous_complete_source_files=147,source_scope_analysis_sha256=sha(files["cumextrema-source-scope-analysis.json"]),
  whole_source_functions=1443,opcode=157,required_single_signed_axis=True,full_upstream_contract_qualified=False,
  batch_success_pairs_max=12,batch_success_outputs_max=24,result_tensors_per_success=2,
  temporary_version_aliases_per_success=2,successful_batches=success_batches,
  source_negative_controls=73,paired_source_negative_controls=40,paired_source_positive_controls=5,
  complete_fields_per_output=17,values_indices_fresh_distinct_Tensor_Storage_Version_required=True,
  both_release_orders_and_full_survivor_witness_required=True,
  actual_reference_Version_independence_required=True,
  Version_witness_uses_empty_alias_fill_not_add_implementation=True,
  original_native_transport_complete_inverse=True,
  only_native_metadata_change_is_expected_actual_version=True,
  two_output_allocation_failure_points_individually_qualified=False)
 contract["descriptor_page_growth"]=dict(old["descriptor_page_growth"],
  reference_census=dict(path=str(Q/"descriptor-highwater-census.json"),
   bytes=len(files["descriptor-highwater-census.json"]),sha256=sha(files["descriptor-highwater-census.json"])),
  new157_reference_counts_independently_rechecked_by_SOURCE=True,
  descriptor_events_per_success=4,whole_per_geometry_descriptor_event_order_required=True,
  source_control_counts=dict(original=73,paired=40,recorded_arena=45,growth=39))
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
 admit=module(Q/"admit.py","cumextrema157_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(sha(contract_raw));need(actual==contract,"complete new local source verifier")
 gate=admit.module(Q/"gate.py","cumextrema157_prepare_gate",sha(files["gate.py"]),ledger)
 need(gate.ACTIONS=={"cummax":1,"cummin":2}and len(gate.SNAPSHOT_FIELDS)==17,"new paired operations and all original observation fields")
 for p,(raw,mode)in WATCH.items():need(read(p,sha(raw))==raw and stat.S_IMODE(Path(p).stat().st_mode)==mode,"all original bytes/modes unchanged")
 report=dict(status="PASS_COMPLETE_CUMEXTREMA157_PRODUCER_PREPARATION_ONLY",
  source_contract_sha256=sha(contract_raw),files=len(files)+1,previous_complete_files=147,
  whole_file_changes=sorted(changed),whole_inverse=True,all_python_compile=True,
  native_support_sha256=sha(files["native.py"]),
  native_support_changed_only_observed_version=data["generated"]["native.py"]["edits"]==[
   dict(before='need(q[8:12] == (0, 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]',after='need(q[8:12] == (expected["version"], 0, 0, 0) and list(q[14:14+rank]) == expected["shape"]',count=1)],
  original_arena_unchanged=sha(files["arena.py"])=="9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
  reference_cases=43264,geometries=1691,successful_pairs=29736,rejected=13528,output_elements=output_elements,
  successful_batches=success_batches,maximum_successful_pairs_per_geometry=census["maximum_success"],
  maximum_descriptor_pages=census["conditional_max_pages"],protocol_refusals=139,late_transactions=8,
  paired_source_refusals_required=40,source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,
  preparer_sha256=sha(own),preparer_derivation_sha256=sys.argv[2])
 write(O/"report.json",js(report));write(O/"source-manifest.json",js(contract["local_inputs"]));write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}));write(O/"prepare.py",own);write(O/"prepare-derivation.json",read(derivation_path,sys.argv[2]))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
