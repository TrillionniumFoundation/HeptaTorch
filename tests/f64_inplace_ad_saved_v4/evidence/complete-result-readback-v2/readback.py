#!/usr/bin/env python3
"""Read every immutable105 result and the complete failed-v4 source/cold report; no native."""
import gzip,hashlib,json,os,resource,time
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-f64-saved105-native-v4")
OUT=Path("/tmp/HeptaTorch-f64-saved105-v4-complete-result-readback-v2")
def need(x,m):
 if not x:raise ValueError(m)
def raw(p):
 a=p.stat();b=p.read_bytes();c=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),"unchanged complete result input")
 return b
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,o):
 with p.open("xb") as f:f.write((json.dumps(o,sort_keys=True,indent=2)+chr(10)).encode())
started=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
source=ROOT/"execution/report.json";original=raw(source);report=json.loads(original)
need(report["cases"]==report["sessions"]==105 and len(report["results"])==105,"complete actual105 population")
need(report["status"]=="FAIL_105_NATIVE_F64_SAVED_CASES_RETAINED" and report["failed_cases"]==1,"original native FAIL status preserved")
ledger=[];failures=[];frames=owners=0
for i,row in enumerate(report["results"]):
 path=ROOT/"execution"/("result-%03d.json"%i);b=raw(path)
 need(json.loads(b)==row,"every complete actual case result equals complete report")
 result=row["result"];stream=row["transport"];frames+=stream["frames"];owners+=stream["owner_reads"]
 ledger.append(dict(index=i,id=result["id"],status=result["status"],actual_path=str(path),complete_file=pin(b),transport=stream))
 if result["status"].startswith("FAIL"):failures.append(dict(index=i,complete_actual_result=row,actual_path=str(path),complete_file=pin(b)))
need(len(failures)==1 and failures[0]["index"]==56 and frames==report["frames"]==21952 and owners==report["owner_reads"]==60296,"complete failure/frame/Owner census")
need(report["source_reference_and_cold_inputs_unchanged"] is True and report["all_frames_and_Owner_bytes_preserved"] is True,"original full gate conclusions retained")
before=raw(ROOT/"execution/complete-cold-before.json");after=raw(ROOT/"execution/complete-cold-after.json")
need(before==after,"entire fourteen-cold before/after bytes")
bound=json.loads(before)
need(bound["total_actual_cold_builds"]==14 and bound["source_sha256"]==report["source_sha256"] and bound["native_sha256"]==report["native_sha256"],"exact actual2812 native identity")
source_rows={}
for name,p in report["source_files"].items():
 current=Path(p["actual_source_path"]);captured=ROOT/"execution/producer"/name
 expected={k:p[k] for k in ("bytes","sha256")}
 need(pin(raw(current))==pin(raw(captured))==expected,"every full original captured/current producer")
 source_rows[str(current)]=expected
process=json.loads(raw(ROOT/"control/runner.json"))
need(process["exit_code"]==1 and process["stdout_EOF"] is True and process["stderr_EOF"] is True and not process.get("resource_violation") and not process.get("timed_out") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"genuine all-case numerical failure, complete exactPID process, no resource or cleanup failure")
with (OUT/"complete-native-report.json.gz").open("xb") as f:
 with gzip.GzipFile(fileobj=f,mode="wb",compresslevel=6,mtime=0) as z:z.write(original)
need(gzip.decompress(raw(OUT/"complete-native-report.json.gz"))==original,"complete original large report gzip inverse")
result=dict(schema="heptatorch.f64-saved105.v4.complete-result-readback.v2",status="PASS_COMPLETE_READBACK_OF_RETAINED_NATIVE_FAILURE",
 native_status=report["status"],source_sha256=report["source_sha256"],native_sha256=report["native_sha256"],cases=105,passed_cases=104,failed_cases=1,
 frames=frames,owner_reads=owners,actual_report=dict(path=str(source),**pin(original)),
 complete_report_gzip=dict(path=str(OUT/"complete-native-report.json.gz"),**pin(raw(OUT/"complete-native-report.json.gz"))),
 complete_case_census=ledger,complete_failures=failures,complete_cold_before=pin(before),complete_cold_after=pin(after),
 complete_cold_before_after_equal=True,complete_captured_current_sources=source_rows,complete_exactPID_process=process,
 expected_singleton_fix_not_yet_applied=True,full105_pass=False,native_reexecuted=False,Torch_executed=False,
 every_Owner_payload_replayed_here=False,elapsed_seconds=time.monotonic()-started,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
save(OUT/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","cases","passed_cases","failed_cases","frames","owner_reads","actual_report","complete_report_gzip","elapsed_seconds","peak_rss_bytes")},sort_keys=True),flush=True)
