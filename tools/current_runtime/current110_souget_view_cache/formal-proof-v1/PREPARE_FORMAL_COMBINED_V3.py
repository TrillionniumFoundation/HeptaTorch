"""Prepare an isolated Owner-query journal source/CI overlay from full fixed inputs.

No canonical file is edited. Native qualifications remain unbound until the
isolated workflow executes the complete original65 and machine64 gates.
"""
import ast,copy,gzip,hashlib,json,re,sys
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-bulk-formal-v3')
WORK=Path('/dev/shm/heptatorch-souget-view-formal-v1')
PREFIX='runtime/current110_souget_view_cache'
ENTRY='tools/current_runtime/current110_souget_view_cache.py'
SUP='tools/current_runtime/current110_souget_view_cache_supervised65.py'
MACHINE='tools/current_runtime/current110_souget_view_cache_machine64.py'
DRIVER='tools/current_runtime/current110_souget_view_cache_ci.py'
BRIDGE='tools/current_runtime/current110_souget_view_cache_original3043.py'
GATE='tools/current_runtime/current110_souget_view_cache/CI_ADMISSION.py'
FROZEN='tests/current110_souget_view_cache/FROZEN_INPUTS.json'
RESTORER='tools/current_runtime/materialize_current110_souget_view_cache.py'
TEST='tests/current110_souget_view_cache/test_adapter.py'
WF='.github/workflows/current110-souget-view-cache.yml'
OWNER={'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def defs(b):
 t=b.decode();a=ast.parse(t)
 return {n.name:ast.get_source_segment(t,n) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def funcs(b):return {m[1]:m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',b,re.M)}
def value_source(b,name):
 t=b.decode();a=ast.parse(t)
 n=next(n for n in a.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets))
 return ast.get_source_segment(t,n.value)
def main():
 out=WORK/'formal-combined';need(not out.exists(),'fresh formal preparation')
 baseline=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110');inputs=json.loads((ROOT/'original/INPUTS.json').read_bytes());old={}
 for row in inputs:
  b=(ROOT/'original'/(row['name']+'.txt')).read_bytes()
  need(pin(b)=={k:row[k]for k in ('bytes','sha256')} and gitsha(b)==row['git_sha'],'complete original input '+row['name']);old[row['name']]=b
 owner=(ROOT/'checkpoint/05-owners.hepta').read_bytes();need(pin(owner)==OWNER,'exact v10 bulk IO owner')
 relation=(ROOT/'checkpoint/06-COMPLETE_SOURCE_RELATION.json').read_bytes();R=json.loads(relation)
 need(R['after']['whole_utf8'].encode()==owner,'entire source inverse destination')
 current={};chains={}
 def begin(name,raw):current[name]=raw;chains[name]=[]
 def edit(name,before,after,count=1):
  b=before.encode() if isinstance(before,str) else before;a=after.encode() if isinstance(after,str)else after
  need(current[name].count(b)==count,'exact edit count '+name+': '+repr(b[:80]))
  for _ in range(count):
   prior=current[name];at=prior.index(b);n=prior[:at]+a+prior[at+len(b):]
   need(n[:at]+b+n[at+len(a):]==prior,'whole immediate inverse')
   chains[name].append(dict(before=pin(prior),after=pin(n),offset=at,before_utf8=b.decode(),after_utf8=a.decode()));current[name]=n
 def assign(name,var,value):edit(name,value_source(current[name],var),repr(value))
 payload={};origin={}
 def publish(path,name):payload[path]=current[name];origin[path]=name
 p=json.loads(old['profile']);need(len(p['files'])==110,'whole parent110')
 source={n:(baseline/n).read_bytes() for n in p['files']}
 need(all(pin(b)==p['files'][n]for n,b in source.items()),'all parent110 bytes')
 ownpath='source82/tools/current_runtime/source/units/owners.hepta';mp='source82/tools/current_runtime/source/manifest.json';bp='source82/tools/current_runtime/build.py'
 need(source[ownpath]==old['owners'] and source[mp]==old['manifest']and source[bp]==old['builder'],'all original source identity')
 for key in ('builder','activebuilder','manifest'):begin(key,old[key]);edit(key,pin(old['owners'])['sha256'],OWNER['sha256'])
 so_root=Path('/workspace/heptatorch-souget-fixed8-v1')
 function_relation=(so_root/'COMPLETE_FUNCTION_INVERSE.json').read_bytes();function=json.loads(function_relation)
 prior_body=function['before']['whole_utf8'].encode();new_body=function['after']['whole_utf8'].encode()
 need(pin(prior_body)=={'bytes':813,'sha256':'a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4'}
      and pin(new_body)=={'bytes':3148,'sha256':'105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1'},'exact previously modeled so_uget bodies')
 rt='source82/tools/current_runtime/source/runtime.hepta';up='source82/tools/current_runtime/source/units/scan3920v1_00.hepta'
 for logical in (rt,up):
  before=source[logical];need(before.count(prior_body)==1,'one exact so_uget definition in source')
  after=before.replace(prior_body,new_body);need(after.replace(new_body,prior_body)==before,'whole so_uget source inverse')
  before_functions,after_functions=funcs(before),funcs(after)
  need(set(before_functions)==set(after_functions)and[n for n in before_functions if before_functions[n]!=after_functions[n]]==[b'so_uget'],'all other whole HIA bodies preserved')
  source[logical]=after
 proven=json.loads((so_root/'COMPLETE110_SOURCE_RELATION.json').read_bytes())
 for logical in (rt,up):
  row=next(x for x in proven['files']if x['logical']==logical);need(pin(source[logical])==row['after'],'complete modeled source endpoint')
 so_aggregate=source[rt]
 view_root=Path('/workspace/heptatorch-view-sync-read-cache-v1')
 view_relation=(view_root/'COMPLETE_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)
 old_view=view['before']['whole_utf8'].encode();new_view=view['after']['whole_utf8'].encode()
 need(pin(old_view)==dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')and pin(new_view)==dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f'),'complete modeled view function bodies')
 vp='source82/tools/current_runtime/source/units/scan3920v1_25.hepta'
 for logical in(rt,vp):
  before=source[logical];need(before.count(old_view)==1,'one exact original view body');after=before.replace(old_view,new_view)
  need(after.replace(new_view,old_view)==before,'whole immediate view inverse');a,b=funcs(before),funcs(after)
  need(set(a)==set(b)and[n for n in a if a[n]!=b[n]]==[b'to_view_sync_requires'],'all other complete bodies unchanged by view step');source[logical]=after
 need(source[vp]==(view_root/'candidate/units/scan3920v1_25.hepta').read_bytes(),'whole previously modeled provider25 endpoint')
 ns={'__name__':'formal_source_builder','__file__':str(baseline/p['builder']['path'])}
 exec(compile(current['activebuilder'],ns['__file__'],'exec'),ns)
 aggregate=ns['parse_source'](source[rt]);nm=json.loads(current['manifest'])
 nm['name']='heptatorch-current110-v10-owner-souget-view-cache-v1';nm['runtime']=dict(path='runtime.hepta',sha256=pin(source[rt])['sha256'],**{k:aggregate[k]for k in('functions','blocks','instructions')})
 for row in nm['units']:
  if row['name']=='scan3920v1_00':row['sha256']=pin(source[up])['sha256']
  if row['name']=='scan3920v1_25':row['sha256']=pin(source[vp])['sha256']
 edit('manifest',current['manifest'],enc(nm))
 source[ownpath]=owner;source[mp]=current['manifest'];source[bp]=current['builder']
 changed=[n for n in source if source[n]!=(baseline/n).read_bytes()]
 need(set(changed)=={ownpath,mp,bp,rt,up,vp},'only exact six physical source members')
 O=funcs(old['owners']);N=funcs(owner)
 need(set(N)-set(O)=={b'owner_inspect_journal_transfer',b'owner_inspect_fast_query'} and set(O)<=set(N),'exact two new private helpers')
 need(all(O[n]==N[n] for n in O if n!=b'step_impl'),'all other original owner functions whole unchanged')
 need(N[b'step_impl']!=O[b'step_impl'],'single explicit dispatch change')
 imports=set(re.findall(rb'^fn (\w+)\([^\n]* external\(\)',owner,re.M))
 calls=re.findall(rb'"function":"(\w+)"',owner)
 need(sum(n in imports for n in calls)==58,'exact owners external58')
 # Execute the complete original64 checker after only the fixed support identity change.
 ns={'__name__':'formal_source_builder','__file__':str(baseline/p['builder']['path'])}
 exec(compile(current['activebuilder'],ns['__file__'],'exec'),ns)
 manifest=json.loads(current['manifest']);sroot=baseline/'source82/tools/current_runtime/source';seen=[]
 def bound(path,sha):
  name='source82/tools/current_runtime/source/'+str(path.relative_to(sroot));raw=source[name]
  need(pin(raw)['sha256']==sha,'whole source reader '+name);seen.append(name);return raw
 runtime,units,summary=ns['check_sources'](manifest,sroot,bound)
 need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'entire original64')
 external=sum(sum(c.decode()in u['imports'] for c in ns['CALL'].findall(body))for row,raw,u in units for body in u['definitions'].values())
 need(external==26586,'complete64 external26586 not inherited')
 need({k:summary[k]for k in p['source_counts']}==dict(functions=4470,blocks=44440,instructions=210465,units_planned=64),'recomputed full aggregate counts')
 np=copy.deepcopy(p);np['source_counts']={k:summary[k]for k in p['source_counts']};np['name']='isolated-v10-owner-souget-view-cache-source110';np['files']={n:pin(b)for n,b in source.items()};np['builder'].update(pin(current['activebuilder']))
 np['source_derivation']=dict(schema='heptatorch.owner-query-journal.isolated-source.v1',parent_profile=pin(old['profile']),original_runtime=p['files'][rt],candidate_runtime=pin(runtime),changed_files=changed,unchanged_files=104,source_relation=pin(relation),so_uget_complete_function_relation=pin(function_relation),view_complete_function_relation=pin(view_relation),owners_external_calls_before=34,owners_external_calls_after=58,all64_external_calls_before=26562,all64_external_calls_after=26586,private_helpers=2,canonical_profile_modified=False,native_qualification=None)
 begin('profile',old['profile']);edit('profile',old['profile'],enc(np));publish(PREFIX+'/PROFILE.json','profile')
 plan=json.loads(old['transplant']);need(plan['final_files']==p['files'] and len(plan['operations'])==58,'all original58 operations retained')
 for n in (ownpath,mp,bp,rt,up):
  a=(baseline/n).read_bytes();b=so_aggregate if n==rt else source[n]
  at=a.index(prior_body) if n in(rt,up)else 0
  old_piece=prior_body if n in(rt,up)else a;new_piece=new_body if n in(rt,up)else b
  need(a[:at]+new_piece+a[at+len(old_piece):]==b and b[:at]+old_piece+b[at+len(new_piece):]==a,'complete physical source transplant in both directions')
  plan['operations'].append(dict(path=n,offset=at,before=pin(a),after=pin(b),old_utf8=old_piece.decode(),new_utf8=new_piece.decode()))
 for n in(rt,vp):
  a=so_aggregate if n==rt else(baseline/n).read_bytes();b=source[n];at=a.index(old_view)
  need(a[:at]+new_view+a[at+len(old_view):]==b and b[:at]+old_view+b[at+len(new_view):]==a,'whole sequential view transplant inverse')
  plan['operations'].append(dict(path=n,offset=at,before=pin(a),after=pin(b),old_utf8=old_view.decode(),new_utf8=new_view.decode()))
 need(len(plan['operations'])==65,'original58 plus exact7 sequential source edits')
 plan['target_profile']={'path':PREFIX+'/PROFILE.json',**pin(current['profile'])};plan['final_files']=np['files'];plan['whole110_final_bytes']=sum(len(b)for b in source.values())
 changed_base={n for n in plan['base_files']if plan['base_files'][n]!=plan['final_files'][n]}
 need(len(changed_base)==16,'exact16 changed vs original base archive')
 plan['changed_files']=16;plan['unchanged_files']=94
 begin('transplant',old['transplant']);edit('transplant',old['transplant'],enc(plan));publish(PREFIX+'/SOURCE_TRANSPLANT.json','transplant')
 # Final source members are materialized create-only by the original restorer;
 # only the five small changed members are additionally frozen as ordinary overlay.
 for n in (ownpath,mp,bp,up,vp):payload[PREFIX+'/'+n]=source[n]
 payload['tools/current_runtime/current110_souget_view_cache/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation
 payload['tools/current_runtime/current110_souget_view_cache/VIEW_COMPLETE_FUNCTION_INVERSE.json']=view_relation
 publish(PREFIX+'/tools/current_runtime/build.py','activebuilder')
 inspector=(ROOT/'delivery/package/runtime/current110_query_journal_bulk_io'/p['stack_inspector']['path']).read_bytes();need(pin(inspector)=={k:p['stack_inspector'][k]for k in ('bytes','sha256')},'entire inspector unchanged')
 payload[PREFIX+'/'+p['stack_inspector']['path']]=inspector
 begin('entry',old['entry']);assign('entry','EXPECTED_PROFILE',pin(current['profile']))
 need(defs(current['entry'])==defs(old['entry']),'original entry entire functions preserved');publish(ENTRY,'entry')
 begin('supervisor',old['supervisor']);assign('supervisor','EXPECTED_ENTRY',pin(current['entry']))
 edit('supervisor','with_name("current110.py")','with_name("current110_souget_view_cache.py")')
 edit('supervisor','dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")','dict(bytes='+str(len(current['builder']))+',sha256="'+pin(current['builder'])['sha256']+'")')
 edit('supervisor','dict(bytes=18797,sha256="1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717")','dict(bytes='+str(len(current['activebuilder']))+',sha256="'+pin(current['activebuilder'])['sha256']+'")')
 edit('supervisor','assert imported_calls==26562','assert imported_calls==26586')
 edit('supervisor','44441','44440',2);edit('supervisor','210404','210465',2)
 need(defs(current['supervisor'])==defs(old['supervisor']),'all original supervisor functions retained');publish(SUP,'supervisor')
 begin('machine',old['machine']);assign('machine','EXPECTED_ENTRY',pin(current['entry']));assign('machine','EXPECTED_SUPERVISOR',pin(current['supervisor']));assign('machine','EXPECTED_PROFILE',pin(current['profile']))
 ec=ast.literal_eval(value_source(current['machine'],'EXPECTED_COUNTS'));ec.update(external_calls=26586,blocks=44440,instructions=210465);assign('machine','EXPECTED_COUNTS',ec)
 edit('machine','44441','44440');edit('machine','210404','210465')
 edit('machine','with_name("current110.py")','with_name("current110_souget_view_cache.py")')
 edit('machine','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46',pin(current['builder'])['sha256'])

 need(defs(current['machine'].replace(b'44440',b'44441').replace(b'210465',b'210404'))==defs(old['machine']),'all machine algorithms retained except exact derived source counts');publish(MACHINE,'machine')
 begin('gate',old['gate']);assign('gate','CI_PROFILE_PIN',pin(current['profile']))
 assign('gate','CI_CONTROLLER_PINS',dict(cold=pin(current['supervisor']),machine=pin(current['machine'])))
 common=ast.literal_eval(value_source(current['gate'],'CI_FIXED_COMMON'));common['counts'].update(external_calls=26586,blocks=44440,instructions=210465);assign('gate','CI_FIXED_COMMON',common)
 edit('gate','44441','44440');edit('gate','210404','210465')
 need(defs(current['gate'].replace(b'44440',b'44441').replace(b'210465',b'210404'))==defs(old['gate']),'all complete admission algorithms retained except exact derived source counts');publish(GATE,'gate')
 begin('frozen',old['frozen']);f=json.loads(old['frozen']);f['shared_ci_admission']={'path':GATE,**pin(current['gate'])};edit('frozen',old['frozen'],enc(f));publish(FROZEN,'frozen')
 begin('original3043',old['original3043']);assign('original3043','FROZEN_IDENTITY',pin(current['frozen']))
 edit('original3043','tests/current110_original3043/FROZEN_INPUTS.json',FROZEN)
 before_defs=defs(old['original3043']);after_defs=defs(current['original3043'])
 need(set(before_defs)==set(after_defs)and all(before_defs[n]==after_defs[n]for n in before_defs if n!='load_frozen'),'all numerical/controller functions unchanged except exact frozen locator')
 publish(BRIDGE,'original3043')
 begin('ci',old['ci'])
 for name,value in [('ENTRY',ENTRY),('ENTRY_PIN',(len(current['entry']),pin(current['entry'])['sha256'])),('PROFILE',PREFIX+'/PROFILE.json'),('PROFILE_PIN',(len(current['profile']),pin(current['profile'])['sha256'])),('MACHINE',MACHINE),('MACHINE_PIN',(len(current['machine']),pin(current['machine'])['sha256'])),('ORIGINAL3043',BRIDGE),('ORIGINAL3043_PIN',(len(current['original3043']),pin(current['original3043'])['sha256'])),('ORIGINAL3043_INPUTS',FROZEN),('ORIGINAL3043_INPUTS_PIN',(len(current['frozen']),pin(current['frozen'])['sha256']))]:assign('ci',name,value)
 edit('ci','root / "runtime/current110"','root / "'+PREFIX+'"',7)
 cd=defs(current['ci']);od=defs(old['ci']);need(all(cd[n]==od[n]for n in od if n!='main'),'all driver non-main functions unchanged')
 need('child' not in {n.id for n in ast.walk(next(n for n in ast.parse(current['ci']).body if isinstance(n,ast.FunctionDef)and n.name=='main'))if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Store)},'global child not shadowed')
 publish(DRIVER,'ci')
 begin('restorer',old['restorer']);assign('restorer','ENTRY_PIN',pin(current['entry']));assign('restorer','PLAN_PIN',pin(current['transplant']))
 edit('restorer','entry_path = "tools/current_runtime/current110.py"','entry_path = "'+ENTRY+'"')
 edit('restorer','consume("runtime/current110/SOURCE_TRANSPLANT.json", PLAN_PIN)','consume("'+PREFIX+'/SOURCE_TRANSPLANT.json", PLAN_PIN)')
 edit('restorer','consume("runtime/current110/" + row["path"], row)','consume("'+PREFIX+'/" + row["path"], row)')
 edit('restorer','destination = repository / "runtime/current110"','destination = repository / "'+PREFIX+'"')
 edit('restorer','"path": "runtime/current110/" + name','"path": "'+PREFIX+'/" + name')
 edit('restorer','== plan["changed_files"] == 13','== plan["changed_files"] == 16')
 edit('restorer','== plan["unchanged_files"] == 97','== plan["unchanged_files"] == 94')
 edit('restorer','"unchanged_source_files": 97','"unchanged_source_files": 94')
 edit('restorer','"exact13 changed and97 unchanged members required"','"exact16 changed and94 unchanged members required"')
 need(all(defs(current['restorer'])[n]==defs(old['restorer'])[n]for n in defs(old['restorer'])if n!='main'),'all strict original restorer helpers unchanged');publish(RESTORER,'restorer')
 begin('test3043',old['test3043']);edit('test3043','ENTRY=ROOT/"tools/current_runtime/current110_original3043.py"','ENTRY=ROOT/'+repr(BRIDGE))
 need(defs(current['test3043'])==defs(old['test3043']),'all original test functions preserved');publish(TEST,'test3043')
 # The workflow generator is independently reviewed and keeps all stage budgets.
 wf=make_workflow(json.loads(old['workflow']),current)
 payload[WF]=enc(wf)
 full=[]
 for name,steps in chains.items():
  before=old[name];after=current[name];rev=after
  for e in reversed(steps):
   a=e['before_utf8'].encode();b=e['after_utf8'].encode();at=e['offset']
   need(pin(rev)==e['after']and rev[at:at+len(b)]==b,'whole inverse input '+name);rev=rev[:at]+a+rev[at+len(b):];need(pin(rev)==e['before'],'whole reverse output '+name)
  need(rev==before,'complete original restoration '+name)
  full.append(dict(name=name,before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=after.decode()),steps=steps))
 payload['tools/current_runtime/current110_souget_view_cache/COMPLETE_OVERLAY_INVERSES.json.gz']=gzip.compress(enc(dict(schema='heptatorch.query-journal.complete-overlay-inverses.v1',files=full,qualification=None)),mtime=0)
 payload['tools/current_runtime/current110_souget_view_cache/OWNERS_V10_COMPLETE_RELATION.json']=relation
 rows=[];out.mkdir()
 for name,b in sorted(payload.items()):
  if name.endswith('.py'):ast.parse(b);compile(b,name,'exec')
  dest=out/'package'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);need(dest.read_bytes()==b,'complete prepared output')
  rows.append(dict(path=name,bytes=len(b),sha256=pin(b)['sha256'],git_sha=gitsha(b)))
 report=dict(schema='heptatorch.query-journal.formal-preparation.v1',status='PREPARED_NATIVE_UNBOUND',files=rows,original_inputs=inputs,source_files=110,changed_source_files=changed,unchanged_source_files=104,original_runtime_unchanged=False,all28_clients_unchanged=True,complete64_source_summary=summary,all14_limits=ns['LIMITS'],all64_imported_calls=external,source110_forward_and_reverse_steps=len(plan['operations']),cumulative_base_changed_files=16,original3043_cases_per_client=3043,batches_per_client=24,processes_per_client=48,worker_seconds=1200,outer_seconds=1300,source_qualification=None,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None)
 (out/'REPORT.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],files=len(rows),report=pin(enc(report)),external_calls=external),sort_keys=True))

def make_workflow(original,current):
 wf=copy.deepcopy(original);wf['name']='Isolated v10 Owner so_uget and view cache full65 machine64 original3043'
 wf['on']={'workflow_dispatch':{},'push':{'branches':['main'],'paths':['.github/workflows/current110-souget-view-cache.yml']}}
 wf['permissions']={'contents':'read','actions':'read'}
 wf['concurrency']={'group':'heptatorch-souget-view-cache-${{ github.ref }}','cancel-in-progress':False}
 job=wf['jobs']['cold-build'];job['permissions']={'contents':'read','actions':'read'}
 steps=job['steps'];keep=[0,1,2,3,11,12,13,14,19,20,21,23,24];selected=[]
 for i in keep:
  s=copy.deepcopy(steps[i])
  if i==0:
   s['name']='Set isolated fresh output without changing canonical roots'
   s['run']=s['run'].replace('heptatorch-current110-%s-%s','heptatorch-souget-view-cache-%s-%s')
  elif i==1:
   sparse=s['with']['sparse-checkout']
   sparse+='\n/'+PREFIX+'/\n/'+GATE.rsplit('/',1)[0]+'/\n/tests/current110_souget_view_cache/\n/'+RESTORER+'\n/'+WF+'\n'
   s['with']['sparse-checkout']=sparse
  elif i==2:
   s['name']='Restore isolated110 with v10 Owner and both complete HIA inverses'
   s['run']=s['run'].replace('tools/current_runtime/materialize_current110.py',RESTORER)
  elif i==3:
   s['name']='Check complete isolated source bindings and full inverse composition'
   s['run']="""set -euo pipefail
python3 -I -S -B tests/current110_souget_view_cache/CHECK_FORMAL.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/formal-preflight.json"
"""
  elif i==19:
   s['run']=s['run'].replace('tests/current110_original3043/test_adapter.py',TEST)
  elif i in(11,12,13,14,20,21):
   s['run']=s['run'].replace('tools/current_runtime/current110_ci.py',DRIVER)
   if i==13:
    s['run']=s['run'].replace('tools/current_runtime/current110_supervised65.py',SUP)
    needle='--supervisor-bytes 21946 --supervisor-sha256 45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7'
    need(s['run'].count(needle)==1,'exact workflow supervisor pin')
    s['run']=s['run'].replace(needle,'--supervisor-bytes '+str(len(current['supervisor']))+' --supervisor-sha256 '+pin(current['supervisor'])['sha256'])
  elif i==24:
   s['with']['name']='souget-view-cache-complete-original3043-${{ github.run_id }}-${{ github.run_attempt }}'
  selected.append(s)
 job['steps']=selected
 need(job['timeout-minutes']==150,'original aggregate workflow bound')
 for s in selected:
  if s.get('id')in('source','toolchain','native','machine'):
   need('RuntimeMaxSec=600s'in s['run'] and 'MemoryMax=4294967296'in s['run'],'original600/4GiB')
  if s.get('id','').startswith('original3043-')and s.get('id')!='original3043-tests':
   need('RuntimeMaxSec=1300s'in s['run']and 'MemoryMax=4294967296'in s['run']and '--property=Nice=0'in s['run'],'original1300/4GiB/Nice0')
 return wf

if __name__=='__main__':main()
