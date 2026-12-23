#!/usr/bin/env python3
import argparse,base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,expected=None):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink path");s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link input");b=p.read_bytes();need(s.st_size==len(b),"complete input")
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"exact input bytes")
 return b
ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output",required=True);ap.add_argument("--report",required=True);a=ap.parse_args()
P=Path(a.package).absolute();O=Path(a.output).absolute();R=Path(a.report).absolute();indexraw=read(P/"ARCHIVE.json");need(hashlib.sha256(indexraw).hexdigest()==a.inputs_sha256,"fixed archive index");idx=json.loads(indexraw)
need(idx["schema"]=="heptatorch.nograd-full-history.archive.r42.v1","archive schema");need(not O.exists()and not R.exists()and O not in R.parents,"new output and outside report")
expected_files=sorted(["ARCHIVE.json"]+list(idx["files"]));actual=[]
for directory,dirs,files in os.walk(P,followlinks=False):
 need(not any((Path(directory)/n).is_symlink()for n in dirs),"ordinary package directories");actual.extend(str((Path(directory)/n).relative_to(P))for n in files)
need(sorted(actual)==expected_files,"exact archive package membership")
parts={n:read(P/n,v)for n,v in idx["files"].items()}
def decode(group):
 b64=b"".join(parts[n]for n in idx[group]["parts"]);raw=base64.b64decode(b"".join(b64.split()),validate=True);need(pin(raw)==idx[group]["compressed"],"whole compressed stream "+group);return raw
archive=decode("archive");manifest_raw=gzip.decompress(decode("manifest"));need(pin(manifest_raw)==idx["manifest"]["decoded"],"complete manifest");manifest=json.loads(manifest_raw);expected=manifest["files"]
need(len(expected)==idx["member_count"]and sum(v["bytes"]for v in expected.values())==idx["member_bytes"],"complete member population")
need(os.statvfs(O.parent).f_bavail*os.statvfs(O.parent).f_frsize>idx["member_bytes"]+100000000,"space for complete restore")
O.mkdir(mode=0o700);seen={}
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
 for member in tf:
  name=member.name;relative=PurePosixPath(name);need(not relative.is_absolute()and".."not in relative.parts and str(relative)==name,"safe archive path")
  need(member.isfile()and not member.islnk()and not member.issym()and name in expected and name not in seen,"exact ordinary member")
  v=expected[name];need(member.size==v["bytes"]and member.mode==v["mode"],"declared size and mode");b=tf.extractfile(member).read(v["bytes"]+1);need(pin(b)=={k:v[k]for k in("bytes","sha256")},"full member bytes")
  p=O.joinpath(*relative.parts);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
  os.chmod(p,v["mode"]);need(read(p)==b,"full restored readback");seen[name]=v
need(seen==expected,"complete exact restored population")
for name,v in expected.items():need(pin(read(O/name))=={k:v[k]for k in("bytes","sha256")},"final complete byte check")
report={"schema":"heptatorch.nograd-full-history.restore.r42.v1","status":"PASS_ALL_HISTORY_MEMBERS_RESTORED_AND_READBACK","member_count":len(seen),"member_bytes":idx["member_bytes"],"archive":idx["archive"]["compressed"],"manifest":idx["manifest"]["decoded"],"native_executed":False,"original_inode_ids_claimed_restored":False}
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();R.parent.mkdir(parents=True,exist_ok=True)
with R.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
need(read(R)==b,"restore report readback");print(json.dumps({"status":report["status"],"report":{"path":str(R),**pin(b)},"files":len(seen),"bytes":idx["member_bytes"]}),flush=True)
