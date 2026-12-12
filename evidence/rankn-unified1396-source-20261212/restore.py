#!/usr/bin/env python3
"""Restore all selected source/evidence originals; execute no runtime."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,lzma,stat,tarfile
EXPECTED={'schema': 'heptatorch.unified1396.archive.v1', 'archive': {'path': 'archive/complete-source-evidence.cas.tar.xz', 'bytes': 622240, 'sha256': 'c18f5429f961fe1c91ab5b5ac13fdc8e5811917b13048550ce0fb25f19927b7a', 'git_blob_sha1': '7346a1780a4842a81c86b735e0e9fe638c87751a'}, 'catalog': {'path': 'complete-members.json', 'bytes': 243966, 'sha256': '1c95fb73458c2c3ad25ab49ea312ea42f4bf94865f4d2d1deba26845dd3bdbae', 'git_blob_sha1': '2043e9e34c38aaa7fa2fb76e409d7f8180f3c770'}, 'original_files': 516, 'original_bytes': 30142419, 'unique_objects': 189, 'unique_bytes': 19832075}
def need(x,m):
 if not x:raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def gitsha(x):return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"single regular input")
 for q in p.parents:need(not q.is_symlink(),"no source symlink")
 r=p.read_bytes();z=p.lstat();need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable input");return r
def restore(evidence,output):
 evidence=Path(evidence).resolve();output=Path(output).absolute()
 need(not output.exists(),"new restore directory")
 for q in output.parents:need(not q.is_symlink(),"no output ancestor symlink")
 cr=read(evidence/"complete-members.json");need(len(cr)==EXPECTED["catalog"]["bytes"]and sha(cr)==EXPECTED["catalog"]["sha256"]and gitsha(cr)==EXPECTED["catalog"]["git_blob_sha1"],"complete exact catalog")
 c=json.loads(cr);rows=c["members"];need(len(rows)==EXPECTED["original_files"]and sum(x["bytes"]for x in rows)==EXPECTED["original_bytes"],"full original denominator")
 paths=set();expected={}
 for r in rows:
  p=PurePosixPath(r["restore_path"]);need(not p.is_absolute()and ".."not in p.parts and str(p)==r["restore_path"]and str(p)not in paths,"unique normalized restore path");paths.add(str(p))
  need(r["mode"]in("0o600","0o644","0o500","0o555","0o700","0o755","0o444"),"ordinary mode only")
  prior=expected.setdefault(r["sha256"],{"bytes":r["bytes"],"git_blob_sha1":r["git_blob_sha1"]});need(prior=={"bytes":r["bytes"],"git_blob_sha1":r["git_blob_sha1"]},"one exact object")
 need(len(expected)==EXPECTED["unique_objects"],"exact unique CAS census")
 ar=read(evidence/EXPECTED["archive"]["path"]);need(len(ar)==EXPECTED["archive"]["bytes"]and sha(ar)==EXPECTED["archive"]["sha256"]and gitsha(ar)==EXPECTED["archive"]["git_blob_sha1"],"whole immutable archive")
 output.mkdir(parents=True);cache=output/"_objects";cache.mkdir();seen=set()
 with lzma.open(evidence/EXPECTED["archive"]["path"],"rb")as compressed:
  with tarfile.open(fileobj=compressed,mode="r|")as tar:
   for item in tar:
    need(item.isfile()and item.name.startswith("objects/")and item.name.count("/")==1 and item.mode==0o444,"ordinary single object member")
    digest=item.name[8:];need(digest in expected and digest not in seen,"no unknown or repeated archive object")
    raw=tar.extractfile(item).read();meta=expected[digest]
    need(len(raw)==item.size==meta["bytes"]and sha(raw)==digest and gitsha(raw)==meta["git_blob_sha1"],"complete CAS object")
    with(cache/digest).open("xb")as stream:stream.write(raw)
    seen.add(digest)
 need(seen==set(expected),"no missing object")
 for row in rows:
  target=output/row["restore_path"];target.parent.mkdir(parents=True,exist_ok=True);raw=read(cache/row["sha256"])
  with target.open("xb")as stream:stream.write(raw)
  target.chmod(int(row["mode"],8));got=read(target)
  need(len(got)==row["bytes"]and sha(got)==row["sha256"]and gitsha(got)==row["git_blob_sha1"]and stat.S_IMODE(target.stat().st_mode)==int(row["mode"],8),"every restored byte and mode")
 restored={str(p.relative_to(output))for p in output.rglob("*")if p.is_file()and cache not in p.parents}
 need(restored==paths,"exact restore file census")
 return {"status":"PASS_COMPLETE_BYTES_MODES_AND_EXACT_CENSUS","restored_files":len(rows),"restored_bytes":sum(r["bytes"]for r in rows),"objects":len(seen),"archive_sha256":EXPECTED["archive"]["sha256"],"catalog_sha256":EXPECTED["catalog"]["sha256"],"product_executed":False}
def main():
 p=argparse.ArgumentParser();p.add_argument("--evidence",type=Path,default=Path(__file__).resolve().parent);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.evidence,a.output),sort_keys=True))
if __name__=="__main__":main()
