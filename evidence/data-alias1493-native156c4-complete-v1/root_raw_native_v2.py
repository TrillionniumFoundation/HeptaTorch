#!/usr/bin/env python3
"""Audit original fixed3 native artifacts without running any producer or model."""
from pathlib import Path
import hashlib,json,struct,zlib,stat
ROOT=Path(__file__).resolve().parent
D=ROOT/"restored"
NATIVE="382996fa18e77ab93ba939e2271102402f12ff13e4425575783ea8b5ec272662"
SOURCE="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(p):return json.loads(p.read_bytes())
def lines(p):return [json.loads(x)for x in p.read_text().splitlines()]
def frames(b,magic):
 out=[];pos=0
 while pos<len(b):
  need(pos+16<=len(b)and b[pos:pos+8]==magic,"complete original frame header")
  n=struct.unpack_from("<Q",b,pos+8)[0];end=pos+16+n
  need(n<=1048576 and end<=len(b),"original frame bounds")
  out.append((b[pos:end],b[pos+16:end]));pos=end
 need(pos==len(b),"full framed stream EOF")
 return out
restoration=js(ROOT/"root-restoration-report.json")
for row in restoration["original_files"]:
 b=(D/row["relative_path"]).read_bytes()
 need(len(b)==row["bytes"]and sha(b)==row["sha256"],"every restored original still exact")
main_raw=(D/"report.json").read_bytes();main=json.loads(main_raw)
need(sha(main_raw)=="bca651a0b1d6ef6ff85fcfdf1de3b093c9d1f818b44a8d46d6129dbcd0656b5c","entire main report")
need(main["source_sha256"]==SOURCE and main["native_sha256"]==NATIVE and main["status"]=="PASS_FIXED3_DATA_ALIAS_NATIVE_ONLY","own exact source/native")
authority=js(ROOT/"native-original-authority.json")
outputs=[json.loads(x)for x in authority["output_pages_raw"]]
stdout="".join(x["stdout"]["text"]for x in outputs)
summaries=[json.loads(x)for x in stdout.splitlines()]
need(len(summaries)==4 and summaries[-1]["report_sha256"]==sha(main_raw)and summaries[-1]["counts"]==main["counts"],"original709-byte stdout binds full main report")
need([x["index"]for x in summaries[:-1]]==[0,1,2]and all(x["status"]=="PASS"for x in summaries[:-1]),"original child completion order")
inventory=js(D/"evidence-files.json")
need(len(inventory)==67 and set(inventory)=={x["relative_path"]for x in restoration["original_files"]}-{"evidence-files.json","report.json"},"exact67 evidence inventory union")
for rel,row in inventory.items():
 b=(D/rel).read_bytes();need(row==dict(bytes=len(b),mode=384,sha256=sha(b)),"complete original evidence inventory "+rel)
sraw=(ROOT/"source1560f-complete-inputs.json").read_bytes()
need(len(sraw)==5123758 and sha(sraw)=="5d10ccd16f9e9fe9bbbdd408e951571d22cf56c39609f144d12e86d72a046ae9","exact originalSOURCE ledger")
source_ledger=json.loads(sraw);native_ledger=js(D/"complete-inputs.json");expected8=js(ROOT/"expected-native-eight-inputs.json")
need(len(source_ledger)==12860 and len(native_ledger)==12868 and set(native_ledger)-set(source_ledger)==set(expected8),"complete12860 plus exact8")
for path,row in source_ledger.items():need(native_ledger[path]==row,"all12860 original whole identities unchanged")
for path,row in native_ledger.items():
 need(set(row)=={"bytes","sha256","identity","mode"}and len(row["identity"])==6 and all(type(n)is int for n in row["identity"]),"lossless complete integer identity")
 need(row["bytes"]==row["identity"][2]and stat.S_ISREG(row["identity"][3])and row["mode"]==stat.S_IMODE(row["identity"][3]),"whole recorded size and mode")
 if path in expected8:need({k:row[k]for k in ("bytes","mode","sha256")}==expected8[path],"exact eight newly consumed inputs")
reference_raw=(ROOT/"original-reference-observations.jsonl").read_bytes()
need(len(reference_raw)==18082 and sha(reference_raw)=="670e67e563f771746f15d97ffe37ae0154a163ac0e4562c5de2c77df9272ceaf","unchanged original14f32 reference")
references=[json.loads(x)for x in reference_raw.splitlines()]
need(len(references)==3,"three original reference cases")
totals=dict(frames=0,checks=0,owner_objects=0,owner_expanded_bytes=0,owner_observations=0,snapshots=0,fields=0,readonly_owner_frames=0)
case_results=[]
for i,reference in enumerate(references):
 q=D/("case-%04d"%i);case=js(q/"report.json")
 need(case==main["cases"][i]and case["spec"]==reference["spec"]and reference["status"]=="SUCCESS","entire physical case report and original case spec")
 need(case["status"]=="PASS"and case["children"]==1 and case["attempted_once"]is True and case["errors"]==[]and case["failed_checks"]==0 and case["public_roles_remaining"]=={},"actual case completion")
 transport=js(q/"native/raw/transport.json");need(transport==case["transport"],"complete physical transport report")
 need(transport["exit_code"]==0 and transport["forced_cleanup"]is False and transport["errors"]==[]and transport["stdout_EOF"]is True and transport["stderr_EOF"]is True,"normal exit and both EOFs")
 need(transport["actual_proc_exe_sha256"]==transport["selected_native_sha256"]==case["actual_proc_exe_sha256"]==NATIVE and transport["selected_image_unchanged"]is True,"actual selected native bytes")
 reqraw=(q/"native/raw/requests.frames.bin").read_bytes();resraw=(q/"native/raw/responses.frames.bin").read_bytes()
 need(sha(reqraw)==transport["request_stream_sha256"]and sha(resraw)==transport["response_stream_sha256"],"whole original frame streams")
 for name,count,digest in [("stderr.bin","stderr_bytes","stderr_sha256"),("extra-stdout-after-frames.bin","extra_stdout_bytes","extra_stdout_sha256")]:
  b=(q/"native/raw"/name).read_bytes();need(len(b)==transport[count]==0 and sha(b)==transport[digest],"empty complete native extra stream")
 requests=frames(reqraw,b"HTOWNR01");responses=frames(resraw,b"HTOWNS01")
 intents=lines(q/"native/raw/request-intents.jsonl");owners=lines(q/"native/owner-frames.jsonl")
 need(len(requests)==len(responses)==len(intents)==len(owners)==transport["frames"]==80,"all80 request/response/Owner rows")
 blobs={};blob_manifest=js(q/"native/owner-blob-manifest.json")
 need(len(blob_manifest)==11,"all11 complete Owner objects percase")
 for digest,row in blob_manifest.items():
  b=(q/"native"/row["path"]).read_bytes()
  need(len(b)==row["compressed_bytes"]and sha(b)==row["compressed_sha256"]and row["mode"]==384,"original full gzip physical identity")
  dec=zlib.decompressobj(31);body=dec.decompress(b,row["bytes"]+1)
  need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and len(body)==row["bytes"]and sha(body)==digest==row["sha256"],"entire gzipOwner CRC/EOF/bytes")
  blobs[digest]=body;totals["owner_objects"]+=1;totals["owner_expanded_bytes"]+=len(body)
 def bind_owner(x):
  if isinstance(x,dict):
   if {"length","pointer","sha256","checks"}<=set(x):
    need(x["sha256"]in blobs and len(blobs[x["sha256"]])==x["length"]and type(x["pointer"])is int,"complete raw Owner observation binding")
    need((x["length"]==0)==(x["pointer"]==0),"empty Owner pointer relation")
    totals["owner_observations"]+=1
   for v in x.values():bind_owner(v)
  elif isinstance(x,list):
   for v in x:bind_owner(v)
 for n,((rf,r),(sf,s),intent,owner)in enumerate(zip(requests,responses,intents,owners)):
  need(intent["frame"]==n+1 and intent["intended_bytes"]==len(rf)and intent["intended_sha256"]==sha(rf),"every full request intent")
  need(owner["index"]==n and owner["request_bytes"]==len(r)and owner["request_sha256"]==sha(r)and owner["response_bytes"]==len(s)and owner["response_sha256"]==sha(s),"all payloads bound to original Owner row")
  need(r[:8]==b"HTORCH03"and struct.unpack_from("<Q",r,16)[0]==len(r)and struct.unpack_from("<Q",r,24)[0]==0,"actual request ABI header")
  count=struct.unpack_from("<Q",r,8)[0]
  need(count==owner["records"]and 32+count*64<=len(r),"request complete command count")
  commands=[list(struct.unpack_from("<8Q",r,32+k*64))for k in range(count)]
  need(commands==owner["commands"],"all original command words")
  need(s[:8]==b"HTORSP03"and struct.unpack_from("<Q",s,8)[0]==3 and struct.unpack_from("<Q",s,16)[0]==count and struct.unpack_from("<Q",s,24)[0]==owner["status"]==0,"actual response ABI and successful status")
  if owner["label"]in {"command-96","command-98"}:
   need(owner["before"]["sha256"]==owner["after"]["sha256"]and owner["before"]["length"]==owner["after"]["length"],"whole readonly Owner equality")
   totals["readonly_owner_frames"]+=1
  bind_owner(owner)
 checks=lines(q/"checks.jsonl")
 need(len(checks)==case["check_count"]==370 and [c["index"]for c in checks]==list(range(370)),"complete ordered370 checks")
 need(all(c["passed"]is True and c["actual"]==c["expected"]for c in checks),"all exact original check comparisons")
 events=lines(q/"events.jsonl");need(len(events)==case["event_count"]==18,"complete18 events")
 snapshot_pairs=[]
 for event in events:
  need(event["case"]==i,"original event case")
  bind_owner(event)
  if event["kind"]=="fourteen-field-reference-phase":
   phase=event["phase"];need(event["reference_index"]==i,"reference index")
   for role,value in event["values"].items():
    expected=reference[phase][role];actual=value["observation"]
    need(len(expected)==14 and set(actual)==set(expected)and actual==expected,"entire14-field original numerical snapshot")
    snapshot_pairs.append([phase,role]);totals["snapshots"]+=1;totals["fields"]+=14
   values=list(event["values"].values())
   need(len({v["storage_identity"]for v in values})==1,"shared original Storage for all live aliases")
   need(len({v["tensor_identity"]for v in values})==len(values),"distinct original Tensor identities")
   need(len({v["native_version_identity"]for v in values})==len(values),"data aliases have independent Version identities")
 declared_pairs=case["lifecycle"]["snapshots"]
 expected_phases=["before","aliased","input_mutation","alias_mutation","second_alias","after_first_alias_release","source_second_mutation","after_source_release","survivor_mutation"]
 need(len(snapshot_pairs)==len(declared_pairs)==len(set(map(tuple,snapshot_pairs)))==len(set(map(tuple,declared_pairs)))==16,"exact16 unique complete phase/role pairs")
 need(set(map(tuple,snapshot_pairs))==set(map(tuple,declared_pairs)),"whole16 reference phase/role identity")
 need(list(dict.fromkeys(x[0]for x in snapshot_pairs))==list(dict.fromkeys(x[0]for x in declared_pairs))==expected_phases,"exact original nine-phase execution order")
 need(case["lifecycle"]["reference_snapshot_count"]==16 and case["lifecycle"]["reference_field_count"]==224,"entire case reference denominator")
 final=case["lifecycle"]["final_owner"];bind_owner(case["lifecycle"])
 need(final["checks"]["live_nodes"]==0 and final["checks"]["public_nodes"]==[]and final["checks"]["unrooted_strong_cycles"]==[],"final recorded Owner has no live Tensor or unrooted cycle")
 totals["checks"]+=len(checks);totals["frames"]+=len(requests)
 case_results.append(dict(index=i,dtype=case["spec"]["dtype"],frames=80,checks=370,snapshots=16,fields=224,normal_child_exit=0,own_native_sha256=NATIVE,all_raw_Owner_objects_verified=11))
need(totals["frames"]==main["actual_frames"]==240 and totals["checks"]==main["actual_checks"]==1110 and totals["snapshots"]==48 and totals["fields"]==672,"complete actual finite scope")
result=dict(schema="heptatorch.root.fixed3-native156c4.complete-raw-numerical-review.v1",status="PASS_COMPLETE_RAW_FRAMES_OWNER_AND48_ORIGINAL_REFERENCE_SNAPSHOTS",source_sha256=SOURCE,native_sha256=NATIVE,source_input_rows=12860,native_input_rows=12868,all12860_whole_original_source_rows_unchanged=True,exact_eight_additional_native_inputs=expected8,lossless_metadata_integers=True,original_main_report_sha256=sha(main_raw),reference_observations_sha256=sha(reference_raw),totals=totals,cases=case_results,producer_imported=False,new_native_Torch_SOURCE_or_cold_execution=False,full_upstream_contract_qualified=False,qualification_transferred_to1524_or1542=False,full_transition_predicates_recomputed=False)
data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with (ROOT/"root-raw-native-report.json").open("xb")as f:f.write(data)
print(json.dumps(dict(status=result["status"],report_bytes=len(data),report_sha256=sha(data),totals=totals),sort_keys=True))
