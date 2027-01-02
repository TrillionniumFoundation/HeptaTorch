#!/usr/bin/env python3
"""New complete b7 + broadcast sum + mean owned-gradient source identity."""
import argparse,copy,hashlib,json,os,re,resource,signal,time,types
from pathlib import Path
PROFILE=dict(bytes=81678,sha256='6d74aaad6542eef4f18d5acd27119e409d5493d15e982bb0aa9f3d8f25a2464b')
RUNTIME=dict(bytes=16221896,sha256='b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b')
ENTRY=dict(bytes=11421,sha256='2dbe70674afcc66b9380728a090c598bb4a444adcba5fecfb974b799d5d05ec1')
ROOT='source82/tools/current_runtime/source/runtime.hepta';MANIFEST='source82/tools/current_runtime/source/manifest.json'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole new readback');return pin(b)
def module(b,p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),'exec'),m.__dict__);return m
def one(raw,b,a):
 need(raw.count(b)==1,'unique before literal');n=raw.replace(b,a);need(n.count(a)==1 and n.replace(a,b)==raw,'whole inverse');return n
def whole(raw,name):
 s=raw.index(('fn '+name+'(').encode());e=raw.index(b'\nend\n',s)+5;return raw[s:e]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','entry','patch','mean-patch','output'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--patch-sha256',required=True);ap.add_argument('--mean-sha256',required=True);q=ap.parse_args();out=q.output;need(not out.exists(),'fresh source preparation');out.mkdir(parents=True);start=time.monotonic();cpu=time.process_time();report=dict(schema='heptatorch.F32.broadcast-row-and-mean.complete113-source.v1',status='FAIL',native_executed=False,source_VM_executed=False,Torch_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.nice(0)==19,'original nice19')
  eraw=q.entry.read_bytes();need(pin(eraw)==ENTRY,'whole original ENTRY');E=module(eraw,q.entry,'_broadcast_parent');need(E.EXPECTED_PROFILE==PROFILE,'parent profile binding')
  pb,pv=E.read(q.patch,dict(bytes=q.patch.stat().st_size,sha256=q.patch_sha256));p=E.parse(pb);need(p['parent_profile']==PROFILE and p['parent_runtime']==RUNTIME and p['changed_functions']==['reduce']and len(p['private_helper_clones'])==3,'exact fixed source derivation')
  c=E.load(q.package);report['parent_source_check']=E.check(c);need(len(c['data'])==113 and pin(c['data'][ROOT])==RUNTIME,'whole original113')
  mb,mv=E.read(q.mean_patch,dict(bytes=59903,sha256=q.mean_sha256));mp=E.parse(mb)
  need(pin(mb)==dict(bytes=59903,sha256='bf9953f9fce8a8a260885f08097c4bd9c0883b911bbdb1037152baa6b14be12d'),'fixed complete mean patch')
  mean_name='expm1_previous_incoming_describe';mean_unit='source82/tools/current_runtime/source/units/scan3920v1_02.hepta'
  need(list(mp['changed'])==[mean_name] and mp['additions']=={} and mp['unit']==mean_unit,'one complete independent mean body')
  mean_change=mp['changed'][mean_name];mean_before=mean_change['before'].encode();mean_after=mean_change['after'].encode();mean_old_unit=c['data'][mean_unit]
  need(whole(c['data'][ROOT],mean_name)==mean_before and whole(mean_old_unit,mean_name)==mean_before,'exact mean parent body in b7 runtime and unit')
  need(pin(mean_before)=={k:mean_change['before_pin'][k]for k in ('bytes','sha256')}and pin(mean_after)=={k:mean_change['after_pin'][k]for k in ('bytes','sha256')},'both complete mean body pins')
  v=mean_before
  for x in mp['edits']:v=one(v,x['before'].encode(),x['after'].encode())
  need(v==mean_after and mean_after.count(b' = ')==mean_before.count(b' = ')+3,'complete mean three-op forward')
  for x in reversed(mp['edits']):v=one(v,x['after'].encode(),x['before'].encode())
  need(v==mean_before and mean_before.splitlines()[0]==mean_after.splitlines()[0],'complete mean inverse and ABI')
  need([x for x in mean_before.splitlines()if b' = call('in x]==[x for x in mean_after.splitlines()if b' = call('in x],'complete mean calls/effects unchanged')
  mean_new_unit=one(mean_old_unit,mean_before,mean_after)
  need(pin(mean_old_unit)=={k:mp['unit_before'][k]for k in ('bytes','sha256')}and pin(mean_new_unit)=={k:mp['unit_after'][k]for k in ('bytes','sha256')},'complete fixed mean unit inverse')
  change=p['changes'][0];b=change['before']['source'].encode();a=change['after']['source'].encode();need(whole(c['data'][ROOT],'reduce')==b and pin(b)=={k:change['before'][k]for k in ('bytes','sha256')}and pin(a)=={k:change['after'][k]for k in ('bytes','sha256')},'complete old/new reduce')
  need(b.splitlines()[0]==a.splitlines()[0],'unchanged public signature');ed=change['branch_edit'];tmp=one(b,ed['before'].encode(),ed['after'].encode());need(tmp[:-4]+change['appended_blocks'].encode()+b'end\n'==a,'exact branch and appended blocks')
  need(a[:a.index(b'block sum32_broadcast_rank')].replace(ed['after'].encode(),ed['before'].encode())+b'end\n'==b,'reduce complete reverse')
  calls=lambda raw:[v.decode()for v in re.findall(rb'"function":"([^"]+)"',raw)];need(calls(b)==change['old_calls']and calls(a)==change['new_calls']and calls(a)[:len(calls(b))]==calls(b),'complete original static call prefix retained')
  added=[];newnames=[]
  for h in p['private_helper_clones']:
   old=h['before']['source'].encode();new=h['after']['source'].encode();need(whole(c['data'][ROOT],h['original_provider'])==old and pin(old)=={k:h['before'][k]for k in ('bytes','sha256')}and pin(new)=={k:h['after'][k]for k in ('bytes','sha256')},'whole fixed original helper and clone')
   v=old
   for x in h['exact_replacements']:
    xx=x['before'].encode();yy=x['after'].encode();need(v.count(xx)==x['occurrences'],'exact helper edit count');v=v.replace(xx,yy)
   need(v==new,'complete helper forward')
   for x in reversed(h['exact_replacements']):
    xx=x['after'].encode();yy=x['before'].encode();need(v.count(xx)==x['occurrences'],'exact reverse edit count');v=v.replace(xx,yy)
   need(v==old and not re.search(rb'^fn '+re.escape(h['name'].encode())+rb'\(',c['data'][ROOT],re.M),'complete helper reverse and genuinely new local name');added.append(new);newnames.append(h['name'])
  need(newnames==p['added_functions'],'all three explicit private names');tail=b''.join(added);unit=p['unit'];u=c['data'][unit];need(pin(u)==p['parent_unit']and whole(u,'reduce')==b,'complete parent unit')
  rexp=p['unit_export_edit'];oldexp=rexp['before'].encode();newexp=rexp['after'].encode();need(newexp==oldexp[:-2]+b','+','.join(newnames).encode()+b')\n','only three appended exports')
  newraw=one(c['data'][ROOT],b,a)+tail;newunit=one(one(u,b,a),oldexp,newexp)+tail;need(pin(newraw)==p['runtime_after']and pin(newunit)==p['unit_after'],'whole fixed candidate source and unit')
  need(newraw[:-len(tail)].replace(a,b)==c['data'][ROOT]and newunit[:-len(tail)].replace(newexp,oldexp).replace(a,b)==u,'whole aggregate and unit inverse')
  newraw=one(newraw,mean_before,mean_after)
  need(newraw[:-len(tail)].replace(mean_after,mean_before).replace(a,b)==c['data'][ROOT],'complete combined runtime reverse')
  heads=lambda x:re.findall(rb'^fn [^\n]+',x,re.M);need(heads(newraw)==heads(c['data'][ROOT])+[h.splitlines()[0]for h in added],'all original ABI/order and precisely three added headers')
  counts=dict(functions=len(heads(newraw)),blocks=len(re.findall(rb'^block ',newraw,re.M)),instructions=newraw.count(b' = '),units_planned=64);need(counts==dict(p['expected_counts'],instructions=p['expected_counts']['instructions']+3),'whole independent combined population')
  m=E.parse(c['data'][MANIFEST]);m['name']='current4671-public-constant-broadcast-mean-v1';m['runtime'].update({k:counts[k]for k in ('functions','blocks','instructions')});m['runtime']['sha256']=pin(newraw)['sha256'];touched=[]
  for row in m['units']:
   if 'source82/tools/current_runtime/source/'+row['path']==unit:row['sha256']=pin(newunit)['sha256'];touched.append(row['name'])
   if 'source82/tools/current_runtime/source/'+row['path']==mean_unit:row['sha256']=pin(mean_new_unit)['sha256'];touched.append(row['name'])
  need(len(touched)==2,'exact two disjoint changed units');changes={ROOT:newraw,unit:newunit,mean_unit:mean_new_unit,MANIFEST:enc(m)};profile=copy.deepcopy(c['profile']);profile['name']=m['name'];profile['source_counts']=counts;profile['source_derivation']=dict(schema='heptatorch.F32.broadcast-row-and-mean.source-derivation.v1',parent_profile=PROFILE,parent_runtime=RUNTIME,parent_source_derivation=c['profile']['source_derivation'],patch=pin(pb),generator=pin(Path(__file__).read_bytes()),changed_functions=['reduce',mean_name],added_private_functions=newnames,scope=p['scope'],mean_patch=pin(mb),mean_scope=mp['semantic_scope'],all_original_ABI_preserved=True,original14_limits_unchanged=True,native_qualification_inherited=False)
  for path,value in changes.items():profile['files'][path]=pin(value)
  changes['PROFILE.json']=enc(profile);newprofile=pin(changes['PROFILE.json']);target=out/'package'
  for path,value in sorted(c['data'].items()):put(target/path,changes.get(path,value))
  oldline=('EXPECTED_PROFILE = '+json.dumps(PROFILE,separators=(',',':'))+'\n').encode();newline=('EXPECTED_PROFILE = '+json.dumps(newprofile,separators=(',',':'))+'\n').encode();newentry=one(eraw,oldline,newline);put(out/'ENTRY.py',newentry);N=module(newentry,out/'ENTRY.py','_broadcast_candidate');nc=N.load(target);report['candidate_source_check']=N.check(nc)
  unchanged=sorted(set(c['data'])-set(changes));need(len(unchanged)==108 and len(nc['data'])==113 and all(nc['data'][x]==c['data'][x]for x in unchanged)and all(nc['data'][x]==v for x,v in changes.items()),'all108 unchanged and five exact complete edits')
  need(profile['original14_limits']==c['profile']['original14_limits']and profile['toolchain']==c['profile']['toolchain']and profile['original_supervised_gate']==c['profile']['original_supervised_gate'],'original gates, limits and tools unchanged');E.recheck(c);N.recheck(nc);last,lastv=E.read(q.patch,pin(pb));mlast,mlastv=E.read(q.mean_patch,pin(mb));need(last==pb and lastv==pv and mlast==mb and mlastv==mv and q.entry.read_bytes()==eraw,'whole fixed controls unchanged')
  relation=dict(schema='heptatorch.F32.broadcast-row-and-mean.complete-source-inverses.v1',patch=p,mean_patch=mp,mean_unit=mean_unit,mean_unit_before=mean_old_unit.decode(),mean_unit_after=mean_new_unit.decode(),runtime_before=RUNTIME,runtime_after=pin(newraw),unit=unit,unit_before=u.decode(),unit_after=newunit.decode(),manifest_before=c['data'][MANIFEST].decode(),manifest_after=changes[MANIFEST].decode(),profile_before=c['data']['PROFILE.json'].decode(),profile_after=changes['PROFILE.json'].decode(),entry_before=eraw.decode(),entry_after=newentry.decode(),unchanged_complete_members=unchanged,all_original_function_headers_preserved=True,original_functions_other_than_two_patched_bodies_wholly_unchanged=True,all_three_private_clones_complete_forward_and_reverse=True,all_whole_inverses_observed=True)
  rp=put(out/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(relation));used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<=15,'actual original CPU/wall boundaries');report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=pin(newraw),profile=newprofile,ENTRY=pin(newentry),unit=pin(newunit),mean_unit=pin(mean_new_unit),source_counts=counts,complete_relation=rp,unchanged_files=len(unchanged),original14_limits=profile['original14_limits'],parent_input_versions={k:list(map(str,v))for k,v in c['versions'].items()},candidate_input_versions={k:list(map(str,v))for k,v in nc['versions'].items()},all113_final_whole_reads=True,observed_CPU_seconds=used,observed_wall_seconds=elapsed);signal.alarm(0)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start);raise
 finally:put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),output=str(out))))
if __name__=='__main__':main()
