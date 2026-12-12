from pathlib import Path
import hashlib,json
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");O=B/"tensor-contiguous-memory-format-draft-v1/model-v1"
paths=sorted(O.glob("case-*/failure.json"));out=[]
for p in paths[:5]:
 raw=p.read_bytes();j=json.loads(raw);out.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),index=j["index"],spec=j["spec"],traceback=j["traceback"],frames=j["frames"],last_owner=j["last_owner"]))
r=dict(current_cases=len(list(O.glob("case-*"))),current_failures=len(paths),first_failures=out)
p=B/"tensor-contiguous-memory-format-draft-v1/model-first-failures-readback-v1.json"
with p.open("x")as f:json.dump(r,f,indent=2,sort_keys=True);f.write("\n")
print(json.dumps(r,sort_keys=True))
