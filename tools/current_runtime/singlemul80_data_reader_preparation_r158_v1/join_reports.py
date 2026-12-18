"""Join complete archived native/replay JSON data without runtime execution."""
import argparse
import collections
import json
from pathlib import Path
import restore_reports as transport
import exact_json
import bounded_report

PINS={
 "reference":dict(bytes=4495119,sha256="40879a03de9cfcde01a6f97ced0eda04ec2d62f1f9cecd179e125c065e8d1919"),
 "cases":dict(bytes=73001,sha256="669ad0a57e3b9b3582653ce359f92d7f7886d65adeb690e3305eb0385e6d76ad"),
 "outer":dict(bytes=127783,sha256="21c6b7c4b520f4621a39906d00e374d12a83cb7887cd5bdaaf80cec2ced32e76")}
SOURCE="3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75"
NATIVE="58d343ff754922e686f373787328235d9e330bfcbc4e6fb6e3c4630cbda5d2b8"
need,pin=transport.need,transport.pin

def pairs(items):
 out={}
 for k,v in items:
  need(k not in out,"unique JSON object keys")
  out[k]=v
 return out

def parse(raw):
 return exact_json.parse(raw)

def encode(value):
 return exact_json.encode(value)

def same(a,b):return bounded_report.same(a,b)

def integer_census(value):
 out=collections.Counter();largest=0
 def visit(x):
  nonlocal largest
  if type(x) is int:
   out["exact_integer_values"]+=1
   if abs(x)>2**53:out["integer_values_above_binary64_exact_limit"]+=1
   largest=max(largest,abs(x).bit_length())
  elif type(x) is exact_json.TokenDecimal:
   out["exact_decimal_tokens"]+=1
  elif isinstance(x,list):
   for item in x:visit(item)
  elif type(x) is dict:
   for item in x.values():visit(item)
 visit(value)
 return dict(out,largest_integer_bits=largest)

def released_constant_contract(sample,row,result):
 need(sample["shared_parent"] is False and len(sample["requires_grad"])==2
      and all(type(v) is bool for v in sample["requires_grad"])
      and sum(sample["requires_grad"])==1,"exact one-gradient original population")
 need(result["new_private_reference_observations_for_released_constants_claimed"] is False,
      "no invented private reference observations")
 def clean(value):
  need(type(value) is dict and set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},
       "entire last actual reference observation")
  need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]==
       value["snapshot"]["version"]==value["identity"]["version"],"original exact Version observations")
  return {k:value[k] for k in ("snapshot","identity")}
 last={role:row["initial"][role] for role in ("left","right")}
 expected=[]
 for index,event in enumerate(row["results"]):
  for phase in ("before","after"):
   for side,role in enumerate(("left","right")):
    value=event[phase][role]
    if value is not None:
     if phase=="before":need(same(clean(value),clean(last[role])),"whole last actual source before event")
     else:last[role]=value
     continue
    previous=last[role]
    need(sample["requires_grad"][side] is False and event["public_variables_"+phase][side] is False
         and previous["identity"]["requires_grad"] is False
         and event[phase][role+"_gradient"] is None,
         "only actual released no-gradient source has no public reference observation")
    expected.append(dict(event=index,phase=phase,owner=role,
      last_actual_reference_snapshot=clean(previous),actual_public_reference_observation=None,
      reference_private_snapshot_observed=False,native_internal_invariance_checked=True,
      public_republish_claimed=False))
 need(same(result["released_constant_internal_invariance_observations"],expected),
      "all and only complete native constant invariance records match actual public None events")
 records=[r for r in result["complete_owner_contract"]["observations"]
          if r["label"]=="all complete internal constant fields equal the last actual reference snapshot"]
 need(len(records)==len(expected),"one complete internal observation for each actual absent reference value")
 return expected

def verify(directory,reference_path,cases_path,outer_path):
 inputs={}
 def read(path,expected,aggregate=False):
  raw=transport.read(path)
  need(pin(raw)==expected,"whole immutable input: "+str(path))
  inputs[str(path)]=pin(raw)
  return bounded_report.parse_complete(raw) if aggregate else parse(raw)
 reports={}
 for kind in ("manifest","native","pure"):
  s=transport.SPEC[kind]
  reports[kind]=read(directory/s["file"],dict(bytes=s["raw_bytes"],sha256=s["raw_sha256"]),aggregate=kind in ("native","pure"))
 reference=read(reference_path,PINS["reference"])
 cases=read(cases_path,PINS["cases"])
 outer=read(outer_path,PINS["outer"])
 manifest,native,pure=(reports[k] for k in ("manifest","native","pure"))
 allowed={
  "schema":("heptatorch.f64-singlemul80-r157.native.v1","heptatorch.f64-singlemul80-r157.replay.v1"),
  "mode":("native","replay"),"native_executed_here":(True,False),
  "status":("PASS_80_F64_MULTIPLICATION_BOUNDED_GATE","PASS_80_F64_MULTIPLICATION_BOUNDED_GATE_FULL_RAW_REPLAY")}
 need(set(native)==set(pure),"complete native and replay report key census")
 differences={k:(native[k],pure[k]) for k in native if not same(native[k],pure[k])}
 need(same(differences,allowed),"all and only four explicit execution-mode fields differ")
 need(same({k:v for k,v in native.items() if k not in allowed},
           {k:v for k,v in pure.items() if k not in allowed}),"all other complete typed JSON values equal")
 need(native["source_sha256"]==manifest["source"]["sha256"]==SOURCE
      and native["native_sha256"]==manifest["native"]["sha256"]==NATIVE,"exact current source and native")
 need(manifest["outer_report"]==PINS["outer"],"whole outer report in archive census")
 need(outer["native_report"]==dict(bytes=transport.SPEC["native"]["raw_bytes"],sha256=transport.SPEC["native"]["raw_sha256"])
      and outer["pure_report"]==dict(bytes=transport.SPEC["pure"]["raw_bytes"],sha256=transport.SPEC["pure"]["raw_sha256"]),
      "both whole report identities equal the original durable outer report")
 need(len(cases)==reference["cases"]==native["cases"]==native["reference_cases"]==80
      and len(reference["rows"])==len(native["results"])==80,"entire fixed population")
 need(reference["failed"]==[] and reference["status"]=="PASS","actual fixed reference completed")
 need(reference["events"]==native["reference_events"]==240
      and reference["backwards"]==native["reference_backwards"]==native["actual_backward_calls"]==204,
      "complete actual reference event and backward populations")
 need(reference["case_source"]==PINS["cases"],"whole original fixed case source")
 need(reference["oracle_provenance"]["status"]=="PASS"
      and len(reference["oracle_provenance"]["checks"])==11
      and all(v is True for v in reference["oracle_provenance"]["checks"].values()),
      "all eleven recorded original reference predicates")
 need(native["failed_cases"]==0 and native["Torch_executed_here"] is False
      and native["full_pytorch_rewrite_complete"] is False
      and native["no_broader_rank_layout_or_resource_contract_qualification_claimed"] is True,
      "original success and scope declarations remain explicit")
 per_case=[];totals=collections.Counter();individual={}
 for index,(sample,row,item) in enumerate(zip(cases,reference["rows"],native["results"])):
  result=item["result"];track=item["transport"]
  need(sample["id"]==row["id"]==result["id"]==index,"all original case identities and order")
  need(result["status"]=="PASS_BOUNDED_F64_BINARY_AD_CASE"
       and result["scope"]==sample["scope"]=="single_grad_same_shape"
       and result["numerical_PyTorch_equivalence"] is True,"complete bounded case status")
  need(row["input_sha256"]==transport.sha(encode(sample)),"whole original case byte identity")
  private_constants=released_constant_contract(sample,row,result)
  totals["released_constant_invariance_records"]+=len(private_constants)
  totals["released_constant_cases"]+=bool(private_constants)
  events=[]
  for event in row["results"]:
   action,status=event["action"],event["status"]
   error_code={"backward_saved_error":6,"backward_freed_error":5}.get(action)
   need(status==("error" if error_code is not None else "success"),
        "closed actual event and Saved/error status domain")
   if error_code is not None:
    need(event["exception_type"]=="RuntimeError" and event["actual_Torch_operator_calls"]==1,
         "genuine original Torch error, without relabeling")
    need(same(event["before"],event["after"]),"whole fixed error-state rollback")
   events.append(dict(action=action,status=status,native_status=error_code or 0,complete_raw_contract=True))
  need(same(result["events"],events)
       and [x["action"] for x in row["results"]]==sample["actions"],"all complete original actual events")
  errors=sum(x["status"]=="error" for x in row["results"])
  mutations=sum(x["action"].startswith("mutate_") for x in row["results"])
  successful_backwards=sum(x["action"].startswith("backward") and x["status"]=="success" for x in row["results"])
  need(result["genuine_saved_errors"]==sample["error_events"]==errors
       and row["actual_mutation_calls"]==mutations
       and row["actual_backward_calls"]==successful_backwards+errors,
       "all actual Saved-error, mutation and backward denominators")
  totals["genuine_saved_errors"]+=errors;totals["mutations"]+=mutations
  totals["successful_backwards"]+=successful_backwards
  need(result["actual_events"]==len(events)
       and result["actual_backward_calls"]==row["actual_backward_calls"],"complete case denominators")
  contract=result["complete_owner_contract"]
  need(set(contract)=={"all84_descriptor_words_and_all8_tables_checked",
      "all_Saved_Storage_Version_references_checked","complete_objects_reclaimed","observations"}
      and all(contract[k] is True for k in contract if k!="observations"),"entire original Owner contract")
  observations=contract["observations"];words=0
  for record in observations:
   need(set(record)=={"label","owner_sha256","descriptors","live_rows"},"entire original observation schema")
   need(set(record["live_rows"])==set(map(str,range(1,9))),"every original typed table retained")
   for node in record["descriptors"].values():
    need(len(node)==84 and all(type(x) is int and 0<=x<1<<64 for x in node),
         "all eighty-four exact unsigned integer words")
    words+=84
   for rows in record["live_rows"].values():
    for token,values in rows.items():
     need(str(int(token))==token and len(values)==8
          and all(type(x) is int and 0<=x<1<<64 for x in values),"all eight complete typed-table words")
  for event in range(len(events)):
   need(sum(r["label"]=="complete actual event%d"%event for r in observations)==1,
        "one complete original post-event observation")
  for kind in ("native80","pure80"):
   name=kind+"/execution/result-%03d.json"%index
   raw=exact_json.encode(item,pretty=True)+b"\n"
   need(pin(raw)==manifest["individual_reports"][name]=={k:v for k,v in manifest["files"][name].items() if k!="mode"},
        "entire reconstructed original individual report bytes: "+name)
   individual[name]=pin(raw)
  for key in ("frames","owner_reads","mapping_reads"):totals[key]+=track[key]
  totals["events"]+=len(events);totals["backwards"]+=row["actual_backward_calls"]
  totals["observations"]+=len(observations);totals["descriptor_words"]+=words
  per_case.append(dict(id=index,events=len(events),backwards=row["actual_backward_calls"],
      observations=len(observations),complete_descriptor_words=words,**track))
 for key in ("frames","owner_reads","mapping_reads"):need(totals[key]==native[key],"whole transport count: "+key)
 need(len(individual)==160 and set(individual)==set(manifest["individual_reports"]),"every original individual report")
 need(totals["genuine_saved_errors"]==native["genuine_Saved_errors"]==16
      and totals["mutations"]==native["actual_mutations"]==24
      and totals["successful_backwards"]==native["successful_backward_calls"]==188
      and totals["released_constant_invariance_records"]==56 and totals["released_constant_cases"]==8,
      "complete exact multiplication Saved/mutation/success populations")
 for path,expected in inputs.items():need(pin(transport.read(Path(path)))==expected,"every complete input reread")
 return dict(status="PASS_COMPLETE_NATIVE_REPLAY_REPORT_BYTES_AND_TYPED_RESULT_IDENTITY",
  source_sha256=SOURCE,native_sha256=NATIVE,inputs=inputs,
  reader=pin(transport.read(Path(__file__))),transport_decoder=pin(transport.read(Path(transport.__file__))),
  allowed_complete_mode_differences=differences,all_other_complete_typed_values_equal=True,
  complete_individual_reports_reconstructed_and_byte_pinned=individual,
  cases=per_case,totals=dict(totals),integer_census=integer_census(native),
  all_inputs_reread_unchanged=True,original_reference_or_native_or_replay_executed_here=False,
  physical_owner_archive_readback_required=True,physical_owner_archive_readback_claimed=False,
  fixed_reference_private_custody_entries_rechecked_here=False,
  source_lineage_or_numeric_qualification_transferred_to_other_images=False,full_pytorch_rewrite_complete=False)

def main():
 parser=argparse.ArgumentParser()
 for name in ("directory","reference","cases","outer"):parser.add_argument("--"+name,type=Path,required=True)
 args=parser.parse_args();report=verify(args.directory,args.reference,args.cases,args.outer)
 out=exact_json.encode(report,pretty=True)+b"\n"
 transport.write(args.directory/"report-join.json",out)
 print(json.dumps({k:report[k] for k in ("status","totals","integer_census")},sort_keys=True))

if __name__=="__main__":main()

