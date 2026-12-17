import base64,gzip,hashlib,json,re
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-saved3125-transport-v1")
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=json.loads(gzip.decompress((D/"whole-function-transfer.json.gz").read_bytes()))
pool={}
for t in p["targets"]:
 for s in t["segments"]:
  if "literal" in s:
   raw=s.pop("literal");h=pin(raw.encode())
   if h["sha256"] in pool:assert pool[h["sha256"]]["content"]==raw
   else:pool[h["sha256"]]=dict(content=raw,**h)
   s["literal_sha256"]=h["sha256"]
p["literals"]=pool;p["schema"]="heptatorch.current-saved3125.whole-function-lossless-transfer.v2"
base=(D/"sources/3056.hepta").read_bytes()
pat=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
bm={m[1].decode():m[0] for m in pat.finditer(base)}
for t in p["targets"]:
 restored=b"".join(bm[s["base_function"]] if "base_function" in s else pool[s["literal_sha256"]]["content"].encode() for s in t["segments"])
 assert restored==(D/"sources"/t["path"]).read_bytes() and pin(restored)=={k:t[k] for k in ("bytes","sha256")}
raw=(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode();gz=gzip.compress(raw,9,mtime=0)
(D/"whole-function-transfer-v2.json.gz").write_bytes(gz)
summary=dict(status="PASS_V2_COMPLETE_RECONSTRUCTION_ALL_FIVE_SOURCES",compressed=pin(gz),uncompressed=pin(raw),unique_literals=len(pool))
(D/"transport-v2-check.json").write_text(json.dumps(summary,sort_keys=True,indent=2)+"\n")
print(json.dumps(summary))
