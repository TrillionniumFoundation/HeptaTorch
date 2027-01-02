#!/usr/bin/env python3
"""Independent D7 -> rank3/4 repeated-dimension sum source package; original113/64 gates."""
import argparse,copy,hashlib,json,os,re,resource,signal,time,types
from pathlib import Path
PROFILE=dict(bytes=86249,sha256='c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314')
RUNTIME=dict(bytes=16237479,sha256='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
ENTRY=dict(bytes=11421,sha256='5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f')
UNIT=dict(bytes=406250,sha256='9b0c92f48ced6c4eb02ba22e48e6ec4af2d837f2a4ceda97cfb408df85cee39a')
PATCH=dict(bytes=129601,sha256='4096aab6f289e6b9d6a0dd12e687452f58072508591ddd153c3e296d54c9868f')
ROOT='source82/tools/current_runtime/source/runtime.hepta';MANIFEST='source82/tools/current_runtime/source/manifest.json'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'new whole readback');return pin(b)
def module(b,p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),'exec'),m.__dict__);return m
def one(raw,b,a):
 need(raw.count(b)==1,'unique before');n=raw.replace(b,a);need(n.count(a)==1 and n.replace(a,b)==raw,'whole inverse');return n
def whole(raw,name):
 start=raw.index(('fn '+name+'(').encode());end=raw.index(b'\nend\n',start)+5;return raw[start:end]
def clone(before):
 lines=[];block=None
 for old in before.splitlines():
  new=old.replace('sum32_broadcast_logical_','sum32_repeat_logical_');bm=re.fullmatch(r'block (\w+)\(([^)]*)\)',old)
  if old.startswith('fn '):new=new.replace(') ->',',entry_ctx_origin:u64,entry_ctx_perm:u64) ->')
  elif bm:
   block=bm[1];new=new[:-1]+(','if bm[2]else'')+block+'_ctx_origin:u64,'+block+'_ctx_perm:u64)'
  elif old.startswith(('  jump ','  branch ')):
   new=re.sub(r'(\w+)\(([^()]*)\)',lambda m:m[1]+'('+m[2]+(','if m[2]else'')+block+'_ctx_origin,'+block+'_ctx_perm)',new)
  elif '{"function":"tget"}'in old:
   m=re.fullmatch(r'  (\w+):u64 = call\(([^)]+)\) \{"function":"tget"\}',old);need(m,'complete original tget');a=m[2].split(',');need(len(a)==3,'tget arity');ix='repeat_index_'+m[1]
   new='  '+ix+':u64 = int.add.wrap('+block+'_ctx_origin,'+a[2]+')\n  '+m[1]+':u64 = call('+a[0]+','+a[1]+','+ix+','+block+'_ctx_perm) {"function":"sum32_repeat_element_v1"}'
  elif '"function":"sum32_broadcast_logical_'in old:new=new.replace(') {"function"',','+block+'_ctx_origin,'+block+'_ctx_perm) {"function"')
  lines.append(new)
 return '\n'.join(lines)+'\n'
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','entry','patch','output'):ap.add_argument('--'+n,type=Path,required=True)
 q=ap.parse_args();out=q.output;need(not out.exists(),'fresh output');out.mkdir(parents=True);start=time.monotonic();cpu=time.process_time()
 report=dict(schema='heptatorch.F32.repeat-rank34.complete113-source.v1',status='FAIL',native_executed=False,source_VM_executed=False,Torch_executed=False,runtime_qualified=False,whole_Owner_proof=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.nice(0)==19,'original nice19')
  eraw=q.entry.read_bytes();need(pin(eraw)==ENTRY,'fixed original ENTRY');E=module(eraw,q.entry,'_repeat_parent');need(E.EXPECTED_PROFILE==PROFILE,'parent profile binding')
  pb,pv=E.read(q.patch,PATCH);p=E.parse(pb);need(p['parent_profile']==PROFILE and p['parent_runtime']==RUNTIME,'source parent')
  c=E.load(q.package);report['parent_source_check']=E.check(c);need(len(c['data'])==113 and pin(c['data'][ROOT])==RUNTIME,'whole parent113')
  need(len(p['changed_functions'])==1 and p['changed_functions'][0]['name']=='reduce','only original reduce changed');ch=p['changed_functions'][0];b=ch['before'].encode();a=ch['after'].encode()
  need(whole(c['data'][ROOT],'reduce')==b and b.splitlines()[0]==a.splitlines()[0],'whole original reduce and ABI')
  v=b
  for e in ch['exact_branch_edits']:v=one(v,e['before'].encode(),e['after'].encode())
  need(v[:-4]+ch['appended_blocks'].encode()+b'end\n'==a,'exact two branches and two new blocks')
  need(a.count(ch['appended_blocks'].encode())==1,'unique appended blocks');v=a.replace(ch['appended_blocks'].encode(),b'')
  for e in reversed(ch['exact_branch_edits']):v=one(v,e['after'].encode(),e['before'].encode())
  need(v==b,'complete reduce inverse')
  calls=lambda x:[s.decode()for s in re.findall(rb'"function":"([^"]+)"',x)]
  need(calls(a)==calls(b)+['sum32_repeat_eligible_v1','sum32_repeat_sum_v1'],'exact ordered call prefix and two new callees')
  geometry=[x.encode()for x in p['new_geometry_functions']];need(len(geometry)==8 and len(p['private_clones'])==3,'eight geometry helpers and three numerical clones')
  clones=[]
  for h in p['private_clones']:
   old=h['before'].encode();new=h['after'].encode();need(whole(c['data'][ROOT],h['original_provider'])==old,'whole original rank2 helper')
   need(clone(h['before'])==h['after'],'independent exact provider/address/context derivation')
   need(''.join(x['before']for x in h['line_relation'])==h['before']and ''.join(x['after']for x in h['line_relation'])==h['after'],'whole clone forward/inverse relation')
   fp=lambda x:[s for s in x.splitlines()if b'"function":"native_softmax_exact_add"'in s]
   need(fp(old)==fp(new),'all floating calls and operand order unchanged');clones.append(new)
  added=geometry+clones;names=[x.split(b'(',1)[0][3:].decode()for x in added];need(names==p['added_functions']and len(set(names))==11,'eleven unique new names')
  for n in names:need(not re.search(rb'^fn '+re.escape(n.encode())+rb'\(',c['data'][ROOT],re.M),'private helper genuinely new')
  tail=b''.join(added);unit=p['unit'];u=c['data'][unit];need(pin(u)==UNIT and whole(u,'reduce')==b,'whole parent unit19')
  exports=re.findall(rb'^exports\([^\n]*\)\n',u,re.M);need(len(exports)==1,'one complete original exports')
  oldexp=exports[0];newexp=oldexp[:-2]+b','+','.join(names).encode()+b')\n'
  newraw=one(c['data'][ROOT],b,a)+tail;newunit=one(one(u,b,a),oldexp,newexp)+tail
  need(newraw[:-len(tail)].replace(a,b)==c['data'][ROOT]and newunit[:-len(tail)].replace(newexp,oldexp).replace(a,b)==u,'complete aggregate/unit inverse')
  heads=lambda x:re.findall(rb'^fn [^\n]+',x,re.M)
  need(heads(newraw)==heads(c['data'][ROOT])+[x.splitlines()[0]for x in added],'every original ABI and function order unchanged')
  for h in p['private_clones']:need(whole(newraw,h['original_provider'])==h['before'].encode(),'rank2 original provider unchanged')
  counts=dict(functions=len(heads(newraw)),blocks=len(re.findall(rb'^block ',newraw,re.M)),instructions=newraw.count(b' = '),units_planned=64);need(counts==p['expected_counts'],'whole population')
  m=E.parse(c['data'][MANIFEST]);m['name']='current4682-public-f32-repeat-rank34-sum-v1';m['runtime'].update({k:counts[k]for k in('functions','blocks','instructions')});m['runtime']['sha256']=pin(newraw)['sha256'];touched=[]
  for row in m['units']:
   if 'source82/tools/current_runtime/source/'+row['path']==unit:row['sha256']=pin(newunit)['sha256'];touched.append(row['name'])
  need(len(touched)==1,'only unit19 changed');changes={ROOT:newraw,unit:newunit,MANIFEST:enc(m)};profile=copy.deepcopy(c['profile']);profile['name']=m['name'];profile['source_counts']=counts
  profile['source_derivation']=dict(schema='heptatorch.F32.repeat-rank34.source-derivation.v1',parent_profile=PROFILE,parent_runtime=RUNTIME,parent_source_derivation=c['profile']['source_derivation'],patch=pin(pb),generator=pin(Path(__file__).read_bytes()),changed_functions=['reduce'],added_private_functions=names,scope=p['scope'],all_original_ABI_preserved=True,original14_limits_unchanged=True,native_qualification_inherited=False)
  for path,value in changes.items():profile['files'][path]=pin(value)
  changes['PROFILE.json']=enc(profile);newprofile=pin(changes['PROFILE.json']);target=out/'package'
  for path,value in sorted(c['data'].items()):put(target/path,changes.get(path,value))
  oldline=('EXPECTED_PROFILE = '+json.dumps(PROFILE,separators=(',',':'))+'\n').encode();newline=('EXPECTED_PROFILE = '+json.dumps(newprofile,separators=(',',':'))+'\n').encode();newentry=one(eraw,oldline,newline);put(out/'ENTRY.py',newentry)
  N=module(newentry,out/'ENTRY.py','_repeat_candidate');nc=N.load(target);report['candidate_source_check']=N.check(nc)
  unchanged=sorted(set(c['data'])-set(changes));need(len(unchanged)==109 and len(nc['data'])==113 and all(nc['data'][x]==c['data'][x]for x in unchanged)and all(nc['data'][x]==v for x,v in changes.items()),'all109 unchanged and four whole edits')
  for name in('original14_limits','toolchain','original_supervised_gate'):need(profile[name]==c['profile'][name],'original limits/tools/gates '+name)
  E.recheck(c);N.recheck(nc);last,lastv=E.read(q.patch,PATCH);need(last==pb and lastv==pv and q.entry.read_bytes()==eraw,'all controls unchanged')
  relation=dict(schema='heptatorch.F32.repeat-rank34.complete-source-inverses.v1',patch=p,runtime_before=RUNTIME,runtime_after=pin(newraw),unit=unit,unit_before=u.decode(),unit_after=newunit.decode(),manifest_before=c['data'][MANIFEST].decode(),manifest_after=changes[MANIFEST].decode(),profile_before=c['data']['PROFILE.json'].decode(),profile_after=changes['PROFILE.json'].decode(),entry_before=eraw.decode(),entry_after=newentry.decode(),unchanged_complete_members=unchanged,all_original_headers_preserved=True,all_original_bodies_other_than_reduce_unchanged=True,all_original_rank2_bodies_unchanged=True,all_whole_inverses_observed=True)
  rp=put(out/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(relation));used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<=15,'actual original CPU/wall')
  report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=pin(newraw),profile=newprofile,ENTRY=pin(newentry),unit=pin(newunit),source_counts=counts,complete_relation=rp,unchanged_files=109,original14_limits=profile['original14_limits'],parent_input_versions=c['versions'],candidate_input_versions=nc['versions'],all113_final_whole_reads=True,observed_CPU_seconds=used,observed_wall_seconds=elapsed);signal.alarm(0)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start);raise
 finally:put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),output=str(out))),flush=True)
if __name__=='__main__':main()
