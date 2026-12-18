import base64,gzip,hashlib,json,stat
from pathlib import Path
root=Path("/data/heptatorch-family-source-coverage-r152-v1")
job=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a2887664ee-774e-4d0b")
rows=[]
for path in [root/"report.json",*(job/name for name in ("exit.json","exit.witness.json","stdout.log","stderr.log"))]:
 if not path.exists():
  rows.append({"path":str(path),"exists":False});continue
 st=path.lstat();assert stat.S_ISREG(st.st_mode) and not path.is_symlink()
 raw=path.read_bytes();after=path.lstat()
 assert (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
 z=gzip.compress(raw,mtime=0);assert gzip.decompress(z)==raw and path.read_bytes()==raw
 rows.append({"path":str(path),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"gzip_bytes":len(z),"gzip_sha256":hashlib.sha256(z).hexdigest(),"gzip_base64":base64.b64encode(z).decode()})
print(json.dumps({"schema":"heptatorch.family-source-coverage-copy.r152.v1","rows":rows},sort_keys=True),flush=True)
