import hashlib,importlib.util,json,os,subprocess,sys,traceback
from pathlib import Path
R=Path("/tmp/HeptaTorch-joint3836-public-Make-v1")
R.mkdir(exist_ok=False)
G=R/"repository";COMMIT="0d25bece2b8824bba15767f466924120529a6a64"
env=dict(os.environ,GIT_TERMINAL_PROMPT="0")
steps=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x")as f:f.write(json.dumps(v,sort_keys=True,indent=2)+"\n")
def git(name,argv,cwd=None):
 C=R/(name+"-control");C.mkdir()
 save(C/"request.json",dict(argv=list(map(str,argv)),cwd=str(cwd)if cwd else None,timeout_seconds=1200))
 r=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,capture_output=True,timeout=1200)
 (C/"stdout").write_bytes(r.stdout);(C/"stderr").write_bytes(r.stderr)
 row=dict(name=name,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr))
 save(C/"terminal.json",row);steps.append(row);print(json.dumps(dict(phase=name,exit_code=r.returncode)),flush=True)
 assert r.returncode==0,(name,r.stderr.decode(errors="replace")[-1500:])
try:
 git("init",["git","init",G])
 git("origin",["git","remote","add","origin","https://github.com/TrillionniumFoundation/HeptaTorch.git"],G)
 git("sparse-init",["git","sparse-checkout","init","--cone"],G)
 git("sparse-set",["git","sparse-checkout","set","tools/current_runtime/combined_scalar67_ad3836_v1","tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3","tools/current_runtime/optimizer_scalar66_powcompat3811_v1"],G)
 git("fetch",["git","fetch","--filter=blob:none","--no-tags","--depth=1","origin",COMMIT],G)
 git("checkout",["git","checkout","--detach",COMMIT],G)
 script=G/"tools/current_runtime/combined_scalar67_ad3836_v1/portable/build.py"
 assert pin(script.read_bytes())==dict(bytes=12248,sha256="983345e84be926c519fedbc720a3b48112996b46afac8185a6b9b05f1cd591c9")
 compile(script.read_bytes(),str(script),"exec")
 assert pin((G/"Makefile").read_bytes())==dict(bytes=107245,sha256="ba404376a206e5bc333a7b7f53f514536fcf1d93f00fb2baf7934c8ad59d04a3")
 process=G/"tools/current_runtime/combined_scalar67_ad3836_v1/native-package-v1/basis-process.py"
 assert pin(process.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
 spec=importlib.util.spec_from_file_location("public_make_original_supervisor",process);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 C=R/"make-control";C.mkdir()
 argv=["make","native3836-build","HT3836_OUTPUT="+str(R/"actual"),"HT3836_PYTHON="+sys.executable]
 save(C/"request-intent.json",dict(argv=argv,cwd=str(G),timeout_seconds=11000,commit=COMMIT))
 t=P.execute(argv,C,11000,cwd=G,mirror_stderr=False);save(C/"terminal.json",t)
 print(json.dumps(dict(phase="root-Make-native3836-build",exit_code=t.get("exit_code"),seconds=t.get("elapsed_seconds"))),flush=True)
 assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
 assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 raw=(R/"actual/report.json").read_bytes();report=json.loads(raw)
 assert report["status"]=="PASS_COMPLETE_FRESH_PORTABLE_PAIRED_BUILD"
 save(R/"report.json",dict(status="PASS_ACTUAL_PUBLIC_ROOT_MAKE_JOINT3836",commit=COMMIT,git_steps=steps,process=t,complete_report=pin(raw),source=report["source"],native=report["native"],paired_products=report["paired_products"],functions=report["functions"],binary=report["binary"],all_input_restoration_and_source_and_cold_phases_executed=True,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False))
 print(json.dumps({k:report[k]for k in("status","source","native","binary","paired_products","functions")}),flush=True)
except BaseException:
 save(R/"failure.json",dict(status="FAIL_ACTUAL_PUBLIC_ROOT_MAKE_JOINT3836",git_steps=steps,error=traceback.format_exc()))
 raise
