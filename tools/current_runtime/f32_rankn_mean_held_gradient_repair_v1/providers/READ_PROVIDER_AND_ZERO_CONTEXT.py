import gzip,hashlib,json,re,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
cpu=time.process_time();wall=time.monotonic()
P=Path("/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/package")
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1/held-gradient-lifecycle-static-v1")
Q.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
raw=(P/"source82/tools/current_runtime/source/runtime.hepta").read_bytes()
assert pin(raw)=={"bytes":16563035,"git_blob_sha":"ee7e3a2de6090fa12ab13c8065078116149cae49","sha256":"12b5cf78d7eff6f6d8263946cf9d57afc8032d1b3750e0b8040b6ae7b6ba0555"}
matches=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw.decode(),re.S))
fn={m[1]:m[0] for m in matches};assert len(fn)==len(matches)==4755
calls={n:re.findall(r'"function":"([A-Za-z0-9_]+)"',b) for n,b in fn.items()}
closure={"owned_rankn_adam_plain"}
while True:
 new=closure|{k for n in closure for k in calls[n]}
 assert new<=fn.keys()
 if new==closure:break
 closure=new
targets=sorted(n for n in fn if re.search(r"zero_?grad|grad.*zero",n))
selected=set(closure)|set(targets)
layers=[]
for i in range(2):
 new={k for n in selected for k in calls[n]}
 assert new<=fn.keys()
 selected|=new;layers.append(sorted(new))
d=dict(schema="heptatorch.held-gradient.complete-provider-and-zero-lifecycle-static.v1",runtime=pin(raw),complete_plain_closure=sorted(closure),zero_targets=targets,layers=layers,functions={n:dict(content=pin(fn[n].encode()),complete_body=fn[n])for n in sorted(selected)},model_executed=False,native_executed=False)
b=enc(d);z=gzip.compress(b,compresslevel=9,mtime=0)
(Q/"CONTEXT.json.gz").write_bytes(z);assert gzip.decompress((Q/"CONTEXT.json.gz").read_bytes())==b
report=dict(schema="heptatorch.held-gradient.complete-provider-and-zero-lifecycle-static-report.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_READ_ONLY",runtime=pin(raw),complete_plain_closure=len(closure),zero_targets=targets,complete_functions=len(selected),artifact=dict(path=str(Q/"CONTEXT.json.gz"),content=pin(z),decoded=pin(b)),limits=dict(CPU_seconds=10,alarm_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,model_executed=False,native_executed=False)
r=enc(report);(Q/"REPORT.json").write_bytes(r)
print(json.dumps(dict(report=pin(r),**report),sort_keys=True,allow_nan=False))
