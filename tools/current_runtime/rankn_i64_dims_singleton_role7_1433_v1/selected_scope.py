"""Explicit selection of the unchanged original maximum128MiB resource role7."""
from pathlib import Path
import copy,hashlib,struct
REQUEST_SHA256="12f68c03c9e749d9deedfde5557546bdb4165d1334ac46a763c9bebacb976a9f"
OUTPUT_SHA256="f7755b778aed03b87454d1a3a2342fdf607f67c5ad5a41213b19ca8b8b2937c1"
GATE_SHA256="ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2"
def need(v,m):
 if not v:raise AssertionError(m)
def select(rows):
 need(type(rows)is list and len(rows)==12 and [x["index"]for x in rows]==list(range(12)),"entire frozen12-plan remains available")
 row=rows[7];need(row["index"]==7 and row["role"]["index"]==7 and row["role"]["name"]=="sum-maximum-I64-result-failure-and-full-recovery"
  and row["role"]["reference_indices"]==[7] and row["role"]["minimum_held"]==0 and row["page_preload"]is None,"exact original maximum-output role")
 need(len(row["references"])==1 and row["references"][0]["spec"]["index"]==7,"one complete original fixed-reference record")
 ref=row["references"][0];spec=ref["spec"];geo=spec["geometry"]
 need(spec["operation"]=="sum"and spec["dim"]["axes"]==[5,6]and spec["keepdim"]is False
  and geo["dtype"]==2 and geo["shape"]==[64,262144,1,1,1,1,1]and geo["strides"]==[0]*7 and geo["offset"]==0
  and bytes.fromhex(geo["physical_hex"])==struct.pack("<q",17),"original exact source geometry and physical17")
 need(ref["status"]=="SUCCESS"and ref["before"]["numel"]==16777216
  and ref["before"]["logical_blob"]==ref["attempts"][0]["output"]["logical_blob"],"fixed full logical single-contribution equality")
 output=ref["attempts"][0]["output"]
 need(output["shape"]==[64,262144,1,1,1]and output["strides"]==[262144,1,1,1,1]
  and output["storage_bytes"]==134217728 and output["physical_blob"]["bytes"]==output["logical_blob"]["bytes"]==134217728
  and output["physical_blob"]["sha256"]==output["logical_blob"]["sha256"]==OUTPUT_SHA256,"frozen complete128MiB expected result")
 return [(7,row)]
def validate_result(result,gate):
 gate.validate_result(result)
 need(result["index"]==7 and result["released_handles"]==3 and result["pressure"]["pressure_successes"]==0
  and len(result["pressure"]["attempts"])==1 and result["pressure"]["attempts"][0]["status"]==3
  and result["pressure"]["failed_request_sha256"]==result["pressure"]["recovery_request_sha256"]==REQUEST_SHA256,
  "only original role7, exact112B request, no held success or reduced recovery")
def expected_counters(rows,gate):
 _,row=select(rows)[0];ref=row["references"][0]
 sentinel=row["sentinel"]["before"];source=ref["before"];output=ref["attempts"][0]["output"]
 values=[(2,sentinel),(3,source),(1,output)]
 result=dict(cases=1,OS_resource_cases=1,actual_OOM_refusals=1,reply_capacity_refusals=0,transaction_refusals=0,semantic_refusals=0,
  pressure_successes=0,pressure_attempts=1,recovery_cases=1,Owner_audits=5,snapshots=6,
  full_physical_bytes_compared=sum(n*x["physical_blob"]["bytes"]for n,x in values),
  full_logical_bytes_compared=sum(n*x["logical_blob"]["bytes"]for n,x in values),
  large_logical_comparisons_without_wire=sum(n for n,x in values if x["logical_blob"]["bytes"]+64>1048576),
  releases=3,stale_refusals=3,independent_results=1,semantic_windows=0)
 need(set(result)==set(gate.counters())and result["full_physical_bytes_compared"]>=134217728
  and result["full_logical_bytes_compared"]>=134217728,"all original counters with exact fixed-case multiplicities")
 return result
def final_check(rows,total,w,gate):
 need(gate.MAX_PRESSURE==128 and gate.WIRE_LIMIT==1048576 and gate.OWNER_LIMIT==536870912,"all original pressure/Owner/wire constants")
 need(type(total)is dict and all(type(v)is int for v in total.values())and total==expected_counters(rows,gate),"complete exact isolated-role counters, every byte, rejection, release and audit")
def check_source(s,gate,rows,state):
 need(s.sha(s.read(Path(gate.__file__)))==GATE_SHA256,"whole original12 numerical/Owner/OS gate unchanged")
 selected=select(rows);row=selected[0][1];w=state["ctx"]["wire"]
 raw=w.packet(gate.reduction_commands(w,row["references"][0]["spec"],4311744514))
 need(len(raw)==112 and hashlib.sha256(raw).hexdigest()==REQUEST_SHA256
  and struct.unpack_from("<8Q",raw,32)==(152,1,1,4311744514,96,2,0,0)
  and struct.unpack_from("<2q",raw,96)==(5,6),"identical original actual role7 encoded request")
 # These source-only objects exercise all new report/check branches; no native success is inferred.
 pressure=dict(attempts=[dict(status=3,whole_Owner_rollback=True)],pressure_successes=0,
  failed_request_sha256=REQUEST_SHA256,recovery_request_sha256=REQUEST_SHA256,allocation_failure_site_observed=False)
 report=gate.result_row(row,1,32,{},{},{},pressure,None,[],[],3,None);validate_result(report,gate)
 counters=expected_counters(rows,gate);final_check(rows,counters,w,gate)
 negatives=[]
 def reject(label,call):
  try:call()
  except(AssertionError,KeyError,TypeError,ValueError,IndexError):negatives.append(label)
  else:raise AssertionError("accepted isolated-role corruption "+label)
 for key in sorted(report):
  bad=copy.deepcopy(report);del bad[key];reject("missing-result-"+key,lambda bad=bad:validate_result(bad,gate))
 for label,edit in(
  ("other-role",lambda x:x.update(index=6)),
  ("old-small-release-count",lambda x:x.update(released_handles=2)),
  ("held-success",lambda x:x["pressure"].update(pressure_successes=1)),
  ("different-recovery",lambda x:x["pressure"].update(recovery_request_sha256="0"*64)),
  ("different-pressure-and-recovery",lambda x:x["pressure"].update(failed_request_sha256="0"*64,recovery_request_sha256="0"*64)),
  ("second-pressure-attempt",lambda x:x["pressure"]["attempts"].append(dict(status=3,whole_Owner_rollback=True))),
  ("smaller-output",lambda x:x.update(maximum_successful_result_bytes=134217720)),
  ("failure-site-claim",lambda x:x.update(actual_allocation_failure_site_claimed=True))):
  bad=copy.deepcopy(report);edit(bad);reject(label,lambda bad=bad:validate_result(bad,gate))
 for key in sorted(counters):
  bad=dict(counters);bad[key]+=1;reject("counter-"+key,lambda bad=bad:final_check(rows,bad,w,gate))
  bad=dict(counters);bad[key]=bool(bad[key]);reject("boolean-counter-"+key,lambda bad=bad:final_check(rows,bad,w,gate))
 need(selected==[(7,rows[7])],"exact one selected role without changing the original plan")
 return dict(status="PASS_ISOLATED_ROLE7_SELECTION_FULL_REPORT_AND_COUNTER_INTERFACES_ONLY",
  original_plan_roles=12,selected_original_roles=[7],reference16_unchanged=True,request_bytes=len(raw),request_sha256=hashlib.sha256(raw).hexdigest(),
  output_bytes=134217728,output_fixed_reference_sha256=OUTPUT_SHA256,all_original_gate_bytes_unchanged=True,
  complete_synthetic_report=report,complete_synthetic_counters=counters,refusals=negatives,native_executed=False,OS_limits_changed=False)
