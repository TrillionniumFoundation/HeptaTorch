#!/usr/bin/env python3
"""Whole completed-directory custody. Reads every original byte; no model rerun."""
import argparse,base64,gzip,hashlib,json,os,pathlib,stat,time,zipfile
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def write(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source",type=pathlib.Path,required=True);ap.add_argument("--output",type=pathlib.Path,required=True);a=ap.parse_args()
 need(a.source.is_dir() and not a.output.exists(),"closed source and new archive directory")
 a.output.mkdir(parents=True);started=time.monotonic();members=[];paths=sorted(a.source.rglob("*"))
 need(all(not p.is_symlink() for p in paths),"no symlink")
 files=[p for p in paths if p.is_file()];need(files,"complete nonempty inventory")
 zpath=a.output/"complete.zip"
 with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for p in files:
   before=physical(p);need(stat.S_ISREG(before["mode"]),"regular original file")
   raw=p.read_bytes();after=physical(p);need(before==after,"physical original stable")
   name=p.relative_to(a.source).as_posix();row=dict(path=name,**pin(raw),physical_before=before,physical_after=after)
   if name.endswith(".gz"):
    decoded=gzip.decompress(raw);row["decoded"]=pin(decoded)
   z.writestr(name,raw);members.append(row)
 names=[r["path"] for r in members];need(len(names)==len(set(names)),"all names unique")
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==names and len(z.infolist())==len(files),"whole ordered ZIP census")
  for r in members:
   raw=z.read(r["path"]);need(pin(raw)=={k:r[k]for k in("bytes","sha256","git_blob_sha")},"full member CRC/SHA/Git/EOF")
   r["zip_crc32"]=z.getinfo(r["path"]).CRC
 rawzip=zpath.read_bytes();zipid=pin(rawzip)
 index=dict(schema="heptatorch.complete-source-diagnostic-custody.v1",source=str(a.source),ZIP=zipid,
  members=members,member_count=len(members),decoded_file_bytes=sum(r["bytes"]for r in members),whole_crc_sha_git_eof=True,
  native_or_model_rerun=False,elapsed_seconds=time.monotonic()-started,parts=[])
 for i,offset in enumerate(range(0,len(rawzip),262144)):
  body=rawzip[offset:offset+262144];name="part-%03d.json"%i
  content=enc(dict(schema="heptatorch.complete-zip-byte-part.v1",whole_ZIP=zipid,index=i,offset=offset,chunk=pin(body),content_base64=base64.b64encode(body).decode()))
  write(a.output/name,content);index["parts"].append(dict(path=name,**pin(content),offset=offset,chunk=pin(body)))
 rebuilt=b"".join(base64.b64decode(json.loads((a.output/r["path"]).read_bytes())["content_base64"],validate=True)for r in index["parts"])
 need(rebuilt==rawzip,"entire partition inverse")
 write(a.output/"INDEX.json",enc(index));print(json.dumps(dict(ZIP=zipid,members=len(members),parts=len(index["parts"]),index=pin((a.output/"INDEX.json").read_bytes()),elapsed_seconds=time.monotonic()-started),sort_keys=True))
if __name__=="__main__":main()
