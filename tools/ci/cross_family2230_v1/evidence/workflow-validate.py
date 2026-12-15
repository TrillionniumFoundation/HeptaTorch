import hashlib,json,subprocess,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross2230-ci-authoring-v2")
import yaml
path=root/"repository/.github/workflows/hia-cross-family2230.yml";raw=path.read_bytes();doc=yaml.safe_load(raw)
assert doc["on"]["push"]["branches"]==["main"]and doc["permissions"]=={"contents":"read"}
job=doc["jobs"]["complete-mixed88-on-two-cold-builds"];steps=job["steps"];assert len(steps)==15
out=root/"workflow-validation";out.mkdir(exist_ok=False);records=[]
for i,step in enumerate(steps):
 if "run"not in step:continue
 text=step["run"];(out/(str(i)+".sh")).write_text(text)
 r=subprocess.run(["/bin/bash","--noprofile","--norc","-n"],input=text.encode(),capture_output=True,timeout=30)
 for name,b in(("stdout",r.stdout),("stderr",r.stderr)):(out/(str(i)+"."+name)).write_bytes(b)
 records.append(dict(step=step["name"],exit_code=r.returncode,stdin_sha256=hashlib.sha256(text.encode()).hexdigest(),stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr)))
 assert r.returncode==0 and not r.stdout and not r.stderr
report=dict(status="PASS_WORKFLOW_STRUCTURE_AND_ALL_BASH_SYNTAX",steps=len(steps),shell_steps=len(records),workflow_sha256=hashlib.sha256(raw).hexdigest(),records=records,workload_executed=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
