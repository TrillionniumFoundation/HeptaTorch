"""Join complete archived native/replay JSON data without runtime execution."""
import argparse
import collections
import json
from pathlib import Path
import restore_reports as transport

PINS={
 "reference":dict(bytes=2700729,sha256="f400a405661d06ab9136f402bf19cd870ae9a80b908e2901a3419041cb347a0f"),
 "cases":dict(bytes=33381,sha256="15b90dcd76435e1cbaa2dea9bf4550553ba2323e353a35a1a9c20d5710405397"),
 "outer":dict(bytes=95679,sha256="6684779c65812e08f74291c699a9205f59bb8bc49aff7bd6580c9b4c814e9b8c")}
SOURCE="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
NATIVE="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"
need,pin=transport.need,transport.pin

def pairs(items):
 out={}
 for k,v in items:
  need(k not in out,"unique JSON object keys")
  out[k]=v
 return out

def parse(raw):
 def invalid(value):raise ValueError("non-finite JSON constant: "+value)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)

def encode(value):
 return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def same(a,b):return encode(a)==encode(b)

def integer_census(value):
 out=collections.Counter();largest=0
 def visit(x):
  nonlocal largest
  if type(x) is int:
   out["exact_integer_values"]+=1
   if abs(x)>2**53:out["integer_values_above_binary64_exact_limit"]+=1
   largest=max(largest,abs(x).bit_length())
  elif type(x) is list:
   for item in x:visit(item)
  elif type(x) is dict:
   for item in x.values():visit(item)
 visit(value)
 return dict(out,largest_integer_bits=largest)

def verify(directory,reference_path,cases_path,outer_path):
 inputs={}
 def read(path,expected):
  raw=transport.read(path)
  need(pin(raw)==expected,"whole immutable input: "+str(path))
  inputs[str(path)]=pin(raw)
  return parse(raw)
 reports={}
 for kind in ("manifest","native","pure"):
  s=transport.SPEC[kind]
  reports[kind]=read(directory/s["file"],dict(bytes=s["raw_bytes"],sha256=s["raw_sha256"]))
 reference=read(reference_path,PINS["reference"])
 cases=read(cases_path,PINS["cases"])
 outer=read(outer_path,PINS["outer"])
 manifest,native,pure=(reports[k] for k in ("manifest","native","pure"))
 allowed={
  "schema":("heptatorch.f64-sub36-r152.native.v1","heptatorch.f64-sub36-r152.replay.v1"),
  "mode":("native","replay"),"native_executed_here":(True,False),
  "status":("PASS_36_F64_SUBTRACTION_BOUNDED_GATE","PASS_36_F64_SUBTRACTION_BOUNDED_GATE_FULL_RAW_REPLAY")}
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
 need(len(cases)==reference["cases"]==native["cases"]==native["reference_cases"]==36
      and len(reference["rows"])==len(native["results"])==36,"entire fixed population")
 need(reference["failed"]==[] and reference["status"]=="PASS","actual fixed reference completed")
 need(reference["events"]==native["reference_events"]==114
      and reference["backwards"]==native["reference_backwards"]==native["actual_backward_calls"]==108,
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
       and result["scope"]==sample["scope"]=="both_grad_same_shape"
       and result["numerical_PyTorch_equivalence"] is True,"complete bounded case status")
  events=[dict(action=x["action"],status=x["status"],native_status=0,complete_raw_contract=True)
          for x in row["results"]]
  need(all(x["status"]=="success" for x in row["results"])
       and same(result["events"],events)
       and [x["action"] for x in row["results"]]==sample["actions"],"all complete original actual events")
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
  for kind in ("native36","pure36"):
   name=kind+"/execution/result-%03d.json"%index
   raw=(json.dumps(item,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
   need(pin(raw)==manifest["individual_reports"][name]=={k:v for k,v in manifest["files"][name].items() if k!="mode"},
        "entire reconstructed original individual report bytes: "+name)
   individual[name]=pin(raw)
  for key in ("frames","owner_reads","mapping_reads"):totals[key]+=track[key]
  totals["events"]+=len(events);totals["backwards"]+=row["actual_backward_calls"]
  totals["observations"]+=len(observations);totals["descriptor_words"]+=words
  per_case.append(dict(id=index,events=len(events),backwards=row["actual_backward_calls"],
      observations=len(observations),complete_descriptor_words=words,**track))
 for key in ("frames","owner_reads","mapping_reads"):need(totals[key]==native[key],"whole transport count: "+key)
 need(len(individual)==72 and set(individual)==set(manifest["individual_reports"]),"every original individual report")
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
 out=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 transport.write(args.directory/"report-join.json",out)
 print(json.dumps({k:report[k] for k in ("status","totals","integer_census")},sort_keys=True))

if __name__=="__main__":main()

