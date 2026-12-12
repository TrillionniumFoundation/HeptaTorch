#!/usr/bin/env python3
import base64,hashlib,json,os,shutil,stat,sys,tempfile,traceback,zlib
from pathlib import Path
BUNDLE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-root1409-archive-split-v1-bundle.json");PIN="5fc15faef68394574a5ad63887a822ba0b603e82df067f569a32473ae73e91b2"
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def git(x):return hashlib.sha1(("blob %d\0"%len(x)).encode()+x).hexdigest()
def read(p):
 p=Path(p);a=p.lstat();r=p.read_bytes();z=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and key(a)==key(z),"stable full regular file")
 return r,stat.S_IMODE(a.st_mode)
def write(p,r,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(r)
 p.chmod(mode)
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
def meta(p):
 r,m=read(p);return dict(path=str(p),bytes=len(r),sha256=sha(r),git_blob_sha1=git(r),mode=m)
def check(r,p):
 need(len(r)==p["bytes"]and sha(r)==p["sha256"],"frozen whole bytes/SHA")
 if"git_blob_sha1"in p:need(git(r)==p["git_blob_sha1"],"frozen whole GitSHA")
def transport(O,name,p):
 r,_=read(p);z=zlib.compress(r,9);need(zlib.decompress(z)==r,"whole zlib inverse");d=O/("transport-"+name);d.mkdir();chunks=[]
 for i,start in enumerate(range(0,len(z),45000)):
  part=z[start:start+45000];enc=base64.b64encode(part);fn="chunk-%04d.txt"%i;write(d/fn,enc)
  chunks.append(dict(name=fn,bytes=len(part),sha256=sha(part),base64_bytes=len(enc),base64_sha256=sha(enc)))
 save(d/"index.json",dict(name=name,original_path=str(p),original_bytes=len(r),original_sha256=sha(r),codec="zlib-deflate",bytes=len(z),sha256=sha(z),chunk_directory=str(d),chunks=chunks));return meta(d/"index.json")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated packaging only")
 raw,_=read(BUNDLE);need(sha(raw)==PIN,"fixed bundle");b=json.loads(raw);O=Path(b["output"]);O.mkdir(exist_ok=False)
 try:
  sv=os.statvfs(O);need(sv.f_bavail*sv.f_frsize>=2*1024**3,"existing space for complete restore")
  E=O/"payload"/b["prefix"];E.mkdir(parents=True)
  ar,am=read(Path(b["archive"]["physical_path"]));check(ar,b["archive"])
  cr,cm=read(Path(b["catalog"]["physical_path"]));check(cr,b["catalog"])
  old,om=read(Path(b["original_restorer"]["path"]));check(old,b["original_restorer"])
  manifest=json.loads(b["files"]["split-manifest.json"]);parts=[]
  for row in manifest["volumes"]:
   start=0 if row["ordinal"]==0 else 9000000;part=ar[start:start+row["bytes"]];check(part,row);parts.append(part);write(E/row["path"],part,row["mode"])
  need(b"".join(parts)==ar,"all original archive bytes reconstructed")
  for name,text in b["files"].items():write(E/name,text.encode(),0o755 if name=="restore.py"else 0o644)
  write(E/"complete-members.json",cr,cm);write(E/manifest["original_restorer"]["path"],old,om)
  for key,name in (("original_failed_receipt","origins/original-upload-failed-receipt.json"),("original_preflight","origins/original-archive-full-transport-preflight.json")):
   v=b[key];r,m=read(Path(v["path"]));check(r,v);write(E/name,r,m)
  write(E/"source/split-package-bundle.json",raw);write(E/"source/prepare-package.py",read(Path(__file__).resolve())[0])
  ns={"__name__":"split_verification"};exec(compile((E/"restore.py").read_bytes(),str(E/"restore.py"),"exec"),ns);ns["admit"](E);negative=[]
  for kind in ("missing","duplicate","extra","size","bytes","reversed","manifest-duplicate","catalog-missing","restorer-corrupt"):
   with tempfile.TemporaryDirectory(prefix="split-negative-",dir=O)as tmp:
    F=Path(tmp);shutil.copytree(E,F,dirs_exist_ok=True);p=F/"archive/part-0000.bin";q=F/"archive/part-0001.bin"
    if kind=="missing":q.unlink()
    elif kind=="duplicate":q.write_bytes(p.read_bytes())
    elif kind=="extra":(F/"archive/part-0002.bin").write_bytes(b"")
    elif kind=="size":q.write_bytes(q.read_bytes()[:-1])
    elif kind=="bytes":
     data=bytearray(q.read_bytes());data[0]^=1;q.write_bytes(data)
    elif kind=="reversed":
     pr=p.read_bytes();qr=q.read_bytes();p.write_bytes(qr);q.write_bytes(pr)
    elif kind=="manifest-duplicate":
     v=json.loads((F/"split-manifest.json").read_bytes());v["volumes"][1]=v["volumes"][0];(F/"split-manifest.json").write_text(json.dumps(v))
    elif kind=="catalog-missing":(F/"complete-members.json").unlink()
    elif kind=="restorer-corrupt":
     p=F/manifest["original_restorer"]["path"];p.write_bytes(p.read_bytes()+b"\n")
    try:ns["admit"](F)
    except (ValueError,FileNotFoundError)as err:negative.append(dict(name=kind,rejected=True,type=type(err).__name__,message=str(err)))
    else:raise AssertionError("negative not rejected "+kind)
  result=ns["restore"](E,O/"roundtrip/restored")
  need(result["original_result"]["restored_files"]==529 and result["original_result"]["restored_bytes"]==503954724 and result["original_result"]["objects"]==297,"all original restore denominators")
  for key in("archive","catalog","original_restorer"):
   v=b[key];check(read(Path(v.get("physical_path",v.get("path"))))[0],v)
  verification=dict(status="PASS_SPLIT_AND_ALL529_ORIGINALS_BYTES_MODES",result=result,negative_controls=negative,old_archive_catalog_restorer_unchanged=True,native_executed=False,reference_executed=False)
  save(E/"verification.json",verification);save(O/"roundtrip-verification.json",verification)
  rows=[];tree=[];blobs=[]
  for p in sorted((O/"payload").rglob("*")):
   if not p.is_file():continue
   r=meta(p);rel=p.relative_to(O/"payload").as_posix();data,_=read(p);r["repository_path"]=rel;r["git_mode"]="100755"if r["mode"]&0o111 else"100644"
   if rel.endswith(".bin"):
    r["inline"]=False;tree.append(dict(path=rel,mode=r["git_mode"],type="blob",sha=r["git_blob_sha1"]));blobs.append(r)
   else:
    r["inline"]=True;tree.append(dict(path=rel,mode=r["git_mode"],type="blob",content=data.decode()))
   rows.append(r)
  need(len(blobs)==2,"two immutable volumes only")
  save(O/"publication-manifest.json",dict(schema="heptatorch.dimensions1409.archive-split-publication.v1",files=rows,original_archive=manifest["original_archive"],catalog=manifest["catalog"]))
  save(O/"tree-entries.json",tree);save(O/"blob-required.json",blobs)
  report=dict(status="PASS_SPLIT_PACKAGE_AND_ORIGINAL_COMPLETE_CATALOG_RESTORE",leaves=len(rows),binary_objects=2,original_files=529,original_bytes=503954724,objects=297,negative_controls=len(negative),manifest=meta(O/"publication-manifest.json"),tree=meta(O/"tree-entries.json"),blob_required=meta(O/"blob-required.json"),roundtrip=meta(O/"roundtrip-verification.json"),catalog_blob_reused=manifest["catalog"]["git_blob_sha1"],new_native_qualification=False)
  report["transport_indices"]=[transport(O,name,O/path)for name,path in(("manifest","publication-manifest.json"),("tree","tree-entries.json"),("blobs","blob-required.json"))]
  save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  save(O/"failure.json",dict(status="FAIL_INDEPENDENT_SPLIT_PACKAGE",traceback=traceback.format_exc(),original_package_unchanged=True));raise
if __name__=="__main__":main()
