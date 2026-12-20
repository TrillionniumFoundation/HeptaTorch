#!/usr/bin/env python3
"""One whole-function move; original31/256/7000/32768 limits remain fixed."""
import argparse,hashlib,importlib.util,json,os,re,stat,sys,time
from pathlib import Path
NAME='f64_dtype_audit'
MOVED='native_f32_glu_word'
OLD_FULL=dict(bytes=12852747,sha256='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69')
NEW_FULL=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
OLD_PROJECTED=dict(bytes=11711768,sha256='c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424')
BEFORE=dict(bytes=5363,sha256='e79bdb0b2af1650398054be251200a6b7630669a08e566babbb7b60cc6d7f7df')
AFTER=dict(bytes=6396,sha256='2ab2e07568ae79346606c403cf19fdc574608ad8d1123092c0ddd40809d7ce79')
MANIFEST=dict(bytes=5570,sha256='89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5')
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,'link_bytes':8388608,'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def source_parts(raw,q):
 tail=b''.join(q['definitions'].values());need(raw.endswith(tail),'complete definition suffix')
 return raw[:-len(tail)],list(q['definitions'])
def namespace(unit,name):return(unit if unit in('rng03','owners') else 'core',name)
def derive(originals_by_name,before,after,full,D):
 """Pure mapping31 -> mapping31 plus complete proof; no I/O or process."""
 need(D.LIMITS==LIMITS,'unchanged original source limits')
 need(pin(before)==BEFORE and pin(after)==AFTER and pin(full)==NEW_FULL,'exact body/fullsource pins')
 need(full.count(after)==1 and full.count(before)==0,'unique whole changed function')
 original_full=full.replace(after,before,1)
 need(pin(original_full)==OLD_FULL and original_full.replace(before,after,1)==full,'whole original3924 inverse')
 old_defs=D.parse_source(original_full)['definitions'];new_defs=D.parse_source(full)['definitions']
 need(list(old_defs)==list(new_defs) and len(old_defs)==3924,'unchanged complete3924 census/order')
 need([n for n in old_defs if old_defs[n]!=new_defs[n]]==[NAME] and old_defs[NAME]==before and new_defs[NAME]==after,'one complete changed body')
 names=list(originals_by_name);need(names==['rng03']+['scan3920v1_%02d'%i for i in range(29)]+['owners'],'exact original31 units/order')
 old={n:D.parse_source(originals_by_name[n],unit=True) for n in names}
 for n in D.SUPPORT:need(pin(originals_by_name[n])['sha256']==D.SUPPORT[n],'frozen support '+n)
 key_bodies={};core=set();donors=[]
 for u in names:
  q=old[u]
  if u not in D.SUPPORT:
   need(q['exports']==list(q['definitions']),'old complete core export order')
   for n,b in q['definitions'].items():need(old_defs.get(n)==b,'whole old runtime body '+n);core.add(n)
  for n,b in q['definitions'].items():
   k=namespace(u,n);need(k not in key_bodies,'unique namespaced definition');key_bodies[k]=b
  if u not in D.SUPPORT and NAME in q['definitions']:donors.append(u)
 need(len(donors)==1 and len(core)==3720,'unique donor/all3720 definitions')
 donor=donors[0];need(MOVED in old[donor]['definitions'] and old_defs[MOVED]==new_defs[MOVED],'one unchanged donor definition');header=original_full.split(b'\n',1)[0]+b'\n'
 old_projected=header+b''.join(b for n,b in old_defs.items() if n in core)
 need(pin(old_projected)==OLD_PROJECTED,'complete original projected source')
 new_projected=old_projected.replace(before,after,1);need(new_projected.replace(after,before,1)==old_projected,'whole projected inverse')
 providers={};declarations={}
 for u in names:
  for n in old[u]['exports']:
   need(n not in providers,'unique global exported symbol');providers[n]=u
   body=new_defs[n] if u not in D.SUPPORT else old[u]['definitions'][n]
   declarations[n]=re.sub(rb' entry\(\w+\)$',b' external()',body.split(b'\n')[0])+b'\n'
 calls={n:[t.decode() for t in D.CALL.findall(b)] for n,b in new_defs.items()}
 def render(u,order):
  need(len(order)==len(set(order)) and set(order)<=core,'unique complete core order')
  local=set(order);imports=sorted(set(t for n in order for t in calls[n])-local)
  need(set(imports)<=declarations.keys(),'all actual imports resolved')
  prefix=f"hia-asm.v1 hepta.hia.program.v8 {u}\nexports({','.join(order)})\n".encode()
  return prefix+b''.join(declarations[n] for n in imports)+b''.join(new_defs[n] for n in order)
 def metrics(raw,q):
  need(q['instructions']<=7000,'original conservative7000')
  return dict(source=pin(raw),definitions=q['functions'],signatures=len(q['signatures']),instructions=q['instructions'],blocks=q['blocks'],external_calls=sum(t.decode() in q['imports'] for t in D.CALL.findall(raw)))
 def analyse(raws,changed):
  parsed={u:(D.parse_source(raws[u],unit=True) if u in changed else old[u]) for u in names}
  exports={};definitions={};rows={}
  for u,q in parsed.items():
   rows[u]=metrics(raws[u],q)
   for n,b in q['definitions'].items():
    k=namespace(u,n);need(k not in definitions,'one actual namespaced definition');definitions[k]=b
   for n in q['exports']:
    need(n not in exports,'unique global exports');exports[n]=(u,q['signatures'][n])
  deps={}
  for u,q in parsed.items():
   targets=set()
   for n,sig in q['imports'].items():
    need(n in exports,'resolved whole imports');v,actual=exports[n];need(v!=u and sig==actual,'complete external ABI/effects');targets.add(v)
   deps[u]=targets
  seen=set()
  while len(seen)<31:
   ready={u for u,d in deps.items() if u not in seen and d<=seen};need(ready,'cyclic module imports');seen|=ready
  need(set(definitions)==set(key_bodies),'complete namespace population')
  for (scope,n),b in definitions.items():need(b==(new_defs[n] if scope=='core' else key_bodies[(scope,n)]),'every complete current body')
  cost=sum(r['external_calls'] for r in rows.values());need(cost<=32768,'original32768 capacity')
  return parsed,rows,{u:sorted(d) for u,d in deps.items()},cost
 old_cost=sum(sum(t.decode() in old[u]['imports'] for t in D.CALL.findall(originals_by_name[u])) for u in names)
 need(old_cost==31894,'whole original external calls')
 naive=render(donor,list(old[donor]['definitions']))
 try:D.parse_source(naive,unit=True)
 except ValueError as e:naive_error=str(e)
 else:raise ValueError('unchanged-layout257 rejection disappeared')
 need(naive_error=='unit exceeds pinned functions' and len(list(D.HEADER.finditer(naive)))==257,'exact original parser257 refusal')
 donor_order=[n for n in old[donor]['definitions'] if n!=MOVED];source_raw=render(donor,donor_order)
 trials=[];valid=[]
 for target in names:
  if target in D.SUPPORT or target==donor:continue
  order0=list(old[target]['definitions']);pos={n:i for i,n in enumerate(order0)}
  low=max((pos[n]+1 for n in calls[MOVED] if n in pos),default=0)
  high=min((pos[n] for n in order0 if MOVED in calls[n]),default=len(order0))
  row=dict(target=target,insertion_low=low,insertion_high=high)
  try:
   need(low<=high,'no insertion preserving other order')
   order=order0[:low]+[MOVED]+order0[low:];raw=render(target,order)
   candidate=dict(originals_by_name);candidate[donor]=source_raw;candidate[target]=raw
   parsed,ms,dag,cost=analyse(candidate,{donor,target})
   need(list(parsed[donor]['definitions'])==donor_order and [n for n in parsed[target]['definitions'] if n!=MOVED]==order0,'other order unchanged')
   row.update(valid=True,external_calls=cost,source_metrics=ms[donor],target_metrics=ms[target],module_DAG=True,insertion=low)
   valid.append((cost,abs(names.index(target)-names.index(donor)),target,candidate,parsed,ms,dag,low))
  except ValueError as e:row.update(valid=False,error=str(e))
  trials.append(row)
 need(len(trials)==28,'all other28 targets examined');need(valid,'no legal one-function move; original limits unchanged')
 _,_,target,derived,parsed,ms,dag,insertion=min(valid,key=lambda x:x[:3])
 all_new={namespace(u,n):b for u in names for n,b in parsed[u]['definitions'].items()}
 inverses=[];changed_units=[]
 for u in names:
  old_prefix,old_order=source_parts(originals_by_name[u],old[u]);new_prefix,new_order=source_parts(derived[u],parsed[u])
  reverse=old_prefix+b''.join(before if n==NAME and u not in D.SUPPORT else all_new[namespace(u,n)] for n in old_order)
  need(reverse==originals_by_name[u],'whole original31 inverse '+u)
  forward=new_prefix+b''.join(after if n==NAME and u not in D.SUPPORT else key_bodies[namespace(u,n)] for n in new_order)
  need(forward==derived[u],'whole forward relocated unit '+u)
  rec=dict(name=u,original=pin(originals_by_name[u]),derived=pin(derived[u]),whole_forward_and_reverse_equal=True)
  if derived[u]!=originals_by_name[u]:
   changed_units.append(u);rec.update(original_prefix=old_prefix.decode(),derived_prefix=new_prefix.decode(),original_order=old_order,derived_order=new_order)
  else:need(old_prefix==new_prefix and old_order==new_order,'unchanged whole unit')
  inverses.append(rec)
 need(set(changed_units)=={donor,target},'only source/target units change')
 for u in names:
  expected=[n for n in old[u]['definitions'] if not(u==donor and n==MOVED)]
  actual=[n for n in parsed[u]['definitions'] if not(u==target and n==MOVED)]
  need(expected==actual,'all other positions/order')
  for n in actual:need(parsed[u]['definitions'][n]==(after if n==NAME and u not in D.SUPPORT else old[u]['definitions'][n]),'all unmoved bodies except exact approved audit')
 proof=dict(status='PASS_PURE_SOURCE_ONE_WHOLE_FUNCTION_RELOCATION',source=pin(full),original_source=pin(original_full),projected=pin(new_projected),original_projected=pin(old_projected),changed_function=NAME,moved_function=MOVED,moved_body=pin(new_defs[MOVED]),before=BEFORE,after=AFTER,source_unit=donor,target_unit=target,insertion_index=insertion,unit_count=31,functions=3924,projected_functions=3720,old_external_calls=old_cost,external_calls=sum(r['external_calls'] for r in ms.values()),global_external_call_limit=32768,conservative_instruction_limit=7000,original_limits=dict(D.LIMITS),naive_rejection=dict(error=naive_error,signatures=257,unit=donor,source=pin(naive)),target_trials=trials,legal_targets=len(valid),changed_units=changed_units,whole31_unit_inverses=inverses,units=ms,module_dependencies=dag,all_other_function_positions_order_and_bytes_equal=True,compiler_executed=False,native_executed=False,numerical_qualification=False)
 return derived,proof

def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'checked isolated source gate')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('basis-partition','full-source','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();here=Path(__file__).resolve().parent;started=time.monotonic();inputs={};raws={};audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event in ('subprocess.Popen','os.system','os.posix_spawn','os.fork','os.forkpty','socket.connect') or event.startswith(('os.exec','os.spawn')):
   audit['process_attempts']+=1;raise RuntimeError('source-only gate refuses processes/network')
  if event=='import' and args and str(args[0]).split('.')[0]=='torch':
   audit['Torch_import_attempts']+=1;raise RuntimeError('source-only gate refuses Torch')
 sys.addaudithook(hook)
 def identity(s):return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
 def read(path,expected=None):
  path=Path(path).absolute();s=path.lstat()
  need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'ordinary complete0644 input '+str(path))
  raw=path.read_bytes();need(identity(s)==identity(path.lstat()) and len(raw)==s.st_size,'stable whole input')
  if expected is not None:need(pin(raw)['sha256']==expected if isinstance(expected,str) else pin(raw)=={k:expected[k] for k in ('bytes','sha256')},'exact full pin '+str(path))
  row=dict(**pin(raw),mode=420,physical=identity(s));key=str(path)
  need(key not in raws or (raws[key]==raw and inputs[key]==row),'same full physical input');raws[key]=raw;inputs[key]=row;return raw
 def save(path,raw):
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb') as f:f.write(raw)
  path.chmod(420);need(path.read_bytes()==raw,'whole output readback')
 lock=json.loads(read(here/'source-lock.json'));rows=lock['files']
 need(len(rows)==len({r['path'] for r in rows}),'unique package rows')
 need(not any(x.is_symlink() for x in here.rglob('*')),'no source symlinks')
 need({x.relative_to(here).as_posix() for x in here.rglob('*') if x.is_file()}=={r['path'] for r in rows}|{'source-lock.json'},'whole closed package')
 for r in rows:read(here/r['path'],r)
 for name,h in [('basis-build-portable.py','46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'),('basis-source-checker.py','9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),('basis-ssa-slot-checker.py','512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7'),('basis-joint-compose.py','c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375')]:read(here/name,h)
 D=module(here/'basis-build-portable.py','audit_layout_original_builder');C=module(here/'basis-source-checker.py','audit_layout_original_checker');S=module(here/'basis-ssa-slot-checker.py','audit_layout_original_ssa');J=module(here/'basis-joint-compose.py','audit_layout_original_joint')
 before=read(here/'before.hepta',BEFORE);after=read(here/'after.hepta',AFTER);inverse=json.loads(read(here/'audit-body-inverse.json'))
 x=inverse['edit'];aa=x['before'].encode();bb=x['after'].encode()
 need(inverse['basis']==BEFORE and inverse['derived']==AFTER and before.count(aa)==after.count(bb)==x['occurrences']==1,'exact original body edit')
 need(before.replace(aa,bb,1)==after and after.replace(bb,aa,1)==before,'complete approved body forward/reverse')
 manifest_raw=read(a.basis_partition/'manifest.json',MANIFEST);manifest=json.loads(manifest_raw)
 need(read(here/'parent-manifest.json',MANIFEST)==manifest_raw,'same frozen old manifest')
 old_runtime,old_units,old_check=D.check_sources(manifest,a.basis_partition,read)
 need(pin(old_runtime)==OLD_PROJECTED and len(old_units)==31,'whole old partition input')
 originals={e['name']:raw for e,raw,q in old_units};full=read(a.full_source,NEW_FULL)
 derived,proof=derive(originals,before,after,full,D)
 need(not a.output.exists() and not a.output.is_symlink(),'fresh source-only output');a.output.mkdir(parents=True)
 new_runtime=old_runtime.replace(before,after,1);need(pin(new_runtime)==proof['projected'],'whole output runtime')
 out=a.output/'partition';save(out/'runtime.hepta',new_runtime)
 q=D.parse_source(new_runtime);mm=dict(manifest,name='scan3924_audit_tail_single_function_relocation_v1',runtime=dict(manifest['runtime'],sha256=pin(new_runtime)['sha256'],functions=q['functions'],blocks=q['blocks'],instructions=q['instructions']),units=[])
 for row in manifest['units']:
  n=row['name'];b=derived[n];save(out/row['path'],b);mm['units'].append(dict(row,sha256=pin(b)['sha256']))
 mmraw=encode(mm);save(out/'manifest.json',mmraw)
 actual,units,checked=D.check_sources(mm,out,read);need(actual==new_runtime and len(units)==31,'original physical31 source recheck')
 unit_checks=[]
 for e,b,q in units:
  for n,body in q['definitions'].items():C.check_function(n,body)
  slots=S.inspect_source(b,D,unit=True);highest=max(v['highest_ssa_slot'] for v in slots)
  need(highest<=2047 and q['instructions']<=7000,'original SSA2047/conservative7000')
  unit_checks.append(dict(name=e['name'],highest_ssa_slot=highest,source=pin(b),functions=q['functions'],signatures=len(q['signatures']),blocks=q['blocks'],instructions=q['instructions']))
 math={n:J.checked_math(b,D,C,S) for n,b in [('full3924',full),('retained3720',new_runtime)]}
 need(math['full3924']['functions']==3924 and math['retained3720']['functions']==3720 and all(v['highest_ssa_slot']<=2047 for v in math.values()),'all complete original math gates')
 need(J.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'pure original joint audit')
 # Two actual altered inputs must be rejected before a layout can be admitted.
 controls=[]
 for label,bad_before,bad_full in [('changed-approved-body',before+b'\n',full),('changed-full-source',before,full+b'\n')]:
  try:derive(originals,bad_before,after,bad_full,D)
  except ValueError as e:controls.append(dict(name=label,rejected=True,error=str(e)))
  else:raise ValueError('accepted mutated whole input '+label)
 for n in proof['changed_units']:
  save(a.output/'originals'/f'{n}.hepta',originals[n]);save(a.output/'derived'/f'{n}.hepta',derived[n])
 save(a.output/'aggregate.hepta',full)
 save(a.output/'plan.json',encode(proof));save(a.output/'whole-unit-inverses.json',encode(proof['whole31_unit_inverses']))
 for path,b in list(raws.items()):need(read(path)==b,'complete physical reread')
 result=dict(status='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SINGLE_FUNCTION_RELOCATION',plan=pin(encode(proof)),source=pin(full),projected=pin(new_runtime),old_manifest=MANIFEST,manifest=pin(mmraw),changed_units=proof['changed_units'],source_unit=proof['source_unit'],target_unit=proof['target_unit'],functions=3924,projected_functions=3720,unit_count=31,external_calls=proof['external_calls'],naive_rejection=proof['naive_rejection'],source_check=checked,original_source_check=old_check,whole_source_checks=math,unit_checks=unit_checks,whole31_unit_inverses=proof['whole31_unit_inverses'],rejection_controls=controls,original_limits=dict(D.LIMITS),conservative_instruction_limit=7000,global_external_call_limit=32768,all_input_bytes_modes_identities_rechecked=True,inputs=inputs,audit=audit,compiler_executed=False,native_executed=False,numerical_qualification=False,elapsed=time.monotonic()-started)
 save(a.output/'report.json',encode(result))
 print(json.dumps({k:result[k] for k in ('status','source','projected','manifest','source_unit','target_unit','unit_count','external_calls','elapsed')},sort_keys=True),flush=True)
if __name__=='__main__':main()
