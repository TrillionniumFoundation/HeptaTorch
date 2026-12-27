"""Read a bounded lossless record bundle. Paths are identity keys, never destinations."""
import base64,hashlib,json,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def load(here,read):
 index=json.loads(read(here/"RECORDS.json"),object_pairs_hook=unique);parts=[]
 for e in index["parts"]:
  b=read(here/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};parts.append(b)
 encoded=b"".join(parts);assert pin(encoded)==index["base64"];packed=base64.b64decode(encoded,validate=True);assert pin(packed)==index["packed"]
 dec=zlib.decompressobj();raw=dec.decompress(packed,index["decoded"]["bytes"]+1);assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==index["decoded"]
 data=json.loads(raw,object_pairs_hook=unique);pool={}
 for k,v in data["pool"].items():
  b=base64.b64decode(v["base64"],validate=True);assert pin(b)==v["pin"]and k==str(len(b))+"-"+pin(b)["sha256"];pool[k]=b
 assert len(data["records"])==index["records"]and len(pool)==index["unique"]
 assert sum(len(pool[k])for k in data["records"].values())==index["logical_bytes"]
 assert set(data["records"].values())==set(pool)
 def recorded(e):
  assert e["path"]in data["records"],e["path"]
  b=pool[data["records"][e["path"]]];assert pin(b)=={k:e[k]for k in("bytes","sha256")},e["path"];return b
 return recorded,dict(records=index["records"],unique=index["unique"],logical_bytes=index["logical_bytes"],decoded=index["decoded"])
