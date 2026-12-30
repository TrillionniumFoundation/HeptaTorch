"""Verify a whole actual v2 install report without executing SOURCE or accepting old qualification."""
import hashlib,json
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pairs(items):
 d={}
 for k,v in items:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(v):return{k:v[k]for k in("bytes","sha256")}
def verify(request_raw,proof_raw,prior_report_raw,report_raw,handoff_raw,outer_raw):
 need(pin(request_raw)=={"bytes":259436,"sha256":"f86794d14fceb16e6682cf86c9c53e26f278728df5c2769ce57bd9a1d81b2cf8"},"whole frozen retry request")
 need(pin(proof_raw)=={"bytes":1938779,"sha256":"ec9091b7bb610ed8baef916ba20ad375c3f387621bbd5f1a3e16076c040531a8"},"whole frozen deterministic retry proof")
 need(pin(prior_report_raw)=={"bytes":4407956,"sha256":"25def3a7a517545218c827ec0da516488db5a45386758dee2d70d821ceb1fd4f"},"whole actual original installation report")
 q=parse(request_raw)["request"];p=parse(proof_raw);r=parse(report_raw);old=parse(prior_report_raw)
 need(q["expected_proof"]==pin(proof_raw),"complete proof request binding")
 extra={"runtime_input_readback","all_outputs_whole_readback","all_inverse_checks_before_creation","output_rows","stage_atomic_publish_completed","audit_output"}
 need(set(r)==set(p)|extra and all(r[k]==v for k,v in p.items()),"every complete deterministic proof field unchanged")
 need(r["status"]=="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY"and all(r[k]is True for k in("all_outputs_whole_readback","all_inverse_checks_before_creation","stage_atomic_publish_completed")),"entire actual atomic installation result")
 need(r["audit_output"]==q["audit"],"exact fresh audit namespace")
 expected_outputs={n:dict(path=q["stage"]+"/"+n,**v)for n,v in sorted(q["output_pins"].items())}
 need(r["output_rows"]==expected_outputs and len(expected_outputs)==27,"all27 actual whole output identities")
 fixed=p["whole_input_rows"];ordered=p["ordered_whole_input_reads"]+fixed
 need(len(fixed)==len({x["path"]for x in fixed})==1865 and fixed==sorted(fixed,key=lambda x:x["path"])and sum(x["bytes"]for x in fixed)==q["fixed_input_bytes"]==510442978,"whole original1833 plus32 fixed linkage rows")
 need(len(p["ordered_whole_input_reads"])==1870 and len(ordered)==3735,"complete before and after read populations")
 records=r["runtime_input_readback"];need(len(records)==3735 and [x["input"]for x in records]==ordered,"all3735 actual reads in exact order")
 prior_versions={}
 for x in old["runtime_input_readback"]:
  path=x["input"]["path"];need(path not in prior_versions or prior_versions[path]==x["version"],"prior actual stable versions");prior_versions[path]=x["version"]
 need(len(prior_versions)==1833,"entire original population")
 keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"};versions={}
 for x in records:
  v=x["version"];e=x["input"];path=e["path"]
  need(set(x)=={"input","result","version"}and x["result"]==ident(e)and set(v)==keys and all(type(z)is int and z>=0 for z in v.values())and v["st_size"]==e["bytes"],"whole result and lossless five-field POSIX version")
  need(path not in versions or versions[path]==v,"complete actual before/after physical identity equality")
  if path in prior_versions:need(v==prior_versions[path],"all1833 original versions equal real earlier installation")
  versions[path]=v
 need(len(versions)==1865 and all(path in versions for path in prior_versions),"all original and added inputs completely read")
 need(len(p["whole_inverse_checks"])==18 and len(p["complete_producer_inverse_checks"])==11 and len(p["exact_reader_closure_whole_inverses"])==7 and len(p["AST"])==16,"complete original and incremental inverse/syntax populations")
 need(p["current_SOURCE_input_count"]==1192 and p["current_SOURCE_input_bytes"]==365524717 and p["all1191_original_rows_retained"]is True and p["unknown_path_implementation_unchanged"]is True,"exact necessary one-row reader closure")
 need(p["original_closed_directory_count"]==26 and p["current_closed_directory_count"]==27 and len(q["closed_directories"])==27,"all original directories plus old27-stage closed")
 need(outer_raw==encoded(q["outer_args"])and pin(outer_raw)==ident(q["outer_launch"]),"exact unchanged prepared639 source execution bytes")
 need(q["SOURCE_resource"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}and q["outer_resource"]=={"timeout_seconds":420,"memory_max_bytes":2147483648,"nice":19}and q["resource"]=={"cpu_seconds":15,"alarm_seconds":30,"timeout_seconds":35,"memory_max_bytes":268435456},"all original budgets")
 h=parse(handoff_raw)
 wanted=dict(schema="r54.matching-inspection.source-stage-install-handoff.v2",status=p["status"],report=dict(path=q["audit"]+"/REPORT.json",**pin(report_raw)),stage=q["stage"],manifest=expected_outputs["CONTROL_MANIFEST.json"],outer_launch=q["outer_launch"],current_endpoint=q["current_endpoint"],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 need(h==wanted,"entire actual handoff and report relationship")
 for k in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"):need(p[k]is None,"no transferred execution qualification")
 need(all(p[k]is False for k in("SOURCE_executed","model_executed","native_executed")),"installation only")
 return dict(status="PASS_COMPLETE_ACTUAL_RETRY_INSTALLATION_ONLY",request=pin(request_raw),proof=pin(proof_raw),report=pin(report_raw),handoff=pin(handoff_raw),outer=pin(outer_raw),original_inputs=1833,linked_inputs=1865,ordered_actual_reads=3735,original_closed_directories=26,old_stage_additional_closed_directory=1,complete_outputs=27,reader_current_inputs=1192,full_SOURCE_admission=None,qualification_scope="historical1cf8/199374 only; current6bac/e1bc not qualified")
if __name__=="__main__":
 import sys
 from pathlib import Path
 need(len(sys.argv)==7,"request expected-proof prior-report actual-report actual-handoff actual-source-launch")
 print(json.dumps(verify(*(Path(p).read_bytes()for p in sys.argv[1:])),sort_keys=True))
