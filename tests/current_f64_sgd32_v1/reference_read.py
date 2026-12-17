#!/usr/bin/env python3
"""Read the unchanged119 captured reference files; no Torch or native execution."""
import argparse,hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GIB=1<<30
MIB=1<<20
def need(value,message):
 if not value: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path); a=path.lstat(); need(path.is_file() and not path.is_symlink(),"complete regular source")
 raw=path.read_bytes(); z=path.lstat()
 need(a.st_size==len(raw) and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete source")
 return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
 report=dict(status="FAIL_PRESERVED_REFERENCE_READ",native_executed=False,Torch_executed=False,scope="Original119 complete captured reference custody only; no current physical Torch installation qualification")
 start=time.monotonic()
 try:
  need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,"isolated full reader")
  lock_raw=read(HERE/"reference-source-lock.json");lock=json.loads(lock_raw)
  before={name:read(ROOT/name) for name in lock["files"]}
  need(all(pin(before[name])==row["pin"] for name,row in lock["files"].items()),"all original reference and supervisor source bytes")
  own=read(__file__)
  reader=ROOT/"tests/common3128_f32_fixed32_r60_v1/reference/fixed32-reader.py"
  resource=load(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","sgd32_original_resource")
  limits=dict(schema="heptatorch.sgd32.reference119.read-only-resource.v1",startup_disk_bytes=3*GIB,disk_reserve_bytes=2*GIB,startup_memory_bytes=3*GIB,memory_reserve_bytes=2*GIB,group_output_cap_bytes=64*MIB,stop_before_group_bytes=56*MIB,sample_interval_seconds=2,timeout_seconds=600,original_numeric_or_reference_predicates_modified=False)
  initial=resource.observation(a.output,a.output);save(a.output/"resource-intent.json",dict(profile=limits,initial=initial))
  need(resource.violation(initial,limits,startup=True) is None,"original read-only startup reserves")
  argv=["/usr/bin/python3","-I","-S","-B",str(reader),"--package","/data/heptatorch-f64-sgd32-fixed-reference-r60-complete-v1/package","--restored","/data/heptatorch-f64-sgd32-fixed-reference-r60-complete-v1/restored","--historical","/data/heptatorch-f64-sgd32-strict-reference-r60-v1/historical32.json","--output",str(a.output/"reference")]
  save(a.output/"request-intent.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=600,limits=limits))
  process=resource.execute(argv,a.output/"process",600,ROOT,a.output,limits)
  need(process["argv"]==argv and process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0 and not process["forced_cleanup"] and not process.get("timed_out") and not process.get("resource_violation") and not process.get("error") and not process.get("execution_error") and not process.get("cleanup_errors") and not process.get("terminated_process_groups") and not process.get("running_descendants_after_cleanup"),"complete original reference reader process")
  rr=read(a.output/"process/resource-report.json");resource_report=json.loads(rr);need(resource_report["final_resource_violation"] is None and resource_report["actual_process_resource_violation"] is None,"complete runtime resource checks")
  raw=read(a.output/"reference/report.json");q=json.loads(raw)
  need(q["status"]=="PASS_FIXED32_ORIGINAL11_FULL_CUSTODY_AND_HISTORICAL_ALL_FIELDS" and q["error"] is None and q["cases"]==32 and q["complete_reference_originals"]==119 and q["snapshots"]==804 and q["fields"]==11256 and not q["differences"] and q["audit"]==dict(process_attempts=0,Torch_imports=0,original_path_reads=0),"all original119,32 and11 predicates")
  need(q["native_reference"]==dict(bytes=613362,sha256="97b3b89c3149ae302967596be17cd80462c303f9d0d56c06d4a943e982865033"),"same complete immutable actual reference")
  need(all(read(ROOT/name)==body for name,body in before.items()) and read(__file__)==own and read(HERE/"reference-source-lock.json")==lock_raw,"all source bytes unchanged")
  report.update(status="PASS_COMPLETE_ORIGINAL119_REFERENCE_READ_ONLY",original_report=q,original_report_file=pin(raw),process=process,resources=resource_report,source_inputs={name:pin(body) for name,body in before.items()},source=pin(own),source_lock=pin(lock_raw),all_source_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 report["elapsed_seconds"]=time.monotonic()-start
 save(a.output/"report.json",report)
 print(json.dumps(dict(status=report["status"],error=report.get("error"),report=pin(read(a.output/"report.json")))),flush=True)
 return int(report["status"]!="PASS_COMPLETE_ORIGINAL119_REFERENCE_READ_ONLY")
if __name__=="__main__": raise SystemExit(main())
