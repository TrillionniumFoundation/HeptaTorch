#!/usr/bin/env python3
"""Restore every logical original from a pinned, streaming content archive."""
import argparse,base64,hashlib,json,lzma,os,shutil,stat,tarfile,time
from pathlib import Path,PurePosixPath
ARCHIVE="cdbdceb72e7c4f8e4c8ec1e49aca16c6329025661e2a95a0bb4da5c8568e148a"
MANIFEST="f93315515f8fa53f491769191ee77ca287b8a7be32bace7842bb6c9232ddf5bf"
def req(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(p):
 s=p.lstat();req(stat.S_ISREG(s.st_mode),"regular file")
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def hashfile(p):
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return n,h.hexdigest()
def safe_member(name):
 q=PurePosixPath(name);req(not q.is_absolute()and".."not in q.parts and str(q)==name and q.parts[0]=="originals","safe exact member");return q.parts
class TarRead:
 def __init__(self,f):
  self.f=f;self.h=hashlib.sha256();self.n=0;self.c=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1);self.ch=hashlib.sha256();self.cn=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);c=self.c.compress(b);self.ch.update(c);self.cn+=len(c);return b
 def finish(self):
  while self.read(1048576):pass
  c=self.c.flush();self.ch.update(c);self.cn+=len(c)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();start=time.monotonic();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);P=Path(__file__).resolve().parent
 idxraw=(P/"data-index.json").read_bytes();idx=json.loads(idxraw);req(idx["archive"]["sha256"]==ARCHIVE and idx["manifest"]["sha256"]==MANIFEST,"fixed archive identity")
 inputs={};archive=O/"originals.tar.xz";ah=hashlib.sha256();offset=0
 with archive.open("xb")as out:
  for row in idx["parts"]:
   q=PurePosixPath(row["path"]);req(q.parts[0]=="transport"and len(q.parts)==2 and str(q)==row["path"],"part path");p=P/row["path"];before=ident(p);b=p.read_bytes();req(ident(p)==before,"stable part")
   req(len(b)==row["bytes"]and sha(b)==row["sha256"]and b.endswith(b"\n")and b.count(b"\n")==1,"whole encoded part")
   raw=base64.b64decode(b[:-1],validate=True);req(base64.b64encode(raw)+b"\n"==b and len(raw)==row["decoded_bytes"]and sha(raw)==row["decoded_sha256"]and offset==row["offset"],"whole decoded part")
   out.write(raw);ah.update(raw);offset+=len(raw);inputs[str(p)]=dict(physical=before,sha256=sha(b))
 req(offset==idx["archive"]["bytes"]and ah.hexdigest()==ARCHIVE,"complete compressed archive")
 seen=set();manifest=None;logical={};blobrows={};groups={};restored=[];temporary=O/".current-blob";first=True
 with lzma.open(archive,"rb")as compressed:
  rd=TarRead(compressed)
  with tarfile.open(fileobj=rd,mode="r|")as tar:
   for member in tar:
    req(member.isfile()and member.name not in seen and member.mode==0o600,"unique regular archive member");seen.add(member.name);src=tar.extractfile(member)
    if first:
     first=False;req(member.name=="manifest.json","manifest first");mraw=src.read();req(len(mraw)==idx["manifest"]["bytes"]and sha(mraw)==MANIFEST,"whole original manifest");manifest=json.loads(mraw);(O/"manifest.json").write_bytes(mraw)
     req(manifest["logical_files"]==idx["logical_files"]==5539 and manifest["logical_bytes"]==idx["logical_bytes"]==466098703 and manifest["unique_blobs"]==idx["unique_blobs"]==3272,"fixed complete population")
     for r in manifest["files"]:
      safe_member(r["member"]);req(r["original"].startswith("/")and r["member"]=="originals/"+r["original"].lstrip("/")and r["original"]not in logical,"unique original mapping")
      req(type(r["mode"])is int and 0<=r["mode"]<=0o777,"logical mode");logical[r["original"]]=r;groups.setdefault(r["sha256"],[]).append(r)
     blobrows={r["sha256"]:r for r in manifest["blobs"]};req(len(blobrows)==3272 and set(blobrows)==set(groups),"complete distinct blobs");continue
    req(member.name.startswith("blobs/")and member.name[6:]in blobrows,"listed blob");key=member.name[6:];h=hashlib.sha256();n=0
    with temporary.open("xb")as out:
     while b:=src.read(1048576):out.write(b);h.update(b);n+=len(b)
    req(h.hexdigest()==key and n==member.size==blobrows[key]["bytes"],"whole raw blob")
    for row in groups[key]:
     dest=O.joinpath(*safe_member(row["member"]));dest.parent.mkdir(parents=True,exist_ok=True);req(not dest.exists(),"fresh logical target")
     shutil.copyfile(temporary,dest);dest.chmod(row["mode"]);req(hashfile(dest)==(row["bytes"],row["sha256"])and ident(dest)["mode"]==row["mode"]and ident(dest)["nlink"]==1,"every logical bytes and mode")
     restored.append(dict(original=row["original"],restored=str(dest),bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"],new_physical=ident(dest)))
    temporary.unlink()
  rd.finish()
 req(manifest is not None and seen=={"manifest.json"}|{"blobs/"+h for h in blobrows},"complete tar population")
 req(rd.n==idx["uncompressed_tar"]["bytes"]and rd.h.hexdigest()==idx["uncompressed_tar"]["sha256"],"whole uncompressed tar")
 req(rd.cn==idx["original_capture_archive"]["bytes"]and rd.ch.hexdigest()==idx["original_capture_archive"]["sha256"],"byte-exact original preset1 capture recreated")
 req(len(restored)==5539 and sum(r["bytes"]for r in restored)==466098703,"all logical population")
 for p,r in inputs.items():req(ident(Path(p))==r["physical"]and hashfile(Path(p))[1]==r["sha256"],"public part stability")
 for row in restored:req(ident(Path(row["restored"]))==row["new_physical"]and hashfile(Path(row["restored"]))==(row["bytes"],row["sha256"]),"all final restored identities/bytes")
 req(len({(r["new_physical"]["device"],r["new_physical"]["inode"])for r in restored})==len(restored),"no hard-linked logical originals")
 for path,row in sorted(manifest["directories"].items(),key=lambda kv:len(Path(kv[0]).parts),reverse=True):
  d=O/"originals"/path.lstrip("/");req(d.is_dir(),"restored recorded directory");d.chmod(row["mode"])
 (O/"restored-input-map.json").write_bytes(enc({"schema":"heptatorch.capacity.restored-input-map.v1","files":sorted(restored,key=lambda r:r["original"])}))
 (O/"transport-readback.json").write_bytes(enc(inputs))
 report=dict(schema="heptatorch.capacity.complete-restore.v1",status="PASS_ALL_5539_LOGICAL_ORIGINALS_RESTORED",logical_files=5539,logical_bytes=466098703,unique_blobs=3272,archive_sha256=ARCHIVE,manifest_sha256=MANIFEST,whole_tar_sha256=rd.h.hexdigest(),original_capture_archive_byte_exact_recreated=True,all_logical_bytes_modes_and_fresh_identities=True,old_physical_identity_transferred=False,source33_qualified=False,strict_pair_qualified=False,original35_qualified=False,default_promoted=False,compiler_executed=False,native_executed=False,torch_executed=False,elapsed_seconds=time.monotonic()-start)
 (O/"report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
