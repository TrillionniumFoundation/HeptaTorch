import ast,contextlib,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-add2281-entry-allocation-original92-v2")
ROOT.mkdir(exist_ok=False);os.umask(0o077)
(ROOT/"coordinator.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(ROOT/"payload.json").write_bytes(payload);data=json.loads(payload)
source=data["source"].encode();ast.parse(source)
prior=Path("/data/heptatorch-1b03-add2281-entry-allocation-probe-v1")
old=(prior/"resource.py").read_bytes()
assert hashlib.sha256(old).hexdigest()=="2f58af359669899128e0db260031758afb432abfca50eec12dc370da601a2b12"
assert hashlib.sha256((prior/"report.json").read_bytes()).hexdigest()=="6bbe2eed3f8d3fe5aed78eba0a1fec5494ed1617ddbdcbce494961c72f08b463"
der=data["derivation"];inverse=source
for change in reversed(der["changes"]):
 before,after=change["before"].encode(),change["after"].encode()
 assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
assert inverse==old and der["original_sha256"]==hashlib.sha256(old).hexdigest()
authority=data["probe_authority"];s=json.loads(authority["status"]);streams=json.loads(authority["streams"])
assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and not streams["stderr"]["text"]
(ROOT/"preceding-probe-source.py").write_bytes(old)
(ROOT/"preceding-probe-report.json").write_bytes((prior/"report.json").read_bytes())
(ROOT/"source-derivation.json").write_text(json.dumps(der,sort_keys=True,indent=2)+"\n")
(ROOT/"probe-authority.json").write_text(json.dumps(authority,sort_keys=True,indent=2)+"\n")
(ROOT/"resource.py").write_bytes(source)
supervisor=Path("/home/qian-qi/heptatorch-1b03-join414-current2019-src-v2/repository/tests/current_runtime_process.py").read_bytes()
assert hashlib.sha256(supervisor).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
(ROOT/"original-process.py").write_bytes(supervisor)
spec=importlib.util.spec_from_file_location("allocation_original_supervisor",ROOT/"original-process.py")
process=importlib.util.module_from_spec(spec);exec(compile(supervisor,str(ROOT/"original-process.py"),"exec"),process.__dict__)
report=dict(status="RUNNING",scope="original92",new_source_bytes=len(source),new_source_sha256=hashlib.sha256(source).hexdigest(),phases=[],
 original_native92_budget_seconds=3600,new_each_phase_budget_seconds=3600,budgets_increased=False,
 numerical_qualification_transferred=False,all92_entry_allocation_qualification_claimed=False,deep_internal_allocation_qualification_claimed=False,full_pytorch_rewrite_complete=False)
def dump(): (ROOT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
try:
 args=["--scope","original92","--producer","/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/producer",
 "--baseline-report","/home/qian-qi/heptatorch-1b03-cross-add2281-qualification92-v1/report.json",
 "--binary","/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native/heptatorch",
 "--build-report","/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native/build.json",
 "--reference","/home/qian-qi/heptatorch-1b03-cross-add224-reference92-v1",
 "--original-package","/data/heptatorch-1b03-owned-sgd2191-v1/source/tests/typed_view_vjp_common_v1",
 "--output",str(ROOT/"record")]
 dump()
 for phase in ("native","replay"):
  d=ROOT/"processes"/phase;d.mkdir(parents=True)
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   r=process.execute([sys.executable,"-I","-S","-B",str(ROOT/"resource.py"),"--mode",phase,*args],d,3600,cwd=ROOT,mirror_stderr=False)
  report["phases"].append(r);dump()
  for channel in("stdout","stderr"):
   b=(d/("runner."+channel)).read_bytes();assert len(b)==r[channel+"_bytes"]and hashlib.sha256(b).hexdigest()==r[channel+"_sha256"]
  assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and not r.get("timed_out")and not r.get("execution_error")and not r["forced_cleanup"]and not r["cleanup_errors"]and not r["running_descendants_after_cleanup"]
  print(json.dumps(dict(phase=phase,status="PASS_COMPLETE_PROCESS",stdout_bytes=r["stdout_bytes"],stderr_bytes=r["stderr_bytes"])),flush=True)
 n=json.loads((ROOT/"record/native.json").read_bytes());q=json.loads((ROOT/"record/replay.json").read_bytes())
 assert n["status"]=="PASS_NATIVE_REAL_ALLOCATION_AND_ORIGINAL_GATE"and q["status"]=="PASS_PURE_FULL_RAW_AND_OS_RESOURCE_REPLAY"
 assert all(n[k]==q[k]for k in("scope","cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries"))
 assert n["cases"]==92 and n["real_allocation_refusals"]==n["identical_command_recoveries"]==128
 assert (ROOT/"resource.py").read_bytes()==source and (ROOT/"original-process.py").read_bytes()==supervisor
 report.update(status="PASS_ORIGINAL92_REAL_ENTRY_ALLOCATION_AND_COMPLETE_RAW_REPLAY",all92_entry_allocation_qualification_claimed=True,actual={k:n[k]for k in("cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries")})
except BaseException as ex:
 report.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc());raise
finally:dump()
print(json.dumps(report["actual"]),flush=True)
