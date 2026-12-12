#!/usr/bin/env python3
"""Restore every catalogued original from the exact SOURCE_BUILD_ONLY CAS parts."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,lzma,os,stat,tarfile
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def stable(p,pin=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink(),"regular source")
 raw=p.read_bytes();z=p.lstat()
 need((a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(raw)==a.st_size,"unchanged whole input")
 need(pin is None or sha(raw)==pin,"complete input SHA");return raw
def rel(name):
 p=PurePosixPath(name);need(str(p)==name and not p.is_absolute()and ".."not in p.parts and "."not in p.parts,"normalized relative path");return p
def restore(index_path,output):
 index=json.loads(stable(index_path));need(index["schema"]=="heptatorch.rankn-source-cold.cas-index.v1","declared archive format")
 chunks=[]
 for row in index["parts"]:
  p=index_path.parent/str(rel(row["path"]));b=stable(p,row["sha256"]);need(len(b)==row["bytes"],"whole part length");chunks.append(b)
 archive=b"".join(chunks);need(len(archive)==index["bytes"]and sha(archive)==index["sha256"],"whole joined archive")
 catrow=index["catalog"];compressed=stable(index_path.parent/str(rel(catrow["path"])),catrow["sha256"])
 catalog_raw=lzma.decompress(compressed);need(len(catalog_raw)==catrow["raw_bytes"]and sha(catalog_raw)==catrow["raw_sha256"],"complete original catalog")
 catalog=json.loads(catalog_raw);need(len({r["path"]for r in catalog["files"]})==len(catalog["files"]),"unique original paths");needed={row["sha256"]for row in catalog["files"]};objects={};names=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tar:
  for m in tar:
   need(m.isfile()and m.name not in names and not m.linkname,"one regular archive member");names.add(m.name)
   stream=tar.extractfile(m);need(stream is not None,"member stream");raw=stream.read();need(len(raw)==m.size,"whole member")
   if m.name=="MANIFEST.json":need(raw==catalog_raw,"exact embedded/external catalog")
   else:
    n=str(rel(m.name));need(n.startswith("objects/")and len(n)==72,"CAS object member");h=n[8:]
    need(h in needed and sha(raw)==h,"all and only exact CAS bytes");objects[h]=raw
 need(names=={"MANIFEST.json"}|{"objects/"+h for h in needed}and set(objects)==needed,"whole CAS member set")
 output.mkdir(parents=True,exist_ok=False);restored=output/"originals";restored.mkdir()
 for row in catalog["files"]:
  original=PurePosixPath(row["path"]);need(original.is_absolute()and ".."not in original.parts,"absolute declared original")
  dst=restored.joinpath(*original.parts[1:]);need(dst not in restored.parents and restored in dst.parents,"inside fresh restore")
  raw=objects[row["sha256"]];need(len(raw)==row["bytes"],"original byte extent")
  dst.parent.mkdir(parents=True,exist_ok=True)
  with dst.open("xb")as f:f.write(raw)
  os.chmod(dst,row["mode"]);need(stable(dst,row["sha256"])==raw and stat.S_IMODE(dst.stat().st_mode)==row["mode"],"complete restored bytes/mode")
 for row in sorted(catalog["directories"],key=lambda x:len(PurePosixPath(x["path"]).parts),reverse=True):
  original=PurePosixPath(row["path"]);dst=restored.joinpath(*original.parts[1:]);dst.mkdir(parents=True,exist_ok=True);os.chmod(dst,row["mode"]);need(stat.S_IMODE(dst.stat().st_mode)==row["mode"],"restored directory mode")
 need({str(p.relative_to(restored))for p in restored.rglob("*")if p.is_file()}=={str(PurePosixPath(r["path"])).lstrip("/")for r in catalog["files"]},"complete restored file census")
 for row in catalog["files"]:
  dst=restored.joinpath(*PurePosixPath(row["path"]).parts[1:])
  need(len(stable(dst,row["sha256"]))==row["bytes"]and stat.S_IMODE(dst.stat().st_mode)==row["mode"],"all restored originals re-read")
 result=dict(status="PASS_COMPLETE_ORIGINAL_RESTORE",originals=len(catalog["files"]),original_bytes=sum(r["bytes"]for r in catalog["files"]),CAS_objects=len(objects),directories=len(catalog["directories"]),archive_sha256=index["sha256"],catalog_sha256=sha(catalog_raw),all_bytes_and_modes=True,native_or_compiler_executed=False)
 with(output/"restore-report.json").open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.index,a.output),sort_keys=True),flush=True)
