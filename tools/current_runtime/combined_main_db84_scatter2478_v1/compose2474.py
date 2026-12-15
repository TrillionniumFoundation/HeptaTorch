#!/usr/bin/env python3
"""Compose exact main689bc 2394 and exact combined2393 without changing their numerical kernels."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
PINS={
'base':{'bytes':7203447,'sha256':'42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450','git_blob_sha1':'49030de85dd3831220a6e6bb1dd408f78176fc95'},
'main':{'bytes':7477254,'sha256':'896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3','git_blob_sha1':'dc6a12137cbe2d94b923fd9b7c8fa3547421c677'},
'extension':{'bytes':7436812,'sha256':'08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892','git_blob_sha1':'bc4be021d402e40c36e74bd778346fd2c09c0ec4'}}
HELPER={'bytes':9493,'sha256':'9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7','git_blob_sha1':'e9df6ff3ea4a94f1cdb9f5e5b68d72e64a8d2e56'}
MAIN_CHANGES=['command','partial_check_node','gradient_direct','private_tensor','expm1_previous_incoming_describe','scalar_previous_incoming_mark_preserve_targets','partial_apply_node','rankn_descriptor_valid','rankn_adview_common_private_base','rankn_triidx60012_previous_command']
ROOT_CHANGES=['command','saved_release','so_audit_records','optimizer_audit']
REBASE='saved_adleaf60001_previous_command'
F=re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n',re.M)
CALL=re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"')
HEADER=re.compile(rb'^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:external\(\)|entry\([^)]*\))\n')
TARGETS={60001:'saved_adleaf60001_command',60002:'rankn_narrow_copy_command',60003:'rankn_select_backward60003_command',60004:'rankn_slice_backward60004_command',60005:'rankn_diagonal_backward60005_command',60006:'rankn_select_scatter60006_command',60007:'rankn_slice_scatter60007_command',60010:'rankn_triangle60010_command',60011:'triangle60011_command',60012:'rankn_triidx60012_command',60013:'rankn_triwrite60013_overlap_command',60014:'rankn_strided60014_command',60015:'strided60015_command'}
def need(v,message):
 if not v:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p,expected=None):
 a=p.lstat();need(p.is_file()and not p.is_symlink(),'ordinary input')
 b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns),'whole input stable')
 if expected is not None:need(pin(b)==expected,'all three whole input identities: '+str(p))
 return b
def functions(b):
 m=list(F.finditer(b));r={x[1].decode():x[0]for x in m};need(len(r)==len(m)==len(re.findall(rb'^fn ',b,re.M)),'complete unique functions');return r
def once(b,old,new):
 need(b.count(old)==1,'one complete substitution');return b.replace(old,new,1)
def renamed(b,old,new):return once(b,('fn '+old+'(').encode(),('fn '+new+'(').encode())
def abi(b):
 m=HEADER.match(b);need(m is not None,'full header')
 return dict(parameters=[x.split(b':')[1].decode()for x in m[2].split(b',')if x],results=m[3].decode().split(',')if m[3]else[],effects=m[4].decode().split(',')if m[4]else[])
def external(f):return sorted(set(m[1].decode()for b in f.values()for m in CALL.finditer(b))-set(f))
def save(p,b):
 with p.open('xb')as f:f.write(b)
 return pin(b)
def jsonbytes(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def route(f,opcode):
 """Evaluate only the statically pinned const/getr/branch router spine. No product state."""
 path=[];terminals=set(TARGETS.values())
 def run(name,args,depth):
  need(depth<256,'finite router depth')
  if name in terminals:return name
  body=f[name].decode();m=re.match(r'fn [^(]+\(([^)]*)\).* entry\(([^)]*)\)\n',body);need(m is not None,'router entry')
  params=[x.split(':')[0]for x in m[1].split(',')if x];env=dict(zip(params,args));blocks={}
  current=None
  for line in body.splitlines()[1:]:
   if line.startswith('block '):
    z=re.fullmatch(r'block ([^(]+)\(([^)]*)\)',line);current=z[1];blocks[current]=([x.split(':')[0]for x in z[2].split(',')if x],[])
   elif current is not None and line!='end':blocks[current][1].append(line.strip())
  label=m[2];values=args;path.append(name)
  for step in range(256):
   parameters,lines=blocks[label];need(len(parameters)==len(values),'router block argument count');env.update(zip(parameters,values))
   jump=None
   for line in lines:
    if line.startswith('ret('):return env[line[4:-1]]
    if line.startswith('branch '):
     z=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line);need(z is not None,'branch syntax')
     k=2 if env[z[1]] else 4;jump=(z[k],[env[x]for x in z[k+1].split(',')if x]);break
    if line.startswith('jump '):
     z=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line);jump=(z[1],[env[x]for x in z[2].split(',')if x]);break
    z=re.fullmatch(r'(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',line);need(z is not None,'only explicit router instruction: '+line)
    var,op,operands,meta=z.groups();vals=[env[x]for x in operands.split(',')if x];md=json.loads(meta)if meta else{}
    if op=='const':value=md['value']
    elif op=='call':
     callee=md['function']
     if callee=='getr':need(vals==['r','rec'],'opcode getter only');value=opcode
     else:value=run(callee,vals,depth+1)
    elif op.startswith('compare.'):
     value={'eq':lambda:vals[0]==vals[1],'ne':lambda:vals[0]!=vals[1],'lt':lambda:vals[0]<vals[1],'le':lambda:vals[0]<=vals[1],'gt':lambda:vals[0]>vals[1],'ge':lambda:vals[0]>=vals[1]}[op.split('.')[1]]()
    elif op=='bool.or':value=vals[0]or vals[1]
    elif op=='bool.and':value=vals[0]and vals[1]
    else:raise ValueError('unmodelled router instruction: '+op)
    env[var]=value
   need(jump is not None,'router branch terminates');label,values=jump
  raise ValueError('router control-flow bound')
 target=run('command',['r','o','s','rec','at','floor'],0)
 need(target==TARGETS[opcode],'exact declared public target')
 return dict(opcode=opcode,functions=path,target=target,source_only=True)
def compose(base,main,extension,helper):
 raw={n:read(p,PINS[n])for n,p in [('base',base),('main',main),('extension',extension)]}
 hraw=read(helper,HELPER);spec=importlib.util.spec_from_file_location('fixed_source_checker',helper);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);need(read(helper,HELPER)==hraw,'helper unchanged through import')
 f={n:functions(b)for n,b in raw.items()};b,m,e=f['base'],f['main'],f['extension']
 need([len(b),len(m),len(e)]==[2313,2394,2393],'exact complete parent populations')
 cm=[n for n in b if m[n]!=b[n]];ce=[n for n in b if e[n]!=b[n]]
 need(cm==MAIN_CHANGES and ce==ROOT_CHANGES,'exact complete changed parents')
 ma=[n for n in m if n not in b];ea=[n for n in e if n not in b]
 need(len(ma)==81 and len(ea)==80 and not(set(ma)&set(ea)),'disjoint additions')
 need(set(cm)&set(ce)=={'command'},'only dispatcher conflict')
 for n in b:need(abi(b[n])==abi(m[n])==abi(e[n]),'every common ABI: '+n)
 graft=renamed(m['command'],'command',REBASE)
 need(e[REBASE]==renamed(b['command'],'command',REBASE),'complete prior extension fallback exactly base command')
 added={n:(graft if n==REBASE else e[n])for n in ea}
 product=raw['main'];edits=[]
 for n in ce:
  edits.append(dict(function=n,before=m[n].decode(),after=e[n].decode(),before_pin=pin(m[n]),after_pin=pin(e[n])))
  product=once(product,m[n],e[n])
 suffix=b''.join(added.values());product+=suffix;a=functions(product)
 need(len(a)==2474 and set(a)==set(m)|set(e),'exact complete union')
 need([n for n in m if a[n]!=m[n]]==ce,'2390 main bodies unchanged')
 need(all(a[n]==e[n]for n in ea if n!=REBASE),'79 original extension additions unchanged')
 need(all(a[n]==e[n]for n in ce),'three audit/dispatch grafts exact')
 need(all(a[n]==e[n]for n in e if n.startswith(('rankn_select_scatter60006_','rankn_slice_scatter60007_'))),'sixdtype60006 and F3260007 full bodies exact')
 need(external(a)==external(m)==external(e),'unchanged full external ABI set')
 for n in ce+ea:h.check_function(n,a[n])
 for n,v in a.items():
  need(all(x[1].decode()in a or x[1].decode()in external(a)for x in CALL.finditer(v)),'all calls resolve')
 recovered_main=product[:-len(suffix)]
 for n in reversed(ce):recovered_main=once(recovered_main,e[n],m[n])
 need(recovered_main==raw['main'],'complete main inverse including all nonfunction bytes')
 recovered_root=product
 for n in reversed(ma):recovered_root=once(recovered_root,m[n],b'')
 for n in reversed(cm):
  if n!='command':recovered_root=once(recovered_root,m[n],b[n])
 recovered_root=once(recovered_root,graft,e[REBASE])
 need(recovered_root==raw['extension'],'complete root inverse including all nonfunction bytes')
 routes={str(op):route(a,op)for op in TARGETS}
 main_routes={str(op):route(m,op)for op in TARGETS if op>=60010}
 extension_routes={str(op):route(e,op)for op in TARGETS if op<=60007 or op in (60010,60012)}
 inverse=dict(schema='heptatorch.main689bc-combined2474.whole-inverse.v1',main_replacements=edits,extension_added_order=ea,extension_added_original_full={n:e[n].decode()for n in ea},single_fallback_rebase=dict(function=REBASE,before=e[REBASE].decode(),after=graft.decode(),before_pin=pin(e[REBASE]),after_pin=pin(graft)),main_added_order=ma,main_added_full={n:m[n].decode()for n in ma},main_ancestor_replacements={n:dict(before=b[n].decode(),after=m[n].decode())for n in cm},whole_main_recovered=pin(recovered_main),whole_extension_recovered=pin(recovered_root))
 lock=dict(schema='heptatorch.main689bc-combined2474.source-lock.v1',fixed_main_commit='689bc38ec08b911f6a2d8569a60ce26cd173d7ca',parents=PINS,helper=HELPER,composer=pin(Path(__file__).read_bytes()),product=pin(product),functions=2474,qualification=dict(cold=None,ELF=None,native=None,pure=None,official=None,original35=None,default_promotion=False))
 report=dict(schema='heptatorch.main689bc-combined2474.source-report.v1',status='PASS_WHOLE_SOURCE_COMPOSITION_ONLY',parents=PINS,source=pin(product),functions=2474,main_functions=2394,extension_functions=2393,common_functions=2313,main_bodies_unchanged=2390,extension_new_bodies_unchanged=79,only_rebased_addition=REBASE,main_changed=ce,main_added=ea,all_common_abi_equal=True,full_external_set=external(a),all_function_pins={n:pin(v)for n,v in a.items()},all_function_abis={n:abi(v)for n,v in a.items()},full_call_graph={n:sorted(set(x[1].decode()for x in CALL.finditer(v)))for n,v in a.items()},router_paths=routes,original_main_router_paths=main_routes,original_root_router_paths=extension_routes,complete_main_inverse=True,complete_root_inverse=True,qualification=lock['qualification'],limits=dict(block_parameters=16,results=3,objects=64,link_input_bytes=33554432,image_bytes=16777216,stack_path_bytes=8384512),semantic_limits=['Saved60001 original F32 rank0..4 leaf domain unchanged','main60015 F32 rank5..64 direct contiguous leaf domain unchanged; noncanonical singleton gradient layouts unqualified','root60006 six dtype canonical-fullstorage noAD domain unchanged','root60007 F32 canonical-fullstorage noAD domain unchanged','No parent execution qualification is transferred'])
 for n,p in [('base',base),('main',main),('extension',extension)]:need(read(p,PINS[n])==raw[n],'complete parent stable after composition')
 return product,inverse,lock,report
def main():
 p=argparse.ArgumentParser()
 for n in ('base','main','extension','helper','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();product,inverse,lock,report=compose(a.base,a.main,a.extension,a.helper);a.output.mkdir(parents=True,exist_ok=False)
 pins={'aggregate.hepta':save(a.output/'aggregate.hepta',product)}
 for n,v in [('whole-inverse.json',inverse),('source-lock.json',lock),('source-report.json',report)]:pins[n]=save(a.output/n,jsonbytes(v))
 print(json.dumps(dict(status=report['status'],files=pins,functions=report['functions'],routes=report['router_paths'],qualification=lock['qualification']),sort_keys=True))
if __name__=='__main__':main()
