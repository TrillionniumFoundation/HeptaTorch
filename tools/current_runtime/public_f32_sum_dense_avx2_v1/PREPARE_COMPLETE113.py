#!/usr/bin/env python3
"""Propagate fixed whole-function patches through the original complete113 gate."""
import argparse,copy,hashlib,json,os,re,resource,signal,sys,time,types
from pathlib import Path
PARENT_PROFILE={'bytes':74174,'sha256':'39c5c954780294fa67d7d4d08aa05c77a336a56e57415975caf44508791c5c76'}
PARENT_RUNTIME={'bytes':16210794,'sha256':'42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb'}
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'
ENTRY_PIN={'bytes':11421,'sha256':'ee0a25ea4110612cdb4a86817af02899560b985983fe37e2deecbe032ccac0e6'}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(raw,path,label):
 m=types.ModuleType(label);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole new output readback');return pin(b)
def replace(raw,b,a):
 need(raw.count(b)==1,'whole original body occurs exactly once');out=raw.replace(b,a);need(out.count(a)==1 and out.replace(a,b)==raw,'whole inverse');return out
def heads(raw):return re.findall(rb'^fn [^\n]+',raw,re.M)
def counts(raw):return {'functions':len(re.findall(rb'^fn ',raw,re.M)),'blocks':len(re.findall(rb'^block ',raw,re.M)),'instructions':raw.count(b' = '),'units_planned':64}
def main():
 a=argparse.ArgumentParser(allow_abbrev=False)
 for n in('package','entry','patch','output'):a.add_argument('--'+n,type=Path,required=True)
 a.add_argument('--patch-sha256',required=True);q=a.parse_args();start=time.monotonic();cpu=time.process_time();out=q.output.resolve();need(not out.exists(),'fresh output');out.mkdir(parents=True)
 report={'schema':'heptatorch.public-f32-sum.dense-avx2.complete113-source.v1','status':'FAIL','limits':{'CPU_seconds':10,'wall_seconds':15,'outer_seconds':20,'address_space_bytes':268435456,'nice':19},'native_executed':False,'source_VM_executed':False,'Torch_executed':False,'runtime_qualified':False,'full_pytorch_rewrite_complete':False}
 try:
  resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.getpriority(os.PRIO_PROCESS,0)>=19,'original nice19')
  entry=q.entry.read_bytes();need(pin(entry)==ENTRY_PIN,'fixed complete original ENTRY');E=mod(entry,q.entry,'_join_parent_entry');need(E.EXPECTED_PROFILE==PARENT_PROFILE,'parent profile binding')
  patch_raw,patch_version=E.read(q.patch,{'bytes':q.patch.stat().st_size,'sha256':q.patch_sha256});patch=E.parse(patch_raw)
  need(patch['parent_runtime']==PARENT_RUNTIME and patch['parent_profile']==PARENT_PROFILE,'fixed aggregate patch parent')
  c=E.load(q.package);report['parent_source_check']=E.check(c);need(len(c['data'])==113 and pin(c['data'][RUNTIME])==PARENT_RUNTIME,'complete113 original source')
  replacement={RUNTIME:c['data'][RUNTIME]};units={};seen=set();all_calls=[]
  for x in patch['changes']:
   need(x['name']not in seen,'unique changed function');seen.add(x['name']);b=x['before']['source'].encode();n=x['after']['source'].encode();unit=x['unit']
   need(pin(b)=={k:x['before'][k]for k in('bytes','sha256')}and pin(n)=={k:x['after'][k]for k in('bytes','sha256')},'both whole-body pins')
   need(heads(b)==heads(n)and len(heads(b))==1,'original public ABI')
   calls=lambda body:re.findall(rb'"function":"([^"]+)"',body)
   extra=patch['new_calls_by_function'][x['name']]
   need(calls(b)==[v.encode()for v in x['old_calls']]and calls(n)==[v.encode()for v in x['new_calls']],'whole declared old/new call sequences')
   need(x['name']=='reduce'and extra==['r43_local_getw_scan3920v1_19','is_dense','mse_reduce_order_sum'],'only scoped rank/dense reads and unchanged original cascade helper')
   expected_calls=calls(b)+[v.encode()for v in extra]
   need(calls(n)==expected_calls,'all original static calls retained as complete prefix')
   edited=b
   for e in x['exact_edits']:edited=replace(edited,e['before'].encode(),e['after'].encode())
   need(edited==n,'every complete body edit applied exactly')
   for e in reversed(x['exact_edits']):edited=replace(edited,e['after'].encode(),e['before'].encode())
   need(edited==b,'every complete body edit reversed exactly')
   replacement[RUNTIME]=replace(replacement[RUNTIME],b,n);units[unit]=replace(units.get(unit,c['data'][unit]),b,n)
   all_calls.append({'function':x['name'],'old_calls':[v.decode()for v in calls(b)],'new_calls':[v.decode()for v in calls(n)],'added_scoped_reads':extra})
  need(seen==set(patch['changed_functions'])=={'reduce'},'exact one changed original function')
  imp=patch['unit_import'];need(imp['unit']in units and imp['provider']=='mse_reduce_order_sum','same one existing unit and original helper provider')
  need(pin(c['data'][imp['unit']])==patch['original_unit'],'complete original unit pin')
  units[imp['unit']]=replace(units[imp['unit']],imp['before_anchor'].encode(),imp['after_anchor'].encode())
  need(pin(units[imp['unit']])==patch['candidate_unit'],'complete exact candidate unit pin')
  replacement.update(units)
  need(heads(c['data'][RUNTIME])==heads(replacement[RUNTIME]),'all4668 original ABI headers unchanged');new_counts=counts(replacement[RUNTIME]);need(new_counts==patch['expected_counts'],'independent aggregate population')
  need(pin(replacement[RUNTIME])=={k:patch['runtime_after'][k]for k in('bytes','sha256')},'complete fixed candidate runtime')
  for path,raw in list(replacement.items()):
   inverse=raw
   if path==imp['unit']:inverse=replace(inverse,imp['after_anchor'].encode(),imp['before_anchor'].encode())
   for x in reversed(patch['changes']):
    if path==RUNTIME or x['unit']==path:inverse=replace(inverse,x['after']['source'].encode(),x['before']['source'].encode())
   need(inverse==c['data'][path],'complete aggregate/unit inverse')
  manifest=E.parse(c['data'][MANIFEST]);manifest['name']='current4668-public-f32-sum-dense-avx2-v1';manifest['runtime'].update({k:new_counts[k]for k in('functions','blocks','instructions')});manifest['runtime']['sha256']=pin(replacement[RUNTIME])['sha256']
  changed_units=[]
  for row in manifest['units']:
   rel='source82/tools/current_runtime/source/'+row['path']
   if rel in units:row['sha256']=pin(units[rel])['sha256'];changed_units.append(rel)
  need(set(changed_units)==set(units),'complete changed unit propagation');replacement[MANIFEST]=enc(manifest)
  p=copy.deepcopy(c['profile']);p['name']=manifest['name'];p['source_counts']=new_counts
  p['source_derivation']={'schema':'heptatorch.public-f32-sum.dense-avx2.scoped-source.v1','parent_profile':PARENT_PROFILE,'parent_runtime':PARENT_RUNTIME,'parent_source_derivation':c['profile']['source_derivation'],'patch':pin(patch_raw),'generator':pin(Path(__file__).read_bytes()),'changed_functions':['reduce'],'original14_limits_unchanged':True,'all_original_ABI_and_static_call_prefix_preserved':True,'unchanged_existing_helper':'mse_reduce_order_sum','scope':patch['scope'],'same_one_unit_with_one_existing_provider_import':True,'native_qualification_inherited':False}
  for rel,raw in replacement.items():p['files'][rel]=pin(raw)
  replacement['PROFILE.json']=enc(p);new_profile=pin(replacement['PROFILE.json'])
  target=out/'package';versions={}
  for rel,raw in sorted(c['data'].items()):versions[rel]=put(target/rel,replacement.get(rel,raw))
  old_line=('EXPECTED_PROFILE = '+json.dumps(PARENT_PROFILE,separators=(',',':'))+'\n').encode();new_line=('EXPECTED_PROFILE = '+json.dumps(new_profile,separators=(',',':'))+'\n').encode();new_entry=replace(entry,old_line,new_line);put(out/'ENTRY.py',new_entry)
  N=mod(new_entry,out/'ENTRY.py','_join_candidate_entry');nc=N.load(target);report['candidate_source_check']=N.check(nc)
  unchanged=sorted(set(c['data'])-set(replacement));need(len(nc['data'])==113 and len(unchanged)==113-len(replacement),'all physical113')
  need(all(nc['data'][k]==c['data'][k]for k in unchanged),'all untouched complete members unchanged');need(all(nc['data'][k]==v for k,v in replacement.items()),'all exact changed member bytes')
  need(p['original14_limits']==c['profile']['original14_limits']and p['toolchain']==c['profile']['toolchain']and p['original_supervised_gate']==c['profile']['original_supervised_gate'],'all original native source limits and toolchain')
  E.recheck(c);N.recheck(nc);final_patch,final_version=E.read(q.patch,pin(patch_raw));need(final_patch==patch_raw and final_version==patch_version,'whole patch immutable');need(q.entry.read_bytes()==entry,'whole entry unchanged')
  full={'schema':'heptatorch.public-f32-sum.dense-avx2.complete113-source-inverses.v1','patch':patch,'runtime_before':PARENT_RUNTIME,'runtime_after':pin(replacement[RUNTIME]),'units':{k:{'before':c['data'][k].decode(),'after':v.decode()}for k,v in units.items()},'manifest_before':c['data'][MANIFEST].decode(),'manifest_after':replacement[MANIFEST].decode(),'profile_before':c['data']['PROFILE.json'].decode(),'profile_after':replacement['PROFILE.json'].decode(),'entry_before':entry.decode(),'entry_after':new_entry.decode(),'unchanged_complete_members':unchanged,'all4668_ABI_headers_unchanged':True,'all_changed_function_calls_in_original_order':all_calls,'all_whole_inverses_observed':True,'source_only':True}
  relation=put(out/'COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json',enc(full));elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,'actual original CPU/wall limits')
  report.update(status='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY',runtime=pin(replacement[RUNTIME]),profile=new_profile,changed_units={k:pin(v)for k,v in units.items()},source_counts=new_counts,ENTRY=pin(new_entry),complete_relation=relation,unchanged_files=len(unchanged),all_original_ABI_and_calls_preserved=True,parent_input_versions=c['versions'],candidate_input_versions=nc['versions'],all113_final_whole_reads=True,observed_CPU_seconds=used,observed_wall_seconds=elapsed,original14_limits=p['original14_limits'])
  signal.alarm(0)
 except BaseException as e:
  report.update(error_type=type(e).__name__,error=str(e),observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start);raise
 finally:
  put(out/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'output':str(out)},sort_keys=True))
if __name__=='__main__':main()
