#!/usr/bin/env python3
"""Execute the exact repaired stdout helper and all30 controls on complete captured files."""
import argparse,hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
SOURCE={"bytes":57856,"sha256":"26137f11704b62aa675550cb8ac34f3bd842cd7cc7cc578df1a53b05ff8160f9"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("reader","fixture-root","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert not a.output.exists();a.output.mkdir();resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("120second exact stdout helper diagnostic")));signal.alarm(120)
 start=time.monotonic();error=None;result={};own=pin(Path(__file__).read_bytes());body=a.reader.read_bytes();assert pin(body)==SOURCE
 try:
  assert os.getpriority(os.PRIO_PROCESS,0)==19
  A=types.ModuleType("_exact_repaired_scalar_stdout_auditor");A.__file__=str(a.reader);exec(compile(body,str(a.reader),"exec"),A.__dict__)
  result=A.runtime_stdout_controls(a.fixture_root,a.fixture_root/"formal-readback",a.output)
  assert result["actual_refusals"]==30 and result["complete_fixture_files"]==110 and result["native_executed"]is False
  assert pin(a.reader.read_bytes())==SOURCE and pin(Path(__file__).read_bytes())==own
 except BaseException:error=traceback.format_exc()
 report={"schema":"heptatorch.scalar-audit.actual-local-complete-stdout-controls.v1","status":"FAIL"if error else"PASS_ALL30_COMPLETE_ACTUAL_HELPER_CONTROLS_ONLY","error":error,"result":result,"actual_controller":own,"actual_reader":SOURCE,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"local_RLIMIT_AS_bytes":268435456,"nice":os.getpriority(os.PRIO_PROCESS,0),"aggregate_resource_qualification":False,"native_executed":False,"Torch_executed":False,"formal_audit_reexecuted":False,"runtime_qualified":False,"production_registry_changed":False}
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(a.output/"REPORT.json").write_bytes(b);assert(a.output/"REPORT.json").read_bytes()==b;signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=="__main__":raise SystemExit(main())
