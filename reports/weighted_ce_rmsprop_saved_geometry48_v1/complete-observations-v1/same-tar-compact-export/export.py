import base64,hashlib,json,lzma,stat,sys
from pathlib import Path
C=json.load(sys.stdin)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,want):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert pin(b)==want and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return b
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
out=Path(C["output"]);out.mkdir(parents=True,exist_ok=False)
tar=read(C["tar_path"],C["tar"]);archive=read(C["archive_path"],C["archive"]);comparison=read(C["comparison_path"],C["comparison"])
xz=lzma.compress(tar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
assert lzma.decompress(xz)==tar
(out/"complete-observations.tar.xz").write_bytes(xz)
(out/"archive.json").write_bytes(archive);(out/"comparison.json").write_bytes(comparison)
parts=[]
for i,offset in enumerate(range(0,len(xz),45000)):
 b=xz[offset:offset+45000];t=base64.b64encode(b);p=f"part-{i:03d}.base64";(out/p).write_bytes(t);parts.append(dict(path=p,offset=offset,raw=pin(b),text=pin(t)))
save(out/"parts.json",dict(schema="heptatorch.complete-xz-parts.v1",xz=pin(xz),parts=parts))
textparts=[]
for name,data in (("archive",archive),("comparison",comparison)):
 for i,offset in enumerate(range(0,len(data),45000)):
  b=data[offset:offset+45000];t=base64.b64encode(b);p=f"{name}-{i:03d}.base64";(out/p).write_bytes(t);textparts.append(dict(kind=name,path=p,offset=offset,raw=pin(b),text=pin(t)))
result=dict(schema="heptatorch.weighted-rmsprop48.same-tar-compact-transport.v1",status="PASS_SAME_WHOLE_TAR_CRC64",tar=pin(tar),xz=pin(xz),archive_manifest=pin(archive),comparison=pin(comparison),parts=len(parts),part_manifest=pin((out/"parts.json").read_bytes()),metadata_parts=textparts,original_file_count=448,original_XZ=C["original_xz"],all_original_bytes_unchanged=True,native_executed=False,Torch_executed=False)
save(out/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
