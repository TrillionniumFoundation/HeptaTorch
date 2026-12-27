"""Load complete immutable original3043 records and recompute every comparison."""
import argparse,base64,hashlib,json,lzma,os,stat,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic links")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link input");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input");return b
def rel(n):
 p=Path(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 here=Path(__file__).absolute().parent;out=a.output.absolute();need(not out.exists()and here!=out and here not in out.parents,"fresh separate output")
 manifest=json.loads(read(here/"PACKAGE_MANIFEST.json"));files={}
 for n,e in manifest["files"].items():
  b=read(here/rel(n));need(pin(b)==e,"full file "+n);files[n]=b
 need(set(str(p.relative_to(here))for p in here.rglob("*")if p.is_file())==set(files)|{"PACKAGE_MANIFEST.json"},"exact package members")
 index=json.loads(files["records/INDEX.json"]);F={};cache={}
 for name,e in index["members"].items():
  key=e["original"]["sha256"]
  if key not in cache:
   packed=b"".join(base64.b64decode(files[p],validate=True)for p in e["parts"]);need(pin(packed)==e["xz"],"whole compressed record")
   dec=lzma.LZMADecompressor();b=dec.decompress(packed);need(dec.eof and not dec.unused_data and pin(b)==e["original"],"whole original decoded record");cache[key]=b
  F[name]=cache[key];need(pin(F[name])==e["original"],"complete record identity")
 need(len(F)==index["logical_files"]and sum(map(len,F.values()))==index["logical_bytes"],"complete logical archive")
 V=types.ModuleType("_unified_original3043_records");V.__file__=str(here/"VERIFY_RECORDS.py");sys.modules[V.__name__]=V;exec(compile(files["VERIFY_RECORDS.py"],V.__file__,"exec"),V.__dict__)
 result=V.verify(F);out.mkdir(parents=True,exist_ok=False)
 put(out/"COMPLETE_COMPARISON_REPORT.json",enc(result))
 put(out/"RECORD_IDENTITIES.json",enc({n:pin(b)for n,b in F.items()}))
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
