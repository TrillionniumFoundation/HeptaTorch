#!/usr/bin/env python3
"""Supervise the full textual ancestry replay using the unchanged original process controller."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source",type=Path,required=True)
 ap.add_argument("--expected-source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True)
 args=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 C=load(HERE/"check.py","retain800_inverse_source_gate");lock=C.check_package(args.expected_source_lock_sha256)
 p=HERE/"basis-process.py";assert C.pin(p.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 P=load(p,"retain800_inverse_original_process")
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(HERE/"check.py"),"--source",str(args.source.absolute()),
       "--expected-source-lock-sha256",args.expected_source_lock_sha256,"--output",str(out/"inverse")]
 C.save(control/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=1200,source_lock=lock))
 terminal=P.execute(argv,control,1200,cwd=out);C.save(control/"terminal.json",terminal)
 clean=terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and not terminal["stderr_bytes"]
 clean=clean and not any(terminal.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 path=out/"inverse/report.json";result=json.loads(path.read_bytes())if path.exists()else None
 passed=clean and result is not None and result["status"]=="PASS_COMPLETE_RETAINED3632_TO3836_TO3700_TO3395_TO800_SOURCE_INVERSE_ONLY"
 report=dict(status="PASS_SUPERVISED_RETAIN800_SOURCE_INVERSE_ONLY"if passed else"FAIL_SUPERVISED_RETAIN800_SOURCE_INVERSE",
  terminal=terminal,source_lock=lock,complete_inverse_report=C.pin(path.read_bytes())if result else None,
  native_executed=False,Torch_executed=False,original35_qualified=False)
 C.save(out/"report.json",report);assert C.check_package(args.expected_source_lock_sha256)==lock
 print(json.dumps(report,sort_keys=True));return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())
