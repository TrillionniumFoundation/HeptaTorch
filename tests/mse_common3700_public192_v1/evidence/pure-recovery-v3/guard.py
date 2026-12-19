"""Independent pure dispatch after an official future-launch fence; historical outcome remains unknown."""
from pathlib import Path
import hashlib,json,os,stat,sys
INPUTS=[{"path":"/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2/bound/pure-factory-v1/factory.py","bytes":9408,"sha256":"b1316d57828b14c66c961a8f8de8d293cec2cbd521ce2a80da0fd33131f79b6c"},{"path":"/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2/bound/pure-factory-v1/source-lock.json","bytes":1372,"sha256":"08afe31803b6387c4c47ca5b752e44360129a9d02a4f1a076ca70b6f6dde8720"},{"path":"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28c228cc7-774e-700f/launch.json","bytes":820,"sha256":"ce303ec3190a27a03722382dc7688a50a4d6c4455ff474e4690ec7fcc79d36fb"},{"path":"/tmp/HeptaTorch-common3700-mse-public192-native-H-v1/report.json","bytes":3613,"sha256":"6dccfeb39e8bf0a2c936c871579e9b3c42bce50ce4750b66ae24036140564043"},{"path":"/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28c2dfbef-774e-7097/launch.json","bytes":820,"sha256":"19c38fb129d6bb295d0d8ce258337120bf9b887a8916ec051d4796e8e8660b6a"}]
def whole(row):
 p=Path(row["path"]);a=p.lstat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input"
 raw=p.read_bytes();z=p.lstat()
 assert len(raw)==a.st_size==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"],"complete input"
 assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"stable whole input"
 return raw
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raws=[whole(row) for row in INPUTS];f=json.loads(raws[2])
assert f["schema"]=="hepta.remote-launch-retirement.v1" and f["backend"]=="retired_unobserved"
assert f["job_id"]=="1a28c228cc7-774e-700f" and f["request_digest"]=="f672ca1bbe8c8dccdba450c2cecb2749e0cb3d93e366160a1e4c1b8ee56040c0"
assert f["historical_execution_outcome"]=="unknown" and f["original_request_must_not_be_replayed"] is True
assert f["current_process_quiescence_verified"] is False and f["business_effects_reverted"] is False
job=Path(INPUTS[2]["path"]).parent;d=job.lstat()
assert stat.S_ISDIR(d.st_mode) and not job.is_symlink() and d.st_dev==f["directory_identity"]["device"] and d.st_ino==f["directory_identity"]["inode"]
assert not os.path.lexists(job/"request.json"),"old workload record remains absent"
g=json.loads(raws[4])
assert g["schema"]=="hepta.remote-launch-retirement.v1" and g["backend"]=="retired_unobserved"
assert g["job_id"]=="1a28c2dfbef-774e-7097" and g["request_digest"]=="ccfc4a93da0d87488bb587b6098dd6480c4e07f458a4449c16ba5e7909fb95b3"
assert g["historical_execution_outcome"]=="unknown" and g["original_request_must_not_be_replayed"] is True
assert g["current_process_quiescence_verified"] is False and g["business_effects_reverted"] is False
gj=Path(INPUTS[4]["path"]).parent;gd=gj.lstat()
assert stat.S_ISDIR(gd.st_mode) and not gj.is_symlink() and gd.st_dev==g["directory_identity"]["device"] and gd.st_ino==g["directory_identity"]["inode"]
assert not os.path.lexists(gj/"request.json"),"second original workload record remains absent"
for path in ["/tmp/HeptaTorch-common3700-mse-public192-pure-preparation-H-v1","/tmp/HeptaTorch-common3700-mse-public192-pure-preparation-H-v2","/tmp/HeptaTorch-common3700-mse-public192-pure-H-v1","/tmp/HeptaTorch-common3700-mse-public192-pure-H-v2","/tmp/HeptaTorch-common3700-mse-public192-pure-preparation-H-v3","/tmp/HeptaTorch-common3700-mse-public192-pure-H-v3"]:assert not os.path.lexists(path),"old and successor pure outputs remain absent"
argv=["/usr/bin/python3","-I","-S","-B","/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2/bound/pure-factory-v1/factory.py","--native-root","/tmp/HeptaTorch-common3700-mse-public192-native-H-v1","--preparation","/tmp/HeptaTorch-common3700-mse-public192-pure-preparation-H-v3","--output","/tmp/HeptaTorch-common3700-mse-public192-pure-H-v3","--execute"]
print(json.dumps(dict(status="PASS_INDEPENDENT_PURE_DISPATCH",original_jobs=[f["job_id"],g["job_id"]],historical_execution_outcome="unknown",current_process_quiescence_verified=False,original_request_replayed=False,original_comparer_unchanged=True,timeout_seconds=2100)),flush=True)
os.execv(argv[0],argv)
