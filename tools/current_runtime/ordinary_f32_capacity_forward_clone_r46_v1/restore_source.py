import argparse,json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bundle_common import namespace,pin,read,put,safe
import base64,io,tarfile
def restore(root,output):
 root=Path(root);namespace(root);B=json.loads(read(root/"SOURCE_BUNDLE.json"));chunks=[]
 for item in B["shards"]:
  text=read(root/item["path"],item);assert text.endswith(b"\n")and b"\n"not in text[:-1]
  chunks.append(base64.b64decode(text[:-1],validate=True))
 archive=b"".join(chunks);assert pin(archive)==B["archive"];blobs={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as t:
  entries=t.getmembers();assert [x.name for x in entries]==B["archive_members"]and len(entries)==len(B["blobs"])
  for x in entries:
   safe(x.name);assert x.isfile()and not x.issym()and not x.islnk()and not x.pax_headers and x.uid==x.gid==0 and x.mode==0o644
   digest=x.name.removeprefix("blobs/");assert x.name=="blobs/"+digest and digest in B["blobs"]
   data=t.extractfile(x).read();assert len(data)==x.size and pin(data)==B["blobs"][digest];blobs[digest]=data
 assert set(blobs)==set(B["blobs"])
 output=Path(output);assert not output.exists()and not any(x.is_symlink()for x in output.parents);output.mkdir(parents=True)
 for name,e in B["files"].items():
  safe(name);data=blobs[e["sha256"]];assert pin(data)=={k:e[k]for k in("bytes","sha256")};put(output/name,data,e["mode"])
 from bundle_common import payload
 payload(output,root)
 return {"status":"PASS_EXACT_SOURCE_RESTORE","files":len(B["files"]),"blobs":len(blobs),"archive":B["archive"],"native_executed":False}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args();print(json.dumps(restore(Path(__file__).resolve().parent,a.output),sort_keys=True))
