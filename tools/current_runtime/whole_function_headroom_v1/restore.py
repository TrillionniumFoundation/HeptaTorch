#!/usr/bin/env python3
"""Restore every selected source-record artifact; no old physical identity is reused."""
import argparse,base64,gzip,hashlib,json,stat,tarfile
from pathlib import Path,PurePosixPath
def require(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(root,name):
 q=PurePosixPath(name);require(not q.is_absolute()and q.parts and ".."not in q.parts and str(q)==name and "\\"not in name,"unsafe relative member")
 p=root.joinpath(*q.parts)
 for ancestor in(p,*p.parents):
  if ancestor==root.parent:break
  require(not ancestor.is_symlink(),"symlink in output")
 return p
def file_sha(p):
 h=hashlib.sha256()
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def restore(package,output):
 package=package.resolve(strict=True);output=output.resolve();output.mkdir(parents=True,exist_ok=False)
 index=json.loads((package/"data-index.json").read_bytes());require(index["schema"]=="heptatorch.function-headroom.transport.v1","transport schema")
 archive=output/"source-records.tar.gz";total=0;digest=hashlib.sha256()
 with archive.open("xb")as f:
  for row in index["parts"]:
   p=safe(package,row["path"]);b=p.read_bytes();require(len(b)==row["bytes"]and sha(b)==row["sha256"],"whole text transport")
   require(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_oid"],"Git blob identity")
   require(b.endswith(b"\n"),"canonical base64 newline");raw=base64.b64decode(b[:-1],validate=True);require(base64.b64encode(raw)+b"\n"==b,"canonical whole base64")
   require(row["raw_offset"]==total and len(raw)==row["raw_bytes"]and sha(raw)==row["raw_sha256"],"decoded transport")
   f.write(raw);digest.update(raw);total+=len(raw)
 require(total==index["archive_bytes"]and digest.hexdigest()==index["archive_sha256"],"whole archive identity")
 originals=output/"records";originals.mkdir();seen=set();expected=None;manifest=None
 with archive.open("rb")as source:
  with gzip.GzipFile(fileobj=source,mode="rb")as gz:
   with tarfile.open(fileobj=gz,mode="r|")as tar:
    for member in tar:
     require(member.isfile()and member.name not in seen,"regular unique member");seen.add(member.name)
     target=safe(originals,member.name);target.parent.mkdir(parents=True,exist_ok=True)
     stream=tar.extractfile(member)
     if member.name=="manifest.json":
      require(expected is None and len(seen)==1,"manifest must be first");raw=stream.read()
      require(len(raw)==index["manifest_bytes"]and sha(raw)==index["manifest_sha256"]and member.mode==0o644,"manifest full identity")
      manifest=json.loads(raw);expected={r["path"]:r for r in manifest["files"]};require(len(expected)==len(manifest["files"])==index["files"],"manifest population")
      with target.open("xb")as f:f.write(raw)
      target.chmod(0o644);continue
     require(expected is not None and member.name in expected,"unexpected member")
     row=expected[member.name];require(member.size==row["bytes"]and member.mode==row["mode"],"member size/mode")
     h=hashlib.sha256();n=0
     with target.open("xb")as f:
      for raw in iter(lambda:stream.read(1048576),b""):f.write(raw);h.update(raw);n+=len(raw)
     require(n==row["bytes"]and h.hexdigest()==row["sha256"],"complete member bytes");target.chmod(row["mode"])
   while gz.read(1048576):pass
 require(seen==set(expected)|{"manifest.json"},"complete archive population")
 for row in expected.values():
  p=safe(originals,row["path"]);require(p.stat().st_size==row["bytes"]and file_sha(p)==row["sha256"]and stat.S_IMODE(p.stat().st_mode)==row["mode"],"whole restored member readback")
 require(sum(r["bytes"]for r in expected.values())==index["logical_bytes"],"complete logical bytes")
 report={"schema":"heptatorch.function-headroom.source-input-restoration.v1","status":"PASS_SELECTED_RECORDS_RESTORED","archive_sha256":index["archive_sha256"],"files":len(expected),"logical_bytes":index["logical_bytes"],"gzip_CRC_and_EOF_checked":True,"all_bytes_and_modes":True,"restored_files_have_new_physical_identities":True,"baseline_runtime_and_units_included":True,"native_objects_and_image_included":False,"native_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
 (output/"restoration-report.json").write_bytes(enc(report));return originals,report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();_,report=restore(Path(__file__).resolve().parent,a.output);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
