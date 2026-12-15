"""Stage and exercise the independently captured CI shell adapter without running the numerical suite."""
import ast,hashlib,importlib.util,json,os,stat,subprocess,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-unified2191-ci-preflight-v1")
assert not ROOT.exists();ROOT.mkdir()
(ROOT/"preflight.py").write_text(sys.argv[1])
payload=json.load(sys.stdin);workspace=ROOT/"workspace";workspace.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
pins={}
for rel,text in payload["files"].items():
 p=workspace/rel;assert p.is_relative_to(workspace)
 p.parent.mkdir(parents=True,exist_ok=True);raw=text.encode();p.write_bytes(raw)
 pins[rel]=dict(bytes=len(raw),sha256=sha(raw))
 if p.suffix==".py":ast.parse(raw,filename=rel)
 if p.suffix==".json":json.loads(raw)
old=payload["original_capture"].encode();assert hashlib.sha1(b"blob "+str(len(old)).encode()+b"\0"+old).hexdigest()=="68798fe9373591b55b13ee77861098f5b32eb59f"
capture=workspace/"tools/ci/unified2191_layout_v1/capture.py"
inverse=capture.read_text()
for row in reversed(payload["capture_derivation"]["edits"]):
 assert inverse.count(row["new"])==1;inverse=inverse.replace(row["new"],row["old"])
assert inverse.encode()==old
(ROOT/"original-capture.py").write_bytes(old)
supervisor=Path("/data/heptatorch-1b03-unified2191-ci-rehearsal-v1/recovered/source/tests/current_runtime_process.py")
raw=supervisor.read_bytes()
assert sha(raw)=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
target=workspace/"bootstrap/tests/current_runtime_process.py";target.parent.mkdir(parents=True);target.write_bytes(raw)
spec=importlib.util.spec_from_file_location("fixed_supervisor",target);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
shells={}
steps=payload["workflow"]["jobs"]["complete-layout-on-two-cold-builds"]["steps"]
for n,step in enumerate(steps):
 if "run" not in step:continue
 script=ROOT/("step-%02d.sh"%n);script.write_text(step["run"]+"\n")
 directory=ROOT/("syntax-%02d"%n);directory.mkdir()
 r=m.execute(["/bin/bash","-n",str(script)],directory,60,cwd=workspace,mirror_stderr=False)
 assert r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0
 shells[str(n)]=r
probe=ROOT/"probe.sh"
probe.write_text("""python3.12 -I -S -B - <<'PY'
import json,os
from pathlib import Path
assert Path.cwd()==Path(os.environ["GITHUB_WORKSPACE"])
assert os.environ["GITHUB_SHA"]=="daaa726d6ebabe9bb8b6b948cf80ce1784df8519"
assert os.environ["PYTHONDONTWRITEBYTECODE"]=="1"
print(json.dumps(dict(status="PASS_CAPTURE_WORKSPACE_AND_COMMIT_FORWARDING",cwd=str(Path.cwd()),sha=os.environ["GITHUB_SHA"],independent_ci_runtime_qualified=False)))
PY
""")
outer=ROOT/"capture-execution";outer.mkdir()
command=["/usr/bin/env","GITHUB_WORKSPACE="+str(workspace),"RUNNER_TEMP="+str(ROOT/"temp"),"GITHUB_ACTION=bounded-adapter-probe","GITHUB_SHA=daaa726d6ebabe9bb8b6b948cf80ce1784df8519","PYTHONDONTWRITEBYTECODE=1",sys.executable,"-I","-S","-B",str(capture),str(probe)]
result=m.execute(command,outer,120,cwd=ROOT,mirror_stderr=False)
assert result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"] and result["stderr_bytes"]==0
child_dir=ROOT/"temp/combined-ci/stage-processes/bounded-adapter-probe"
child=json.loads((child_dir/"runner.json").read_bytes())
assert child["exit_code"]==0 and child["stdout_EOF"] and child["stderr_EOF"] and child["stderr_bytes"]==0
for directory,receipt in[(outer,result),(child_dir,child)]:
 for channel in("stdout","stderr"):
  data=(directory/("runner."+channel)).read_bytes()
  assert len(data)==receipt[channel+"_bytes"] and sha(data)==receipt[channel+"_sha256"]
assert json.loads((child_dir/"runner.stdout").read_bytes())["status"]=="PASS_CAPTURE_WORKSPACE_AND_COMMIT_FORWARDING"
for rel,pin in pins.items():
 raw=(workspace/rel).read_bytes();assert len(raw)==pin["bytes"] and sha(raw)==pin["sha256"]
report=dict(status="PASS_CI_ADAPTER_AND_FULL_SCRIPT_PREFLIGHT",files=pins,python_AST_files=5,shell_syntax_phases=shells,capture_outer=result,capture_child=child,whole_capture_inverse=True,independent_ci_runtime_qualified=False,native_application_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
dump(ROOT/"report.json",report)
print(json.dumps(dict(status=report["status"],files=len(pins),python_AST_files=5,shell_scripts=len(shells),capture_actual_exit=result["exit_code"],independent_ci_runtime_qualified=False)))
