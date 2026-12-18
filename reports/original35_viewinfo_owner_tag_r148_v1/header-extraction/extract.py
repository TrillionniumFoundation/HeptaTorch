import gzip,hashlib,json,os,re,stat,sys
from pathlib import Path
q=json.load(sys.stdin);source=Path(q["source"]);root=Path(q["root"])
assert sys.flags.isolated and not sys.flags.optimize and __debug__
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and p.resolve()==p and not p.is_symlink()
 b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return b
raw=read(source);assert pin(raw)==q["pin"]
header=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
pattern=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",re.M|re.S)
bodies={};cursor=len(header);assert raw.startswith(header)
for m in pattern.finditer(raw):
 assert m.start()==cursor and m[1].decode() not in bodies
 bodies[m[1].decode()]=m[0];cursor=m.end()
assert cursor==len(raw) and len(bodies)==3335 and header+b"".join(bodies.values())==raw
call=re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')
header_roots=("state_header","so_state_header");seen=set();pending=list(header_roots)
while pending:
 n=pending.pop()
 if n in seen:continue
 assert n in bodies;seen.add(n);pending.extend(x.decode() for x in call.findall(bodies[n]))
selected=set(q["roots"])|seen|{n for n in bodies if n.endswith("_previous_command_argument")}
assert selected<=set(bodies) and len(selected)<300
report=dict(schema="heptatorch.exact3335.header-and-route-whole-source-extract.r148.v1",status="PASS_COMPLETE_SELECTED_BODY_EXTRACTION_ONLY",source=dict(path=str(source),**pin(raw)),functions=3335,full_source_reassembled_exact=True,header_roots=list(header_roots),complete_header_call_closure=sorted(seen),roots=q["roots"],selected_functions=len(selected),bodies={n:dict(**pin(bodies[n]),calls=sorted(set(x.decode() for x in call.findall(bodies[n]))),text=bodies[n].decode()) for n in sorted(selected)},native_executed=False,Torch_executed=False,source_modified=False)
assert read(source)==raw
assert root.is_absolute() and root.resolve()==root and not root.exists()
root.mkdir();payload=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();packed=gzip.compress(payload,compresslevel=9,mtime=0)
(root/"report.json").write_bytes(payload);(root/"report.json.gz").write_bytes(packed)
summary=dict(status=report["status"],source=report["source"],functions=3335,selected_functions=len(selected),header_closure_functions=len(seen),report=pin(payload),gzip=pin(packed),path=str(root/"report.json.gz"),native_executed=False,Torch_executed=False)
(root/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
print(json.dumps(summary,sort_keys=True),flush=True)
