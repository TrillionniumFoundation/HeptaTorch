#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,stat,tarfile,io,zlib
from pathlib import Path,PurePosixPath
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def safe(s):
 p=PurePosixPath(s);need(not p.is_absolute()and".."not in p.parts and str(p)==s,"unsafe path");return p
def main(a):
 root=a.root.resolve();c=json.loads((root/"complete-selected-originals.json").read_bytes());d=c["archive"]
 chunks=[]
 for row in d["parts"]:
  b=(root/row["path"]).read_bytes();need(len(b)==row["text_bytes"]and sha(b)==row["text_sha256"],"part text")
  x=base64.b64decode(b,validate=True);need(len(x)==row["raw_bytes"]and sha(x)==row["raw_sha256"],"part raw");chunks.append(x)
 packed=b"".join(chunks);need(len(packed)==d["bytes"]and sha(packed)==d["sha256"],"whole archive")
 decoder=zlib.decompressobj(31);unpacked=decoder.decompress(packed)+decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one complete gzip member")
 expected={m["sha256"]:m["bytes"]for m in c["members"]};objects={}
 with tarfile.open(fileobj=io.BytesIO(unpacked),mode="r:")as t:
  for item in t:
   need(item.isfile()and item.name.startswith("objects/")and item.name.count("/")==1,"regular CAS member")
   h=item.name.split("/")[1];need(h in expected and h not in objects and item.size==expected[h],"exact CAS census")
   b=t.extractfile(item).read();need(len(b)==expected[h]and sha(b)==h,"complete CAS bytes");objects[h]=b
 need(set(objects)==set(expected),"all CAS present");a.output.mkdir(parents=True,exist_ok=False);seen=set()
 for m in c["members"]:
  name=m["archive_path"];safe(name);need(name not in seen,"duplicate original");seen.add(name)
  p=a.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(objects[m["sha256"]])
  os.chmod(p,m["mode"]);s=p.lstat()
  need(stat.S_ISREG(s.st_mode)and stat.S_IMODE(s.st_mode)==m["mode"]and len(p.read_bytes())==m["bytes"]and sha(p.read_bytes())==m["sha256"],"complete restore")
 actual={p.relative_to(a.output).as_posix()for p in a.output.rglob("*")if p.is_file()}
 need(actual==seen,"restored complete census")
 print(json.dumps({"status":"PASS_COMPLETE_SELECTED_RESTORE","members":len(seen),"objects":len(objects),"bytes":sum(m["bytes"]for m in c["members"])},sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
