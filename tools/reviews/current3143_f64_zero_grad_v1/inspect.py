import hashlib,json,re,stat,time
from pathlib import Path
P=Path("/tmp/HeptaTorch-current-f64-clone3131-source-v1/source/aggregate.hepta")
D=Path("/tmp/HeptaTorch-current3143-zero-grad-body-inspection-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
start=time.monotonic();raw=read(P)
assert pin(raw)==dict(bytes=10291637,sha256="7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c")
rx=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M);bodies={};cursor=len(b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n")
assert raw[:cursor]==b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
for m in rx.finditer(raw):
 assert m.start()==cursor and m[1].decode() not in bodies;bodies[m[1].decode()]=m[0];cursor=m.end()
assert cursor==len(raw) and len(bodies)==3143
calls={n:sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',b))) for n,b in bodies.items()}
zero_names=sorted(n for n in bodies if "zero" in n and "grad" in n)
direct=sorted(n for n in bodies if "zero_grad" in calls[n])
selected=set(zero_names)|set(direct)
closure=set();todo=["zero_grad"]
while todo:
 n=todo.pop()
 if n in closure:continue
 assert n in bodies;closure.add(n);todo.extend(k for k in calls[n] if k in bodies)
D.mkdir(exist_ok=False);records={}
for name in sorted(selected):
 b=bodies[name];p=D/(name+".hepta");p.write_bytes(b);records[name]=dict(path=str(p),**pin(b),calls=calls[name])
closure_raw=(json.dumps({n:bodies[n].decode() for n in sorted(closure)},sort_keys=True,indent=2)+"\n").encode()
(D/"whole-zero-grad-closure.json").write_bytes(closure_raw)
assert read(P)==raw
report=dict(schema="heptatorch.current3143.actual-zero-grad-body-inspection.v1",status="PASS_WHOLE_CURRENT_SOURCE_READ_ONLY",source=dict(path=str(P),**pin(raw)),functions=len(bodies),selected=records,direct_zero_grad_callers=direct,zero_gradient_functions=zero_names,complete_zero_grad_closure=dict(functions=len(closure),path=str(D/"whole-zero-grad-closure.json"),**pin(closure_raw)),all_source_bytes_unchanged=True,native_executed=False,elapsed_seconds=time.monotonic()-start)
(D/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report),flush=True)
