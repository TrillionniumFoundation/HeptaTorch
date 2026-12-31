"""Derive the capacity/zero formal route from the full frozen cp102 controllers."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PARENT=Path('/workspace/heptatorch-souget-view-formal-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def write_new(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete new output')
def derive(name,dest,changes):
 before=(PARENT/name).read_bytes();s=before.decode();steps=[]
 for old,new,count in changes:
  need(s.count(old)==count,'exact controller derivation count '+name+': '+repr(old[:90]))
  for _ in range(count):
   prior=s;at=s.index(old);s=s[:at]+new+s[at+len(old):]
   need(s[:at]+old+s[at+len(new):]==prior,'entire immediate inverse')
   steps.append(dict(before=pin(prior.encode()),after=pin(s.encode()),offset=len(prior[:at].encode()),old_utf8=old,new_utf8=new))
 after=s.encode();ast.parse(after);compile(after,dest,'exec')
 value=after
 for x in reversed(steps):
  a,b=x['old_utf8'].encode(),x['new_utf8'].encode();at=x['offset']
  need(pin(value)==x['after']and value[at:at+len(b)]==b,'whole derivation inverse input')
  value=value[:at]+a+value[at+len(b):];need(pin(value)==x['before'],'whole derivation inverse output')
 need(value==before,'complete original controller restored')
 write_new(ROOT/dest,after)
 write_new(ROOT/('COMPLETE_'+dest.replace('.','_')+'_DERIVATION.json'),enc(dict(schema='heptatorch.capacity-souget-zero.full-controller-derivation.v1',before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=s),steps=steps)))
 return after

OWNER_SETUP=""" root_package=Path('/dev/shm/heptatorch-root-capacity-souget-zero-v1/source/package')
 root_control=Path('/workspace/heptatorch-root-capacity-souget-zero-v1')
 root_profile_raw=(root_package/'PROFILE.json').read_bytes()
 need(pin(root_profile_raw)==dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95'),'complete actual root profile')
 root_profile=json.loads(root_profile_raw)
 owner=(root_package/'source82/tools/current_runtime/source/units/owners.hepta').read_bytes();need(pin(owner)==OWNER,'exact root Owner-v9 bytes')
 relation=enc(dict(schema='heptatorch.capacity-souget-zero.canonical-owner-whole-relation.v1',before=dict(pin(old['owners']),whole_utf8=old['owners'].decode()),after=dict(pin(owner),whole_utf8=owner.decode()),canonical_profile_modified=False,native_qualification=None))
"""

SOURCE_BLOCK=""" for key in ('builder','activebuilder'):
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
 view_relation=(root_control/'VIEW_COMPLETE_FUNCTION_INVERSE.json').read_bytes();view=json.loads(view_relation)
 need(pin(function_relation)==dict(bytes=4736,sha256='64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'),'whole frozen so_uget function relation')
 need(pin(view_relation)==dict(bytes=12135,sha256='4dc5740b0e0dd8f02eba50be0941312ac510953ae7709d22c96fe2bd40079fb5'),'whole frozen ordered-zero function relation')
 prior_body,new_body=(function[k]['whole_utf8'].encode()for k in('before','after'))
 old_view,new_view=(view[k]['whole_utf8'].encode()for k in('before','after'))
 old_capacity,new_capacity=(d[b'u1524_rankn_leaf_state_valid']for d in(canonical_core,root_core))
 for actual,expected in[(prior_body,dict(bytes=813,sha256='a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4')),(new_body,dict(bytes=3148,sha256='105cfe28855064e4aa5bcb9b93ef0067901f9a5cf338831822612dff1064d8a1')),(old_view,dict(bytes=2793,sha256='07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c')),(new_view,dict(bytes=8064,sha256='94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0')),(old_capacity,dict(bytes=12384,sha256='22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929')),(new_capacity,dict(bytes=6586,sha256='0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4'))]:need(pin(actual)==expected,'entire modeled HIA function')
 need(prior_body==canonical_core[b'so_uget']and new_body==root_core[b'so_uget']and old_view==canonical_core[b'to_view_sync_requires']and new_view==root_core[b'to_view_sync_requires'],'complete modeled bodies equal actual root package')
 capacity_relation=enc(dict(schema='heptatorch.capacity-souget-zero.capacity-function-relation.v1',function='u1524_rankn_leaf_state_valid',before=dict(pin(old_capacity),whole_utf8=old_capacity.decode()),after=dict(pin(new_capacity),whole_utf8=new_capacity.decode()),provider='scan3920v1_00',native_qualification=None))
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
 imports=set(re.findall(rb'^fn (\\w+)\\([^\\n]* external\\(\\)',owner,re.M));calls=re.findall(rb'"function":"(\\w+)"',owner)
 need(sum(n in imports for n in calls)==66,'actual Owner imported call count66')
 ns={'__name__':'formal_source_builder','__file__':str(baseline/p['builder']['path'])};exec(compile(current['activebuilder'],ns['__file__'],'exec'),ns)
 manifest=json.loads(current['manifest']);sroot=baseline/'source82/tools/current_runtime/source';seen=[]
 def bound(path,sha):
  n='source82/tools/current_runtime/source/'+str(path.relative_to(sroot));raw=source[n];need(pin(raw)['sha256']==sha,'full source reader '+n);seen.append(n);return raw
 runtime,units,summary=ns['check_sources'](manifest,sroot,bound)
 need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'entire original64 checked')
 external=sum(sum(c.decode()in u['imports']for c in ns['CALL'].findall(body))for row,raw,u in units for body in u['definitions'].values())
 need(external==26596,'measured complete64 imported call count26596')
 need({k:summary[k]for k in p['source_counts']}==dict(functions=4470,blocks=44442,instructions=210408,units_planned=64),'actual aggregate counts')
 aggregate_calls=len(re.findall(rb'"function":"(\\w+)"',runtime));need(aggregate_calls==51403,'measured aggregate call instruction count51403')
 need(root_profile['source_counts']=={k:summary[k]for k in p['source_counts']}and root_profile['original14_limits']==p['original14_limits']==ns['LIMITS'],'root full source counts and immutable14 limits')
 need(root_profile['source_derivation']['current_external_calls']==aggregate_calls,'preserved original root metadata observation')
 np=copy.deepcopy(root_profile);np['source_derivation']['current_external_calls']=external;np['source_derivation']['aggregate_call_instructions']=aggregate_calls
 need(np['builder']==dict(path=p['builder']['path'],**pin(current['activebuilder'])),'actual root active builder')
 begin('profile',old['profile']);edit('profile',old['profile'],enc(np));publish(PREFIX+'/PROFILE.json','profile')
 profile_relation=enc(dict(schema='heptatorch.capacity-souget-zero.root-profile-metadata-correction.v1',before=dict(pin(root_profile_raw),whole_utf8=root_profile_raw.decode()),after=dict(pin(current['profile']),whole_utf8=current['profile'].decode()),changed_fields={'source_derivation.current_external_calls':{'before':51403,'after':26596},'source_derivation.aggregate_call_instructions':{'before':None,'after':51403}},all110_sources_and_builder_byte_identical=True,original_native_build_report_unmodified=True,native_reexecuted=False))
 plan=json.loads(old['transplant']);need(plan['final_files']==p['files']and len(plan['operations'])==58,'entire original58 source operations')
 plan['operations'].extend(source_operations);need(len(plan['operations'])==67,'exact original58 plus nine source edits')
 plan['target_profile']={'path':PREFIX+'/PROFILE.json',**pin(current['profile'])};plan['final_files']=np['files'];plan['whole110_final_bytes']=sum(len(b)for b in source.values())
 changed_base={n for n in plan['base_files']if plan['base_files'][n]!=plan['final_files'][n]};need(len(changed_base)==16,'exact16 changed vs original archive')
 plan['changed_files']=16;plan['unchanged_files']=94
 begin('transplant',old['transplant']);edit('transplant',old['transplant'],enc(plan));publish(PREFIX+'/SOURCE_TRANSPLANT.json','transplant')
 for n in(ownpath,mp,bp,up,vp):payload[PREFIX+'/'+n]=source[n]
 payload['tools/current_runtime/current110_capacity_souget_zero/SOUGET_COMPLETE_FUNCTION_INVERSE.json']=function_relation
 payload['tools/current_runtime/current110_capacity_souget_zero/VIEW_COMPLETE_FUNCTION_INVERSE.json']=view_relation
 payload['tools/current_runtime/current110_capacity_souget_zero/CAPACITY_COMPLETE_FUNCTION_INVERSE.json']=capacity_relation
 payload['tools/current_runtime/current110_capacity_souget_zero/ROOT_PROFILE_METADATA_RELATION.json']=profile_relation
 publish(PREFIX+'/tools/current_runtime/build.py','activebuilder')
 inspector=(root_package/p['stack_inspector']['path']).read_bytes();need(pin(inspector)=={k:p['stack_inspector'][k]for k in('bytes','sha256')},'whole original stack inspector')
 payload[PREFIX+'/'+p['stack_inspector']['path']]=inspector
"""

CHECK_EXTRA=""" # Preserve the root's original misnamed call counter and expose its exact correction.
 meta=parse(raw['tools/current_runtime/current110_capacity_souget_zero/ROOT_PROFILE_METADATA_RELATION.json'])
 root_raw=meta['before']['whole_utf8'].encode();formal_raw=meta['after']['whole_utf8'].encode()
 need(pin(root_raw)==dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95')and formal_raw==pairs['profile'][1],'whole root-to-formal profile relation')
 root_profile=parse(root_raw);corrected=copy.deepcopy(root_profile)
 need(root_profile['source_derivation']['current_external_calls']==51403,'original root full-call count retained')
 corrected['source_derivation']['current_external_calls']=26596;corrected['source_derivation']['aggregate_call_instructions']=51403
 need(corrected==after and enc(corrected)==formal_raw and root_profile['files']==after['files']and root_profile['builder']==after['builder'],'only two explicit metadata corrections')
 owner_relation=parse(raw['tools/current_runtime/current110_capacity_souget_zero/OWNERS_V9_COMPLETE_RELATION.json'])
 need(owner_relation['before']['whole_utf8'].encode()==ob and owner_relation['after']['whole_utf8'].encode()==nb,'full direct Owner-v9 relation')
 imports=set(re.findall(rb'^fn (\\w+)\\([^\\n]* external\\(\\)',nb,re.M))
 need(sum(x in imports for x in re.findall(rb'"function":"(\\w+)"',nb))==66,'actual Owner66 imported calls')
 capacity=parse(raw['tools/current_runtime/current110_capacity_souget_zero/CAPACITY_COMPLETE_FUNCTION_INVERSE.json'])
 oc,nc=(capacity[k]['whole_utf8'].encode()for k in('before','after'))
 need(pin(oc)==dict(bytes=12384,sha256='22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929')and pin(nc)==dict(bytes=6586,sha256='0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4'),'complete actual capacity function relation')
"""

def main():
 old=(PARENT/'PREPARE_FORMAL_COMBINED_V3.py').read_text()
 owner_start=old.index(" owner=(ROOT/'checkpoint/05-owners.hepta')")
 owner_end=old.index(' current={};chains={}',owner_start)
 source_start=old.index(" for key in ('builder','activebuilder','manifest')")
 source_end=old.index(" begin('entry',old['entry'])",source_start)
 changes=[(old[owner_start:owner_end],OWNER_SETUP,1),(old[source_start:source_end],SOURCE_BLOCK,1),
  ('heptatorch-souget-view-formal-v1','heptatorch-capacity-souget-zero-formal-v1',1),
  ('current110_souget_view_cache','current110_capacity_souget_zero',old.count('current110_souget_view_cache')-old[source_start:source_end].count('current110_souget_view_cache')),
  ('current110-souget-view-cache','current110-capacity-souget-zero',old.count('current110-souget-view-cache')),
  ("OWNER={'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}","OWNER={'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}",1),
  ('26586','26596',old[source_end:].count('26586')),('44440','44442',old[source_end:].count('44440')),('210465','210408',old[source_end:].count('210465')),
  ('OWNERS_V10_COMPLETE_RELATION.json','OWNERS_V9_COMPLETE_RELATION.json',1),
  ('Isolated v10 Owner so_uget and view cache full65 machine64 original3043','Isolated Owner-v9 capacity so_uget ordered-zero full65 machine64 original3043',1),
  ('heptatorch-souget-view-cache','heptatorch-capacity-souget-zero',2),
  ('Restore isolated110 with v10 Owner and both complete HIA inverses','Restore isolated110 with Owner-v9 and three complete HIA inverses',1),
  ('souget-view-cache-complete-original3043','capacity-souget-zero-complete-original3043',1)]
 # Counts above refer to the remaining canonical adapter tail, not the replacement source block.
 derive('PREPARE_FORMAL_COMBINED_V3.py','PREPARE_FORMAL_CAPACITY_ZERO.py',changes)
 check=(PARENT/'CHECK_FORMAL_COMBINED_V2.template.py').read_text()
 old_indices="""  ('source82/tools/current_runtime/source/runtime.hepta',[61,63],{b'so_uget',b'to_view_sync_requires'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_00.hepta',[62],{b'so_uget'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_25.hepta',[64],{b'to_view_sync_requires'})"""
 new_indices="""  ('source82/tools/current_runtime/source/runtime.hepta',[61,63,65],{b'u1524_rankn_leaf_state_valid',b'so_uget',b'to_view_sync_requires'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_00.hepta',[62,64],{b'u1524_rankn_leaf_state_valid',b'so_uget'}),
  ('source82/tools/current_runtime/source/units/scan3920v1_25.hepta',[66],{b'to_view_sync_requires'})"""
 changes=[('current110_souget_view_cache','current110_capacity_souget_zero',check.count('current110_souget_view_cache')),('current110-souget-view-cache','current110-capacity-souget-zero',check.count('current110-souget-view-cache')),
  ('blocks=44440,instructions=210465','blocks=44442,instructions=210408',1),('canonical20509 -> v10','canonical20509 -> Owner-v9',1),
  ("len(plan['operations'])==65,'all original58 plus exact7 full source edits'","len(plan['operations'])==67,'all original58 plus exact9 full source edits'",1),
  ("{'bytes': 47552, 'sha256': 'fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb'}","{'bytes': 52179, 'sha256': '91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c'}",1),
  ("dict(bytes=3684,sha256='df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f')","dict(bytes=8064,sha256='94ab20e781827fc7f50fc5636f15d73a033134764c0b3489e9a5e54321eec2d0')",1),
  (' combined_relations=[]',CHECK_EXTRA+' combined_relations=[]',1),(old_indices,new_indices,1),
  ("a,b=(obody,nbody)if i in(61,62)else(ov,nv)","a,b=(oc,nc)if i in(61,62)else((obody,nbody)if i in(63,64)else(ov,nv))",1),
  ("candidate.replace(b'44440',b'44441').replace(b'210465',b'210404')","candidate.replace(b'44442',b'44441').replace(b'210408',b'210404')",1),
  (" workflow=parse(raw['.github/workflows/current110-capacity-souget-zero.yml']);commands=0", """ B=types.ModuleType('formal_actual_source_builder');B.__file__=str(root/PATHS['activebuilder']);exec(compile(pairs['activebuilder'][1],B.__file__,'exec'),B.__dict__)
 sroot=pp/'source82/tools/current_runtime/source'
 def actual_source_read(path,sha):
  b=path.read_bytes();need(pin(b)['sha256']==sha,'entire actual source import-count input');return b
 runtime,units,summary=B.check_sources(parse(pairs['manifest'][1]),sroot,actual_source_read)
 external=sum(sum(c.decode()in u['imports']for c in B.CALL.findall(body))for row,raw_unit,u in units for body in u['definitions'].values())
 aggregate_calls=len(re.findall(rb'"function":"(\\w+)"',runtime))
 need(external==26596 and aggregate_calls==51403 and len(units)==64 and summary['complete_core_bodies_matched']==4470,'independently recomputed complete64 imported and aggregate call counts')
 workflow=parse(raw['.github/workflows/current110-capacity-souget-zero.yml']);commands=0""",1),
  ("full_native_or_original3043_qualification=None)","measured_external_calls=external,aggregate_call_instructions=aggregate_calls,owners_external_calls=66,root_profile_metadata_corrected=True,full_native_or_original3043_qualification=None)",1)]
 derive('CHECK_FORMAL_COMBINED_V2.template.py','CHECK_FORMAL_CAPACITY_ZERO.template.py',changes)
 for parent,dest in [('FINALIZE_FORMAL_COMBINED.py','FINALIZE_FORMAL_CAPACITY_ZERO.py'),('RUN_LOCAL_BRIDGE_CHECKS.py','RUN_LOCAL_BRIDGE_CHECKS.py')]:
  t=(PARENT/parent).read_text();changes=[]
  for a,b in [('current110_souget_view_cache','current110_capacity_souget_zero'),('heptatorch-souget-view-formal-v1','heptatorch-capacity-souget-zero-formal-v1'),("len(rows)==23,'complete23 prepared overlay'","len(rows)==25,'complete25 prepared overlay'")]:
   count=t.count(a)
   if count:changes.append((a,b,count))
  derive(parent,dest,changes)
 print(json.dumps({'status':'DERIVED_FULL_CONTROLLERS','root':str(ROOT)},sort_keys=True))
if __name__=='__main__':main()
