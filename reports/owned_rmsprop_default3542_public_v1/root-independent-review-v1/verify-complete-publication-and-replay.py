import hashlib,json,stat,subprocess,sys
from pathlib import Path
root=Path("/run/heptatorch-root-rmsprop-default-public-v1")
repo=Path("/var/tmp/heptatorch-rmsprop-default-f64-v1/evidence-repository")
manifest=(root/"bundle-manifest.json").read_bytes();d=json.loads(manifest)
assert len(manifest)==50778 and hashlib.sha256(manifest).hexdigest()=="c604d1320b569cca52907166057ca89982660b888507e0f594b0393fcb03ad18"
assert len(d["files"])==125
verified={}
for name,want in d["files"].items():
    rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts
    p=repo/rel;a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
    raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
    assert len(raw)==want["bytes"] and hashlib.sha256(raw).hexdigest()==want["sha256"]
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()==want["git_blob_sha1"]
    verified[name]=want
assert (repo/"reports/owned_rmsprop_default3542_public_v1/bundle-manifest.json").read_bytes()==manifest
command=[sys.executable,"-I","-S","-B",str(repo/"tests/owned_rmsprop_default3542_public_v1/recover_evidence.py"),"--repository",str(repo),"--output",str(root/"replayed")]
r=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
(root/"replay.stdout").write_bytes(r.stdout);(root/"replay.stderr").write_bytes(r.stderr)
assert r.returncode==0 and not r.stderr,r.stderr.decode()
replay=json.loads(r.stdout);assert replay["status"]=="PASS_PORTABLE_OBSERVATION_REPLAY" and replay["difference_count"]==0 and replay["earlier_public_regression_differences"]==0
for name,want in verified.items():assert hashlib.sha256((repo/name).read_bytes()).hexdigest()==want["sha256"]
result=dict(schema="heptatorch.rmsprop-default3542.root-independent-public-replay.v1",status="PASS_ALL_PUBLISHED_BYTES_AND_COMPLETE_PUBLIC_REPLAY",source_commit="61ef3760aca8c93c1006c461770ea63a410e663e",verified_files_including_manifest=126,all_git_blob_identities_verified=True,all_inputs_reread_unchanged=True,actual_command=command,exit_code=r.returncode,replay=replay,native_executed_here=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
(root/"root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
