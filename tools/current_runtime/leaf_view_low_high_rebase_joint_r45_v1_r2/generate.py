#!/usr/bin/env python3
"""Add strict native F64 leaf-view history and inactive rebase relations."""
import argparse,base64,gzip,hashlib,json,re,sys,types
from pathlib import Path
BEFORE='e87ac9217210d98bc07d036e276d7392036c2fca6595b77588eabc36aea9d367'
MANIFEST='2293ae5b5f2405d16280458f1cc755d5f8801c82ac172282433bdc443673aa7e'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
APPLIER='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283'
SCHEMA='heptatorch.leaf-view-low-high-rebase-joint-r45-v1'
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('ascii')
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'use unoptimized -I -S -B')
 p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--package-output',type=Path,required=True);a=p.parse_args()
 need(all(x.is_absolute()for x in(a.basis,a.output,a.package_output))and not a.output.exists()and not a.package_output.exists(),'fresh absolute outputs')
 for x,y in[(a.basis,a.output),(a.basis,a.package_output),(a.output,a.package_output)]:need(x!=y and x not in y.parents and y not in x.parents,'disjoint source and outputs')
 P=Path(__file__).resolve().parent;ap=P.parent/'rankn_f64_complex_joint_r41_v1/apply.py';ar=ap.read_bytes();need(sha(ar)==APPLIER,'fixed original applier')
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
 runtime,units,bc=B.check_sources(manifest,sr,read);need(sha(runtime)==BEFORE,'complete qualified r4 leaf-view children aggregate')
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
 need(changed==patch['changed_functions']==["f64cloneview_parent_v1","f64history_view_valid_v1","f64mmad2806_clone_valid","f64permview_relation_v1","f64permview_valid_v1","publicinspect_lookup_v1","publicinspect_typed_body_v1","to_view_refresh"] and added==patch['added_functions']==["r45_f64_clone_valid_reserved_fields","r45_f64_no_grad_untracked_root","r45_f64_untracked_inactive_child_relation","r45_f64_untracked_inactive_child_valid","r45_f64_untracked_root_valid"],'exact eight changed and five added functions')
 order=list(bp['definitions'])+sorted(added);first=next(iter(bp['definitions'].values()));header=runtime[:runtime.index(first)];candidate=header+b''.join(defs[n]for n in order);cp=B.parse_source(candidate)
 need({'bytes':len(candidate),'sha256':sha(candidate)}==patch['expected_target_runtime'],'fixed proposal aggregate')
 need(cp['functions']==patch['expected_functions']==4014+len(added),'explicit target function count')
 need(all(cp['signatures'][n]==v for n,v in bp['signatures'].items()),'all original function ABI preserved')
 need({n for n,b in bp['definitions'].items()if cp['definitions'][n]!=b}==set(changed),'all unrelated original complete bodies unchanged')
 inverse=dict(cp['definitions'])
 for n in added:inverse.pop(n)
 for n in changed:inverse[n]=bp['definitions'][n]
 need(header+b''.join(inverse[n]for n in bp['definitions'])==runtime,'complete aggregate byte inverse')
 complete={n:b for entry,raw,up in units for n,b in up['definitions'].items()};complete.update(cp['definitions'])
 owners={n:entry['name']for entry,raw,up in units if entry['name']not in B.SUPPORT for n in up['definitions']}
 for n in changed:need(patch['functions'][n]['owner']==owners[n],'existing function owner fixed')
 for n in added:
  need(patch['functions'][n]['owner']in {e['name']for e,_,_ in units if e['name']not in B.SUPPORT},'existing owner for new function')
  owners[n]=patch['functions'][n]['owner']
 original_owners={n:entry['name']for entry,raw,up in units if entry['name']not in B.SUPPORT for n in up['definitions']}
 expected_moves={"dview_trim_preserve":["scan3920v1_01","scan3920v1_14"],"native_incoming_preserve_prepare":["scan3920v1_01","scan3920v1_14"],"scanad3845_previous_ranknmmad3128_audit_f64":["scan3920v1_04","scan3920v1_05"],"sd_expand_gradient_layout":["scan3920v1_01","scan3920v1_02"],"sd_validate_metadata":["scan3920v1_01","scan3920v1_02"]}
 need(set(patch['moves'])==set(expected_moves),'exact five whole byte-unchanged function owner moves')
 for n,(old_owner,new_owner)in expected_moves.items():
  need(patch['moves'][n]=={'before':old_owner,'after':new_owner}and owners[n]==old_owner,'exact owner transition '+n)
  if n not in changed:need(cp['definitions'][n]==bp['definitions'][n],'whole moved helper bytes '+n)
  owners[n]=new_owner
 need(all(owners[n]==v for n,v in original_owners.items()if n not in expected_moves),'all other existing owners preserved')
 need({n:owners[n]for n in added}==patch['new_owners'],'exact five new validator owners')
 data={'runtime.hepta':candidate};target_manifest=json.loads(mr);target_manifest['name']='leaf-view-low-high-rebase-joint-r45-v1';target_manifest['runtime'].update(sha256=sha(candidate),functions=cp['functions'],blocks=cp['blocks'],instructions=cp['instructions']);unit_changes=[];declarations=[]
 for i,(entry,raw,up)in enumerate(units):
  unit=entry['name'];incoming_moves=sorted(n for n in expected_moves if owners[n]==unit and original_owners[n]!=unit);outgoing_moves=sorted(n for n in expected_moves if original_owners[n]==unit and owners[n]!=unit);unit_order=[n for n in up['definitions']if owners.get(n,unit)==unit]+incoming_moves+[n for n in sorted(added)if owners[n]==unit];target=raw
  relevant=[n for n in changed if owners[n]==unit];new_owned=[n for n in added if owners[n]==unit]
  if relevant or new_owned or incoming_moves or outgoing_moves:
   need(unit not in B.SUPPORT,'support units unchanged')
   external={c.decode('ascii')for n in unit_order for c in B.CALL.findall(cp['definitions'][n])}-set(unit_order)
   missing=sorted(external-set(up['imports']))
   if new_owned or missing or incoming_moves or outgoing_moves:
    unpruned_imports=[n for n in up['imports']if n not in unit_order]+missing
    removed_unused_imports=[n for n in unpruned_imports if n not in external]
    need(not set(removed_unused_imports)&external,'removed declarations have no complete-body call sites')
    imports=[n for n in unpruned_imports if n in external]
    need(set(imports)==external and len(imports)==len(set(imports)),'every and only external complete-body callee declared')
    prefix=raw.split(b'\n',1)[0]+b'\n'+('exports('+','.join(unit_order)+')\n').encode('ascii')
    for name in imports:
     h=complete[name].split(b'\n',1)[0];at=h.rfind(b' entry(');need(at>0,'original complete callee declaration');prefix+=h[:at]+b' external()\n'
    target=prefix+b''.join(cp['definitions'][n]for n in unit_order)
    declarations.append({'unit':unit,'added_imports':missing,'original_imports_preserved':not removed_unused_imports,'removed_unused_imports':removed_unused_imports,'removed_imports_have_zero_complete_body_call_sites':True,'unpruned_signature_count':len(unit_order)+len(unpruned_imports),'final_signature_count':len(unit_order)+len(imports),'added_exports':new_owned+incoming_moves,'whole_functions_moved_out':outgoing_moves})
   else:
    for n in relevant:
     old=bp['definitions'][n];need(target.count(old)==1,'unique original body in owner');target=target.replace(old,cp['definitions'][n],1)
  part=B.parse_source(target,unit=True);need(len(part['signatures'])<=256,'original signature limit')
  if target!=raw:unit_changes.append(unit)
  data[entry['path']]=target;target_manifest['units'][i]['sha256']=sha(target)
 def mem(path,digest):
  b=data[str(path.relative_to(sr))];need(sha(b)==digest,'exact memory source pin');return b
 _,target_units,cc=B.check_sources(target_manifest,sr,mem)
 count=lambda us:sum(sum(c.decode()in up['imports']for c in B.CALL.findall(raw))for _,raw,up in us)
 counts=[count(units),count(target_units)];need(counts[0]==32606 and counts[1]<=32768,'original external call limit')
 for name,body in cp['definitions'].items():
  lines=body.splitlines();h=lines[0];entry_name=h.rsplit(b' entry(',1)[1].split(b')',1)[0]
  entry_lines=[x for x in lines if x.startswith(b'block '+entry_name+b'(')]
  need(len(entry_lines)==1,'one entry block '+name)
  params=lambda line:tuple(x.strip()for x in line.split(b'(',1)[1].split(b')',1)[0].split(b',')if x.strip())
  need(params(h)==params(entry_lines[0]),'exact header-entry names types order '+name)
  names=[]
  for line in body.splitlines():
   if line.startswith(b'block '):names.extend(x.strip().split(b':',1)[0]for x in line.split(b'(',1)[1].rsplit(b')',1)[0].split(b',')if x.strip())
   elif b' = 'in line:names.extend(x.strip().split(b':',1)[0]for x in line.split(b' = ',1)[0].split(b',')if x.strip())
  names=[n for n in names if n!=b'_'];need(len(names)==len(set(names)),'whole SSA '+name)
  if name in changed or name in added:
   graph={};block=None
   for line in body.splitlines():
    if line.startswith(b'block '):block=line.split(b'(',1)[0].split()[1];graph[block]=[]
    elif line.lstrip().startswith((b'branch ',b'jump ')):graph[block].extend(re.findall(rb'([A-Za-z0-9_]+)\(',line))
   visited=set();pending=[entry_name]
   while pending:
    at=pending.pop();need(at in graph,'defined branch target '+name)
    if at in visited:continue
    visited.add(at);pending.extend(graph[at])
   need(visited==set(graph),'every changed/new block reachable '+name)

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
 contract={'schema':SCHEMA+'.exact-transform.r41.v1','tools':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in tool_bytes.items()},'limits':B.LIMITS,'changed_functions':changed,'added_functions':added,'before':states['before'],'after':states['after'],'scope':patch['scope']}
 contract['leaf_view_geometry']=patch['leaf_view_geometry']
 applier=ar.replace(b'rankn-f64-complex-joint',b'leaf-view-low-high-rebase-joint-r45-v1').replace(b'Exact reversible cumulative rank-N F64 and complex source transform.',b'Exact reversible independent leaf-view rebase source transform.')
 files={'apply.py':applier,'CONTRACT.json':js(contract),'functions.json':js(functions),'manifest-before.json':mr,'manifest-after.json':js(target_manifest),'unit-layout.json.gz.b64':base64.encodebytes(gzip.compress(js(layouts),mtime=0))}
 need(set(files)==A.FILES,'six complete static transform files')
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'all source bytes and nine fields unchanged')
 a.output.mkdir(parents=True,exist_ok=False);outputs={}
 for rel,b in tool_bytes.items():outputs[rel]=A.write(a.output/rel,b)
 for rel,b in data.items():outputs['tools/current_runtime/source/'+rel]=A.write(a.output/'tools/current_runtime/source'/rel,b)
 outputs['tools/current_runtime/source/manifest.json']=A.write(a.output/'tools/current_runtime/source/manifest.json',mrs['after']);need(len(outputs)==47,'complete 47-file output')
 A.write(a.output/'SOURCE_INPUTS.json',js({'schema':SCHEMA+'.source-inputs.r41.v1','files':{n:{k:v for k,v in s.items()if k!='physical'}for n,s in outputs.items()}}))
 a.package_output.mkdir(parents=True,exist_ok=False)
 for n,b in files.items():A.write(a.package_output/n,b)
 index={'schema':SCHEMA+'.package-inputs.r41.v1','files':{n:{'bytes':len(b),'sha256':sha(b)}for n,b in files.items()}};A.write(a.package_output/'INPUTS.json',js(index))
 for p,(b,s)in watch.items():need(A.read(Path(p))==(b,s),'accepted input identities unchanged after write')
 report={'schema':SCHEMA+'.source-generation.r41.v1','status':'PASS_SOURCE_AND_STATIC_ONLY','products':states['after'],'changed_functions':changed,'added_functions':added,'unrelated_original_complete_bodies_unchanged':4014-len(changed),'complete_aggregate_inverse':True,'complete_ssa_functions':cp['functions'],'exact_entry_parameter_lists':cp['functions'],'whole_function_owner_moves':patch['moves'],'all_other_function_owners_unchanged':True,'changed_units':unit_changes,'declaration_changes':declarations,'external_calls_before_after':counts,'original_limits':B.LIMITS,'module_dag_unchanged':bc['module_dependencies']==cc['module_dependencies'],'original_module_checker_passed':True,'inputs':{p:s for p,(_,s)in watch.items()},'outputs':outputs,'static_package':index,'native_executions':0,'runtime_qualified':False}
 A.write(a.output/'generate-report.json',js(report));A.write(a.package_output/'generate-report.json',js(report))
 print(json.dumps({'status':report['status'],'runtime':states['after']['runtime'],'manifest':states['after']['manifest'],'functions':cp['functions'],'instructions':cp['instructions'],'external_calls':counts[1],'changed_units':unit_changes},sort_keys=True))
if __name__=='__main__':main()
