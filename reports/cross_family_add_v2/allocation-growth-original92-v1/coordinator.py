import ast,contextlib,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-add2281-growth-allocation-original92-v1")
ROOT.mkdir(exist_ok=False);os.umask(0o077)
(ROOT/"coordinator.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(ROOT/"payload.json").write_bytes(payload);data=json.loads(payload)
source=data["source"].encode();ast.parse(source)
prior=Path("/data/heptatorch-1b03-add2281-growth-syscall-probe-v3")
probe_source=(prior/"probe.py").read_bytes()
entry_source=Path("/data/heptatorch-1b03-add2281-entry-allocation-original92-v2/resource.py").read_bytes()
assert hashlib.sha256(probe_source).hexdigest()=="5af7c3128de8884d42cc209a19f771e549ddf88c02be28f7077b2b391ccfac99"
assert hashlib.sha256(entry_source).hexdigest()=="a9b3e634cae20ba5012106f8bff771524ee1993d0ff5e46a3c142df94d8e185a"
def scoped(before,changes):
 value=before.decode()
 for old,new,count in changes:
  assert value.count(old)==count;value=value.replace(old,new)
 inverse=value
 for old,new,count in reversed(changes):
  assert inverse.count(new)==count;inverse=inverse.replace(new,old)
 assert inverse.encode()==before
 return value.encode()
prefix=probe_source[:probe_source.index(b"def main():")]
main=entry_source[entry_source.index(b"def main():"):]
pure=data["new_pure_verifier"].encode();ast.parse(pure)
assert scoped(prefix,data["native_derivation"])+pure+scoped(main,data["main_derivation"])==source
authority=data["probe_authority"];s=json.loads(authority["status"]);streams=json.loads(authority["streams"])
assert s["job_id"]=="1a27bfbb2db-10ced-1ec48"and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for channel in("stdout","stderr"):
 q=streams[channel]
 assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][channel]["seen"]==s["log_bytes"][channel]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
assert streams["stderr"]["size"]==0
prior_report=(prior/"report.json").read_bytes();p=json.loads(prior_report)
assert p["status"]=="PASS_ORIGINAL_CASE_TWO_EXACT_GROWTH_ENOMEM_CONTROLS"and p["source_sha256"]==hashlib.sha256(probe_source).hexdigest()and p["original_case_gate_passed"]
(ROOT/"preceding-probe-source.py").write_bytes(probe_source);(ROOT/"preceding-probe-report.json").write_bytes(prior_report)
(ROOT/"original-entry-resource.py").write_bytes(entry_source)
(ROOT/"source-derivation.json").write_text(json.dumps({k:data[k]for k in("native_derivation","main_derivation")},sort_keys=True,indent=2)+"\n")
(ROOT/"new-pure-verifier.py").write_bytes(pure)
(ROOT/"probe-authority.json").write_text(json.dumps(authority,sort_keys=True,indent=2)+"\n")
(ROOT/"resource.py").write_bytes(source)
supervisor=Path("/home/qian-qi/heptatorch-1b03-join414-current2019-src-v2/repository/tests/current_runtime_process.py").read_bytes()
assert hashlib.sha256(supervisor).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
(ROOT/"original-process.py").write_bytes(supervisor)
spec=importlib.util.spec_from_file_location("allocation_original_supervisor",ROOT/"original-process.py")
process=importlib.util.module_from_spec(spec);exec(compile(supervisor,str(ROOT/"original-process.py"),"exec"),process.__dict__)
report=dict(status="RUNNING",scope="original92",new_source_bytes=len(source),new_source_sha256=hashlib.sha256(source).hexdigest(),phases=[],
 original_native92_budget_seconds=3600,new_each_phase_budget_seconds=3600,budgets_increased=False,
 numerical_qualification_transferred=False,all92_deep_growth_qualification_claimed=False,full_pytorch_rewrite_complete=False)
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
 assert n["status"]=="PASS_NATIVE_EXACT_GROWTH_ALLOCATION_AND_ORIGINAL_GATE"and q["status"]=="PASS_PURE_FULL_RAW_AND_EXACT_GROWTH_SYSCALL_REPLAY"
 assert all(n[k]==q[k]for k in("scope","cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries"))
 assert n["cases"]==92 and n["real_allocation_refusals"]==n["identical_command_recoveries"]==128 and q["deep_internal_growth_qualified"] and q["complete_raw_reconstruction"] and q["actual_control_records_revalidated"]
 assert (ROOT/"resource.py").read_bytes()==source and (ROOT/"original-process.py").read_bytes()==supervisor
 report.update(status="PASS_ORIGINAL92_EXACT_GROWTH_ENOMEM_AND_COMPLETE_INDEPENDENT_RAW_REPLAY",all92_deep_growth_qualification_claimed=True,actual={k:n[k]for k in("cases","frames","owner_observations","fields","real_allocation_refusals","identical_command_recoveries")})
except BaseException as ex:
 report.update(status="FAIL",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc());raise
finally:dump()
print(json.dumps(report["actual"]),flush=True)
