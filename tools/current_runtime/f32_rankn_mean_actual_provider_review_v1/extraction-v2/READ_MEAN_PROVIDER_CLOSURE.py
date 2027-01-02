#!/usr/bin/env python3
"""Read complete frozen mean provider closure. No HIA evaluation."""
import argparse,hashlib,json,os,re,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
cpu=time.process_time();wall=time.monotonic()
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.stat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular input');return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
inputs={}
def read(p,w):
 a=physical(p);b=p.read_bytes();need(physical(p)==a,'stable input');q=pin(b);need(all(q[k]==w[k]for k in('bytes','sha256')),'exact input pin');inputs[str(p)]=(a,q);return b
def write(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole output')
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def doc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
ap=argparse.ArgumentParser();ap.add_argument('--package',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
profile=read(a.package/'PROFILE.json',dict(bytes=63981,sha256='5027d890063ef75a8c036b22598f350f845a1a1bebc3b1cc1e6c6981b694e2a9'));p=json.loads(profile)
relative='source82/tools/current_runtime/source/runtime.hepta';raw=read(a.package/relative,p['files'][relative]);text=raw.decode();bodies={}
for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n',text,re.M):
 need(m[1]not in bodies,'unique definition');bodies[m[1]]=m[0]
need(len(bodies)==p['source_counts']['functions']==4740,'complete definition census')
core_population=len(bodies);providers={}
units=[(n,w)for n,w in p['files'].items()if n.startswith('source82/tools/current_runtime/source/units/')and n.endswith('.hepta')]
need(len(units)==64,'complete original64 provider units')
for relative,w in units:
 unit=read(a.package/relative,w).decode()
 for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n',unit,re.M):
  name=m[1];body=m[0];need(name not in providers,'unique all64 provider')
  if name in bodies:need(bodies[name]==body,'whole runtime/unit body equality')
  else:bodies[name]=body
  providers[name]=relative
need(set(providers)==set(bodies),'all complete bodies have exact source units')
edges={}
for name,body in bodies.items():
 edges[name]=[]
 for line in body.splitlines():
  if re.match(r'\s+[A-Za-z_][A-Za-z0-9_]*:[^=]+ = call\(',line):
   callee=json.loads(line[line.index('{'):])['function'];need(callee in bodies,'complete direct callee '+callee);edges[name].append(callee)
roots=['native_softmax_exact_div','fromu','rankn_lookup','sum32_rankn_tensor_v1','publish_tensor','finish_command'];need(all(x in bodies for x in roots),'fixed providers')
seen=set();todo=list(roots)
while todo:
 n=todo.pop()
 if n not in seen:seen.add(n);todo.extend(edges[n])
order=[];active=set();done=set()
def visit(n):
 need(n not in active,'acyclic provider closure')
 if n in done:return
 active.add(n)
 for v in edges[n]:visit(v)
 active.remove(n);done.add(n);order.append(n)
for n in roots:visit(n)
need(done==seen,'exact closure');a.output.mkdir(parents=True,exist_ok=False)
context=dict(schema='heptatorch.mean-actual-provider-complete-context.v1',profile=pin(profile),runtime=pin(raw),roots=roots,providers={n:providers[n]for n in sorted(seen)},bodies={n:bodies[n]for n in sorted(seen)},calls={n:edges[n]for n in sorted(seen)})
content=doc(context);cp=write(a.output/'COMPLETE_PROVIDER_CONTEXT.json',content);packed=zlib.compress(content,9);zp=write(a.output/'COMPLETE_PROVIDER_CONTEXT.json.zlib',packed)
d=zlib.decompressobj();rebuilt=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and rebuilt==content,'complete zlib inverse')
names=roots+['divf','mish_log32_divf_r46_v1','mish_log32_fromu_r46_v1','rankn_previous_public_node','rankn_previous_valid','rankn_valid','rankn_descriptor_valid','rankn_shape_base','rankn_stride_base','rankn_to_copy_offset','tnew','alloc','hold_release']
kp=write(a.output/'KEY_PROVIDER_BODIES.json',doc(dict(schema='heptatorch.mean-actual-key-provider-context.v1',runtime=pin(raw),bodies={n:bodies[n]for n in names if n in bodies})))
ip=write(a.output/'COMPLETE_PROVIDER_INDEX.json',doc(dict(schema='heptatorch.mean-provider-closure-index.v1',roots=roots,members=[dict(name=n,content=pin(bodies[n].encode()),callees=edges[n])for n in sorted(seen)],topological_order=order,complete_context=cp,compressed_context=zp)))
for path,(observed,w)in inputs.items():need(physical(Path(path))==observed and pin(Path(path).read_bytes())==w,'whole inputs unchanged')
report=dict(schema='heptatorch.mean-provider-extraction.actual-report.v1',status='PASS_COMPLETE_FIXED_SOURCE_PROVIDER_CLOSURE_READ_ONLY',profile=pin(profile),runtime=pin(raw),whole_runtime_definitions=core_population,all64_definitions=len(bodies),source_units=len(units),roots=roots,closure_definitions=len(seen),direct_edges=sum(len(edges[n])for n in seen),all_direct_targets_defined=True,acyclic=True,context=cp,compressed_context=zp,index=ip,key_bodies=kp,input_bindings_before_after_equal=[dict(path=n,content=w,physical_decimal_strings=s)for n,(s,w)in inputs.items()],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),HIA_VM_execution=False,native_execution=False,Torch_execution=False)
rp=write(a.output/'REPORT.json',doc(report));print(json.dumps(dict(status=report['status'],closure_definitions=len(seen),report=rp,context=cp,compressed_context=zp,key_bodies=kp,index=ip)))
