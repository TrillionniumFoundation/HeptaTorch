"""Prepare an isolated Owner-query journal source/CI overlay from full fixed inputs.

No canonical file is edited. Native qualifications remain unbound until the
isolated workflow executes the complete original65 and machine64 gates.
"""
import ast,copy,gzip,hashlib,json,re,sys
from pathlib import Path
ROOT=Path('/workspace/heptatorch-owner-bulk-formal-v3')
WORK=Path('/dev/shm/heptatorch-physical-cursor-formal-v1')
PREFIX='runtime/current110_capacity_souget_physical_cursor'
ENTRY='tools/current_runtime/current110_capacity_souget_physical_cursor.py'
SUP='tools/current_runtime/current110_capacity_souget_physical_cursor_supervised65.py'
MACHINE='tools/current_runtime/current110_capacity_souget_physical_cursor_machine64.py'
DRIVER='tools/current_runtime/current110_capacity_souget_physical_cursor_ci.py'
BRIDGE='tools/current_runtime/current110_capacity_souget_physical_cursor_original3043.py'
GATE='tools/current_runtime/current110_capacity_souget_physical_cursor/CI_ADMISSION.py'
FROZEN='tests/current110_capacity_souget_physical_cursor/FROZEN_INPUTS.json'
RESTORER='tools/current_runtime/materialize_current110_capacity_souget_physical_cursor.py'
TEST='tests/current110_capacity_souget_physical_cursor/test_adapter.py'
WF='.github/workflows/current110-capacity-souget-physical-cursor.yml'
OWNER={'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}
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
 root_package=Path('/dev/shm/heptatorch-physical-cursor-formal-v1/root-fixed-inputs/source/package')
 root_control=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2')
 root_profile_raw=(root_package/'PROFILE.json').read_bytes()
 need(pin(root_profile_raw)==dict(bytes=25886,sha256='3af3ba7a0103b74dba3efdab9e8b9fc7f9c581f4f4ed6944aba8246df8b45da8'),'complete actual root profile')
 root_profile=json.loads(root_profile_raw)
 owner=(root_package/'source82/tools/current_runtime/source/units/owners.hepta').read_bytes();need(pin(owner)==OWNER,'exact root Owner-v9 bytes')
 relation=enc(dict(schema='heptatorch.capacity-souget-physical-cursor.canonical-owner-whole-relation.v1',before=dict(pin(old['owners']),whole_utf8=old['owners'].decode()),after=dict(pin(owner),whole_utf8=owner.decode()),canonical_profile_modified=False,native_qualification=None))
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
 for key in ('builder','activebuilder'):
  begin(key,old[key]);edit(key,pin(old['owners'])['sha256'],OWNER['sha256'])
  logical=bp if key=='builder'else p['builder']['path']
  need(current[key]==(root_package/logical).read_bytes(),'root builder differs only at Owner digest')
 begin('manifest',old['manifest']);edit('manifest',old['manifest'],(root_package/mp).read_bytes())
 rt='source82/tools/current_runtime/source/runtime.hepta';up='source82/tools/current_runtime/source/units/scan3920v1_00.hepta';vp='source82/tools/current_runtime/source/units/scan3920v1_25.hepta'
 canonical_core=funcs(source[rt]);root_core=funcs((root_package/rt).read_bytes())
 need(len(canonical_core)==len(root_core)==4470 and set(canonical_core)==set(root_core),'all4470 canonical and root callable names')
 need({n for n in canonical_core if canonical_core[n]!=root_core[n]}=={b'so_uget',b'to_view_sync_requires',b'u1524_rankn_leaf_state_valid'},'only exact three changed root bodies')
 need(all(canonical_core[n].splitlines()[0]==root_core[n].splitlines()[0]for n in canonical_core),'all4470 signatures/effects unchanged')
 function_relation=(root_control/'SOUGET_COMPLETE_FUNCTION_INVERSE.json').read_bytes();function=json.loads(function_relation)
 view_relation=(root_control/'CANONICAL_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)
 need(pin(function_relation)==dict(bytes=4736,sha256='64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'),'whole frozen so_uget function relation')
 need(pin(view_relation)==dict(bytes=27370,sha256='657ddd72f48646709869cf246eb2320dae09d5831a149301663ab4dc2b47a5e8'),'whole frozen physical-cursor function relation')
 prior_body,new_body=(function[k]['whole_utf8'].encode()for k in('before','after'))
 old_view,new_view=(view[k]['whole_utf8'].encode()for k in('before','after'))
 old_capacity,new_capacity=(d[b'u1524_rankn_leaf_state_valid']for d in(canonical_core,root_core))
 for actual,expected in[(prior_body,dict(bytes=813,sha256='a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4')),(new_body,dict(bytes=3148,sha256='105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1')),(old_view,dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')),(new_view,dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')),(old_capacity,dict(bytes=12384,sha256='22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929')),(new_capacity,dict(bytes=6586,sha256='0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4'))]:need(pin(actual)==expected,'entire modeled HIA function')
 need(prior_body==canonical_core[b'so_uget']and new_body==root_core[b'so_uget']and old_view==canonical_core[b'to_view_sync_requires']and new_view==root_core[b'to_view_sync_requires'],'complete modeled bodies equal actual root package')
 capacity_relation=enc(dict(schema='heptatorch.capacity-souget-physical-cursor.capacity-function-relation.v1',function='u1524_rankn_leaf_state_valid',before=dict(pin(old_capacity),whole_utf8=old_capacity.decode()),after=dict(pin(new_capacity),whole_utf8=new_capacity.decode()),provider='scan3920v1_00',native_qualification=None))
 source_operations=[]
 for logical,after in((ownpath,owner),(mp,current['manifest']),(bp,current['builder'])):
  before=source[logical];source_operations.append(dict(path=logical,offset=0,before=pin(before),after=pin(after),old_utf8=before.decode(),new_utf8=after.decode()));source[logical]=after
 for bodyname,a,b,paths in[(b'u1524_rankn_leaf_state_valid',old_capacity,new_capacity,(rt,up)),(b'so_uget',prior_body,new_body,(rt,up)),(b'to_view_sync_requires',old_view,new_view,(rt,vp))]:
  for logical in paths:
   before=source[logical];need(before.count(a)==1,'one entire function definition at source step');at=before.index(a);after=before[:at]+b+before[at+len(a):]
   need(after[:at]+a+after[at+len(b):]==before,'whole immediate source inverse')
   A,B=funcs(before),funcs(after);need(set(A)==set(B)and{n for n in A if A[n]!=B[n]}=={bodyname},'all other complete functions preserved at each source step')
   source_operations.append(dict(path=logical,offset=at,before=pin(before),after=pin(after),old_utf8=a.decode(),new_utf8=b.decode()));source[logical]=after
 need(len(source_operations)==9,'exact nine reversible source edits')
 changed=[n for n in source if source[n]!=(baseline/n).read_bytes()]
 need(set(changed)=={ownpath,mp,bp,rt,up,vp},'exact six changed canonical physical files')
 need(set(root_profile['files'])==set(source),'same complete110 roots')
 for n,b in source.items():need(b==(root_package/n).read_bytes()and pin(b)==root_profile['files'][n],'entire root package source member '+n)
 need(all(source[n]==(baseline/n).read_bytes()for n in source if n.startswith(('client14/','canonical-client14/'))),'all28 original clients byte-identical')
 O,N=funcs(old['owners']),funcs(owner)
 need(set(N)-set(O)=={b'owner_inspect_journal_transfer',b'owner_inspect_fast_query'}and set(O)<=set(N),'exact two private Owner helpers')
 need(all(O[n]==N[n]for n in O if n!=b'step_impl')and O[b'step_impl']!=N[b'step_impl'],'only common Owner step_impl body changes')
 need(re.findall(rb'^export .*$',old['owners'],re.M)==re.findall(rb'^export .*$',owner,re.M),'all original Owner exports retained')
 imports=set(re.findall(rb'^fn (\w+)\([^\n]* external\(\)',owner,re.M));calls=re.findall(rb'"function":"(\w+)"',owner)
 need(sum(n in imports for n in calls)==66,'actual Owner imported call count66')
 ns={'__name__':'formal_source_builder','__file__':str(baseline/p['builder']['path'])};exec(compile(current['activebuilder'],ns['__file__'],'exec'),ns)
 manifest=json.loads(current['manifest']);sroot=baseline/'source82/tools/current_runtime/source';seen=[]
 def bound(path,sha):
  n='source82/tools/current_runtime/source/'+str(path.relative_to(sroot));raw=source[n];need(pin(raw)['sha256']==sha,'full source reader '+n);seen.append(n);return raw
 runtime,units,summary=ns['check_sources'](manifest,sroot,bound)
 need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'entire original64 checked')
 external=sum(sum(c.decode()in u['imports']for c in ns['CALL'].findall(body))for row,raw,u in units for body in u['definitions'].values())
 need(external==26596,'measured complete64 imported call count26596')
 need({k:summary[k]for k in p['source_counts']}==dict(functions=4470,blocks=44444,instructions=210388,units_planned=64),'actual aggregate counts')
 aggregate_calls=len(re.findall(rb'"function":"(\w+)"',runtime));need(aggregate_calls==51403,'measured aggregate call instruction count51403')
 need(root_profile['source_counts']=={k:summary[k]for k in p['source_counts']}and root_profile['original14_limits']==p['original14_limits']==ns['LIMITS'],'root full source counts and immutable14 limits')
 need(root_profile['source_derivation']['current_external_calls']==external and root_profile['source_derivation']['aggregate_call_instructions']==aggregate_calls and root_profile['source_derivation']['owners_external_calls']==66,'complete already-correct root call metadata')
 np=copy.deepcopy(root_profile);need(enc(np)==root_profile_raw,'complete root profile exact serialization, no metadata change')
 need(np['builder']==dict(path=p['builder']['path'],**pin(current['activebuilder'])),'actual root active builder')
 begin('profile',old['profile']);edit('profile',old['profile'],enc(np));publish(PREFIX+'/PROFILE.json','profile')
 profile_relation=enc(dict(schema='heptatorch.capacity-souget-physical-cursor.root-profile-metadata-correction.v1',before=dict(pin(root_profile_raw),whole_utf8=root_profile_raw.decode()),after=dict(pin(current['profile']),whole_utf8=current['profile'].decode()),changed_fields={},all110_sources_and_builder_byte_identical=True,original_native_build_report_unmodified=True,native_reexecuted=False))
 plan=json.loads(old['transplant']);need(plan['final_files']==p['files']and len(plan['operations'])==58,'entire original58 source operations')
 plan['operations'].extend(source_operations);need(len(plan['operations'])==67,'exact original58 plus nine source edits')
 plan['target_profile']={'path':PREFIX+'/PROFILE.json',**pin(current['profile'])};plan['final_files']=np['files'];plan['whole110_final_bytes']=sum(len(b)for b in source.values())
 changed_base={n for n in plan['base_files']if plan['base_files'][n]!=plan['final_files'][n]};need(len(changed_base)==16,'exact16 changed vs original archive')
 plan['changed_files']=16;plan['unchanged_files']=94
 begin('transplant',old['transplant']);edit('transplant',old['transplant'],enc(plan));publish(PREFIX+'/SOURCE_TRANSPLANT.json','transplant')
 for n in(ownpath,mp,bp,up,vp):payload[PREFIX+'/'+n]=source[n]
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/VIEW_COMPLETE_FUNCTION_INVERSE.json']=view_relation
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/CAPACITY_COMPLETE_FUNCTION_INVERSE.json']=capacity_relation
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/ROOT_PROFILE_METADATA_RELATION.json']=profile_relation
 publish(PREFIX+'/tools/current_runtime/build.py','activebuilder')
 inspector=(root_package/p['stack_inspector']['path']).read_bytes();need(pin(inspector)=={k:p['stack_inspector'][k]for k in('bytes','sha256')},'whole original stack inspector')
 payload[PREFIX+'/'+p['stack_inspector']['path']]=inspector
 begin('entry',old['entry']);assign('entry','EXPECTED_PROFILE',pin(current['profile']))
 need(defs(current['entry'])==defs(old['entry']),'original entry entire functions preserved');publish(ENTRY,'entry')
 begin('supervisor',old['supervisor']);assign('supervisor','EXPECTED_ENTRY',pin(current['entry']))
 edit('supervisor','with_name("current110.py")','with_name("current110_capacity_souget_physical_cursor.py")')
 edit('supervisor','dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")','dict(bytes='+str(len(current['builder']))+',sha256="'+pin(current['builder'])['sha256']+'")')
 edit('supervisor','dict(bytes=18797,sha256="1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717")','dict(bytes='+str(len(current['activebuilder']))+',sha256="'+pin(current['activebuilder'])['sha256']+'")')
 edit('supervisor','assert imported_calls==26562','assert imported_calls==26596')
 edit('supervisor','44441','44444',2);edit('supervisor','210404','210388',2)
 need(defs(current['supervisor'])==defs(old['supervisor']),'all original supervisor functions retained');publish(SUP,'supervisor')
 begin('machine',old['machine']);assign('machine','EXPECTED_ENTRY',pin(current['entry']));assign('machine','EXPECTED_SUPERVISOR',pin(current['supervisor']));assign('machine','EXPECTED_PROFILE',pin(current['profile']))
 ec=ast.literal_eval(value_source(current['machine'],'EXPECTED_COUNTS'));ec.update(external_calls=26596,blocks=44444,instructions=210388);assign('machine','EXPECTED_COUNTS',ec)
 edit('machine','44441','44444');edit('machine','210404','210388')
 edit('machine','with_name("current110.py")','with_name("current110_capacity_souget_physical_cursor.py")')
 edit('machine','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46',pin(current['builder'])['sha256'])

 edit('machine','profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}','profile["source_origin_index"] == {"bytes": 23305, "sha256": "75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}')
 need(defs(current['machine'].replace(b'44444',b'44441').replace(b'210388',b'210404').replace(b'profile["source_origin_index"] == {"bytes": 23305, "sha256": "75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}',b'profile["source_origin_index"] == {"bytes": 42712, "sha256": "b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}'))==defs(old['machine']),'all machine algorithms retained except exact derived source counts and proved origin identity');publish(MACHINE,'machine')
 begin('gate',old['gate']);assign('gate','CI_PROFILE_PIN',pin(current['profile']))
 assign('gate','CI_CONTROLLER_PINS',dict(cold=pin(current['supervisor']),machine=pin(current['machine'])))
 common=ast.literal_eval(value_source(current['gate'],'CI_FIXED_COMMON'));common['counts'].update(external_calls=26596,blocks=44444,instructions=210388);assign('gate','CI_FIXED_COMMON',common)
 edit('gate','44441','44444');edit('gate','210404','210388')
 need(defs(current['gate'].replace(b'44444',b'44441').replace(b'210388',b'210404'))==defs(old['gate']),'all complete admission algorithms retained except exact derived source counts');publish(GATE,'gate')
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
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/COMPLETE_OVERLAY_INVERSES.json.gz']=gzip.compress(enc(dict(schema='heptatorch.query-journal.complete-overlay-inverses.v1',files=full,qualification=None)),mtime=0)
 payload['tools/current_runtime/current110_capacity_souget_physical_cursor/OWNERS_V9_COMPLETE_RELATION.json']=relation
 rows=[];out.mkdir()
 for name,b in sorted(payload.items()):
  if name.endswith('.py'):ast.parse(b);compile(b,name,'exec')
  dest=out/'package'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);need(dest.read_bytes()==b,'complete prepared output')
  rows.append(dict(path=name,bytes=len(b),sha256=pin(b)['sha256'],git_sha=gitsha(b)))
 report=dict(schema='heptatorch.query-journal.formal-preparation.v1',status='PREPARED_NATIVE_UNBOUND',files=rows,original_inputs=inputs,source_files=110,changed_source_files=changed,unchanged_source_files=104,original_runtime_unchanged=False,all28_clients_unchanged=True,complete64_source_summary=summary,all14_limits=ns['LIMITS'],all64_imported_calls=external,source110_forward_and_reverse_steps=len(plan['operations']),cumulative_base_changed_files=16,original3043_cases_per_client=3043,batches_per_client=24,processes_per_client=48,worker_seconds=1200,outer_seconds=1300,source_qualification=None,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None)
 (out/'REPORT.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],files=len(rows),report=pin(enc(report)),external_calls=external),sort_keys=True))

def make_workflow(original,current):
 wf=copy.deepcopy(original);wf['name']='Isolated Owner-v9 capacity so_uget physical cursor full65 machine64 original3043'
 wf['on']={'workflow_dispatch':{},'push':{'branches':['main'],'paths':['.github/workflows/current110-capacity-souget-physical-cursor.yml']}}
 wf['permissions']={'contents':'read','actions':'read'}
 wf['concurrency']={'group':'heptatorch-capacity-souget-physical-cursor-${{ github.ref }}','cancel-in-progress':False}
 job=wf['jobs']['cold-build'];job['permissions']={'contents':'read','actions':'read'}
 steps=job['steps'];keep=[0,1,2,3,11,12,13,14,19,20,21,23,24];selected=[]
 for i in keep:
  s=copy.deepcopy(steps[i])
  if i==0:
   s['name']='Set isolated fresh output without changing canonical roots'
   s['run']=s['run'].replace('heptatorch-current110-%s-%s','heptatorch-capacity-souget-physical-cursor-%s-%s')
  elif i==1:
   sparse=s['with']['sparse-checkout']
   sparse+='\n/'+PREFIX+'/\n/'+GATE.rsplit('/',1)[0]+'/\n/tests/current110_capacity_souget_physical_cursor/\n/'+RESTORER+'\n/'+WF+'\n'
   s['with']['sparse-checkout']=sparse
  elif i==2:
   s['name']='Restore isolated110 with Owner-v9 and three complete HIA inverses'
   s['run']=s['run'].replace('tools/current_runtime/materialize_current110.py',RESTORER)
  elif i==3:
   s['name']='Check complete isolated source bindings and full inverse composition'
   s['run']="""set -euo pipefail
python3 -I -S -B tests/current110_capacity_souget_physical_cursor/CHECK_FORMAL.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/formal-preflight.json"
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
   s['with']['name']='capacity-souget-physical-cursor-complete-original3043-${{ github.run_id }}-${{ github.run_attempt }}'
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
