#!/usr/bin/env python3
"""Read complete actual3125 native and pure reports and join all48 original records."""
import gzip, hashlib, json, os, shutil, stat, sys, time
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-current3125-original48-pure-v2")
NATIVE=Path("/tmp/HeptaTorch-current3125-original48-native-v1")
OUT=Path("/tmp/HeptaTorch-current3125-original48-complete-readback-v3")
SOURCE="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"
ELF="62dfee2efcd1be2e837b573221c3a92b04e13bac5db46e909bd7de4d6eaa7acb"
def need(value,message):
 if not value: raise ValueError(message)
def guard():
 free=shutil.disk_usage(OUT.parent).free
 mem=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
 need(free>=2*(1<<30) and mem>=2*(1<<30),"read-only capture reserves")
 return dict(disk_free=free,MemAvailable=mem)
def pin(path):
 a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"complete ordinary file")
 with path.open("rb") as f: sha=hashlib.file_digest(f,"sha256").hexdigest();need(f.read(1)==b"","whole file EOF")
 z=path.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
 return dict(bytes=z.st_size,sha256=sha,mode=stat.S_IMODE(z.st_mode))
def raw_read(path):
 before=pin(path);raw=path.read_bytes();need(pin(path)==before and len(raw)==before["bytes"] and hashlib.sha256(raw).hexdigest()==before["sha256"],"whole raw read")
 return raw,before
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def copy_raw(source,target):
 raw,ident=raw_read(source);target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb") as f:f.write(raw)
 os.chmod(target,ident["mode"]);need(pin(target)==ident,"retained original bytes and mode")
 return ident
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated read-only stage")
initial=guard();need(initial["MemAvailable"]>=6*(1<<30),"explicit complete JSON parse startup memory")
OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
save(OUT/"resource-start.json",dict(scope="read-only completed native report and case join; no numeric execution",initial=initial,startup_memory_bytes=6*(1<<30),running_memory_reserve_bytes=2*(1<<30),disk_reserve_bytes=2*(1<<30),compressed_report_cap_bytes=64*(1<<20),bounded_copy_chunk_bytes=1<<20))
report_path=ROOT/"execution/report.json";before=pin(report_path)
need(before["bytes"]<=512*(1<<20),"explicit completed report parse cap")
with report_path.open("r") as f:report=json.load(f);need(f.read(1)=="","full original JSON EOF")
need(pin(report_path)==before,"stable whole original native report")
need(report["schema"]=="heptatorch.current3125.complete-original-ad48.replay.v1" and report["status"]=="PASS_ALL48_NATIVE_AD_CASES_FULL_RAW_REPLAY","actual successful complete original pure replay")
need(report["cases"]==report["sessions"]==len(report["results"])==48 and report["failed_cases"]==0,"entire completed population")
need(report["source_sha256"]==SOURCE and report["native_sha256"]==ELF,"actual3125 full identity")
need(report["source_reference_and_cold_inputs_unchanged"] is True and report["all_frames_and_Owner_bytes_preserved"] is True and report["native_executed_here"] is False and report["Torch_executed_here"] is False,"all original final actual predicates")
native_report_identity=pin(NATIVE/"execution/report.json")
need(native_report_identity==dict(bytes=205531245,mode=384,sha256="8b7ae166eaf4d7e0ece1a3a7cc57dde3e47546c108bfd58a0dab0c13fbd16bfb"),"complete original native report remains unchanged")
guard()
need(native_report_identity["bytes"]<=512*(1<<20),"complete native JSON parse cap")
with (NATIVE/"execution/report.json").open("r") as f:
 native_report=json.load(f);need(f.read(1)=="","complete original native JSON EOF")
expected_native=dict(report)
expected_native.update(schema="heptatorch.current3125.complete-original-ad48.native.v1",
 status="PASS_ALL48_NATIVE_AD_CASES",mode="native",native_executed_here=True)
need(native_report==expected_native,"entire native and pure reports agree except four explicit actual-mode fields")
need(pin(NATIVE/"execution/report.json")==native_report_identity,"native complete JSON remained unchanged during parse")
need(report["mode"]=="replay" and report["actual_backward_calls"]==384 and report["genuine_Saved_errors"]==96
 and report["actual_graph_constructions"]==288 and report["actual_inplace_calls"]==96,
 "all original successful full48 numerical event counts")
del native_report,expected_native
rows=[];failures=[];copied={}
for i,expected in enumerate(report["results"]):
 guard();path=ROOT/"execution"/("result-%02d.json"%i);raw,ident=raw_read(path)
 current=json.loads(raw);need(current==expected,"whole original result joined without projection")
 native_raw,native_identity=raw_read(NATIVE/"execution"/("result-%02d.json"%i))
 need(json.loads(native_raw)==current,"every complete original native and pure record is equal without projection")
 need(native_raw==raw,"original deterministic full native and pure JSON bytes are equal")
 result=current["result"];transport=current["transport"]
 need(result["status"] in ("PASS_COMPLETE_ORIGINAL_AD48_CASE","FAIL_COMPLETE_AD48_CASE_RETAINED"),"one original actual case outcome")
 row=dict(index=i,id=result["id"],status=result["status"],identity=ident,transport=transport,native_identity=native_identity,complete_native_pure_bytes_equal=True)
 rows.append(row)
 if result["status"]=="FAIL_COMPLETE_AD48_CASE_RETAINED":
  target=OUT/"failures"/path.name;copied[str(target.relative_to(OUT))]=copy_raw(path,target);failures.append(dict(index=i,original_record=current))
need(len({r["id"] for r in rows})==48 and len(failures)==0,"all distinct actual recipes and retained failures")
need(sum(r["transport"]["frames"] for r in rows)==report["frames"]==41988 and sum(r["transport"]["owner_reads"] for r in rows)==report["owner_reads"]==109872,"all actual native transport totals")
need(sum(r["transport"]["mapping_reads"] for r in rows)==report["mapping_reads"],"all actual mapping reads joined")
phase_records={}
for label,group,expected_status,expected_identity in (
 ("native",NATIVE,"PASS_ALL48_NATIVE_AD_CASES",native_report_identity),
 ("pure",ROOT,"PASS_ALL48_NATIVE_AD_CASES_FULL_RAW_REPLAY",before)):
 guard()
 raw,outer_identity=raw_read(group/"report.json");outer=json.loads(raw)
 process_raw,process_identity=raw_read(group/"control/runner.json");whole_process=json.loads(process_raw)
 resource_raw,resource_identity=raw_read(group/"control/resource-report.json");resource=json.loads(resource_raw)
 input_before,input_before_identity=raw_read(group/"inputs-before.json")
 input_after,input_after_identity=raw_read(group/"inputs-after.json")
 need(input_before==input_after,"entire original outer before and after source census")
 need(outer["schema"]=="heptatorch.current3125.original48-full-gate-attempt.v1"
  and outer["mode"]==("native" if label=="native" else "replay") and outer["status"]==expected_status
  and outer["all_inputs_unchanged"] is True and outer["process"]==whole_process,
  "complete original outer report joined with original process")
 need(outer["report"]=={k:expected_identity[k] for k in ("bytes","sha256")},"actual full execution report identity")
 need(whole_process["exit_code"]==0 and whole_process["stdout_EOF"] is True and whole_process["stderr_EOF"] is True
  and whole_process["stderr_bytes"]==0 and not whole_process.get("forced_cleanup")
  and not whole_process.get("timed_out") and not whole_process.get("cleanup_errors")
  and not whole_process.get("running_descendants_after_cleanup") and not whole_process.get("execution_error")
  and not whole_process.get("resource_violation"),"both entire original processes successful and clean")
 for stream in ("stdout","stderr"):
  stream_identity=pin(group/"control"/("runner."+stream))
  need(stream_identity["bytes"]==whole_process[stream+"_bytes"] and stream_identity["sha256"]==whole_process[stream+"_sha256"],
   "both full original process streams")
 need(resource["actual_process_resource_violation"] is None and resource["final_resource_violation"] is None,
  "both original resource observations no violation")
 need(resource["profile"]==dict(schema="heptatorch.current3125.original48-full-resource.v1",
  startup_disk_bytes=3*(1<<30),startup_memory_bytes=3*(1<<30),disk_reserve_bytes=2*(1<<30),
  memory_reserve_bytes=2*(1<<30),group_output_cap_bytes=1536*(1<<20),stop_before_group_bytes=1408*(1<<20),
  sample_interval_seconds=2,timeout_seconds=3600,
  original_native_numeric_Owner_Saved_reference_and_rollback_predicates_unchanged=True),
  "all original exact numeric/resource limits remain unchanged")
 phase_records[label]=dict(outer=outer,outer_identity=outer_identity,process_identity=process_identity,
  resource=resource,resource_identity=resource_identity,inputs_before=input_before_identity,inputs_after=input_after_identity)
 if label=="native":
  for item in ("report.json","resource-start.json","argv.json","inputs-before.json","inputs-after.json","control/runner.json",
   "control/resource-report.json","control/runner.stdout","control/runner.stderr"):
   copied["original-native-group/"+item]=copy_raw(group/item,OUT/"original-native-group"/item)
for item in ("report.json","resource-start.json","argv.json","inputs-before.json","inputs-after.json","control/runner.json","control/resource-report.json","control/runner.stdout","control/runner.stderr"):
 source=ROOT/item;copied["original-group/"+item]=copy_raw(source,OUT/"original-group"/item)
process=json.loads((OUT/"original-group/control/runner.json").read_bytes())
need(process["exit_code"]==0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True and process["stderr_bytes"]==0 and not process.get("forced_cleanup") and not process.get("timed_out") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"original complete child success without cleanup or missing stream")
for stream in ("stdout","stderr"):
 p=OUT/"original-group/control"/("runner."+stream);ident=pin(p)
 need(ident["bytes"]==process[stream+"_bytes"] and ident["sha256"]==process[stream+"_sha256"],"complete original process bytes")
cold_before=pin(ROOT/"execution/complete-cold-before.json");cold_after=pin(ROOT/"execution/complete-cold-after.json")
need(cold_before==cold_after,"entire original before-after cold proof byte identical")
need(cold_before==pin(NATIVE/"execution/complete-cold-before.json")==pin(NATIVE/"execution/complete-cold-after.json"),"all four full native/pure before-after original cold proofs identical")
need(pin(NATIVE/"execution/report.json")==native_report_identity,"whole native report unchanged through independent pure join")
compressed=OUT/"complete-original-pure-report.json.gz"
with report_path.open("rb") as source,compressed.open("xb") as target:
 with gzip.GzipFile(fileobj=target,mode="wb",filename="",mtime=0,compresslevel=9) as archive:
  while True:
   chunk=source.read(1<<20)
   if not chunk:break
   guard();archive.write(chunk);need(target.tell()<=64*(1<<20),"explicit read-only compressed cap")
need(pin(report_path)==before,"original report unchanged through compression")
h=hashlib.sha256();count=0
with gzip.open(compressed,"rb") as f:
 while True:
  chunk=f.read(1<<20)
  if not chunk:break
  guard();count+=len(chunk);h.update(chunk)
need(count==before["bytes"] and h.hexdigest()==before["sha256"],"complete gzip original bytes with CRC and EOF")
value=dict(schema="heptatorch.current3125.ad48.complete-native-pure-readback.v1",status="PASS_COMPLETE_ORIGINAL48_NATIVE_AND_PURE_READBACK",original_status=report["status"],cases=48,passed_cases=48,failed_cases=0,rows=rows,complete_failed_records=failures,original_top_counts={k:report[k] for k in ("frames","owner_reads","mapping_reads","actual_backward_calls","genuine_Saved_errors","actual_graph_constructions","actual_inplace_calls")},original_pure_report=before,original_native_report=native_report_identity,original_report_gzip=pin(compressed),whole_report_gzip_crc_EOF_verified=True,entire48_original_records_joined=True,entire_native_and_pure_reports_joined_without_projection=True,original_complete_phase_records=phase_records,all48_native_pure_complete_bytes_equal=True,all_four_complete_cold_proofs_equal=True,complete_cold_before=cold_before,complete_cold_after=cold_after,original_group_files=copied,native_or_Torch_executed_here=False,no_numerical_qualification_granted=True,full_raw_owner_corpus_independently_transferred=False,elapsed_seconds=time.monotonic()-started,final_resource=guard())
save(OUT/"report.json",value)
print(json.dumps(dict(status=value["status"],failed_cases=[dict(index=x["index"],id=x["original_record"]["result"]["id"],error=x["original_record"]["result"]["error"]) for x in failures],report=pin(OUT/"report.json"),gzip=pin(compressed))),flush=True)
