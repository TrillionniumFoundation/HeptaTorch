import hashlib,json,subprocess,sys
from pathlib import Path
root=Path("/run/heptatorch-root-weighted3483-v1")
pack=json.loads((root/"files.json").read_bytes());repo=root/"source";repo.mkdir()
for row in pack:
    p=repo/row["path"];p.parent.mkdir(parents=True,exist_ok=True);data=row["content"].encode()
    assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
    p.write_bytes(data)
cmd=[sys.executable,"-I","-S","-B",str(repo/"compose.py"),"--parent","/run/heptatorch-root-optimizer132-v1/restored/image/aggregate.hepta","--output",str(root/"composed")]
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
(root/"stdout").write_bytes(r.stdout);(root/"stderr").write_bytes(r.stderr)
assert r.returncode==0,(r.returncode,r.stdout.decode(),r.stderr.decode())
result=json.loads(r.stdout)
assert result["source"]==dict(bytes=11375311,sha256="840e38e25efb715ab56081b0f45453e2dde986892824966713c09eb5da54edb2")
assert result["functions"]==3483 and result["negative_controls"]==15
for row in pack:assert (repo/row["path"]).read_bytes()==row["content"].encode()
proof=dict(schema="heptatorch.class-index-weighted.root-independent-source.v1",source_commit="20590cf58a773d76eefbd33d21f6e92e236d01c4",status="PASS_COMPLETE_WEIGHTED_SOURCE_FROM_PUBLISHED_PARENT",complete_files=15,all_source_inputs_unchanged=True,actual_command=cmd,exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),result=result,numerically_qualified=False,full_pytorch_rewrite_complete=False)
(root/"review.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
