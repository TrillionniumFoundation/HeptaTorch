"""Install complete frozen source inputs; no source gate or native execution."""
import argparse,hashlib,json,os,stat,zlib
from pathlib import Path
PACKED={"bytes":652970,"sha256":"1e475d66495b164096bd76cfb844bafd030b77e9131ed2ae2583158513a06970"}
RAW={"bytes":3255224,"sha256":"d725e28cc73c2048ad6816f9d83edcdd9f7c1570d146d609e4e8656a9b450561"}
MANIFEST={"bytes":10936,"sha256":"e7984d3ea19607c0c3c66d2cdfda2596474efdb3f93559238e94027140f763eb"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"duplicate key");out[k]=v
 return out
def read(p):
 need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"absolute ordinary path")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read");return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 need(not any(x.is_symlink() for x in(p,*p.parents)),"ordinary output path")
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete written bytes")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--packed",type=Path,required=True);ap.add_argument("--manifest",type=Path,required=True);a=ap.parse_args()
 packed=read(a.packed.absolute());need(pin(packed)==PACKED,"whole compressed input identity")
 manifest_raw=read(a.manifest.absolute());need(pin(manifest_raw)==MANIFEST,"whole physical manifest")
 M=json.loads(manifest_raw,object_pairs_hook=unique)
 D=zlib.decompressobj();raw=D.decompress(packed,RAW["bytes"]+1)
 need(D.eof and not D.unused_data and not D.unconsumed_tail and pin(raw)==RAW,"complete single zlib stream")
 transport=json.loads(raw,object_pairs_hook=unique);need(transport["schema"]=="r47.c188.fixed-input-transport.v1","transport schema")
 files={n:t.encode() for n,t in transport["files"].items()};need(set(files)==set(M["files"]) and len(files)==38,"all38 fixed files")
 for n,b in files.items():
  rel=Path(n);need(str(rel)==n and not rel.is_absolute() and ".." not in rel.parts,"relative member")
  e=M["files"][n];need(pin(b)=={k:e[k] for k in("bytes","sha256")},"complete source member")
  need(hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==e["git_blob_sha1"],"exact Git blob identity")
 root=Path(M["output_root"]);need(root.is_absolute() and not any(x.is_symlink() for x in(root,*root.parents)),"ordinary fixed output directory")
 prior={}
 if root.exists():
  for p in root.rglob("*"):
   need(not p.is_symlink() and (p.is_dir() or p.is_file()),"ordinary existing output")
   if p.is_file():
    n=p.relative_to(root).as_posix();need(n in files and read(p)==files[n],"existing output must be an exact fixed member");prior[n]=pin(files[n])
 else:root.mkdir(parents=True)
 for n,b in files.items():
  p=root/n
  if not p.exists():put(p,b)
  need(read(p)==b,"complete final member")
 actual={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
 need(actual==set(files),"exact complete repository-input membership")
 report=dict(schema="r47.c188.fixed-input-installation.v1",status="PASS_FIXED_INPUT_INSTALLATION_ONLY",
  repository=str(root),fixed_commit=M["fixed_commit"],manifest=dict(path=str(a.manifest.absolute()),**MANIFEST),
  packed=dict(path=str(a.packed.absolute()),**PACKED),decoded=RAW,files=M["files"],prior_exact_members=prior,
  total_files=38,total_bytes=sum(len(b) for b in files.values()),source_gate_executed=False,compiler_executed=False,native_executed=False)
 target=root.parent/"FIXED_INPUT_INSTALLATION.json";body=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(target,body)
 print(json.dumps(dict(status=report["status"],report=dict(path=str(target),**pin(body))),sort_keys=True),flush=True)
if __name__=="__main__":main()
