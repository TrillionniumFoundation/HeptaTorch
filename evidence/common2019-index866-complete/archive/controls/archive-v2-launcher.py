import sys,json,hashlib,ast,io,subprocess,stat
from pathlib import Path
source=Path(sys.argv[1]);controls_path=Path(sys.argv[2])
code=source.read_bytes();incoming=controls_path.read_bytes()
assert hashlib.sha256(code).hexdigest()==sys.argv[3]and hashlib.sha256(incoming).hexdigest()==sys.argv[4]
ast.parse(code)
controls=json.loads(incoming);retired=json.loads(controls["archive-v1-immutable-retirement.json"])
assert retired["state"]=="retired_unobserved"and retired["historical_execution_outcome"]=="unknown"
assert retired["future_original_launch_fenced"]and retired["retirement_publication_confirmed"]and retired["original_request_must_not_be_replayed"]
fence=Path(retired["job_dir"])/"launch.json"
assert hashlib.sha256(fence.read_bytes()).hexdigest()==retired["fence_sha256"]
assert not Path("/home/qian-qi/heptatorch-1b03-index866-archive-v1").exists()
cmd=["systemctl","--user","show",retired["unit"],"--property=LoadState,ActiveState,SubState,MainPID,ControlPID,ControlGroup"]
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
state=dict(line.split("=",1)for line in r.stdout.decode().splitlines()if"="in line)
assert state=={"ActiveState":"inactive","ControlGroup":"","ControlPID":"0","LoadState":"not-found","MainPID":"0","SubState":"dead"}
preflight=dict(status="PASS_RETIRED_ARCHIVE_CURRENT_QUIESCENCE_AND_PINNED_SUCCESSOR_SOURCE",historical_original_execution="unknown",original_request_not_replayed=True,argv=cmd,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),old_output_directory_absent=True)
controls["archive-v1-current-quiescence.json"]=json.dumps(preflight,sort_keys=True,indent=2)+"\n"
controls["archive-v2-launcher.py"]=Path(__file__).read_text()
controls["archive-v2-launched-inputs.json"]=json.dumps(dict(source=dict(path=str(source),bytes=len(code),sha256=hashlib.sha256(code).hexdigest()),controls=dict(path=str(controls_path),bytes=len(incoming),sha256=hashlib.sha256(incoming).hexdigest()),launcher=dict(path=__file__,sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())),sort_keys=True,indent=2)+"\n"
print(json.dumps(preflight,sort_keys=True),flush=True)
sys.stdin=io.TextIOWrapper(io.BytesIO(json.dumps(controls).encode()),encoding="utf-8")
sys.argv=[str(source),code.decode()]
exec(compile(code,str(source),"exec"),{"__name__":"__main__","__file__":str(source)})
