import base64,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
raw=sys.stdin.buffer.read();Q=json.loads(raw);D=Path(Q["stage"]);D.mkdir(parents=True,exist_ok=True)
assert str(D)=="/home/qq/HeptaTorch-work/r47-complex32-original-owner-model-numeric-v1/archive-portable-v1/transport"and not D.is_symlink()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=D/("INPUTS-"+str(Q["batch"]).zfill(3)+".json")
with p.open("xb")as f:f.write(raw)
assert p.read_bytes()==raw
rows=[]
for x in Q["pieces"]:
 assert "/"not in x["name"]and x["name"].startswith("piece-")
 b=base64.b64decode(x["data_base64"],validate=True);assert pin(b)=={k:x[k]for k in("bytes","sha256")}
 q=D/x["name"]
 with q.open("xb")as f:f.write(b)
 assert q.read_bytes()==b;rows.append(dict(path=str(q),**pin(b)))
print(json.dumps(dict(status="PASS_CREATE_ONLY_EXACT_ARCHIVE_TRANSPORT_PIECES",batch=Q["batch"],input=dict(path=str(p),**pin(raw)),pieces=rows,model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False),sort_keys=True),flush=True)
