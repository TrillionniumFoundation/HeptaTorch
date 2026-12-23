#!/usr/bin/env python3
"""Admit tracked view seeds only through the complete existing descriptor validator."""
import argparse,collections,hashlib,json,sys,types
from pathlib import Path
BEFORE='edc94e4bca19b576e765427a0ab001d0c2c08cdf21893779c9336b3273d19424'
MANIFEST='2d83187954a061746ce1672283d491fcf704cfa57b1e63b0359f62f9d451d534'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
FUNCTIONS={'r41_rankn_external_seed_valid'}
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
 read(ap,APPLIER);read(Path(__file__).resolve());patch=json.loads(read(package/'PATCH.json'));need(set(patch['functions'])==FUNCTIONS,'one complete existing validator only')
 bp=a.basis/'tools/current_runtime/build.py';br=read(bp,BUILDER);B=types.ModuleType('fixed_builder');B.__file__=str(bp);exec(compile(br,str(bp),'exec'),B.__dict__)
 sr=a.basis/'tools/current_runtime/source';mr=read(sr/'manifest.json',MANIFEST);m=json.loads(mr)
 runtime,units,before=B.check_sources(m,sr,read);need(sha(runtime)==BEFORE,'frozen high-axis cumulative aggregate')
 parsed=B.parse_source(runtime);pairs={}
 for name,entry in patch['functions'].items():
  old=entry['before'].encode('ascii');new=entry['after'].encode('ascii')
  need(parsed['definitions'][name]==old and runtime.count(old)==1,'complete original function '+name)
  transformed=old
  for edit in patch['edits']:
   lhs=edit['before'].encode('ascii');rhs=edit['after'].encode('ascii');need(transformed.count(lhs)==1,'unique upstream literal hunk');transformed=transformed.replace(lhs,rhs,1)
  need(transformed==new and len(old)==3109 and len(new)==2226,'exact three-hunk whole-function transformation')
  inverse=new
  for edit in reversed(patch['edits']):
   lhs=edit['before'].encode('ascii');rhs=edit['after'].encode('ascii');need(inverse.count(rhs)==1,'unique inverse literal hunk');inverse=inverse.replace(rhs,lhs,1)
  need(inverse==old,'complete one-function inverse')
  oc=B.CALL.findall(old);nc=B.CALL.findall(new)
  need(collections.Counter(oc)-collections.Counter(nc)=={b'getw':5} and not collections.Counter(nc)-collections.Counter(oc),'exactly five removed getw callsites')
  retained=iter(oc);need(all(any(x==callee for x in retained)for callee in nc),'retained ordered callsites unchanged')
  need(b'{"function":"rankn_descriptor_valid"}'in new and b'{"function":"r41_rankn_seed_layout_valid"}'in new,'complete descriptor and cumulative layout gate retained')
  pairs[name]=(old,new)
 newruntime=runtime
 for name,(old,new)in pairs.items():newruntime=newruntime.replace(old,new,1)
 need(sha(newruntime)==patch['after_runtime_sha256'],'fixed target aggregate');np=B.parse_source(newruntime)
 need(np['signatures']==parsed['signatures']and np['functions']==3964 and np['definitions'].keys()==parsed['definitions'].keys(),'unchanged full ABI and function order')
 need({n for n,b in np['definitions'].items()if b!=parsed['definitions'][n]}==FUNCTIONS,'exact whole function change set')
 inverse=newruntime
 for name,(old,new)in reversed(list(pairs.items())):need(inverse.count(new)==1,'unique complete inverse');inverse=inverse.replace(new,old,1)
 need(inverse==runtime,'complete aggregate inverse')
 data={'runtime.hepta':newruntime};manifest=json.loads(mr);manifest['name']='rankn-view-seed-r41-v1';manifest['runtime'].update(sha256=sha(newruntime),instructions=np['instructions'],blocks=np['blocks'])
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
 need(calls==32063 and before['module_dependencies']==after['module_dependencies'],'same full DAG and exact reduced external call census')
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
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':'heptatorch.rankn-view-seed.source-inputs.r41.v1','files':{n:{k:v for k,v in row.items()if k!='physical'}for n,row in outputs.items()}}))
 report={'status':'PASS_SOURCE_ONLY','schema':'heptatorch.rankn-view-seed.generate.r41.v1','changed_functions':sorted(FUNCTIONS),'added_functions':[],'unchanged_functions':3963,'complete_ssa_functions':3964,'whole_function_inverse':True,'complete_aggregate_inverse':True,'ordered_retained_callsites_unchanged':True,'removed_getw_callsites':5,'instruction_delta':np['instructions']-parsed['instructions'],'upstream_literal_hunks':3,'external_calls':calls,'remaining_calls':32768-calls,'limits':B.LIMITS,'module_dag_unchanged':True,'changed_units':changed_units,'source_check':after,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':{'bytes':len(newruntime),'sha256':sha(newruntime)},'manifest':{'bytes':len(js(manifest)),'sha256':sha(js(manifest))},'external_calls':calls,'instructions':np['instructions'],'changed_units':changed_units},sort_keys=True))
if __name__=='__main__':main()
