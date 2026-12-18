import hashlib,json,shutil,subprocess
from pathlib import Path
root=Path("/run/heptatorch-root-default-public-make-v1")
original=Path("/var/tmp/heptatorch-rmsprop-default-f64-v1/evidence-repository")
repo=root/"repository";repo.mkdir()
manifest=json.loads((original/"reports/owned_rmsprop_default3542_public_v1/bundle-manifest.json").read_bytes())
rows=manifest["files"]
if isinstance(rows,dict): rows=[dict(path=k,**v) for k,v in rows.items()]
for row in rows:
    data=(original/row["path"]).read_bytes()
    assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
    dst=repo/row["path"];dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
shutil.copy2(original/"reports/owned_rmsprop_default3542_public_v1/bundle-manifest.json",repo/"reports/owned_rmsprop_default3542_public_v1/bundle-manifest.json")
shutil.copy2(root/"Makefile",repo/"Makefile")
output=root/"actual output with spaces"
cmd=["make","-j8","owned-rmsprop-default3542-public-replay","OWNED_RMSPROP_DEFAULT3542_PUBLIC_REPLAY_OUTPUT="+str(output)]
r=subprocess.run(cmd,cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
(root/"make.stdout").write_bytes(r.stdout);(root/"make.stderr").write_bytes(r.stderr)
assert r.returncode==0,(r.returncode,r.stdout.decode(),r.stderr.decode())
reports=[json.loads(line) for line in r.stdout.decode().splitlines() if line.startswith("{")]
assert len(reports)==1
result=reports[0]
assert result["status"]=="PASS_PORTABLE_OBSERVATION_REPLAY"
assert [result[k] for k in ("cases","cycles","snapshots","metadata_fields","f32_words","f64_words","frames","recovered_files","difference_count")]==[31,154,1740,19140,5488,16,7691,332,0]
assert result["earlier_public_cases_unchanged"]==29 and result["earlier_public_regression_differences"]==0
proof=dict(schema="heptatorch.rmsprop-default3542.actual-make-public-replay.v1",status="PASS_ACTUAL_PARALLEL_MAKE_WITH_SPACE_PATH",actual_command=cmd,cwd=str(repo),exit_code=r.returncode,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),result=result,full_pytorch_rewrite_complete=False)
(root/"proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
