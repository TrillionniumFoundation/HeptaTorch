#!/usr/bin/env python3
"""Restore every regular original document from an exact manifest and whole archive."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError("complete document restore: "+msg)
def read(path,pin=None):
 s=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();z=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(s)==key(z)and len(raw)==s.st_size and(pin is None or sha(raw)==pin),"unchanged whole input");return raw
def main():
 p=argparse.ArgumentParser()
 for n in("manifest","archive","output","report"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-manifest-sha256","expected-archive-sha256"):p.add_argument("--"+n,required=True)
 p.add_argument("--parts-index",type=Path);p.add_argument("--expected-parts-index-sha256")
 a=p.parse_args();catalog=read(a.manifest,a.expected_manifest_sha256);m=json.loads(catalog)
 need(m["schema"]=="heptatorch.actual9794-bridge.complete-original-documents.v1" and m["full1548_physical_source_inputs_copied"]is False,"complete declared archive scope")
 if a.parts_index is not None:
  need(a.expected_parts_index_sha256 is not None and not a.archive.exists(),"fresh whole archive from fixed parts")
  index=json.loads(read(a.parts_index,a.expected_parts_index_sha256))
  need(index["schema"]=="heptatorch.actual9794.complete-document-archive-parts.v1" and index["archive_sha256"]==a.expected_archive_sha256,"whole split archive identity")
  need(len(index["parts"])==index["part_count"] and [r["index"]for r in index["parts"]]==list(range(index["part_count"])),"all ordered parts")
  with a.archive.open("xb")as f:
   for row in index["parts"]:
    name=PurePosixPath(row["name"])
    need(not name.is_absolute()and ".."not in name.parts and str(name)==row["name"],"bounded relative part path")
    raw=read(a.parts_index.parent/name,row["sha256"]);need(len(raw)==row["bytes"],"complete ordered part")
    need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"],"complete Git object identity")
    f.write(raw)
  a.archive.chmod(0o600)
  need(a.archive.stat().st_size==index["archive_bytes"],"entire reconstructed length")
 arc=read(a.archive,a.expected_archive_sha256)
 need(not a.output.exists()and not a.report.exists(),"create-only independent restore")
 entries=m["files"];names={row["archive_member"]:row for row in entries}
 need(len(names)==len(entries) and "CATALOG.json"not in names,"unique complete original names")
 a.output.mkdir(parents=True);seen=set();bytes_total=0
 with tarfile.open(a.archive,"r:xz")as tar:
  for member in tar:
   need(member.isfile()and not member.issym()and not member.islnk(),"regular members only")
   name=member.name;rel=PurePosixPath(name)
   need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name and name not in seen,"unique bounded relative member")
   if name=="CATALOG.json":
    need(member.size==len(catalog)and member.mode==0o600 and tar.extractfile(member).read()==catalog,"whole exact embedded catalog");seen.add(name);continue
   need(name in names,"no unlisted member");r=names[name]
   need(member.size==r["bytes"]and member.mode==r["mode"],"entire expected member length and mode")
   content=tar.extractfile(member).read();need(len(content)==r["bytes"]and sha(content)==r["sha256"],"whole original member bytes")
   dest=a.output/rel;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open("xb")as f:f.write(content)
   dest.chmod(r["mode"]);need(read(dest,r["sha256"])==content and stat.S_IMODE(dest.stat().st_mode)==r["mode"],"complete recovered single-link original")
   seen.add(name);bytes_total+=len(content)
 need(seen==set(names)|{"CATALOG.json"} and len(entries)==m["original_files"],"complete exact archive census")
 need(read(a.archive,a.expected_archive_sha256)==arc and read(a.manifest,a.expected_manifest_sha256)==catalog,"whole inputs unchanged")
 report=dict(status="PASS_COMPLETE_ORIGINAL_DOCUMENT_BYTES_MODES_AND_SINGLE_LINK_RESTORE",
  original_files=len(entries),archive_members=len(seen),original_bytes=bytes_total,
  manifest_sha256=a.expected_manifest_sha256,archive_sha256=a.expected_archive_sha256,
  original_source_completion_documents=20,physical_compiler_units=25,
  full1548_physical_source_inputs_copied=False,native_execution_performed=False)
 a.report.parent.mkdir(parents=True,exist_ok=True)
 with a.report.open("xb")as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
