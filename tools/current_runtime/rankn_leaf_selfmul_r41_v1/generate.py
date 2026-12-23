#!/usr/bin/env python3
"""Integrate the three exact leaf-self-multiply bodies into the cumulative HIA source."""
import argparse,collections,hashlib,json,sys,types
from pathlib import Path
BEFORE='b52c71bf16f637d6d6f61227baa7b12ec5cb9d8ca703c97db3428519d91862ae'
MANIFEST='764daff596c99c92bc15bdb0808bc284073cc2c82c119545337a799a6901db48'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
FUNCTIONS={'r41_selfmul_parent','r41_selfmul_backward','native_f32_nograd_fill_admit_v1'}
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
 read(ap,APPLIER);read(Path(__file__).resolve());patch=json.loads(read(package/'PATCH.json'));need(set(patch['functions'])==FUNCTIONS,'three exact complete leaf-self-multiply functions only')
 bp=a.basis/'tools/current_runtime/build.py';br=read(bp,BUILDER);B=types.ModuleType('fixed_builder');B.__file__=str(bp);exec(compile(br,str(bp),'exec'),B.__dict__)
 sr=a.basis/'tools/current_runtime/source';mr=read(sr/'manifest.json',MANIFEST);m=json.loads(mr)
 runtime,units,before=B.check_sources(m,sr,read);need(sha(runtime)==BEFORE,'frozen tracked-view-seed cumulative aggregate')
 parsed=B.parse_source(runtime);pairs={}
 for name,entry in patch['functions'].items():
  old=entry['before'].encode('ascii');new=entry['after'].encode('ascii')
  need(parsed['definitions'][name]==old and runtime.count(old)==1,'complete original function '+name)
  need(sha(old)==entry['before_sha256'],'fixed original function SHA '+name)
  source=package/'patch'
  need(read(source/'before'/(name+'.hepta'))==old,'upstream original complete bytes '+name)
  need(read(source/'after'/(name+'.hepta'))==new,'upstream repaired complete bytes '+name)
  oc=B.CALL.findall(old);nc=B.CALL.findall(new)
  need(not collections.Counter(oc)-collections.Counter(nc),'existing complete callsites retained '+name)
  pairs[name]=(old,new)
 newruntime=runtime
 for name,(old,new)in pairs.items():newruntime=newruntime.replace(old,new,1)
 np=B.parse_source(newruntime)
 need(np['signatures']==parsed['signatures']and np['functions']==3964 and np['definitions'].keys()==parsed['definitions'].keys(),'unchanged full ABI and function order')
 need({n for n,b in np['definitions'].items()if b!=parsed['definitions'][n]}==FUNCTIONS,'exact whole function change set')
 inverse=newruntime
 for name,(old,new)in reversed(list(pairs.items())):need(inverse.count(new)==1,'unique complete inverse');inverse=inverse.replace(new,old,1)
 need(inverse==runtime,'complete aggregate inverse')
 data={'runtime.hepta':newruntime};manifest=json.loads(mr);manifest['name']='rankn-leaf-selfmul-r41-v1';manifest['runtime'].update(sha256=sha(newruntime),instructions=np['instructions'],blocks=np['blocks'])
 changed_units=[];layout_changes=[]
 move_name='native_f32_nograd_fill_admit_v1';move_from='scan3920v1_21';move_to='resize_inplace_storage_v1'
 orders={entry['name']:list(up['definitions'])for entry,raw,up in units}
 need(move_name in orders[move_from]and move_name not in orders[move_to],'one exact whole-function relocation')
 orders[move_from].remove(move_name);orders[move_to].append(move_name)
 complete_definitions={name:body for entry,raw,up in units for name,body in up['definitions'].items()}
 complete_definitions.update(np['definitions'])
 for i,(entry,raw,up)in enumerate(units):
  unit_name=entry['name'];order=orders[unit_name];target=raw
  if order!=list(up['definitions']):
   external={target for name in order for target in B.CALL.findall(np['definitions'][name])}
   external={x.decode('ascii')for x in external}-set(order)
   imported=[name for name in up['imports']if name in external]
   imported+=sorted(external-set(imported))
   prefix=raw.split(b'\n',1)[0]+b'\n'+('exports('+','.join(order)+')\n').encode('ascii')
   for imported_name in imported:
    header=complete_definitions[imported_name].split(b'\n',1)[0]
    at=header.rfind(b' entry(');need(at>0,'original complete callee header')
    prefix+=header[:at]+b' external()\n'
   target=prefix+b''.join(np['definitions'][name]for name in order)
   layout_changes.append({'unit':unit_name,'before_order':list(up['definitions']),'after_order':order,
                          'before_imports':list(up['imports']),'after_imports':imported})
  else:
   for name,(old,new)in pairs.items():
    if name in up['definitions']:need(target.count(old)==1,'unique complete unit function');target=target.replace(old,new,1)
  if target!=raw:changed_units.append(unit_name)
  data[entry['path']]=target;manifest['units'][i]['sha256']=sha(target)
 def mb(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'memory target pin');return b
 _,target_units,after=B.check_sources(manifest,sr,mb)
 calls=sum(sum(n.decode()in up['imports']for n in B.CALL.findall(raw))for _,raw,up in target_units)
 need(calls<=32768,'original external call budget; full module DAG checked by original builder')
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
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':'heptatorch.rankn-leaf-selfmul.source-inputs.r41.v1','files':{n:{k:v for k,v in row.items()if k!='physical'}for n,row in outputs.items()}}))
 report={'status':'PASS_SOURCE_ONLY','schema':'heptatorch.rankn-leaf-selfmul.generate.r41.v1','changed_functions':sorted(FUNCTIONS),'added_functions':[],'unchanged_functions':3961,'complete_ssa_functions':3964,'whole_function_inverse':True,'complete_aggregate_inverse':True,'all_three_complete_replacements_equal_upstream_bytes':True,'instruction_delta':np['instructions']-parsed['instructions'],'upstream_replaced_whole_functions':3,'external_calls':calls,'remaining_calls':32768-calls,'limits':B.LIMITS,'module_dag_unchanged':before['module_dependencies']==after['module_dependencies'],'original_module_dag_checker_passed':True,'whole_function_moves':[{'function':move_name,'before':move_from,'after':move_to}],'layout_changes':layout_changes,'changed_units':changed_units,'source_check':after,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':{'bytes':len(newruntime),'sha256':sha(newruntime)},'manifest':{'bytes':len(js(manifest)),'sha256':sha(js(manifest))},'external_calls':calls,'instructions':np['instructions'],'changed_units':changed_units},sort_keys=True))
if __name__=='__main__':main()
