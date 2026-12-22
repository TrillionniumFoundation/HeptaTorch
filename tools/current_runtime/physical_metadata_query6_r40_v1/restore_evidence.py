"""Restore complete finite evidence bytes without executing any report or runner."""
import argparse,base64,gzip,hashlib,io,json,os,stat
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def read(p):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"symlink refused")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable input");return b
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 os.umask(0o077);p=argparse.ArgumentParser();p.add_argument("--output",required=True,type=Path);a=p.parse_args();need(a.output.is_absolute()and not a.output.exists(),"new absolute output")
 root=Path(__file__).resolve().parent;idx=json.loads(read(root/"EVIDENCE_INPUTS.json"));need(idx["schema"]=="heptatorch.physical-query6.evidence-inputs.r40.v1","schema");a.output.mkdir(mode=0o700,parents=True)
 for name,row in idx["files"].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts,"relative member");encoded=read(root/rel);need(len(encoded)==row["encoded"]["bytes"]and sha(encoded)==row["encoded"]["sha256"],"encoded pin")
  with gzip.GzipFile(fileobj=io.BytesIO(base64.b64decode(encoded,validate=True)))as f:raw=f.read(row["decoded"]["bytes"]+1)
  need(len(raw)==row["decoded"]["bytes"]and sha(raw)==row["decoded"]["sha256"],"complete decoded pin")
  target=a.output/row["restored_name"];need(target.parent==a.output,"flat restored member")
  with target.open("xb")as f:need(f.write(raw)==len(raw),"full write");f.flush();os.fsync(f.fileno())
  target.chmod(0o600);need(read(target)==raw,"full readback")
 print(json.dumps({"status":"PASS","restored":len(idx["files"]),"native_executions":0,"torch_executions":0},sort_keys=True))
if __name__=="__main__":main()
