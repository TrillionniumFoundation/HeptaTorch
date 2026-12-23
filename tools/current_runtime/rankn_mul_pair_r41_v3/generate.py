#!/usr/bin/env python3
"""Compose exact multiply-pair functions and one declared native unit over frozen V26 R4."""
import argparse,base64,gzip,hashlib,json,sys,types
from pathlib import Path
BEFORE='3e894e6ec6ddafe4cd5892ba0d4047309c282b240331d362c26a9b94f7d58c26'
MANIFEST='2f764f395bde99f04db2f97696a13bf832ce14b63329c7653c195d6e49589a0a'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='7fa34594340165cd6e35aae247d2d24430c4487391a11675dc5fefd3e816d859'
SCHEMA='heptatorch.rankn-mul-pair'
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'use unoptimized -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--package-output',type=Path,required=True);a=p.parse_args()
 need(all(x.is_absolute()for x in(a.basis,a.output,a.package_output))and not a.output.exists()and not a.package_output.exists(),'fresh absolute outputs')
 for x,y in[(a.basis,a.output),(a.basis,a.package_output),(a.output,a.package_output)]:need(x!=y and x not in y.parents and y not in x.parents,'disjoint source and outputs')
 P=Path(__file__).resolve().parent;ap=P/'apply-template.py';ar=ap.read_bytes();need(sha(ar)==APPLIER,'fixed explicit added-unit applier')
 A=types.ModuleType('fixed_io');A.__file__=str(ap);exec(compile(ar,str(ap),'exec'),A.__dict__);watch={}
 def read(p,pin=None):
  b,s=A.read(p)
  if isinstance(pin,str):need(sha(b)==pin,'fixed digest '+str(p))
  elif pin:need(len(b)==pin['bytes']and sha(b)==pin['sha256'],'fixed complete pin '+str(p))
  if str(p)in watch:need(watch[str(p)]==(b,s),'stable repeat input')
  watch[str(p)]=(b,s);return b
 read(ap,{'bytes':len(ar),'sha256':APPLIER});read(Path(__file__).resolve());patch=json.loads(read(P/'PATCH.json'));need(patch['basis_runtime_sha256']==BEFORE and patch['basis_manifest_sha256']==MANIFEST,'fixed qualified basis')
 br=read(a.basis/'tools/current_runtime/build.py');need(sha(br)==BUILDER,'original build byte pin');B=types.ModuleType('fixed_builder');B.__file__=str(a.basis/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 sr=a.basis/'tools/current_runtime/source';mr=read(sr/'manifest.json');need(sha(mr)==MANIFEST,'original manifest byte pin');manifest=json.loads(mr)
 runtime,units,bc=B.check_sources(manifest,sr,read);need(sha(runtime)==BEFORE,'complete frozen V26 R4 aggregate')
 bp=B.parse_source(runtime);defs=dict(bp['definitions']);changed=[];added=[];functions={}
 for name,item in patch['functions'].items():
  old=None if item['before']is None else read(P/item['before']['path'],item['before'])
  new=read(P/item['after']['path'],item['after'])
  parsed_new=B.parse_source(runtime.split(b'\n',1)[0]+b'\n'+new)
  need(parsed_new['functions']==1 and parsed_new['definitions'].get(name)==new,'one complete after function')
  if old is None:need(name not in defs,'new function absent');added.append(name)
  else:need(defs.get(name)==old and old!=new,'exact changed complete before function');changed.append(name)
  defs[name]=new
  functions[name]={side:None if b is None else {'text':b.decode('ascii'),'bytes':len(b),'sha256':sha(b)}for side,b in [('before',old),('after',new)]}
 need(set(changed)==set(patch['changed_functions'])=={'binary','r41_selfmul_command','r41_selfmul_valid','backward_command'}and len(changed)==4,'fixed four whole-function changes')
 need(set(added)==set(patch['added_functions'])=={'r41_mul_forward','r41_mul_backward','r41_mul_pair_propagate'}and len(added)==3,'fixed three complete added functions')
 order=list(bp['definitions'])+sorted(added);first=next(iter(bp['definitions'].values()));header=runtime[:runtime.index(first)];candidate=header+b''.join(defs[n]for n in order);cp=B.parse_source(candidate)
 need({'bytes':len(candidate),'sha256':sha(candidate)}==patch['expected_target_runtime'],'fixed proposal aggregate')
 need(cp['functions']==patch['expected_functions']==3965+len(added),'explicit target function count')
 need(all(cp['signatures'][n]==v for n,v in bp['signatures'].items()),'all original function ABI preserved')
 need({n for n,b in bp['definitions'].items()if cp['definitions'][n]!=b}==set(changed),'all unrelated original complete bodies unchanged')
 inverse=dict(cp['definitions'])
 for n in added:inverse.pop(n)
 for n in changed:inverse[n]=bp['definitions'][n]
 need(header+b''.join(inverse[n]for n in bp['definitions'])==runtime,'complete aggregate byte inverse')
 complete={n:b for entry,raw,up in units for n,b in up['definitions'].items()};complete.update(cp['definitions'])
 original_owners={n:entry['name']for entry,raw,up in units if entry['name']not in B.SUPPORT for n in up['definitions']}
 owners=dict(original_owners);unit_names={e['name']for e,_,_ in units}
 transition=patch['unit_transition'];new_name='rankn_mul_pair_r41_v1';new_path='units/rankn_mul_pair_r41_v1.hepta'
 need(set(transition)=={'added_units','moved_functions','before_unit_count','after_unit_count','before_file_count','after_file_count'},'explicit unit transition fields')
 need(transition['added_units']==[{'name':new_name,'path':new_path}]and transition['before_unit_count']==42 and transition['after_unit_count']==43 and transition['before_file_count']==46 and transition['after_file_count']==47,'fixed 42-to-43 native unit transition')
 need(len(units)==42 and new_name not in unit_names and new_name not in B.SUPPORT,'fresh non-support unit')
 move_names=['r41_selfmul_backward','r41_selfmul_saved_check','ranknmmad3128_accumulate','ranknmmad3128_accumulate_fill']
 need([row['function']for row in transition['moved_functions']]==move_names,'fixed four whole-function move order')
 for row in transition['moved_functions']:
  name=row['function'];body=bp['definitions'][name]
  need(set(row)=={'function','before_owner','after_owner','bytes','sha256'}and original_owners[name]==row['before_owner']=='scan3920v1_21'and row['after_owner']==new_name,'exact moved function ownership')
  need(name not in changed and body==cp['definitions'][name]and len(body)==row['bytes']and sha(body)==row['sha256'],'whole moved function body byte identity')
  local={c.decode()for c in B.CALL.findall(body)if original_owners.get(c.decode())=='scan3920v1_21'}
  need(local<=set(move_names),'complete original unit21 callee closure')
  owners[name]=new_name
 need(next(row for row in transition['moved_functions']if row['function']=='r41_selfmul_backward')['sha256']=='b61e835d1964acd5c45b7b3a6b4a597bb56414aaf4222f6fc097d3f04e912872','final R4 common-version self backward moved intact')
 for n in changed:need(patch['functions'][n]['owner']==original_owners[n],'existing modified function owner fixed')
 expected_new_owners={'r41_mul_forward':'scan3920v1_08','r41_mul_backward':new_name,'r41_mul_pair_propagate':new_name}
 for n in added:
  need(patch['functions'][n]['owner']==expected_new_owners[n],'fixed added function owner');owners[n]=expected_new_owners[n]
 need(set(owners)==set(cp['definitions']),'complete target core ownership')
 data={'runtime.hepta':candidate};target_manifest=json.loads(mr);target_manifest['name']='rankn-mul-pair-r41-v3'
 target_manifest['runtime'].update(sha256=sha(candidate),functions=cp['functions'],blocks=cp['blocks'],instructions=cp['instructions'])
 need(target_manifest['units'][0]['name']=='rng03'and target_manifest['units'][-1]['name']=='owners','original pinned support order')
 target_manifest['units'].insert(len(target_manifest['units'])-1,{'name':new_name,'path':new_path,'sha256':''})
 old21=next(raw for entry,raw,up in units if entry['name']=='scan3920v1_21')
 old_header=old21.split(b'\n',1)[0];need(old_header.endswith(b' scan3920v1_21'),'original module header')
 new_header=old_header[:-len(b'scan3920v1_21')]+new_name.encode('ascii')
 unit_changes=[];declarations=[];records=list(units[:-1])+[(target_manifest['units'][-2],None,None),units[-1]]
 for i,(entry,raw,up)in enumerate(records):
  unit=entry['name']
  if unit in B.SUPPORT:
   need(unit!=new_name and sha(raw)==entry['sha256'],'complete unchanged original support unit')
   target=raw
  else:
   previous_order=[]if up is None else list(up['definitions'])
   unit_order=[n for n in previous_order if owners[n]==unit]
   unit_order += [n for n in move_names if owners[n]==unit and n not in unit_order]
   unit_order += [n for n in sorted(added)if owners[n]==unit]
   need(len(unit_order)==len(set(unit_order))and {n for n,o in owners.items()if o==unit}==set(unit_order),'complete single unit ownership')
   relevant=[n for n in changed if owners[n]==unit]
   owner_change=up is None or unit_order!=previous_order
   if relevant or owner_change:
    external={c.decode('ascii')for n in unit_order for c in B.CALL.findall(cp['definitions'][n])}-set(unit_order)
    original_imports=[]if up is None else list(up['imports'])
    imports=[n for n in original_imports if n not in unit_order];missing=sorted(external-set(imports));imports+=missing
    prefix=(new_header if raw is None else raw.split(b'\n',1)[0])+b'\n'+('exports('+','.join(unit_order)+')\n').encode('ascii')
    for name in imports:
     need(name in complete,'complete callee body for external ABI');h=complete[name].split(b'\n',1)[0];at=h.rfind(b' entry(');need(at>0,'original callee declaration');prefix+=h[:at]+b' external()\n'
    target=prefix+b''.join(cp['definitions'][n]for n in unit_order)
    declarations.append({'unit':unit,'added_imports':missing,'removed_imports':sorted(set(original_imports)-set(imports)),'removed_exports':sorted(set(previous_order)-set(unit_order)),'added_exports':sorted(set(unit_order)-set(previous_order))})
   else:target=raw
  part=B.parse_source(target,unit=True);need(len(part['signatures'])<=256,'original signature limit')
  if target!=raw:
   unit_changes.append(unit);target_manifest['units'][i].pop('expected_object_sha256',None)
  data[entry['path']]=target;target_manifest['units'][i]['sha256']=sha(target)
 need(len(target_manifest['units'])==43,'fixed complete target module count')
 def mem(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'exact memory source pin');return b
 _,target_units,cc=B.check_sources(target_manifest,sr,mem)
 count=lambda us:sum(sum(c.decode()in up['imports']for c in B.CALL.findall(raw))for _,raw,up in us)
 counts=[count(units),count(target_units)];need(counts[0]==32086 and counts[1]<=32768,'original external call limit')
 for name,body in cp['definitions'].items():
  names=[]
  for line in body.splitlines():
   if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
   elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
  names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'whole SSA '+name)
 layouts={};states={};mrs={'before':mr,'after':js(target_manifest)}
 for side,aggregate,parts,parsed,check,calls in [('before',runtime,units,bp,bc,counts[0]),('after',candidate,target_units,cp,cc,counts[1])]:
  first=next(iter(parsed['definitions'].values()));head=aggregate[:aggregate.index(first)];layouts[side]={}
  for entry,raw,up in parts:
   if entry['name']in B.SUPPORT:layouts[side][entry['name']]={'support':True}
   else:
    ns=list(up['definitions']);prefix=raw[:raw.index(up['definitions'][ns[0]])];need(prefix+b''.join(parsed['definitions'][n]for n in ns)==raw,'complete unit reconstruction')
    layouts[side][entry['name']]={'prefix':prefix.decode('ascii'),'definitions':ns}
  states[side]={'manifest':{'bytes':len(mrs[side]),'sha256':sha(mrs[side])},'runtime':{'bytes':len(aggregate),'sha256':sha(aggregate)},'runtime_header':head.decode('ascii'),'function_order':list(parsed['definitions']),'source_check':check,'external_calls':calls}
 tool_bytes={rel:read(a.basis/rel)for rel in('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py')}
 contract={'schema':SCHEMA+'.exact-transform.r41.v1','tools':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in tool_bytes.items()},'limits':B.LIMITS,'changed_functions':changed,'added_functions':added,'unit_transition':transition,'before':states['before'],'after':states['after'],'scope':patch['scope']}
 applier=ar
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js(functions),'manifest-before.json':mr,'manifest-after.json':js(target_manifest),'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js(layouts),mtime=0))}
 need(set(files)==A.FILES,'six complete static transform files')
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all source bytes and nine fields unchanged')
 a.output.mkdir(parents=True,exist_ok=False);outputs={}
 for rel,b in tool_bytes.items():outputs[rel]=A.write(a.output/rel,b)
 for rel,b in data.items():outputs['tools/current_runtime/source/'+rel]=A.write(a.output/'tools/current_runtime/source'/rel,b)
 outputs['tools/current_runtime/source/manifest.json']=A.write(a.output/'tools/current_runtime/source/manifest.json',mrs['after']);need(len(outputs)==47,'complete 47-file target output')
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':SCHEMA+'.source-inputs.r41.v1','files':{n:{k:v for k,v in s.items()if k!='physical'}for n,s in outputs.items()}}))
 a.package_output.mkdir(parents=True,exist_ok=False)
 for n,b in files.items():A.write(a.package_output/n,b)
 index={'schema':SCHEMA+'.package-inputs.r41.v1','files':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in files.items()}};A.write(a.package_output/'INPUTS.json',js(index))
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'accepted input identities unchanged after write')
 report={'schema':SCHEMA+'.source-generation.r41.v1','status':'PASS_SOURCE_AND_STATIC_ONLY','products':states['after'],'changed_functions':changed,'added_functions':added,'unrelated_original_complete_bodies_unchanged':3965-len(changed),'complete_aggregate_inverse':True,'complete_ssa_functions':cp['functions'],'changed_units':unit_changes,'declaration_changes':declarations,'external_calls_before_after':counts,'original_limits':B.LIMITS,'module_dag_unchanged':bc['module_dependencies']==cc['module_dependencies'],'original_module_checker_passed':True,'explicit_unit_transition':transition,'complete_source_file_counts':[46,47],'whole_moved_function_bodies_unchanged':True,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'static_package':index,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report));A.write(a.package_output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':states['after']['runtime'],'manifest':states['after']['manifest'],'functions':cp['functions'],'instructions':cp['instructions'],'external_calls':counts[1],'changed_units':unit_changes},sort_keys=True))
if __name__=='__main__':main()
