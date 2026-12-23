#!/usr/bin/env python3
"""Build and freeze one reversible retained-gradient error-side-effect source increment."""
import argparse,base64,collections,gzip,hashlib,json,sys,types
from pathlib import Path
BEFORE='e57ca5847fb9d2933957cc4711c291e003981176a345020c5a6ddaff2a7a70fb'
MANIFEST='ef9f21f189388c45eab96c354f83dd9852379eb3379c59706ee3f77db03a886e'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
CHANGED='r41_selfmul_backward'
ADDED='r41_selfmul_saved_check'
OWNER='scan3920v1_21'
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--package-output',type=Path,required=True);a=p.parse_args()
 need(all(x.is_absolute()for x in(a.basis,a.output,a.package_output))and not a.output.exists()and not a.package_output.exists(),'fresh absolute outputs')
 need(a.output!=a.package_output and a.output not in a.package_output.parents and a.package_output not in a.output.parents,'disjoint outputs')
 package=Path(__file__).resolve().parent;parent=package.parent/'rankn_f64_complex_joint_r41_v1';ap=parent/'apply.py';ar=ap.read_bytes();need(sha(ar)==APPLIER,'fixed source I/O')
 A=types.ModuleType('fixed_io');A.__file__=str(ap);exec(compile(ar,str(ap),'exec'),A.__dict__);watch={}
 def read(p,digest=None):
  b,s=A.read(p);need(digest is None or sha(b)==digest,'exact input pin '+str(p))
  if str(p)in watch:need(watch[str(p)]==(b,s),'stable repeat')
  watch[str(p)]=(b,s);return b
 read(ap,APPLIER);read(Path(__file__).resolve());patch=json.loads(read(package/'PATCH.json'));read(package/'BACKWARD_DERIVATION.json')
 br=read(a.basis/'tools/current_runtime/build.py',BUILDER);B=types.ModuleType('fixed_builder');B.__file__=str(a.basis/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 sr=a.basis/'tools/current_runtime/source';mr=read(sr/'manifest.json',MANIFEST);m=json.loads(mr)
 runtime,units,before=B.check_sources(m,sr,read);need(sha(runtime)==BEFORE,'exact cumulative V24 basis')
 parsed=B.parse_source(runtime);old=read(package/'patch/before'/(CHANGED+'.hepta'),patch['before_sha256']);new=read(package/'patch/after'/(CHANGED+'.hepta'),patch['after_sha256']);helper=read(package/'patch/after'/(ADDED+'.hepta'),patch['helper_sha256'])
 need(parsed['definitions'][CHANGED]==old and runtime.count(old)==1 and ADDED not in parsed['definitions'],'exact old complete function and absent helper')
 newruntime=runtime.replace(old,new+helper,1);np=B.parse_source(newruntime)
 need(np['functions']==3965 and set(np['definitions'])==set(parsed['definitions'])|{ADDED},'one added function')
 need({n for n,b in parsed['definitions'].items()if np['definitions'][n]!=b}=={CHANGED},'one changed complete body; all 3963 others unchanged')
 need(all(np['signatures'][n]==s for n,s in parsed['signatures'].items()),'all previous full ABI unchanged')
 need(newruntime.count(helper)==1 and newruntime.replace(helper,b'',1).replace(new,old,1)==runtime,'complete aggregate inverse')
 manifest=json.loads(mr);manifest['name']='rankn-error-grad-r41-v1';manifest['runtime'].update(sha256=sha(newruntime),functions=np['functions'],blocks=np['blocks'],instructions=np['instructions'])
 data={'runtime.hepta':newruntime};definitions={name:body for entry,raw,up in units for name,body in up['definitions'].items()};definitions.update(np['definitions']);changed_units=[];unit_signatures={}
 for i,(entry,raw,up)in enumerate(units):
  target=raw
  if entry['name']==OWNER:
   order=list(up['definitions']);need(CHANGED in order and ADDED not in order,'fixed owner')
   order.insert(order.index(CHANGED)+1,ADDED)
   external={x.decode('ascii')for name in order for x in B.CALL.findall(np['definitions'][name])}-set(order)
   imported=[name for name in up['imports']if name in external];imported+=sorted(external-set(imported))
   prefix=raw.split(b'\n',1)[0]+b'\n'+('exports('+','.join(order)+')\n').encode('ascii')
   for name in imported:
    header=definitions[name].split(b'\n',1)[0];at=header.rfind(b' entry(');need(at>0,'original complete callee signature')
    prefix+=header[:at]+b' external()\n'
   target=prefix+b''.join(np['definitions'][name]for name in order)
  else:need(CHANGED not in up['definitions'],'single unchanged function owner')
  part=B.parse_source(target,unit=True);unit_signatures[entry['name']]=len(part['signatures']);need(len(part['signatures'])<=256,'original per-module signature limit')
  if target!=raw:changed_units.append(entry['name'])
  data[entry['path']]=target;manifest['units'][i]['sha256']=sha(target)
 need(changed_units==[OWNER],'one changed owner unit')
 def memory(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'memory exact pin');return b
 _,target_units,after=B.check_sources(manifest,sr,memory)
 calls=lambda us:sum(sum(n.decode()in up['imports']for n in B.CALL.findall(raw))for _,raw,up in us)
 before_calls,after_calls=calls(units),calls(target_units);need(before_calls==32067 and after_calls<=32768,'unchanged original external call budget')
 for name,body in np['definitions'].items():
  names=[]
  for line in body.splitlines():
   if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
   elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
  names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'complete SSA '+name)
 layouts={};states={};manifest_raws={'before':mr,'after':js(manifest)}
 for side,aggregate,parts,rp,check,count in [('before',runtime,units,parsed,before,before_calls),('after',newruntime,target_units,np,after,after_calls)]:
  first=next(iter(rp['definitions'].values()));head=aggregate[:aggregate.index(first)];layouts[side]={}
  for entry,raw,up in parts:
   if entry['name']in B.SUPPORT:layouts[side][entry['name']]={'support':True}
   else:
    order=list(up['definitions']);prefix=raw[:raw.index(up['definitions'][order[0]])]
    need(prefix+b''.join(rp['definitions'][n]for n in order)==raw,'complete unit reconstruction')
    layouts[side][entry['name']]={'prefix':prefix.decode('ascii'),'definitions':order}
  states[side]={'manifest':{'bytes':len(manifest_raws[side]),'sha256':sha(manifest_raws[side])},'runtime':{'bytes':len(aggregate),'sha256':sha(aggregate)},'runtime_header':head.decode('ascii'),'function_order':list(rp['definitions']),'source_check':check,'external_calls':count}
 def body(b):return None if b is None else {'text':b.decode('ascii'),'bytes':len(b),'sha256':sha(b)}
 functions={CHANGED:{'before':body(old),'after':body(new)},ADDED:{'before':None,'after':body(helper)}}
 tool_bytes={rel:read(a.basis/rel)for rel in('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py')}
 contract={'schema':'heptatorch.rankn-error-grad.exact-transform.r41.v1','tools':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in tool_bytes.items()},'limits':B.LIMITS,'changed_functions':[CHANGED],'added_functions':[ADDED],'before':states['before'],'after':states['after'],'scope':{'known_saved_version_and_freed_graph_errors_only':True,'capture_and_cleanup_before_original_error':True,'normal_backward_capture_and_rounding_unchanged':True,'saved_failure_handle_4016_preserved':True,'all_other_3963_complete_function_bodies_unchanged':True,'numeric_qualification':'NOT_YET_RUN'}}
 applier=ar.replace(b'rankn-f64-complex-joint',b'rankn-error-grad').replace(b'Exact reversible cumulative rank-N F64 and complex source transform.',b'Exact reversible retained-gradient error-side-effect source transform.')
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js(functions),'manifest-before.json':mr,'manifest-after.json':js(manifest),'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js(layouts),mtime=0))}
 need(set(files)==A.FILES,'original complete six-file static transform')
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all input bytes and nine fields unchanged')
 a.output.mkdir(parents=True,exist_ok=False);outputs={}
 for rel,b in tool_bytes.items():outputs[rel]=A.write(a.output/rel,b)
 for rel,b in data.items():outputs['tools/current_runtime/source/'+rel]=A.write(a.output/'tools/current_runtime/source'/rel,b)
 outputs['tools/current_runtime/source/manifest.json']=A.write(a.output/'tools/current_runtime/source/manifest.json',js(manifest))
 need(len(outputs)==46,'complete 46-file source/tool output')
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':'heptatorch.rankn-error-grad.source-inputs.r41.v1','files':{n:{k:v for k,v in row.items()if k!='physical'}for n,row in outputs.items()}}))
 a.package_output.mkdir(parents=True,exist_ok=False)
 for n,b in files.items():A.write(a.package_output/n,b)
 index={'schema':'heptatorch.rankn-error-grad.package-inputs.r41.v1','files':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in files.items()}}
 A.write(a.package_output/'INPUTS.json',js(index))
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all input identities unchanged after publication')
 report={'schema':'heptatorch.rankn-error-grad.source-generation.r41.v1','status':'PASS_SOURCE_AND_STATIC_ONLY','changed_functions':[CHANGED],'added_functions':[ADDED],'unchanged_functions':3963,'complete_aggregate_inverse':True,'old_ABI_unchanged':True,'complete_ssa_functions':3965,'changed_units':changed_units,'unit_signatures':unit_signatures,'calls_before_after':[before_calls,after_calls],'instruction_delta':np['instructions']-parsed['instructions'],'original_limits':B.LIMITS,'module_dag_unchanged':before['module_dependencies']==after['module_dependencies'],'complete_original_module_checker_passed':True,'products':states['after'],'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'static_package':index,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report));A.write(a.package_output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':states['after']['runtime'],'manifest':states['after']['manifest'],'functions':np['functions'],'instructions':np['instructions'],'external_calls':after_calls,'changed_units':changed_units,'owner_signatures':unit_signatures[OWNER]},sort_keys=True))
if __name__=='__main__':main()

