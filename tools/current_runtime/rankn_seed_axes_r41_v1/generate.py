#!/usr/bin/env python3
"""Preserve native seed strides and per-group sum dispatch across up to 64 axes."""
import argparse,hashlib,json,sys,types
from pathlib import Path
BEFORE='d74a132cf765ece24a26d8c38997ebd29210e2b19d43d4cd9a96ef5c66bafd51'
MANIFEST='90967427942c6dd20b6b54e8a077883b61467b9f24d0bf7c3dcbee9427068bdf'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
FUNCTIONS={'r41_rankn_f64_reduce_seed_axis','r41_rankn_f64_seed_domain'}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists(),'fresh absolute output')
 package=Path(__file__).resolve().parent;ap=package.parent/'rankn_f64_complex_joint_r41_v1/apply.py';ar=ap.read_bytes();need(sha(ar)==APPLIER,'fixed stable source I/O')
 A=types.ModuleType('fixed_io');A.__file__=str(ap);exec(compile(ar,str(ap),'exec'),A.__dict__);watch={}
 def read(p,digest=None):
  b,s=A.read(p);need(digest is None or sha(b)==digest,'exact input pin')
  if str(p)in watch:need(watch[str(p)]==(b,s),'stable repeat')
  watch[str(p)]=(b,s);return b
 read(ap,APPLIER);read(Path(__file__).resolve());patch=json.loads(read(package/'PATCH.json'));need(set(patch['functions'])==FUNCTIONS,'two complete functions only')
 bp=a.basis/'tools/current_runtime/build.py';br=read(bp,BUILDER);B=types.ModuleType('fixed_builder');B.__file__=str(bp);exec(compile(br,str(bp),'exec'),B.__dict__)
 sr=a.basis/'tools/current_runtime/source';mr=read(sr/'manifest.json',MANIFEST);m=json.loads(mr)
 runtime,units,before=B.check_sources(m,sr,read);need(sha(runtime)==BEFORE,'frozen tracked-seed aggregate')
 parsed=B.parse_source(runtime);pairs={}
 for name,entry in patch['functions'].items():
  old=entry['before'].encode('ascii');new=entry['after'].encode('ascii')
  need(parsed['definitions'][name]==old and runtime.count(old)==1,'complete original function '+name)
  need(B.CALL.findall(old)==B.CALL.findall(new),'identical complete ordered callsites '+name)
  pairs[name]=(old,new)
 newruntime=runtime
 for name,(old,new)in pairs.items():newruntime=newruntime.replace(old,new,1)
 need(sha(newruntime)==patch['after_runtime_sha256'],'fixed target aggregate');np=B.parse_source(newruntime)
 need(np['signatures']==parsed['signatures']and np['functions']==3964 and np['definitions'].keys()==parsed['definitions'].keys(),'unchanged full ABI and function order')
 need({n for n,b in np['definitions'].items()if b!=parsed['definitions'][n]}==FUNCTIONS,'exact whole function change set')
 inverse=newruntime
 for name,(old,new)in reversed(list(pairs.items())):need(inverse.count(new)==1,'unique complete inverse');inverse=inverse.replace(new,old,1)
 need(inverse==runtime,'complete aggregate inverse')
 data={'runtime.hepta':newruntime};manifest=json.loads(mr);manifest['name']='rankn-seed-axes-r41-v1';manifest['runtime'].update(sha256=sha(newruntime),instructions=np['instructions'],blocks=np['blocks'])
 changed_units=[]
 for i,(entry,raw,up)in enumerate(units):
  target=raw
  for name,(old,new)in pairs.items():
   if name in up['definitions']:need(target.count(old)==1,'unique complete unit function');target=target.replace(old,new,1)
  if target!=raw:changed_units.append(entry['name'])
  data[entry['path']]=target;manifest['units'][i]['sha256']=sha(target)
 def mb(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'memory target pin');return b
 _,target_units,after=B.check_sources(manifest,sr,mb)
 calls=sum(sum(n.decode()in up['imports']for n in B.CALL.findall(raw))for _,raw,up in target_units)
 need(calls==32068 and before['module_dependencies']==after['module_dependencies'],'same full DAG and external call census')
 for name,body in np['definitions'].items():
  names=[]
  for line in body.splitlines():
   if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
   elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
  names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'complete SSA '+name)
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all input bytes and nine physical fields unchanged')
 a.output.mkdir(parents=True,exist_ok=False);outputs={}
 for rel in ('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py'):outputs[rel]=A.write(a.output/rel,read(a.basis/rel))
 for rel,b in data.items():outputs['tools/current_runtime/source/'+rel]=A.write(a.output/'tools/current_runtime/source'/rel,b)
 outputs['tools/current_runtime/source/manifest.json']=A.write(a.output/'tools/current_runtime/source/manifest.json',js(manifest))
 need(len(outputs)==46,'exact 46 source/tool outputs')
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'input identities unchanged after source publication')
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':'heptatorch.rankn-seed-axes.source-inputs.r41.v1','files':{n:{k:v for k,v in row.items()if k!='physical'}for n,row in outputs.items()}}))
 report={'status':'PASS_SOURCE_ONLY','schema':'heptatorch.rankn-seed-axes.generate.r41.v1','changed_functions':sorted(FUNCTIONS),'added_functions':[],'unchanged_functions':3962,'complete_ssa_functions':3964,'whole_function_inverse':True,'complete_aggregate_inverse':True,'ordered_callsites_unchanged':True,'external_calls':calls,'remaining_calls':32768-calls,'limits':B.LIMITS,'module_dag_unchanged':True,'changed_units':changed_units,'source_check':after,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':{'bytes':len(newruntime),'sha256':sha(newruntime)},'manifest':{'bytes':len(js(manifest)),'sha256':sha(js(manifest))},'external_calls':calls,'instructions':np['instructions'],'changed_units':changed_units},sort_keys=True))
if __name__=='__main__':main()
