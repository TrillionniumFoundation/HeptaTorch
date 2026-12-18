import base64,decimal,hashlib,json,sys,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parse(b):return json.loads(b,parse_float=decimal.Decimal)
def tool(r):
 need(not r.get("isError"),"successful recorded read")
 return r.get("structuredContent") or parse(next(x["text"] for x in r["content"] if x["type"]=="text"))
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only restored file")
root=Path("/dev/shm/heptatorch-ng6-div48-reference-r154-v1")
raw=(root/"lossless-input.json").read_bytes();need(pin(raw)=={"bytes":540606,"sha256":"f9199dbe4c4346ed6b433388c30e140e5714048580b682f46cc39afa6229dcef"},"whole frozen readback input");D=parse(raw)
out=root/"lossless-readback-v1";out.mkdir(exist_ok=False);restored={};archives={}
for kind,row in D["archives"].items():
 parts=[];offset=0;version=None
 for q in row["parts"]:
  b=base64.b64decode(q["data_base64"],validate=True)
  need(q["offset"]==offset and q["next_offset"]==offset+len(b) and pin(b)["sha256"]==q["chunk_sha256"],"every immutable transport range")
  if version is None:version=q["version"]
  need(q["version"]==version,"one immutable gzip version");parts.append(b);offset+=len(b)
 need(row["parts"][-1]["eof"] and offset==row["gzip"]["bytes"],"complete gzip EOF")
 g=b"".join(parts);need(pin(g)==row["gzip"],"whole gzip bytes")
 z=zlib.decompressobj(31);value=z.decompress(g,row["raw"]["bytes"]+1)
 need(not z.unconsumed_tail,"bounded complete gzip");value+=z.flush()
 need(z.eof and not z.unused_data and pin(value)==row["raw"],"full CRC EOF exact output")
 write(out/(kind+".json.gz"),g);write(out/(kind+".json"),value);restored[kind]=value;archives[kind]=dict(gzip=pin(g),raw=pin(value))
meta=parse(restored["metadata"]);members={}
for name,row in meta["files"].items():
 b=row["text"].encode();need(pin(b)==row["pin"],"every entire metadata file")
 members[name]=b;write(out/"actual"/name,b)
source=D["source"];index_raw=source["files"]["source-index.json"]["text"].encode();index=parse(index_raw)
need(pin(index_raw)==source["source_manifest"],"whole frozen source index")
for name,row in source["files"].items():
 b=row["text"].encode();need(pin(b)==row["pin"],"entire frozen source file")
 if name!="source-index.json":need(row["pin"]==index["files"][name],"full closed source census")
 write(out/"source"/name,b)
need(set(source["files"])==set(index["files"])|{"source-index.json"} and len(source["files"])==25,"all25 exact source files")
need(members["source/source-index.json"]==index_raw,"actual and frozen source index same bytes")
N=parse(restored["numeric"]);O=parse(members["actual/report.json"]);P=parse(members["actual/actual-provenance/report.json"]);W=parse(members["actual/actual-provenance/div48-report.json"])
need(O["status"]=="PASS_COMPLETE_FIXED_TORCH48_F64_DIVISION_AND_FULL_CUSTODY" and O["error"] is None and O["all_inputs_unchanged"] and O["entire_before_after_custody_equal"],"complete actual reference coordinator")
need(pin(restored["numeric"])==O["actual_native_reference"]==W["native_reference"],"same whole numeric report")
need(pin(members["actual/actual-provenance/report.json"])==O["actual_eleven_report"]==N["original_eleven_report"]==W["original_eleven_report"],"same original eleven raw report")
need(pin(members["actual/actual-provenance/div48-report.json"])==O["actual_div48_report"],"same actual worker raw report")
need(P["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and P["oracle_provenance"]["status"]=="PASS" and len(P["oracle_provenance"]["checks"])==11 and all(x is True for x in P["oracle_provenance"]["checks"].values()),"all original eleven recorded predicates")
need(N["actual_process"]==W["actual_process"] and N["actual_process"]["pid"]==P["actual_process"]["pid"]==O["process"]["pid"] and N["actual_process"]["argv"]==P["actual_process"]["argv"]==O["process"]["argv"],"one exact actual fixed child PID and argv")
need(N["source_manifest"]==W["source_manifest"]==O["source_manifest"]==pin(index_raw) and N["oracle_provenance"]==P["oracle_provenance"],"whole original same-process source and provenance")
need(N["collector_derivation"]==W["collector_derivation"] and N["collector_derivation"]["complete_original_collect_inverse"] and N["host_expected_numeric_values_computed"] is False and N["actual_PyTorch_reference_executed"] is True and N["native_executed"] is False,"actual observation with complete collector inverse")
need(parse(members["actual/process/runner.json"])==O["process"] and parse(members["actual/process/request-intent.json"])==O["request_intent"],"complete exact child receipt and request")
for channel in ("stdout","stderr"):
 need(pin(members["actual/process/runner."+channel])==dict(bytes=O["process"][channel+"_bytes"],sha256=O["process"][channel+"_sha256"]),"complete exact child streams")
need(O["process"]["exit_code"]==0 and O["process"]["stdout_EOF"] and O["process"]["stderr_EOF"] and members["actual/process/runner.stderr"]==b"","child successful with both EOF")
cases_raw=source["files"]["cases.json"]["text"].encode();cases=parse(cases_raw)
need(N["cases"]==len(N["rows"])==len(cases)==48 and N["status"]=="PASS" and N["failed"]==[] and N["case_source"]==W["case_source"]==pin(cases_raw),"all48 whole literal cases")
counts=dict(events=0,backwards=0,mutations=0,errors=0)
for i,(spec,row) in enumerate(zip(cases,N["rows"],strict=True)):
 need(spec["id"]==row["id"]==i and spec["operation"]=="div" and spec["operation_selector"]==4 and spec["scope"]==row["scope"]=="both_grad_same_shape","exact new input domain")
 need(row["input_sha256"]==hashlib.sha256(json.dumps(spec,sort_keys=True,separators=(",",":")).encode()).hexdigest(),"complete original input equality")
 need([e["action"] for e in row["results"]]==spec["actions"] and row["calls"]==len(spec["actions"]),"whole original action order")
 need(row["held_seeds_before"]==row["held_seeds_after"] and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False and row["actual_Torch_executed"] and not row["native_executed"],"unchanged real observations and seeds")
 for e in row["results"]:
  expected_error=e["action"] in ("backward_saved_error","backward_freed_error")
  need(e["status"]==("error" if expected_error else "success"),"every expected actual success or Saved error")
  if expected_error:
   need(e["exception_type"]=="RuntimeError" and e["before"]==e["after"],"genuine atomic-compatible Saved error")
   need(("modified by an inplace operation" if e["action"]=="backward_saved_error" else "backward through the graph a second time") in e["message"],"original error class and message")
 errors=sum(e["status"]=="error" for e in row["results"]);need(errors==spec["error_events"],"exact declared error count")
 need(row["actual_backward_calls"]==sum(x.startswith("backward_") for x in spec["actions"]) and row["actual_mutation_calls"]==sum(x.startswith("mutate_") for x in spec["actions"]),"exact original operator counts")
 counts["events"]+=row["calls"];counts["backwards"]+=row["actual_backward_calls"];counts["mutations"]+=row["actual_mutation_calls"];counts["errors"]+=errors
need(counts==dict(events=144,backwards=126,mutations=12,errors=12),"complete declared population")
custody_raw=Path(D["custody"]["path"]).read_bytes();need(pin(custody_raw)==D["custody"]["pin"],"whole archived original custody bytes");custody=parse(custody_raw)
need(custody["files"]==len(custody["whole_private_installation"])==17467 and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567 and custody["logical_bytes"]==1143467578,"complete original custody population")
for k in ("before","after"):need({n:O[k][n] for n in ("bytes","sha256")}==pin(custody_raw),"same new actual full custody")
copy=parse(D["copy_report"]);need(copy["status"]=="PASS_COMPLETE_DIV48_EXISTING_REFERENCE_COPY_ONLY" and copy["all_three_entire_custody_files_identical"] and copy["custody"]==pin(custody_raw),"all three new and canonical full custody bytes compared on original host")
terminals={}
for name in ("reference","copy"):
 t=tool(D[name+"_terminal"]);s=tool(D[name+"_streams"])
 need(t["state"]=="succeeded" and t["exit_code"]==0 and all(t[k] for k in ("output_complete","output_durable","terminal_publication_confirmed")) and not t["timed_out"] and not t["cancelled"],"durable exact successful job")
 need(t["job_id"]==s["job_id"],"same recorded job")
 for channel in ("stdout","stderr"):
  q=s[channel];b=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"] and q["next_offset"]==q["size"]==len(b)==t["log_bytes"][channel]["stored"]==t["log_bytes"][channel]["seen"] and b.decode()==q["text"],"every complete durable output byte")
  write(out/(name+"."+channel),b)
 need(s["stderr"]["size"]==0,"strict empty durable stderr");terminals[name]=dict(job=t["job_id"],exit_code=t["exit_code"],stdout_bytes=s["stdout"]["size"],stderr_bytes=0)
need(parse(bytes.fromhex(tool(D["copy_streams"])["stdout"]["bytes_hex"]))==copy,"whole data-only transport output")
integer_count=large_count=decimal_count=0;stack=[N]
while stack:
 v=stack.pop()
 if isinstance(v,dict):stack.extend(v.values())
 elif isinstance(v,list):stack.extend(v)
 elif type(v) is int:
  integer_count+=1;large_count+=abs(v)>2**53
 elif isinstance(v,decimal.Decimal):decimal_count+=1;need(v.is_finite(),"finite exact decimal")
report=dict(schema="heptatorch.div48.complete-reference-integer-lossless-readback.r154.v1",status="PASS_COMPLETE_ACTUAL48_FIXED215_REFERENCE_BYTES_AND_ORIGINAL_LIFETIMES",input=pin(raw),archives=archives,complete_metadata_files=len(members),complete_source_files=25,counts=counts,reference=pin(restored["numeric"]),same_actual_child_PID=O["process"]["pid"],actual_eleven_predicates=11,original_collector_inverse_preserved=True,integer_tokens=integer_count,integer_tokens_above_2pow53=large_count,decimal_tokens=decimal_count,all_numbers_parsed_losslessly=True,custody=pin(custody_raw),private_records=17467,official_member_records=12567,actual_before_after_and_canonical_whole_custody_equal=True,new_private_installation_rescan_performed_here=False,terminals=terminals,native_executed_here=False,Torch_executed_here=False,native48_qualified=False)
encoded=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();write(out/"report.json",encoded);need((root/"lossless-input.json").read_bytes()==raw,"all frozen input bytes unchanged")
print(json.dumps(dict(status=report["status"],counts=counts,integers=integer_count,large_integers=large_count,report=pin(encoded))),flush=True)
