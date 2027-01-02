import gzip,hashlib,json,os,re,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
started=time.monotonic();cpu=time.process_time()
P=Path("/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/package")
Q=Path("/home/qq/HeptaTorch-work/precision-mean-backward-case04-public53-r75-v1/held-gradient-context-v1")
Q.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(n,b):
 p=Q/n;p.write_bytes(b);assert p.read_bytes()==b;return dict(path=str(p),content=pin(b))
raw=(P/"source82/tools/current_runtime/source/runtime.hepta").read_bytes()
assert len(raw)==16563035 and pin(raw)["sha256"]=="12b5cf78d7eff6f6d8263946cf9d57afc8032d1b3750e0b8040b6ae7b6ba0555"
matches=list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw.decode(),re.S))
fn={m[1]:m[0] for m in matches};assert len(fn)==len(matches)==4755
targets=["scanad3845_gradient","ranknmmad3128_gradient","tracked_gradient_value_r54_v1","scanad3845_private_gradient","scanad3845_unbind","node_release","node_retain","scanad3845_previous_tensor_row_release","tensor_row_release","so_audit","gradient_unbind","owned_rankn_adam_plain","owned_rankn_adam_geometry","owned_rankn_adam_counts","sum32_rankn_accumulate_leaf_v2","sum32_rankn_accumulate_v2","gradient_object_command","gradient_assign","scanad3845_previous_gradient_unbind"]
targets=[n for n in targets if n in fn]
calls={n:re.findall(r'"function":"([A-Za-z0-9_]+)"',b)for n,b in fn.items()}
callers={n:[k for k,v in calls.items()if n in v]for n in targets}
selected=set(targets)
for n in ["scanad3845_gradient","ranknmmad3128_gradient","tracked_gradient_value_r54_v1"]:selected.update(callers[n])
layers=[sorted(selected)]
for i in range(2):
 new={x for n in selected for x in calls[n]if x in fn};selected.update(new);layers.append(sorted(new))
units={}
for p in sorted((P/"source82/tools/current_runtime/source/units").glob("*.hepta")):
 b=p.read_bytes();t=b.decode();defs=re.findall(r"(?m)^fn ([A-Za-z0-9_]+)\(",t)
 present=[n for n in selected if n in defs]
 if present:units[p.name]=dict(content=pin(b),declarations=len(re.findall(r"(?m)^(?:external )?fn ",t)),assignments=len(re.findall(r"(?m)^  [^\n]* = ",t)),selected=sorted(present))
obj=dict(schema="heptatorch.mean-case04.held-gradient.complete-readonly-context.v1",runtime=pin(raw),targets=targets,callers=callers,layers=layers,functions={n:dict(content=pin(fn[n].encode()),complete_body=fn[n])for n in sorted(selected)},units=units,native_executed=False,VM_executed=False)
data=enc(obj);z=gzip.compress(data,mtime=0);assert gzip.decompress(z)==data
files=[emit("CONTEXT.json.gz",z)];files[0]["decoded"]=pin(data)
report=dict(status="PASS_COMPLETE_READONLY_CONTEXT",runtime=pin(raw),selected_functions=len(selected),files=files,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started)
assert report["CPU_seconds"]<10 and report["wall_seconds"]<15
r=emit("REPORT.json",enc(report));print(json.dumps(dict(report=r,**report)));signal.alarm(0)
