#!/usr/bin/env python3
"""Apply the explicit empty leaf-gradient stride repair to the complete fixed package."""
import argparse,copy,hashlib,json,resource,signal,time,types
from pathlib import Path
P={'bytes':26534,'sha256':'bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a'}
E={'bytes':11421,'sha256':'20935db543c8eafe3a6e5825d6dc8bb23e00a9a919a8a8a2225f5d6af7c56320'}
R={'bytes':15674964,'sha256':'6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd'}
F={'bytes':1150,'sha256':'42afe8d435ae7f7cdb1149fc71492ec832e7c936ba1bf1af8ce0572808b5daee'}
S='source82/tools/current_runtime/source/'
U=S+'units/scan3920v1_09.hepta'
OLD='''block allocate(av7:mutbuf,av8:u64,av9:u64,av10:u64)
  av11:u64 = call(av7,av9) {"function":"te_output"}
'''
NEW='''block allocate(av7:mutbuf,av8:u64,av9:u64,av10:u64)
  lg_ptr:u64 = call(av7,av9) {"function":"dptr"}
  lg_eight:u64 = const() {"value":8}
  lg_count_at:u64 = int.add.wrap(lg_ptr,lg_eight)
  lg_count:u64 = call(av7,lg_count_at) {"function":"r43_local_getw_scan3920v1_09"}
  lg_zero:u64 = const() {"value":0}
  lg_empty:bool = compare.eq(lg_count,lg_zero)
  branch lg_empty allocate_empty(av7,av8,av9,av10) allocate_nonempty(av7,av8,av9,av10)
block allocate_empty(le_s:mutbuf,le_view:u64,le_base:u64,le_seed:u64)
  le_node:u64 = call(le_s,le_base) {"function":"leaflayout2849_allocate"}
  jump allocated(le_s,le_view,le_base,le_seed,le_node)
block allocate_nonempty(av7:mutbuf,av8:u64,av9:u64,av10:u64)
  av11:u64 = call(av7,av9) {"function":"te_output"}
  jump allocated(av7,av8,av9,av10,av11)
block allocated(av7:mutbuf,av8:u64,av9:u64,av10:u64,av11:u64)
'''
def need(ok,label):
    if not ok:raise AssertionError(label)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True),m.__dict__)
    return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','entry','output'):ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);start=time.monotonic()
    eraw=a.entry.read_bytes();need(pin(eraw)==E,'fixed complete original entry')
    entry=mod(eraw,a.entry,'_original_leaf_gradient_parent');state=entry.load(a.parent)
    need(pin(state['data']['PROFILE.json'])==P,'fixed profile')
    oldcheck=entry.check(state);B=state['builder'];old=state['data'][S+'runtime.hepta']
    need(pin(old)==R,'fixed complete original runtime')
    parsed=B.parse_source(old);before=parsed['definitions']['te220_tensor']
    need(pin(before)==F and before.count(OLD.encode())==1,'exact whole function preimage')
    after=before.replace(OLD.encode(),NEW.encode(),1)
    need(after.replace(NEW.encode(),OLD.encode(),1)==before,'entire function inverse')
    new=old.replace(before,after,1)
    need(old.count(before)==1 and new.replace(after,before,1)==old,'entire runtime inverse')
    np=B.parse_source(new)
    need(set(np['definitions'])==set(parsed['definitions']),'complete same4483 population')
    need([n for n in parsed['definitions'] if parsed['definitions'][n]!=np['definitions'][n]]==['te220_tensor'],'only one complete body changes')
    need(parsed['signatures']==np['signatures'],'all original ABI signatures')
    need(np['calls']['te220_tensor']-parsed['calls']['te220_tensor']=={'dptr','leaflayout2849_allocate'} and parsed['calls']['te220_tensor']<=np['calls']['te220_tensor'],'exact2 added edges')
    ub=state['data'][U];need(ub.count(before)==1,'complete unit preimage');ua=ub.replace(before,after,1)
    need(ua.replace(after,before,1)==ub,'entire unit inverse')
    up=B.parse_source(ub,unit=True);un=B.parse_source(ua,unit=True)
    need(up['imports']==un['imports'] and up['exports']==un['exports'],'unchanged unit imports/exports')
    need(np['functions']==4483 and np['blocks']==parsed['blocks']+3 and np['instructions']==parsed['instructions']+7,'exact source count changes')
    manifest=json.loads(state['data'][S+'manifest.json']);manifest['name']+='__empty_leaf_gradient_strides_v2'
    manifest['runtime']['sha256']=pin(new)['sha256']
    for k in ('functions','blocks','instructions'):manifest['runtime'][k]=np[k]
    selected=[r for r in manifest['units'] if r['name']=='scan3920v1_09'];need(len(selected)==1,'one unit09')
    selected[0]['sha256']=pin(ua)['sha256'];mr=enc(manifest)
    changed={S+'runtime.hepta':new,U:ua,S+'manifest.json':mr}
    profile=copy.deepcopy(state['profile']);profile['name']='current4483-empty-leaf-gradient-strides-explicit-source-v2'
    for n,b in changed.items():profile['files'][n]=pin(b)
    for k in ('functions','blocks','instructions'):profile['source_counts'][k]=np[k]
    profile['source_derivation']={'schema':'heptatorch.empty-leaf-gradient-strides.source-derivation.v2',
      'parent_profile':P,'parent_source_derivation':state['profile']['source_derivation'],
      'runtime_chain':state['profile']['source_derivation']['runtime_chain']+[pin(new)],
      'changed_functions':['te220_tensor'],'unchanged_functions':4482,'changed_source_members':sorted(changed),
      'unchanged_source_members':107,'function_before':pin(before),'function_after':pin(after),
      'unit_before':pin(ub),'unit_after':pin(ua),'whole_runtime_unit_function_inverse':True,
      'original14_limits_unchanged':True,'parent_native_qualification_inherited':False,
      'native_qualification':None,'Owner_transaction_qualification':None,'full_SOURCE_admission':None,
      'Core_gate_grant_issued':False,'new_execution_identity_required_after_executor_replacement':True}
    pr=enc(profile)
    oldline='EXPECTED_PROFILE = {"bytes":26534,"sha256":"bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a"}'
    newline='EXPECTED_PROFILE = '+json.dumps(pin(pr),separators=(',',':'))
    need(eraw.decode().count(oldline)==1,'one fixed entry profile')
    nr=eraw.decode().replace(oldline,newline).encode()
    need(nr.decode().replace(newline,oldline).encode()==eraw,'whole entry inverse')
    a.output.mkdir(exist_ok=False);destination=a.output/'package';destination.mkdir();inventory=[]
    need(len(state['data'])==113,'original complete113')
    for n,b in sorted(state['data'].items()):
        v=pr if n=='PROFILE.json' else changed.get(n,b);target=destination/n
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(v)
        need(target.read_bytes()==v,'whole member '+n)
        inventory.append({'path':n,**pin(v),'unchanged':v==b})
    need({p.relative_to(destination).as_posix() for p in destination.rglob('*') if p.is_file()}==set(state['data']),'exact113 physical inventory')
    (a.output/'ENTRY.py').write_bytes(nr);ne=mod(nr,a.output/'ENTRY.py','_new_leaf_gradient_entry')
    ns=ne.load(destination);newcheck=ne.check(ns);refusals=[]
    for label,runner,path in [('old-entry-new-profile',entry,destination),('new-entry-old-profile',ne,a.parent)]:
        try:runner.load(path)
        except ValueError as error:refusals.append({'label':label,'refused':True,'type':type(error).__name__,'message':str(error)})
        else:raise AssertionError('cross-profile accepted')
    entry.recheck(state);ne.recheck(ns)
    need(profile['original14_limits']==state['profile']['original14_limits']==B.LIMITS,'all original14 limits')
    report={'schema':'heptatorch.empty-leaf-gradient-strides.complete-relation.v2',
      'status':'PASS_COMPLETE113_ALL64_AND_BOTH_PROFILE_REFUSALS',
      'runtime_before':pin(old),'runtime_after':pin(new),'unit_before':pin(ub),'unit_after':pin(ua),
      'function':{'name':'te220_tensor','before':before.decode(),'after':after.decode(),'before_pin':pin(before),'after_pin':pin(after),'whole_inverse':True},
      'entry_before':E,'entry_after':pin(nr),'entry_edit':{'before':oldline,'after':newline},'whole_entry_inverse':True,
      'profile_before':P,'profile_after':pin(pr),'source_counts':profile['source_counts'],'original14_limits':B.LIMITS,
      'source_check_before':oldcheck,'source_check_after':newcheck,'changed_source_members':sorted(changed),
      'unchanged_source_members':107,'unchanged_active_helpers':2,'all113_inventory':inventory,
      'cross_profile_refusals':refusals,'model_executed':False,'native_executed':False,
      'full_SOURCE_admission':None,'Core_grant':False,'lost_prior_model_results_inherited':False,
      'elapsed_seconds':time.monotonic()-start,'program':pin(Path(__file__).read_bytes())}
    (a.output/'SOURCE_RELATION.json').write_bytes(enc(report))
    (a.output/'te220_tensor.before.hepta').write_bytes(before);(a.output/'te220_tensor.after.hepta').write_bytes(after)
    signal.alarm(0)
    print(json.dumps({'status':report['status'],'runtime':pin(new),'profile':pin(pr),'entry':pin(nr),'report':pin(enc(report)),'elapsed_seconds':report['elapsed_seconds']},sort_keys=True),flush=True)
if __name__=='__main__':main()
