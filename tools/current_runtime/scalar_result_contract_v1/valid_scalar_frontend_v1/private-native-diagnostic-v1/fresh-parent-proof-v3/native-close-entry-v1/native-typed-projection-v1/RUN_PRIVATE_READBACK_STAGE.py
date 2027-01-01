#!/usr/bin/env python3
"""Exact1500/1800/4GiB systemd stage launcher; create-only, no automatic rerun."""
import argparse,hashlib,importlib.util,json,os,signal,subprocess,sys,time,traceback,uuid
from pathlib import Path
COMMON_PIN={"bytes":17951,"sha256":"28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4"}
BUILD_PIN={"bytes":20806,"sha256":"08a06cda727f26f8cc7ce7a61aa3c0dd2e863699fa182f77f039f31941e7f877"}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("root","parent-actual","diagnostic-model","diagnostic-process","native-stage","official","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument('--parent-proof-profile',choices=('fresh-pair-proof-v3','live-ci-pair-v1'),default='fresh-pair-proof-v3')
 a=ap.parse_args();root=a.root.absolute();common=root/"COMMON.py";raw=common.read_bytes()
 if len(raw)!=COMMON_PIN["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON_PIN["sha256"]:raise AssertionError("whole launcher common")
 spec=importlib.util.spec_from_file_location("private_stage_common",common);C=importlib.util.module_from_spec(spec);exec(compile(raw,str(common),"exec"),C.__dict__)
 C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated launcher interpreter")
 C.need(not a.output.exists(),"fresh create-only stage output; never duplicate an unknown prior launch");a.output.mkdir(parents=True)
 build=root/"READ_PRIVATE_DIAGNOSTIC_MACHINE.py";C.read(build,BUILD_PIN);self_before=C.read(Path(__file__));python=Path(sys.executable).resolve(strict=True);python_before=C.read(python)
 unit="hepta-private-typemeta-readback-"+uuid.uuid4().hex
 child=[str(python),"-I","-S","-B",str(build)]
 for name in("root","parent_actual","diagnostic_model","diagnostic_process","native_stage","official"):child.extend(["--"+name.replace("_","-"),str(getattr(a,name).absolute())])
 child.extend(["--parent-proof-profile",a.parent_proof_profile,"--output",str((a.output/"readback").absolute())])
 properties=["MemoryMax=4294967296","MemoryAccounting=yes","RuntimeMaxSec=1800s","TimeoutStopSec=5s","KillMode=control-group","LimitCPU=infinity","Nice=19","User="+str(os.getuid()),"Group="+str(os.getgid()),"WorkingDirectory="+str(root)]
 argv=["sudo","--non-interactive","systemd-run","--unit="+unit,"--service-type=exec","--wait","--pipe","--collect"]
 for item in properties:argv.append("--property="+item)
 argv.extend(["--",*child])
 request=dict(schema="heptatorch.private-typemeta.create-only-readback-launch.v1",unit=unit,argv=argv,worker_argv=child,systemd_properties=properties,outer_seconds=1800,worker_seconds=1500,memory_max_bytes=4294967296,nice=19,python_executable=dict(path=str(python),**C.pin(python_before)),launcher=C.pin(self_before),worker=BUILD_PIN,source_root=str(root),no_native_application_execution=True)
 C.emit(a.output/"LAUNCH_REQUEST.json",request);started=time.monotonic();p=None;stdout=b"";stderr=b"";timed=False;failure=None;stdout_EOF=False;stderr_EOF=False;cleanups=[]
 try:
  p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,env={"PATH":"/usr/sbin:/usr/bin:/sbin:/bin","LC_ALL":"C"},start_new_session=True)
  try:stdout,stderr=p.communicate(timeout=1800);stdout_EOF=stderr_EOF=True
  except subprocess.TimeoutExpired:
   timed=True
   for verb in("kill","stop"):
    command=["sudo","--non-interactive","systemctl",verb]
    if verb=="kill":command+=["--kill-who=all","--signal=SIGKILL"]
    command+=[unit]
    try:
     r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,env={"PATH":"/usr/sbin:/usr/bin:/sbin:/bin","LC_ALL":"C"});record=dict(command=command,returncode=r.returncode,stdout_hex=r.stdout.hex(),stderr_hex=r.stderr.hex(),stdout_EOF=True,stderr_EOF=True)
    except BaseException as e:record=dict(command=command,error=repr(e))
    cleanups.append(record)
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   stdout,stderr=p.communicate(timeout=10);stdout_EOF=stderr_EOF=True
 except BaseException as e:
  failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if p is not None:
   for verb in("kill","stop"):
    command=["sudo","--non-interactive","systemctl",verb]
    if verb=="kill":command+=["--kill-who=all","--signal=SIGKILL"]
    command+=[unit]
    try:
     q=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,env={"PATH":"/usr/sbin:/usr/bin:/sbin:/bin","LC_ALL":"C"});cleanups.append(dict(command=command,returncode=q.returncode,stdout_hex=q.stdout.hex(),stderr_hex=q.stderr.hex(),stdout_EOF=True,stderr_EOF=True))
    except BaseException as more:cleanups.append(dict(command=command,error=repr(more)))
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:stdout,stderr=p.communicate(timeout=10);stdout_EOF=stderr_EOF=True
   except BaseException as more:
    stdout=getattr(more,"output",None)or stdout;stderr=getattr(more,"stderr",None)or stderr;failure["cleanup_error"]=repr(more)
 C.put(a.output/"launcher.stdout",stdout);C.put(a.output/"launcher.stderr",stderr)
 try:os.killpg(p.pid,0);gone=False
 except ProcessLookupError:gone=True
 except (AttributeError,TypeError):gone=p is None
 inner=None
 if(a.output/"readback/REPORT.json").exists():inner=C.parse(C.read(a.output/"readback/REPORT.json"))
 unchanged=C.read(python)==python_before and C.read(Path(__file__))==self_before
 passed=failure is None and not timed and p is not None and p.returncode==0 and stdout_EOF and stderr_EOF and gone and unchanged and inner is not None and inner["status"]=="PASS_COMPLETE_PRIVATE28_MACHINE_STACK_AND_ORIGINAL_STARTUP"
 report=dict(schema="heptatorch.private-typemeta.actual-readback-bounded-stage.v1",status="PASS_PRIVATE_READBACK_STAGE_ONLY"if passed else"FAIL_PRIVATE_READBACK_STAGE",actual_executed_controller=C.pin(self_before),launch_request=C.pin(C.read(a.output/"LAUNCH_REQUEST.json")),unit=unit,pid=None if p is None else p.pid,returncode=None if p is None else p.poll(),elapsed_seconds=time.monotonic()-started,timed_out=timed,stdout_EOF=stdout_EOF,stderr_EOF=stderr_EOF,process_reaped=p is not None and p.poll()is not None,process_group_gone=gone,stdout=C.pin(stdout),stderr=C.pin(stderr),cleanup_records=cleanups,failure=failure,all_launcher_inputs_unchanged=unchanged,worker_report=None if inner is None else C.pin(C.read(a.output/"readback/REPORT.json")),outer_seconds=1800,worker_seconds=1500,aggregate_memory_bytes=4294967296,nice=19,application_executed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False)
 C.emit(a.output/"REPORT.json",report);print(json.dumps(report,sort_keys=True),flush=True);return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())
