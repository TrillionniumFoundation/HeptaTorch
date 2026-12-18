import json,subprocess,sys
from pathlib import Path
root=Path("/run/heptatorch-root-weighted-rmsprop3595-v1")
repo=root/"repository/tools/current_runtime/weighted_rmsprop3595_v1";repo.mkdir(parents=True)
for row in json.loads((root/"source-pack.json").read_bytes()): (repo/row["path"]).write_text(row["content"])
command=[sys.executable,"-I","-S","-B",str(repo/"compose.py"),"--joint3471","/run/heptatorch-root-optimizer132-v1/restored/image/aggregate.hepta","--weighted3483","/run/heptatorch-root-weighted3483-v1/composed/aggregate.hepta","--rmsprop3583","/var/tmp/heptatorch-rmsprop-f64-sqrt3583-v1/source-v1/aggregate.hepta","--output",str(root/"source-v1")]
r=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
(root/"producer.stdout").write_bytes(r.stdout);(root/"producer.stderr").write_bytes(r.stderr)
record=dict(actual_command=command,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_complete=True,stderr_complete=True)
(root/"process.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
print(json.dumps(record,sort_keys=True));sys.exit(r.returncode)
