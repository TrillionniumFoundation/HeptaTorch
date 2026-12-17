#!/usr/bin/env python3
"""Read the completed full AD48 v2 attempt without invoking its native executable."""
import gzip, hashlib, json, os, shutil, stat, sys, time
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-typed2990-original48-observer-v2-native-v1")
OUT=Path("/tmp/HeptaTorch-typed2990-original48-observer-v2-native-readback-v1")
SOURCE="48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462"
ELF="b46dbb662dd15713b10dae593a158b4325db28ab90a7dc7f8fe77b23b49eeb5d"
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
need(report["schema"]=="heptatorch.typed2990.complete-original-ad48.native.v1" and report["status"]=="FAIL_COMPLETE_AD48_CASES_RETAINED","retained real failed attempt, never reclassify")
need(report["cases"]==report["sessions"]==len(report["results"])==48 and report["failed_cases"]==3,"entire completed population")
need(report["source_sha256"]==SOURCE and report["native_sha256"]==ELF,"actual2990 full identity")
need(report["source_reference_and_cold_inputs_unchanged"] is True and report["all_frames_and_Owner_bytes_preserved"] is True and report["native_executed_here"] is True and report["Torch_executed_here"] is False,"all original final actual predicates")
rows=[];failures=[];copied={}
for i,expected in enumerate(report["results"]):
 guard();path=ROOT/"execution"/("result-%02d.json"%i);raw,ident=raw_read(path)
 current=json.loads(raw);need(current==expected,"whole original result joined without projection")
 result=current["result"];transport=current["transport"]
 need(result["status"] in ("PASS_COMPLETE_ORIGINAL_AD48_CASE","FAIL_COMPLETE_AD48_CASE_RETAINED"),"one original actual case outcome")
 row=dict(index=i,id=result["id"],status=result["status"],identity=ident,transport=transport)
 rows.append(row)
 if result["status"]=="FAIL_COMPLETE_AD48_CASE_RETAINED":
  target=OUT/"failures"/path.name;copied[str(target.relative_to(OUT))]=copy_raw(path,target);failures.append(dict(index=i,original_record=current))
need(len({r["id"] for r in rows})==48 and len(failures)==3,"all distinct actual recipes and retained failures")
need(sum(r["transport"]["frames"] for r in rows)==report["frames"]==39378 and sum(r["transport"]["owner_reads"] for r in rows)==report["owner_reads"]==103008,"all actual native transport totals")
for item in ("report.json","resource-start.json","argv.json","inputs-before.json","control/runner.json","control/resource-report.json","control/runner.stdout","control/runner.stderr"):
 source=ROOT/item;copied["original-group/"+item]=copy_raw(source,OUT/"original-group"/item)
process=json.loads((OUT/"original-group/control/runner.json").read_bytes())
need(process["exit_code"]==1 and process["stdout_EOF"] is True and process["stderr_EOF"] is True and process["stderr_bytes"]==0 and not process.get("forced_cleanup") and not process.get("timed_out") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"original complete child fail without cleanup or missing stream")
for stream in ("stdout","stderr"):
 p=OUT/"original-group/control"/("runner."+stream);ident=pin(p)
 need(ident["bytes"]==process[stream+"_bytes"] and ident["sha256"]==process[stream+"_sha256"],"complete original process bytes")
cold_before=pin(ROOT/"execution/complete-cold-before.json");cold_after=pin(ROOT/"execution/complete-cold-after.json")
need(cold_before==cold_after,"entire original before-after cold proof byte identical")
compressed=OUT/"complete-original-native-report.json.gz"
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
value=dict(schema="heptatorch.ad48.observer-v2.complete-failed-native-readback.v1",status="PASS_COMPLETE_RETAINED_FAILURE_READBACK_NOT_NUMERICAL_PASS",original_status=report["status"],cases=48,passed_cases=45,failed_cases=3,rows=rows,complete_failed_records=failures,original_top_counts={k:report[k] for k in ("frames","owner_reads","mapping_reads","actual_backward_calls","genuine_Saved_errors","actual_graph_constructions","actual_inplace_calls")},original_native_report=before,original_report_gzip=pin(compressed),whole_report_gzip_crc_EOF_verified=True,entire48_original_records_joined=True,complete_cold_before=cold_before,complete_cold_after=cold_after,original_group_files=copied,native_or_Torch_executed_here=False,no_numerical_qualification_granted=True,full_raw_owner_corpus_independently_transferred=False,elapsed_seconds=time.monotonic()-started,final_resource=guard())
save(OUT/"report.json",value)
print(json.dumps(dict(status=value["status"],failed_cases=[dict(index=x["index"],id=x["original_record"]["result"]["id"],error=x["original_record"]["result"]["error"]) for x in failures],report=pin(OUT/"report.json"),gzip=pin(compressed))),flush=True)
