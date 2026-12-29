"""Verify an exact raw-byte archive; never execute native code or compare tensors."""
import argparse,base64,hashlib,io,json,struct,zlib
from pathlib import Path
MAGIC=b"R47RAW01"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,s):
 if not v:raise AssertionError(s)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def verify_stream(stream,meta):
 zh=hashlib.sha256();dh=hashlib.sha256();zs=0;ds=0;de=zlib.decompressobj()
 def chunks():
  nonlocal zs,ds
  while True:
   z=stream.read(65536)
   if not z:break
   zs+=len(z);zh.update(z);need(zs<=meta["compressed"]["bytes"],"compressed upper bound")
   pending=z
   while pending:
    b=de.decompress(pending,1048576);pending=de.unconsumed_tail
    need(not de.unused_data,"single zlib stream")
    if b:
     ds+=len(b);dh.update(b);need(ds<=meta["decoded"]["bytes"],"decoded upper bound");yield b
   need(not(de.eof and stream.tell()<meta["compressed"]["bytes"]),"no compressed suffix")
  tail=de.flush()
  if tail:ds+=len(tail);dh.update(tail);need(ds<=meta["decoded"]["bytes"],"decoded flush bound");yield tail
  need(de.eof and not de.unused_data and not de.unconsumed_tail,"complete single zlib stream")
 it=iter(chunks());buf=bytearray();ended=False
 def take(n):
  nonlocal ended
  need(0<=n<=1048576,"bounded decoded read")
  while len(buf)<n and not ended:
   try:buf.extend(next(it))
   except StopIteration:ended=True
  need(len(buf)>=n,"complete decoded member");v=bytes(buf[:n]);del buf[:n];return v
 need(take(8)==MAGIC,"raw archive magic")
 n=struct.unpack("<Q",take(8))[0];need(n<=1048576,"bounded member manifest")
 raw=take(n);need(pin(raw)==meta["member_manifest"],"whole member manifest");manifest=json.loads(raw)
 need(manifest["schema"]=="r47.original3043.canonical-exact-raw-members.v1","member manifest schema")
 members=manifest["members"];need(members==meta["members"],"complete original member identities")
 need(len({x["name"]for x in members})==len(members),"unique logical members")
 verified=[]
 for e in members:
  left=e["bytes"];hh=hashlib.sha256()
  while left:
   b=take(min(left,1048576));hh.update(b);left-=len(b)
  need(hh.hexdigest()==e["sha256"],"whole original member "+e["name"])
  verified.append(dict(name=e["name"],bytes=e["bytes"],sha256=e["sha256"]))
 while not ended:
  try:buf.extend(next(it))
  except StopIteration:ended=True
 need(not buf,"no decoded suffix")
 need(dict(bytes=zs,sha256=zh.hexdigest())==meta["compressed"],"whole compressed identity")
 need(dict(bytes=ds,sha256=dh.hexdigest())==meta["decoded"],"whole decoded identity")
 return dict(status="PASS_EXACT_RAW_ORIGINAL_MEMBER_INTEGRITY",members=verified,member_count=len(verified),original_bytes=sum(x["bytes"]for x in verified),compressed=meta["compressed"],decoded=meta["decoded"],native_executed=False,comparison_executed=False,qualification=False)
def verify_transport(index_path):
 index_path=Path(index_path);index=json.loads(index_path.read_bytes());root=index_path.parent
 need(index["schema"]=="r47.original3043.canonical-raw-transport.v1","transport schema")
 parts=[]
 for e in index["parts"]:
  need(Path(e["name"]).name==e["name"],"portable part basename")
  b=(root/e["name"]).read_bytes();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole transport part")
  need(b.endswith(b"\n")and b.count(b"\n")==1,"one transport LF");parts.append(b[:-1])
 compressed=base64.b64decode(b"".join(parts),validate=True);need(pin(compressed)==index["archive"]["compressed"],"reconstructed compressed identity")
 return verify_stream(io.BytesIO(compressed),index["archive"])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--index",default=str(Path(__file__).with_name("ARTIFACT_INDEX.json")));a=ap.parse_args()
 print(json.dumps(verify_transport(a.index),sort_keys=True),flush=True)
if __name__=="__main__":main()
