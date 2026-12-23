"""Complete original forward462 census with bounded real allocation attempts.
The full original reader replays every request, response, Owner, mapping,
numerical predicate, status3 rollback, restored limit and identical retry.
No cases, comparisons, gradient checks or original32 attempt bound change.
"""
import hashlib
import json
from pathlib import Path
import types
SOURCE_PINS={
 "tests/forward_nograd/native.py":"0eb353810022ebdd2f4df2bfb6759a55d612f9b535c24c26566d331e253f442e",
 "tests/forward_nograd/cases.py":"e97359274f9385e0e76879762d7c9c099055d90eb34655d4da77c0922e777066",
 "tests/forward_nograd/run.py":"1084d01a5bdee65d742710235e55e1b76285093dbbfa39f01102fe0950b38f21",
 "tests/numeric_predicates/native.py":"b064a2ad9b9308e4704dbb863073a8ddce8e7e762e174ca78c84943af503cb73",
 "tests/half_logical/native.py":"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"}
COUNTERS=("frames","owner_reads","mapping_reads","checks")
CASE_SHA="9d373bba4d8118f5f71581769c61c8e07e873398c33c0c6a49be609a79c4b784"
def need(value,message):
 if not value:raise ValueError("forward462 complete protocol census: "+message)
def fixed_cases(repository,bind):
 values={rel:bind(Path(repository)/rel,digest) for rel,digest in SOURCE_PINS.items()}
 for rel,raw in values.items():
  need(hashlib.sha256(raw).hexdigest()==SOURCE_PINS[rel],"entire exact primitive/driver/literal source: "+rel)
 p=Path(repository)/"tests/forward_nograd/cases.py"
 module=types.ModuleType("forward462_original_literal_cases");module.__file__=str(p)
 exec(compile(values["tests/forward_nograd/cases.py"],str(p),"exec",dont_inherit=True,optimize=0),module.__dict__)
 need(len(module.CASES)==462 and module.CASE_SHA256==CASE_SHA
      and sum(row["allocation"] for row in module.CASES)==3
      and sum(row["controls"] for row in module.CASES)==3,"whole unchanged literal inventory")
 return module.CASES
def shape_counts(row):
 spec=row["spec"];sources=[spec["a"]]+([spec["b"]] if spec["b"] is not None else [])
 k=len(sources)
 unique=[spec["a"]]+([spec["b"]] if spec["b"] is not None and not spec["same_input"] else [])
 h=sum(1+int(value["strides"] is not None) for value in unique)
 need(spec["comparison"] in ("exact","float32") and spec["atol"]==1e-6 and spec["rtol"]==1e-5,
      "whole original fixed numerical policy")
 v=3 if spec["comparison"]=="exact" else 4
 return k,h,v,1+2*v,not any(value["requires_grad"] for value in sources)
def session_counts(row,attempts=None):
 spec=row["spec"];k,h,v,r,ng=shape_counts(row)
 if attempts is not None:
  need(type(attempts)is int and 1<=attempts<=32 and spec["allocation"]is True
       and spec["same_input"]is False and ng and h==k and row["accepted"]is True
       and spec["native_limit"]is None and row["result"]["requires_grad"]is False,
       "original dense no-grad allocation anchor and full32 attempt bound")
  # A bounded packets: A-1 successes and one real failure, then the same
  # successful retry. Exactly A result releases follow. Each issue reads two
  # complete Owners; only the one refusal adds two original rollback checks.
  return dict(frames=12+2*h+6*k+2*attempts,owner_reads=6+2*k+2*attempts,
              mapping_reads=0,checks=46+r+27*k+4*h+2*attempts)
 accepted=row["accepted"] and spec["native_limit"]is None
 # Original primitives: one/create=1 frame/2 checks; tensor=3 frames/1 Owner/
 # 13 checks; issue=1 frame/2 Owners and2 checks iff failure; begin=2/0/5;
 # end=3/1/10. Setup/release h counts unique actual handles, not aliases.
 if not accepted:
  need(not spec["controls"],"no unexecuted controls granted to refused inputs")
  return dict(frames=6+2*h+6*k,owner_reads=2*k+3,mapping_reads=0,
              checks=18+4*h+28*k+int(ng)*k)
 grad="seed" in row;g=sum("gradient_"+label in row for label in ("a","b"))
 need(grad is (not ng) and row["result"]["requires_grad"]is grad
      and g==sum(bool(value["requires_grad"]) for value in [spec["a"]]+([spec["b"]] if spec["b"] is not None else [])),
      "all original actual independent gradient participation")
 # result()=one metadata check plus two values() calls of3 exact/4 float
 # checks. Each gradient adds one command, values(), and one element check.
 result=dict(frames=13+2*h+6*k+(3+g if grad else 0),owner_reads=2*k+5,mapping_reads=0,
             checks=45+r+29*k+int(ng)*k+int(not grad)+4*h+(6+(3+v)*g if grad else 0))
 if spec["controls"]:
  b=int(spec["b"]is not None)
  # Three bad inputs, stale input, optional second wrong-kind input, F64
  # domains, failed prefix, success FE and four failed FE. All10 map reads.
  result["frames"]+=20+k+3*b;result["owner_reads"]+=25+2*b
  result["checks"]+=62+r+2*k+7*b;result["mapping_reads"]+=10
 return result

def model(report,reference,cases):
 need(report["schema"]=="heptatorch.forward-nograd.native.v1" and report["group"]=="forward_nograd"
      and report["status"]=="PASS" and report["cases"]==report["expected_cases"]==462
      and report["case_sha256"]==reference["case_sha256"]==CASE_SHA and report["failures"]==[],
      "exact complete actual original native report")
 need(reference["schema"]=="heptatorch.forward-nograd.reference.v1"
      and reference["status"]=="OBSERVED_FORWARD_NOGRAD"
      and reference["cases"]==reference["expected_cases"]==len(reference["rows"])==len(cases)==462
      and reference["production_oracle_qualified"]is True and reference["failures"]==[],
      "whole strict independent reference")
 for i,(row,spec) in enumerate(zip(reference["rows"],cases)):
  need(row["index"]==i and row["spec"]==spec,"whole immutable reference case order")
 anchors=[i for i,spec in enumerate(cases) if spec["allocation"]]
 ordered=[("case-%04d"%i,i,False) for i in range(462)]+[("allocation-%04d"%i,i,True) for i in anchors]
 need(len(anchors)==3 and len(report["results"])==len(ordered)==465,"whole original465 sessions")
 ordinary={k:0 for k in COUNTERS};resources={k:0 for k in COUNTERS};details=[]
 actual_gradient_cases=protocol_controls=capacity_refusals=0
 for saved,(name,index,allocation) in zip(report["results"],ordered):
  need(saved["name"]==name and saved["status"]=="PASS" and saved["result"]["index"]==index,
       "whole actual session identity: "+name)
  row=reference["rows"][index];spec=row["spec"];value=saved["result"]
  need(value["operation"]==spec["operation"],"unchanged original operation")
  if allocation:
   need(value["actual_allocation_failures"]==1 and value["identical_request_recovered"]is True,
        "actual status3 complete rollback and identical recovery required")
   attempts=value["attempts"]
  else:
   attempts=None;accepted=row["accepted"] and spec["native_limit"]is None
   status=0 if accepted else 3 if spec["native_limit"]is not None else 2
   controls=12+int(spec["b"]is not None) if spec["controls"] else 0
   gradient=("seed" in row) and accepted
   need(value["accepted"]is accepted and value["status"]==status
        and value["elements"]==(row["result"]["numel"] if accepted else 0)
        and value["controls"]==controls and value["gradient_checked"]is gradient
        and value["capacity_refusal"]==spec["native_limit"],
        "every original acceptance, refusal, VJP and control: "+name)
   actual_gradient_cases+=int(gradient);protocol_controls+=controls
   capacity_refusals+=int(spec["native_limit"]is not None)
  expected=session_counts(row,attempts);actual=dict(saved["finish"],checks=saved["checks"])
  need(set(actual)==set(expected) and all(type(actual[k])is int and actual[k]==v for k,v in expected.items()),
       "exact independent complete session "+name+": "+repr((actual,expected)))
  target=resources if allocation else ordinary
  for k in COUNTERS:target[k]+=expected[k]
  details.append(dict(name=name,index=index,allocation=allocation,bounded_attempts=attempts,
      successful_bounded_requests=(attempts-1 if allocation else None),
      identical_recovery_requests=(1 if allocation else None),result_releases=(attempts if allocation else None),
      counters=expected))
 totals={k:ordinary[k]+resources[k] for k in COUNTERS}
 need(report["totals"]==totals and all(type(report[k])is int and report[k]==v for k,v in totals.items())
      and totals["mapping_reads"]==30 and actual_gradient_cases==243 and protocol_controls==37
      and capacity_refusals==2,"all original numerical, gradient, frame and control denominators")
 return dict(schema="heptatorch.successor.forward462-protocol-census.v1",ordinary_sessions=462,
      resource_sessions=3,ordinary_counters=ordinary,resource_counters=resources,total_counters=totals,
      sessions=details,actual_gradient_cases=243,protocol_controls=37,native_capacity_refusals=2,
      resource_attempt_bound=32,bounded_success_count_fixed=False,
      numerical_cases_or_tolerances_modified=False,native_or_Torch_execution_performed=False,
      numerical_qualification_transferred=False,original_complete_raw_replay_required=True)
def admit(report,reference,counts,repository,output,bind):
 cases=fixed_cases(repository,bind);output=Path(output)
 need(report==json.loads(bind(output/"report.json"))
      and reference==json.loads(bind(output/"reference/report.json"))
      and counts==json.loads(bind(output/"physical-qualification.json")),
      "same complete actual report, strict reference and original independent physical replay")
 proof=model(report,reference,cases);totals=proof["total_counters"]
 exact=dict(frames=totals["frames"],owner_snapshots=totals["owner_reads"],assertions=totals["checks"])
 need(all(type(counts[k])is int and counts[k]==v for k,v in exact.items())
      and counts["cases"]==462 and counts["native_sessions"]==465
      and counts["physical_replay"]is True and counts["complete_ci_admission"]is True
      and counts["actual_autograd_cases"]==243 and counts["additional_protocol_controls"]==37
      and counts["additional_allocation_recoveries"]==3 and counts["native_resource_capacity_refusals"]==2
      and counts["mapping_snapshots"]==30,"original complete physical reader and all coverage retained")
 return exact,proof
