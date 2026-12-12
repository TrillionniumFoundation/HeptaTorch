#!/usr/bin/env python3
"""Independent all-case raw readback comparison. Never executes HIA or Torch."""
from pathlib import Path
import copy,hashlib,itertools,json,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");REF=B/"rankn-broadcast-shapes-fixed-reference-v1";MODEL=B/"rankn-checked-broadcast-shape-model-v1";O=B/"rankn-broadcast-shapes-official-comparison-v1"
INPUTS={
 REF/"report.json":"67a7529a8958bad8b9a2b1fe65556e30de78775a2375fa1293c812d1909fcb1d",REF/"observations.jsonl":"5001bee1a4686e56873f7c5a4f960b9a38e4b69de1929fc6b3405ace298547ac",
 MODEL/"report.json":"9dbec5210dfd4bb2b489a40e1dd3fd1be969bc1f0a78720d4f26d644f623b20d",MODEL/"results.jsonl":"d20b02522464a8d5fe45e55a4d80f0bd7934a01893620b23de50eeb48aa9f02f"}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(p,h):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular whole input");b=p.read_bytes();need(sha(b)==h,"whole actual original "+str(p));return b
def write(p,b):
 with p.open("xb")as f:f.write(b)
def compare(i,m,r):
 s=r["spec"];need(s["index"]==m["case"]==i,"same full ordered case")
 need(m["left_shape"]==s["left_shape"]and m["right_shape"]==s["right_shape"]and m["left_rank"]==s["left_rank_word"]and m["right_rank"]==s["right_rank_word"],"complete original tuple")
 need(m["complete_guarded_state_equal"]is True and m["all_validation_precedes_output"]is True and r["input_arrays_unchanged"]is True,"original memory/source observational guarantees")
 need(type(m["actual"])is int and m["actual"]>=0 and r["status"]in("SUCCESS","REJECTED"),"actual result schema")
 ar=m["left_rank"];br=m["right_rank"];abi=ar<=64 and br<=64 and ar==len(m["left_shape"])and br==len(m["right_shape"])
 if not abi:
  need(m["actual"]==0 and m["refusal_zero_writes"]is True and m["reads"]==[]and m["writes"]==[],"invalid-rank helper rejects before memory")
  need(r["status"]=="SUCCESS","record real public shape-only behavior without falsifying ABI ranks")
  return "OUTSIDE_HIA_RANK_ABI",None
 if m["actual"]==0:
  need(m["writes"]==[]and m["refusal_zero_writes"]is True,"whole refusal zero writes")
  need(r["status"]=="REJECTED","HIA rejection versus official public result")
  return "MATCHING_REFUSAL",None
 rank=m["actual"]-1;need(rank==max(ar,br),"actual rank-plus-one encoding")
 writes=m["writes"];need(len(writes)==rank and all(type(p)is int and type(v)is int for p,v in writes),"complete actual written words")
 expected_addresses=[32768+8*j for j in range(rank)]
 need(sorted(p for p,_ in writes)==expected_addresses,"exact full output addresses")
 values=[v for p,v in sorted(writes)]
 need(r["status"]=="SUCCESS"and r["output_rank"]==rank and r["output"]==values,"full actual output words versus official Torch")
 return "MATCHING_SHAPE",values
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"pure original-result readback")
 need(not O.exists(),"fresh output");O.mkdir();contents={p:load(p,h)for p,h in INPUTS.items()}
 rr=json.loads(contents[REF/"report.json"]);mr=json.loads(contents[MODEL/"report.json"]);need(rr["cases"]==mr["cases"]==119182,"complete denominator")
 need(rr["custody"]["installed_before_members"]==rr["custody"]["installed_after_members"]==12567 and len(rr["custody"]["original_eleven_checks"])==11 and all(v is True for v in rr["custody"]["original_eleven_checks"].values()),"fixed original custody")
 counts={x:0 for x in("MATCHING_SHAPE","MATCHING_REFUSAL","OUTSIDE_HIA_RANK_ABI")};outside=[];samples={};cases=0;extra={"unsigned_dimensions":0,"unsigned_matching_shape":0,"unsigned_matching_refusal":0,"accepted_shapes_outside_Tensor_policy":0}
 with (O/"comparisons.jsonl").open("x")as f:
  for i,(mb,rb)in enumerate(itertools.zip_longest(contents[MODEL/"results.jsonl"].splitlines(),contents[REF/"observations.jsonl"].splitlines())):
   need(mb is not None and rb is not None,"both complete EOFs");m=json.loads(mb);r=json.loads(rb);kind,values=compare(i,m,r);counts[kind]+=1;cases+=1
   if kind not in samples or(kind=="MATCHING_SHAPE"and values):samples[kind]=(i,m,r)
   if kind=="OUTSIDE_HIA_RANK_ABI":outside.append(dict(case=i,model=m,official_reference=r))
   if not r["input_domains"]["dimensions_within_signed64"]:
    extra["unsigned_dimensions"]+=1
    if kind=="MATCHING_SHAPE":extra["unsigned_matching_shape"]+=1
    elif kind=="MATCHING_REFUSAL":extra["unsigned_matching_refusal"]+=1
   if r["status"]=="SUCCESS"and not all(r["output_tensor_domain"].values()):extra["accepted_shapes_outside_Tensor_policy"]+=1
   f.write(json.dumps(dict(case=i,spec=r["spec"],classification=kind,actual_helper_return=m["actual"],actual_helper_output_words=values,official_status=r["status"],official_output=r.get("output"),model_line_sha256=sha(mb),reference_line_sha256=sha(rb)),sort_keys=True,separators=(",",":"))+"\n")
 need(cases==119182 and counts["OUTSIDE_HIA_RANK_ABI"]==4,"entire frozen denominator and explicit four ABI boundaries")
 controls=[]
 def reject(label,which,change):
  i,m,r=copy.deepcopy(samples[which]);change(m,r)
  try:compare(i,m,r)
  except(AssertionError,KeyError,TypeError,ValueError)as e:controls.append(dict(label=label,reason=str(e)));return
  raise AssertionError("invalid readback accepted "+label)
 reject("wrong-case-ordinal","MATCHING_SHAPE",lambda m,r:m.update(case=m["case"]+1))
 reject("changed-input-shape","MATCHING_SHAPE",lambda m,r:m["left_shape"].append(1))
 reject("missing-written-word","MATCHING_SHAPE",lambda m,r:m["writes"].pop())
 reject("wrong-actual-output-word","MATCHING_SHAPE",lambda m,r:m["writes"][0].__setitem__(1,m["writes"][0][1]+1))
 reject("wrong-output-address","MATCHING_SHAPE",lambda m,r:m["writes"][0].__setitem__(0,32760))
 reject("wrong-Torch-output-word","MATCHING_SHAPE",lambda m,r:r["output"].__setitem__(0,r["output"][0]+1))
 reject("write-during-refusal","MATCHING_REFUSAL",lambda m,r:m["writes"].append([32768,1]))
 reject("refusal-claimed-success","MATCHING_REFUSAL",lambda m,r:r.update(status="SUCCESS"))
 reject("invalid-rank-read","OUTSIDE_HIA_RANK_ABI",lambda m,r:m["reads"].append(8192))
 reject("invalid-rank-accepted","OUTSIDE_HIA_RANK_ABI",lambda m,r:m.update(actual=1))
 reject("guard-state-changed","MATCHING_SHAPE",lambda m,r:m.update(complete_guarded_state_equal=False))
 reject("Torch-inputs-mutated","MATCHING_SHAPE",lambda m,r:r.update(input_arrays_unchanged=False))
 for p,h in INPUTS.items():need(load(p,h)==contents[p],"whole original bytes unchanged")
 write(O/"four-ABI-boundary-differences.json",js(outside));write(O/"readback-controls.json",js(controls))
 inv={str(p):dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))for p,b in contents.items()};write(O/"input-inventory.json",js(inv))
 output=(O/"comparisons.jsonl").read_bytes()
 report=dict(status="PASS_ALL_ORIGINAL_CASES_OFFICIAL_REFERENCE_READBACK_WITH_EXPLICIT_RANK_ABI_BOUNDARY",cases=cases,counts=counts,domain_details=extra,comparable_cases=cases-counts["OUTSIDE_HIA_RANK_ABI"],unexpected_differences=0,
  four_expected_domain_differences_preserved=True,all_unsigned_dimension_cases_retained=True,source_sha256=mr["source_sha256"],fixed_reference_report_sha256=sha(contents[REF/"report.json"]),model_report_sha256=sha(contents[MODEL/"report.json"]),
  comparisons=dict(bytes=len(output),sha256=sha(output)),readback_controls=len(controls),all_input_bytes_and_modes_unchanged=True,
  Torch_executed=False,HIA_executed=False,native_executed=False,Tensor_or_numel_contract_qualified=False,
  explanation="Torch accepts the two actual rank65 shape pairs and receives empty arrays for the two u64max declared-rank words. HIA explicitly rejects all four before array access. The remaining exact supplied shapes are compared without unsigned-value filtering.")
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
