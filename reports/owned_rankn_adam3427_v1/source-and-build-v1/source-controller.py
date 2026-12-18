import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
root=Path("/tmp/HeptaTorch-owned-rankn-adam3427-H-v1")
repo=root/"repository/tools/current_runtime/owned_rankn_adam3427_v1"
files=json.loads(sys.stdin.read())
repo.mkdir(parents=True,exist_ok=False)
for n,t in files.items():
 p=repo/n
 with p.open("x") as f:f.write(t)
 p.chmod(0o644)
 assert p.read_text()==t
parent=Path("/tmp/HeptaTorch-owned-amsgrad3410-H-v1/lerp-refinement-v1/source-v1/aggregate.hepta")
supervisor=Path("/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository/tools/current_runtime/unified_profiles_r126_v1/process.py")
assert pin(parent.read_bytes())=={"bytes":11188689,"sha256":"e3727544e7035d1ef4966da56a7b646eb84a2a1edf90f6508436c2ceea2ec6cf"}
assert pin(supervisor.read_bytes())=={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
spec=importlib.util.spec_from_file_location("rankn_original_process",supervisor);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
logs=root/"source-process-v1";logs.mkdir(exist_ok=False)
argv=[sys.executable,"-I","-S","-B",str(repo/"compose.py"),"--parent",str(parent),"--output",str(root/"source-v1")]
(logs/"request.json").write_text(json.dumps({"argv":argv,"timeout_seconds":600,"cwd":str(root)},sort_keys=True,indent=2)+"\n")
terminal=P.execute(argv,logs,600,cwd=root,mirror_stderr=True)
(logs/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2)+"\n")
for channel in ("stdout","stderr"):assert pin((logs/("runner."+channel)).read_bytes())=={"bytes":terminal[channel+"_bytes"],"sha256":terminal[channel+"_sha256"]}
assert terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0
assert not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
proof=json.loads((root/"source-v1/source-admission.json").read_text())
assert proof["source"]=={"bytes":11246732,"sha256":"c83684ffa80add4aeaa894b2fb1615324305bbc9c6daaf8206a6a7af9b7db0eb"} and proof["functions"]==3449
assert all((repo/n).read_text()==t for n,t in files.items())
assert pin(parent.read_bytes())==proof["parent"]
print(json.dumps({"status":"PASS_SOURCE_STRUCTURE_ONLY","source":proof["source"],"functions":proof["functions"],"terminal":terminal}),flush=True)
