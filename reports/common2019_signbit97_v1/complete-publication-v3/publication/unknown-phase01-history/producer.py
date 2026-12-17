import sys,json,subprocess,hashlib,os
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-signbit97-publication-v1/phase01-unobserved-history-v1");root.mkdir(exist_ok=False);os.umask(0o077)
(root/"producer.py").write_text(sys.argv[1]);payload=json.loads(sys.stdin.buffer.read())
for name,text in payload.items():(root/name).open("x").write(text)
retirement=json.loads(payload["retirement.json"])
assert retirement["state"]=="retired_unobserved"and retirement["future_original_launch_fenced"]and retirement["retirement_publication_confirmed"]
assert retirement["historical_execution_outcome"]=="unknown"and retirement["original_request_must_not_be_replayed"]
fence=Path(retirement["job_dir"])/"launch.json";b=fence.read_bytes()
assert len(b)==retirement["fence_bytes"]and hashlib.sha256(b).hexdigest()==retirement["fence_sha256"]
(root/"original-immutable-fence.json").write_bytes(b)
unit=retirement["unit"]
argv=["systemctl","--user","show",unit,"--property=LoadState,ActiveState,SubState,MainPID,ControlPID,ControlGroup"]
r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(root/"systemctl.stdout").write_bytes(r.stdout);(root/"systemctl.stderr").write_bytes(r.stderr)
state=dict(line.split("=",1)for line in r.stdout.decode().splitlines()if"="in line)
assert state["LoadState"]=="not-found"and state["ActiveState"]=="inactive"and state["SubState"]=="dead"
assert state["MainPID"]==state["ControlPID"]=="0"and not state["ControlGroup"]
oldout=Path("/home/qian-qi/heptatorch-1b03-signbit97-publication-v1/run-phase01")
assert not oldout.exists()
cmd=["git","-C","/home/qian-qi/heptatorch-1b03-run/repo","ls-remote","--heads","origin","refs/heads/codex/hia-signbit97-full-raw-20261215"]
g=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
(root/"remote.stdout").write_bytes(g.stdout);(root/"remote.stderr").write_bytes(g.stderr)
assert g.returncode==0 and g.stdout.decode().strip()=="019cfd342f84c7ccacbb58aca366ea0593f4bad1\trefs/heads/codex/hia-signbit97-full-raw-20261215"
report=dict(status="PASS_IMMUTABLE_FENCE_CURRENT_QUIESCENCE_AND_EXACT_REMOTE_PARENT",
retired_identity=retirement["job_id"],historical_execution_outcome="unknown",original_request_must_not_be_replayed=True,
fence_sha256=hashlib.sha256(b).hexdigest(),systemctl=dict(argv=argv,exit_code=r.returncode,state=state),
original_output_directory_absent_at_observation=True,remote=dict(argv=cmd,exit_code=g.returncode,stdout_sha256=hashlib.sha256(g.stdout).hexdigest()),
new_successor_output="/home/qian-qi/heptatorch-1b03-signbit97-publication-v1/run-phase01-v2",native_executed=False,publication_executed=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
