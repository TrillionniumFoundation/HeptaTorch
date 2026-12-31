"""Compose the exact bulk reply/scratch transfer into the qualified u8 source110."""
from pathlib import Path
import gzip,hashlib,json,os,re,resource,signal,time,traceback
ROOT=Path(__file__).resolve().parent
PARENT=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1/source')
OUT=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5')
CANON=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source/runtime.hepta')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete create-only source output '+str(p));return pin(b)
def alarm(a,b):raise TimeoutError('original120second source composition wall bound')
def main():
 need(not OUT.exists(),'fresh independent complete source output');OUT.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
 signal.signal(signal.SIGALRM,alarm);signal.alarm(120);start=time.monotonic()
 report=dict(schema='heptatorch.physical-cursor.u8-bulk-io.complete-source110.v1',status='RUNNING',source_only=True,native_executed=False,fresh65_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
 try:
  parent_report_raw=(PARENT/'REPORT.json').read_bytes()
  need(pin(parent_report_raw)==dict(bytes=48967,sha256='d1c7313618bbac50a82b8af6fad00ab23ba6f1c339f5a5c03eeb40a05aa317d2'),'whole actual fixed parent source report')
  parent_report=json.loads(parent_report_raw);need(parent_report['status']=='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY','fixed parent source status')
  prior={p:(PARENT/'package'/p).read_bytes()for p in parent_report['all113_prepared_files']}
  need(len(prior)==113,'all113 complete prepared source files')
  for path,p in parent_report['all113_prepared_files'].items():need(pin(prior[path])==p,'whole fixed actual parent file '+path)
  need(pin(prior['PROFILE.json'])==dict(bytes=27249,sha256='b20670517066d9c86cf8d359f0588627d379f50582fb03769fb04ad563d4c961'),'whole fixed parent PROFILE')
  profile=json.loads(prior['PROFILE.json']);need(len(profile['files'])==110,'all110 source files')
  for path,p in profile['files'].items():need(pin(prior[path])==p,'all fixed parent110 identities')
  builder=profile['builder'];inspector=profile['stack_inspector']
  need(pin(prior[builder['path']])=={k:builder[k]for k in('bytes','sha256')}and pin(prior[inspector['path']])=={k:inspector[k]for k in('bytes','sha256')},'both complete original validators')
  B={'__name__':'physical_cursor_u8_bulk_source_checker','__file__':str(PARENT/'package'/builder['path'])}
  exec(compile(prior[builder['path']],B['__file__'],'exec'),B)
  need(B['LIMITS']==profile['original14_limits']==parent_report['all14_original_limits'],'all14 original caps identical')
  rel='source82/tools/current_runtime/source/';before=prior[rel+'runtime.hepta']
  need(pin(before)==dict(bytes=15698069,sha256='b6b969bfa197a611cf5dd671c1da639e97768dcddfce120cb341582c9bbc28c0'),'entire fixed parent aggregate')
  canonical=CANON.read_bytes()
  need(pin(canonical)==dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'),'whole original canonical aggregate')
  C=B['parse_source'](canonical);P=B['parse_source'](before)
  need(C['signatures']==P['signatures']and len(C['definitions'])==4470,'all4470 original ABI/effect signatures')
  need(sorted(n for n in C['definitions']if C['definitions'][n]!=P['definitions'][n])==['so_uget','to_view_sync_requires','u1524_rankn_leaf_state_valid'],'all three fixed inherited differences')
  def closure(name):
   pending=[name];seen=set()
   while pending:
    n=pending.pop()
    if n in seen:continue
    need(n in C['definitions'],'complete canonical closure');seen.add(n);pending.extend(C['calls'][n]-seen)
   return sorted(seen)
  view=closure('to_view_sync_requires');get=closure('so_uget')
  need(len(view)==205 and get==['so_uget']and 'u1524_rankn_leaf_state_valid'not in view,'all205 original closure and disjoint capacity change')
  need(all(C['definitions'][n]==P['definitions'][n]for n in set(view+get)-{'so_uget','to_view_sync_requires'}),'every other original closure body exact')
  body_raw=(ROOT/'COMPLETE_OWNER_MODULE_INVERSE.json').read_bytes()
  need(pin(body_raw)==dict(bytes=145067,sha256='0893aa5ee18131da56f3f45eb3b6bc9ce044af37af2e95a01529ea1dfeff8be9'),'whole frozen Owner module inverse')
  r=json.loads(body_raw);old=r['before']['whole_utf8'].encode();new=r['after']['whole_utf8'].encode()
  need(pin(old)==dict(bytes=52179,sha256='91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c')and pin(new)==dict(bytes=47552,sha256='fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb')and(ROOT/'OWNERS.hepta').read_bytes()==new,'both entire Owner module identities')
  unit=rel+'units/owners.hepta';need(prior[unit]==old,'entire fixed current Owner provider')
  candidate=dict(prior);after=before;candidate[unit]=new
  prior_builder=prior[builder['path']]
  prior_binding=b'"owners": "91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c"'
  current_binding=b'"owners": "fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb"'
  need(prior_builder.count(prior_binding)==1,'single complete original Owner support binding')
  current_builder=prior_builder.replace(prior_binding,current_binding)
  need(current_builder.count(current_binding)==1 and current_builder.replace(current_binding,prior_binding)==prior_builder,'whole strict Owner binding inverse')
  candidate[builder['path']]=current_builder
  source_builder_path='source82/tools/current_runtime/build.py';source_builder_before=prior[source_builder_path]
  need(source_builder_before.count(prior_binding)==1,'single complete source110 builder Owner binding')
  source_builder_after=source_builder_before.replace(prior_binding,current_binding)
  need(source_builder_after.count(current_binding)==1 and source_builder_after.replace(current_binding,prior_binding)==source_builder_before,'complete source110 builder strict binding inverse')
  candidate[source_builder_path]=source_builder_after
  builder_inverse=dict(schema='heptatorch.physical-u8.bulk-io.complete-validator-owner-binding-inverse.v1',before=dict(pin(prior_builder),whole_utf8=prior_builder.decode()),after=dict(pin(current_builder),whole_utf8=current_builder.decode()),one_exact_binding_changed=True,old_owner=pin(old),new_owner=pin(new),all_checks_limits_and_algorithms_unchanged=True)
  OA=B['parse_source'](old,unit=True);NA=B['parse_source'](new,unit=True)
  need(OA['signatures']==NA['signatures'],'all original Owner ABI and effects identical')
  need(sorted(n for n in OA['definitions']if OA['definitions'][n]!=NA['definitions'][n])==['owner_inspect_journal_transfer'],'one private transfer function changes')
  A=B['parse_source'](after)
  need(A['signatures']==P['signatures']==C['signatures']and A['definitions']==P['definitions'],'every complete original4470 runtime body remains equal to u8 parent')
  need((A['functions'],A['blocks'],A['instructions'])==(4470,44444,210372),'complete unchanged current runtime counts')
  m=json.loads(prior[rel+'manifest.json']);m['name']='heptatorch-owner-v9-capacity-v2-souget-physical-cursor-u8-bulk-io-v1'
  m['runtime'].update(sha256=pin(after)['sha256'],**{k:A[k]for k in('functions','blocks','instructions')})
  for row in m['units']:row['sha256']=pin(candidate[rel+row['path']])['sha256']
  candidate[rel+'manifest.json']=enc(m)
  changed=sorted(p for p in profile['files']if candidate[p]!=prior[p])
  need(changed==sorted([unit,rel+'manifest.json',source_builder_path]),'exactly three changed source110 paths')
  whole=dict(schema='heptatorch.physical-cursor.u8-bulk-io.complete-source-inverse.v1',complete_builder_owner_binding_inverse=builder_inverse,complete_parent_source_report=pin(parent_report_raw),complete_parent_profile=pin(prior['PROFILE.json']),function_relation=pin(body_raw),complete_file_inverses={p:dict(before=dict(pin(prior[p]),whole_utf8=prior[p].decode()),after=dict(pin(candidate[p]),whole_utf8=candidate[p].decode()))for p in changed},view_complete205_closure={n:pin(P['definitions'][n])for n in view},so_uget_complete_closure={n:pin(P['definitions'][n])for n in get},all_other107_source_files_unchanged=True,all4470_ABI_effects_unchanged=True,all14_limits_unchanged=True)
  wr=enc(whole);wz=gzip.compress(wr,compresslevel=9,mtime=0);need(gzip.decompress(wz)==wr,'entire complete-source inverse roundtrip')
  put(OUT/'COMPLETE_SOURCE_INVERSE.json.gz',wz);put(OUT/'COMPLETE_BUILDER_OWNER_BINDING_INVERSE.json',enc(builder_inverse))
  def imported_calls(raw):
   text=raw.decode();imports=set(re.findall(r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)$',text,re.M))
   return sum(n in imports for n in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',text))
  imports={u['name']:imported_calls(candidate[rel+u['path']])for u in m['units']}
  need(len(imports)==64 and sum(imports.values())==26588 and imports['owners']==58,'all64 exact imported-call counts')
  prior_profile=json.loads(prior['PROFILE.json']);profile['name']='isolated-owner-v9-capacity-v2-souget-physical-cursor-u8-bulk-io-source110'
  profile['files']={p:pin(candidate[p])for p in prior_profile['files']};profile['source_counts']={**{k:A[k]for k in('functions','blocks','instructions')},'units_planned':64}
  profile['source_derivation']=dict(schema='heptatorch.physical-cursor.u8-bulk-io.source-composition.v1',complete_parent_profile=pin(prior['PROFILE.json']),complete_parent_source_derivation=prior_profile['source_derivation'],complete_source_inverse=pin(wr),complete_source_inverse_gzip=pin(wz),changed_files=changed,unchanged_files=107,current_runtime=pin(after),current_external_calls=sum(imports.values()),aggregate_call_instructions=sum(A['definitions'][n].count(b' = call(')for n in A['definitions']),owners_external_calls=imports['owners'],canonical_profile_modified=False,native_qualification=None)
  need(profile['source_derivation']['aggregate_call_instructions']==51403,'all original aggregate call instructions')
  profile['builder'].update(pin(current_builder))
  candidate['PROFILE.json']=enc(profile)
  put(OUT/'PARENT_PROFILE.json',prior['PROFILE.json']);put(OUT/'COMPLETE_PROFILE_INVERSE.json',enc(dict(before=dict(pin(prior['PROFILE.json']),whole_utf8=prior['PROFILE.json'].decode()),after=dict(pin(candidate['PROFILE.json']),whole_utf8=candidate['PROFILE.json'].decode()))))
  for p,b in candidate.items():put(OUT/'package'/p,b)
  def bind(p,sha):
   raw=p.read_bytes();need(pin(raw)['sha256']==sha,'whole current source pin');return raw
  current_B={'__name__':'strict_candidate_owner_binding_checker','__file__':str(OUT/'package'/builder['path'])}
  exec(compile(current_builder,current_B['__file__'],'exec'),current_B)
  need(current_B['LIMITS']==B['LIMITS']and current_B['INSPECTOR']==B['INSPECTOR']and current_B['SUPPORT']=={**B['SUPPORT'],'owners':pin(new)['sha256']},'all strict validator checks and exact support map retained')
  _,units,summary=current_B['check_sources'](m,OUT/'package'/rel,bind)
  source_B={'__name__':'strict_source110_owner_binding_checker','__file__':str(OUT/'package'/source_builder_path)}
  exec(compile(source_builder_after,source_B['__file__'],'exec'),source_B)
  need(source_B['LIMITS']==current_B['LIMITS']and source_B['SUPPORT']==current_B['SUPPORT']and source_B['INSPECTOR']==current_B['INSPECTOR'],'both complete original validator maps and all14 limits retained')
  _,source_units,source_summary=source_B['check_sources'](m,OUT/'package'/rel,bind)
  need(source_summary==summary and len(source_units)==len(units)==64,'both complete source validators agree on all64 and4470')
  need(len(units)==64 and summary['complete_core_bodies_matched']==4470,'full64-provider source graph and4470 complete core bodies')
  for p,b in candidate.items():need((OUT/'package'/p).read_bytes()==b,'every complete113 output file read back')
  for p,b in prior.items():need((PARENT/'package'/p).read_bytes()==b,'every complete113 original input unchanged')
  need(CANON.read_bytes()==canonical and(PARENT/'REPORT.json').read_bytes()==parent_report_raw,'all complete original controls unchanged')
  report.update(status='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY',parent_source_report=pin(parent_report_raw),parent_profile=pin(prior['PROFILE.json']),profile=pin(candidate['PROFILE.json']),source_summary=summary,all14_original_limits=B['LIMITS'],all110_source_pins_verified=True,changed_files=changed,unchanged_source_files=107,exact_changed_functions=['owner_inspect_journal_transfer'],all4470_runtime_bodies_unchanged=True,all4470_ABI_effects_unchanged=True,capacity_change_outside_original205_view_closure=True,view_closure_count=len(view),whole_source_inverse=pin(wr),whole_source_inverse_gzip=pin(wz),all113_prepared_files={p:pin(b)for p,b in candidate.items()},canonical_inputs_unchanged=True)
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);put(OUT/'REPORT.json',raw);put(ROOT/'SOURCE_PREPARATION_REPORT_V5.json',raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),source_summary={k:v for k,v in report.get('source_summary',{}).items()if k!='module_dependencies'},error=report.get('error')),sort_keys=True))
 return int(report['status']!='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY')
if __name__=='__main__':raise SystemExit(main())
