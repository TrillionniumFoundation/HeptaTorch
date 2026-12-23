#!/usr/bin/env python3
"""New recovery generator; exact v18 plus six upstream bodies, no native tools."""
import argparse,copy,hashlib,itertools,json,os,stat,sys,types
from pathlib import Path
V18='4ba57cbd675bbf778b7efa34b706b4928d0678ea237549a31c3d648aff0c9b52'
V19='d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee'
V19M='5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
P=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
MOVED=('u1524_rankn_fill_address','rankn_checked_linear_offset','rankn_as_strided_vjp_base_nan')
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def read(p):
 with p.open('rb')as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 s={k:str(getattr(a,k))for k in P};need(s=={k:str(getattr(z,k))for k in P}=={k:str(getattr(p.lstat(),k))for k in P},'stable read')
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and len(b)==a.st_size,'ordinary complete input')
 return b,{'bytes':len(b),'sha256':sha(b),'physical':s}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'full write')
 need(p.read_bytes()==b,'writeback');return {'bytes':len(b),'sha256':sha(b)}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists(),'fresh absolute output')
 root=Path(__file__).resolve().parent;watch={}
 def checked(path,digest=None):
  b,s=read(path);need(digest is None or sha(b)==digest,'pin '+str(path))
  if str(path)in watch:need(watch[str(path)]==(b,s),'repeat read')
  watch[str(path)]=(b,s);return b
 br=checked(a.basis/'tools/current_runtime/build.py',BUILDER);B=types.ModuleType('pinned_builder');B.__file__=str(a.basis/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 base=a.basis/'tools/current_runtime/source';mr=checked(base/'manifest.json');manifest=json.loads(mr)
 runtime,units,before=B.check_sources(manifest,base,checked);need(sha(runtime)==V18,'exact v18 source')
 parsed=B.parse_source(runtime);defs=dict(parsed['definitions']);delta=json.loads(checked(root/'upstream/SOURCE_DELTA.json'));need(len(delta['functions'])==6,'six deltas')
 for change in delta['functions']:
  name=change['name'];old=checked(root/change['old'],change['old_pin']['sha256']);new=checked(root/change['new'],change['new_pin']['sha256'])
  need(defs[name]==old and len(old)==change['old_pin']['bytes']and len(new)==change['new_pin']['bytes'],'whole function input');defs[name]=new
 header=runtime[:runtime.index(next(iter(parsed['definitions'].values())))]
 transformed=header+b''.join(defs[n]for n in parsed['definitions'])
 need(len(transformed)==13104209 and sha(transformed)==V19,'exact recovered v19 aggregate')
 target=B.parse_source(transformed);need(target['functions']==3964,'same function membership');inverse=dict(defs)
 for change in delta['functions']:inverse[change['name']]=checked(root/change['old'])
 need(header+b''.join(inverse[n]for n in parsed['definitions'])==runtime,'complete aggregate inverse')
 need(all(defs[n]==body for n,body in parsed['definitions'].items()if n not in {x['name']for x in delta['functions']}),'3958 other functions unchanged')
 providers={}
 for entry,raw,up in units:
  for name in up['exports']:providers[name]=up['definitions'][name] if entry['name']in B.SUPPORT else defs[name]
 baseline_order={e['name']:list(p['definitions'])for e,r,p in units if e['name']not in B.SUPPORT}
 old_owner={f:u for u,fs in baseline_order.items()for f in fs}
 need(old_owner[MOVED[0]]==old_owner[MOVED[2]]=='alpha_view_partition_r40_v1'and old_owner[MOVED[1]]=='scan3920v1_07','exact original movement owners')
 chosen=None;attempts=[]
 for movement in ((MOVED[1],MOVED[0],MOVED[2]),):
  order=copy.deepcopy(baseline_order)
  for name in movement:order[old_owner[name]].remove(name);order['scan3920v1_06'].append(name)
  data={'runtime.hepta':transformed};m=copy.deepcopy(manifest);m.pop('expected_native_sha256',None)
  m['runtime'].update(sha256=V19,functions=target['functions'],blocks=target['blocks'],instructions=target['instructions'])
  for i,(entry,raw,up)in enumerate(units):
   if entry['name']in B.SUPPORT:new=raw
   else:
    ns=order[entry['name']];local=set(ns);calls=set()
    for name in ns:calls.update(x.decode('ascii')for x in B.CALL.findall(defs[name]))
    imports=sorted(calls-local)
    new=raw.split(b'\n',1)[0]+b'\nexports('+','.join(ns).encode('ascii')+b')\n'
    new+=b''.join(providers[n].split(b'\n',1)[0].split(b' entry(',1)[0]+b' external()\n'for n in imports)
    new+=b''.join(defs[n]for n in ns)
   data[entry['path']]=new;m['units'][i]['sha256']=sha(new)
  for name in ('rankn-f64-complex-native-r41-v1',):
   m['name']=name;encoded=js(m);attempts.append({'move_order':movement,'name':name,'manifest_sha256':sha(encoded)})
   if sha(encoded)==V19M:chosen=(copy.deepcopy(m),data,order,movement);break
  if chosen:break
 need(chosen is not None,'recovered layout mismatch: '+json.dumps(attempts))
 m,data,order,movement=chosen
 def mb(path,digest):
  b=data[str(path.relative_to(base))];need(sha(b)==digest,'memory source pin');return b
 _,new_units,after=B.check_sources(m,base,mb)
 calls=sum(sum(n.decode('ascii')in up['imports']for n in B.CALL.findall(raw))for _,raw,up in new_units)
 need(calls==32764,'exact original call census')
 for fn,body in target['definitions'].items():
  names=[]
  for line in body.splitlines():
   if line.startswith(b'block '):
    params=line.split(b'(',1)[1].rsplit(b')',1)[0];names.extend(x.strip().split(b':',1)[0]for x in params.split(b',')if x.strip())
   elif b' = ' in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
  names=[n for n in names if n!=b'_']
  need(len(names)==len(set(names)),'complete SSA uniqueness '+fn)
 for path,(b,s)in watch.items():need(read(Path(path))==(b,s),'all inputs stable')
 a.output.mkdir(parents=True,exist_ok=False);outputs={}
 for rel in ['tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py']:outputs[rel]=write(a.output/rel,checked(a.basis/rel))
 for rel,b in data.items():outputs['tools/current_runtime/source/'+rel]=write(a.output/'tools/current_runtime/source'/rel,b)
 outputs['tools/current_runtime/source/manifest.json']=write(a.output/'tools/current_runtime/source/manifest.json',js(m))
 for path,(b,s)in watch.items():need(read(Path(path))==(b,s),'all inputs unchanged after output')
 report={'schema':'heptatorch.rankn-f64-complex-joint.recovered-composition.r41.v1','status':'PASS_SOURCE_COMPOSITION_ONLY','recovery_new_generator':True,'old_executor_trace_reconstructed':False,'runtime_pin_restored':True,'manifest_pin_restored':False,'original_lost_manifest_sha256':'946934cb95309c2c44eabeb3a22aee8fabc275bc672aaefff7ca5f7e3190048d','recovery_layout':'r2 canonical upstream appended move order','changed_functions':[x['name']for x in delta['functions']],'added_functions':[],'unchanged_whole_functions':3958,'complete_aggregate_inverse':True,'movement_order':movement,'external_calls':calls,'source_check':after,'limits':B.LIMITS,'ssa_unique_functions':3964,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'native_executions':0,'runtime_qualified':False}
 write(a.output/'SOURCE_INPUTS.json',js({'schema':'heptatorch.rankn-f64-complex-joint.source-inputs.r41.v1','files':outputs}))
 write(a.output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime_sha256':sha(transformed),'manifest_sha256':sha(js(m)),'external_calls':calls,'movement_order':movement},sort_keys=True))
if __name__=='__main__':main()
