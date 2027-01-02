#!/usr/bin/env python3
"""Read complete frozen clone/typed-copy provider closure. No HIA evaluation."""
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
profile=read(a.package/'PROFILE.json',dict(bytes=68093,sha256='4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd'));p=json.loads(profile)
need(len(p['files'])==110,'complete110 listed payloads')
for relative,w in p['files'].items():read(a.package/relative,w)
relative='source82/tools/current_runtime/source/runtime.hepta';raw=read(a.package/relative,p['files'][relative]);text=raw.decode();bodies={}
for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n',text,re.M):
 need(m[1]not in bodies,'unique definition');bodies[m[1]]=m[0]
need(len(bodies)==p['source_counts']['functions']==4740,'complete definition census')
core_population=len(bodies);core_bodies=bodies;bodies={};providers={};modules={};exports={};by_name={};edges={};resolution=[]
units=[(n,w)for n,w in p['files'].items()if n.startswith('source82/tools/current_runtime/source/units/')and n.endswith('.hepta')]
need(len(units)==64,'complete original64 provider units')
pattern=r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n'
for relative,w in units:
 unit=read(a.package/relative,w).decode();lines=unit.splitlines();module=lines[0].split()[-1]
 need(module not in modules,'unique module identity')
 declarations={m[1]:m[0]for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* external\(\)$',unit,re.M)}
 local={}
 for m in re.finditer(pattern,unit,re.M):
  name=m[1];body=m[0];key=module+'::'+name;need(name not in local,'unique module-local provider')
  local[name]=key;bodies[key]=body;providers[key]=relative;by_name.setdefault(name,[]).append(key)
 em=re.fullmatch(r'exports\((.*)\)',lines[1]);need(em is not None,'explicit complete module exports')
 exported=[]if not em[1]else em[1].split(',')
 for name in exported:
  need(name in local,'export has complete local body '+module+'::'+name);need(name not in exports,'unique exported ABI '+name);exports[name]=local[name]
 modules[module]=dict(local=local,externals=declarations,exported=exported)
core_matches={}
for name,body in core_bodies.items():
 matches=[k for k in by_name.get(name,[])if bodies[k]==body]
 need(len(matches)==1,'exact whole core runtime provider '+name);core_matches[name]=matches[0]
def abi(header):
 m=re.fullmatch(r'fn [A-Za-z_][A-Za-z0-9_]*\(([^)]*)\)( -> \([^)]*\) effects\([^)]*\)) (?:entry\([^)]*\)|external\(\))',header)
 need(m is not None,'complete ABI header')
 return ([v.split(':',1)[1]for v in m[1].split(',')]if m[1]else[],m[2])
for key,body in bodies.items():
 module=key.split('::',1)[0];m=modules[module];edges[key]=[]
 for line in body.splitlines():
  if re.match(r'\s+[A-Za-z_][A-Za-z0-9_]*:[^=]+ = call\(',line):
   callee=json.loads(line[line.index('{'):])['function']
   if callee in m['local']:target=m['local'][callee];kind='local'
   else:
    need(callee in m['externals'],'explicit external declaration '+key+' -> '+callee)
    need(callee in exports,'complete exported provider '+callee);target=exports[callee];kind='external'
    need(abi(m['externals'][callee])==abi(bodies[target].splitlines()[0]),'complete external ABI '+callee)
   edges[key].append(target);resolution.append(dict(caller=key,callee=callee,target=target,kind=kind))
def unique(name):
 need(name in exports or len(by_name.get(name,[]))==1,'unambiguous requested provider '+name)
 return exports[name]if name in exports else by_name[name][0]
root_names=sorted(n for n in by_name if 'memory_format_'in n)
need('native_memory_format_clone_command'in root_names,'public143 full provider exists')
root_names+=['halfclone2806_clone_structure','halfclone2806_node_valid']
roots=[unique(n)for n in root_names]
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
context=dict(schema='heptatorch.lowp-clone-actual-provider-complete-context.v1',profile=pin(profile),runtime=pin(raw),roots=roots,providers={n:providers[n]for n in sorted(seen)},resolution=[x for x in resolution if x['caller']in seen],bodies={n:bodies[n]for n in sorted(seen)},calls={n:edges[n]for n in sorted(seen)})
content=doc(context);cp=write(a.output/'COMPLETE_PROVIDER_CONTEXT.json',content);packed=zlib.compress(content,9);zp=write(a.output/'COMPLETE_PROVIDER_CONTEXT.json.zlib',packed)
d=zlib.decompressobj();rebuilt=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and rebuilt==content,'complete zlib inverse')
names=root_names+['half_dtype_audit','gradient_leaf_state_r53_v1','rankn_previous_public_node','public_node','private_tensor','rankn_valid','rankn_descriptor_valid','rankn_shape_base','rankn_stride_base','rankn_to_copy_offset','tnew','alloc','hold_release']
kp=write(a.output/'KEY_PROVIDER_BODIES.json',doc(dict(schema='heptatorch.lowp-clone-actual-key-provider-context.v1',runtime=pin(raw),bodies={n:bodies[unique(n)]for n in names if n in by_name},providers={n:unique(n)for n in names if n in by_name})))
ip=write(a.output/'COMPLETE_PROVIDER_INDEX.json',doc(dict(schema='heptatorch.lowp-clone-provider-closure-index.v1',roots=roots,members=[dict(name=n,content=pin(bodies[n].encode()),callees=edges[n])for n in sorted(seen)],topological_order=order,complete_context=cp,compressed_context=zp)))
for path,(observed,w)in inputs.items():need(physical(Path(path))==observed and pin(Path(path).read_bytes())==w,'whole inputs unchanged')
report=dict(schema='heptatorch.lowp-clone-provider-extraction.actual-report.v1',status='PASS_COMPLETE_FIXED_SOURCE_PROVIDER_CLOSURE_READ_ONLY',profile=pin(profile),runtime=pin(raw),whole_runtime_definitions=core_population,all64_definitions=len(bodies),source_units=len(units),core_whole_body_provider_matches=len(core_matches),duplicate_private_names={n:v for n,v in by_name.items()if len(v)>1},roots=roots,closure_definitions=len(seen),direct_edges=sum(len(edges[n])for n in seen),all_direct_targets_defined=True,acyclic=True,context=cp,compressed_context=zp,index=ip,key_bodies=kp,input_bindings_before_after_equal=[dict(path=n,content=w,physical_decimal_strings=s)for n,(s,w)in inputs.items()],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),HIA_VM_execution=False,native_execution=False,Torch_execution=False)
rp=write(a.output/'REPORT.json',doc(report));print(json.dumps(dict(status=report['status'],closure_definitions=len(seen),report=rp,context=cp,compressed_context=zp,key_bodies=kp,index=ip)))
