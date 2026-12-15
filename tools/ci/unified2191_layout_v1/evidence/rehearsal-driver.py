import ast,contextlib,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
payload=json.load(sys.stdin)
root=Path("/data/heptatorch-1b03-unified2191-ci-rehearsal-v1")
source=root/"recovered/source"
assert json.loads((root/"recovered/report.json").read_bytes())["status"]=="PASS_COMPLETE_TEXT_SOURCE_RECOVERY"
code=payload["bind"].encode();ast.parse(code);(root/"bind.py").write_bytes(code)
(root/"rehearsal-driver.py").write_text(payload["driver"])
stage=json.loads((source/"unified2191-layout-staging.json").read_bytes())
assert len(stage["files"])==491
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 for rel,row in stage["files"].items():
  p=source/rel
  assert p.stat().st_size==row["bytes"] and sha(p)==row["sha256"],rel
sup=source/"tests/current_runtime_process.py"
assert sha(sup)=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
spec=importlib.util.spec_from_file_location("ci2191_rehearsal_supervisor",sup)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
report=dict(status="RUNNING",phases={},native_application_executed=False,independent_ci_runtime_qualified=False)
def run(name,command,budget):
 out=root/(name+"-execution");out.mkdir()
 try:
  with open(os.devnull,"w") as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   receipt=module.execute(command,out,budget,cwd=source,mirror_stderr=False)
 finally:
  if(out/"runner.json").exists():report["phases"][name]=json.loads((out/"runner.json").read_bytes())
 assert report["phases"][name]==receipt
 assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
 assert not receipt.get("timed_out") and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and receipt["stderr_bytes"]==0
 for channel in("stdout","stderr"):
  p=out/("runner."+channel);assert p.stat().st_size==receipt[channel+"_bytes"] and sha(p)==receipt[channel+"_sha256"]
try:
 check()
 run("build",[sys.executable,"-I","-S","-B",str(source/"tools/current_runtime/unified_autograd_v1/build.py"),
  "--compiler","/home/qian-qi/heptatorch-1b03-typed-vjp-src/common1988-a/native/toolchain/stack-module-compiler",
  "--linker","/home/qian-qi/heptatorch-1b03-typed-vjp-src/common1988-a/native/toolchain/stack-linker-session",
  "--source2019","/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/source/runtime.hepta",
  "--original1572",str(root/"recovered/historical/original1572.hepta"),"--output",str(root/"cold-new"),"--timeout","1800"],7200)
 run("binding",[sys.executable,"-I","-S","-B",str(root/"bind.py"),
  "--first","/data/heptatorch-1b03-unified2191-build-v1/fresh","--second",str(root/"cold-new"),
  "--source",str(source),"--output",str(root/"cold-pair.json")],1200)
 bound=json.loads((root/"cold-pair.json").read_bytes())
 assert bound["status"]=="PASS_COMPLETE_UNIFIED2191_COLD_PAIR"
 check()
 report.update(status="PASS_SOURCE_RECOVERY_AND_NEW_COLD_BUILD_REHEARSAL",source_files=491,
  cold_pair_report_sha256=sha(root/"cold-pair.json"),native_sha256=bound["runtime_native_sha256"],
  first_build_is_preexisting_independent_actual_build=True,second_build_is_new_actual_build=True)
except BaseException as e:
 report.update(status="FAIL",error=repr(e),traceback=traceback.format_exc())
 raise
finally:
 (root/"rehearsal-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k]for k in("status","source_files","native_sha256","independent_ci_runtime_qualified")},sort_keys=True))
