"""Compose the tag-guarded physical-cursor HIA body onto the exact full source110
from actual fresh65 run52956927656. Preserve every original byte inverse.
This stage executes source checks only, with the original120second/1GiB bounds.
"""
from pathlib import Path
import gzip,hashlib,json,os,re,resource,signal,time,traceback,zipfile

ROOT=Path(__file__).resolve().parent
OUT=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/source')
ARCHIVE=Path('/dev/shm/heptatorch-root-zero52956927656/complete.zip')
CANON=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source/runtime.hepta')
ARCHIVE_PIN={'bytes':25165920,'sha256':'bbab42962635cf6416726ac2cad61e5409a52a4147563a45480515e9198b1f37'}
INVERSES={
 'to_view_sync_requires':('VIEW_COMPLETE_FUNCTION_INVERSE.json','scan3920v1_25',{'bytes':36076,'sha256':'745c5947c1c57b94f44bb6ae1260db61d5305a8d88c33e98b7217e19346e2a0a'}),
}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole output equal '+str(p))
 return pin(b)
def alarm(a,b):raise TimeoutError('source composition 120 second wall limit')
def main():
 need(not OUT.exists(),'fresh source composition output');OUT.mkdir(parents=True)
 start=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 os.nice(19);signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
 report={'schema':'heptatorch.owner-capacity-souget-physical-cursor-source.v1','status':'RUNNING','source_only':True,'native_executed':False,'fresh65_qualification':None,'original3043_qualification':None,'full_pytorch_rewrite_complete':False}
 try:
  raw=ARCHIVE.read_bytes();need(pin(raw)==ARCHIVE_PIN,'complete original capacity archive');del raw
  with zipfile.ZipFile(ARCHIVE)as z:
   prefix='restored/';names=[n for n in z.namelist()if n.startswith(prefix)and not z.getinfo(n).is_dir()and n!=prefix+'SOURCE_TRANSPLANT_REPORT.json']
   need(len(names)==113 and len(set(names))==113,'all113 original prepared files')
   prior={n[len(prefix):]:z.read(n)for n in names}
  prior_profile=json.loads(prior['PROFILE.json']);need(len(prior_profile['files'])==110,'original110')
  need(pin(prior['PROFILE.json'])=={'bytes':24579,'sha256':'6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee'},'complete actual fresh65 parent profile')
  for path,p in prior_profile['files'].items():need(pin(prior[path])==p,'original110 pin '+path)
  need(pin(prior[prior_profile['builder']['path']])=={k:prior_profile['builder'][k]for k in('bytes','sha256')},'original exact builder')
  need(pin(prior[prior_profile['stack_inspector']['path']])=={k:prior_profile['stack_inspector'][k]for k in('bytes','sha256')},'original exact inspector')
  B={'__name__':'capacity_source_checker','__file__':str(OUT/'package/tools/current_runtime/build.py')}
  exec(compile(prior[prior_profile['builder']['path']],B['__file__'],'exec'),B)
  need(B['LIMITS']==prior_profile['original14_limits'],'all14 original limits unchanged')
  rel='source82/tools/current_runtime/source/';before=prior[rel+'runtime.hepta']
  need(pin(before)=={'bytes':15699217,'sha256':'36163ac05887f5fe7470106839e9d5226dc6cd1479f8d7572395bee976d815e6'},'complete capacity runtime')
  canonical=CANON.read_bytes();need(pin(canonical)=={'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'},'complete canonical runtime')
  C=B['parse_source'](canonical);P=B['parse_source'](before)
  need(C['signatures']==P['signatures']and len(C['definitions'])==4470,'all4470 capacity ABI/effects preserved')
  changed_from_canonical=sorted(n for n in C['definitions']if C['definitions'][n]!=P['definitions'][n])
  need(changed_from_canonical==['so_uget','to_view_sync_requires','u1524_rankn_leaf_state_valid'],'three exact inherited core differences')
  def closure(name):
   pending=[name];seen=set()
   while pending:
    n=pending.pop()
    if n in seen:continue
    need(n in C['definitions'],'complete canonical closure '+n);seen.add(n);pending.extend(C['calls'][n]-seen)
   return sorted(seen)
  view_closure=closure('to_view_sync_requires');get_closure=closure('so_uget')
  need(len(view_closure)==205 and get_closure==['so_uget'],'original complete proven call closures')
  inherited_raw=(ROOT/'SOUGET_COMPLETE_FUNCTION_INVERSE.json').read_bytes()
  need(pin(inherited_raw)=={'bytes':4736,'sha256':'64f7ab7f9a350bfe4e4bbbdc5fb3a096e204eefd8c3b9cc7f01d60e3ec1c1ad3'},'whole inherited so_uget source relation')
  need(P['definitions']['so_uget']==json.loads(inherited_raw)['after']['whole_utf8'].encode(),'whole inherited ordered so_uget')
  need(all(C['definitions'][n]==P['definitions'][n]for n in set(view_closure+get_closure)-{'so_uget','to_view_sync_requires'}),'all other original205 closure bodies unchanged')
  candidate=dict(prior);after=before;body_relations={}
  for function,(filename,provider,expected)in INVERSES.items():
   raw=(ROOT/filename).read_bytes();need(pin(raw)==expected,'whole published function inverse '+function)
   relation=json.loads(raw);old=relation['before']['whole_utf8'].encode();new=relation['after']['whole_utf8'].encode()
   need(pin(old)=={k:relation['before'][k]for k in('bytes','sha256')}and pin(new)=={k:relation['after'][k]for k in('bytes','sha256')},'both full function body pins')
   need(P['definitions'][function]==old and after.count(old)==1,'single old aggregate body '+function)
   after=after.replace(old,new);p=rel+'units/'+provider+'.hepta';unit=prior[p]
   need(unit.count(old)==1,'single old provider body '+function);candidate[p]=unit.replace(old,new)
   need(candidate[p].replace(new,old)==unit,'complete reverse provider '+function)
   body_relations[function]={'provider':provider,'inverse':expected,'before':relation['before'],'after':relation['after']}
  candidate[rel+'runtime.hepta']=after;A=B['parse_source'](after)
  need(A['signatures']==P['signatures'],'all4470 resulting ABI/effects preserved')
  need((A['functions'],A['blocks'],A['instructions'])==(4470,44444,210388),'complete fixed compact source counts')
  need(sorted(n for n in P['definitions']if A['definitions'][n]!=P['definitions'][n])==sorted(INVERSES),'exactly one replaced whole runtime body')
  recovered=after
  for function in reversed(list(INVERSES)):
   r=body_relations[function];recovered=recovered.replace(r['after']['whole_utf8'].encode(),r['before']['whole_utf8'].encode())
  need(recovered==before,'complete reverse aggregate')
  m=json.loads(prior[rel+'manifest.json']);m['name']='heptatorch-owner-v9-capacity-v2-souget-physical-cursor-flags-v2'
  m['runtime'].update(sha256=pin(after)['sha256'],**{k:A[k]for k in('functions','blocks','instructions')})
  for row in m['units']:
   row['sha256']=pin(candidate[rel+row['path']])['sha256']
  candidate[rel+'manifest.json']=enc(m)
  changed=sorted(p for p in prior_profile['files']if candidate[p]!=prior[p])
  need(changed==sorted([rel+'runtime.hepta',rel+'manifest.json',rel+'units/scan3920v1_25.hepta']),'three exact changed110 files')
  relation={'schema':'heptatorch.owner-capacity-souget-physical-cursor.whole-source-inverse.v1','parent_archive':ARCHIVE_PIN,'parent_profile':pin(prior['PROFILE.json']),
   'body_relations':body_relations,'complete_file_inverses':{p:{'before':{**pin(prior[p]),'whole_utf8':prior[p].decode()},'after':{**pin(candidate[p]),'whole_utf8':candidate[p].decode()}}for p in changed},
   'canonical_capacity_body':{'function':'u1524_rankn_leaf_state_valid','canonical':C['definitions']['u1524_rankn_leaf_state_valid'].decode(),'capacity':P['definitions']['u1524_rankn_leaf_state_valid'].decode()},
   'view_complete205_closure':{n:pin(P['definitions'][n])for n in view_closure},'so_uget_complete_closure':{n:pin(P['definitions'][n])for n in get_closure},
   'all_other107_source_files_unchanged':True,'all4470_ABI_effects_unchanged':True,'all14_limits_unchanged':True}
  relation_raw=enc(relation);relation_zip=gzip.compress(relation_raw,compresslevel=9,mtime=0)
  put(OUT/'COMPLETE_SOURCE_INVERSE.json.gz',relation_zip);need(gzip.decompress(relation_zip)==relation_raw,'whole compressed source inverse roundtrip')
  profile=json.loads(prior['PROFILE.json']);profile['name']='isolated-owner-v9-capacity-v2-souget-physical-cursor-flags-source110'
  def imported_calls(raw):
   text=raw.decode();imports=set(re.findall(r'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)$',text,re.M))
   return sum(n in imports for n in re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}',text))
  imports={u['name']:imported_calls(candidate[rel+u['path']])for u in m['units']}
  need(sum(imports.values())==26596 and imports['owners']==66,'all64 actual imported-call counts')
  profile['files']={p:pin(candidate[p])for p in prior_profile['files']};profile['source_counts']={**{k:A[k]for k in('functions','blocks','instructions')},'units_planned':64}
  profile['source_derivation']={'schema':'heptatorch.owner-capacity-souget-physical-cursor-composition.v1','complete_parent_profile':pin(prior['PROFILE.json']),
   'complete_parent_source_derivation':prior_profile['source_derivation'],'complete_source_inverse':pin(relation_raw),'complete_source_inverse_gzip':pin(relation_zip),
   'changed_files':changed,'unchanged_files':107,'current_runtime':pin(after),'current_external_calls':sum(imports.values()),'aggregate_call_instructions':sum(A['definitions'][n].count(b' = call(')for n in A['definitions']),'owners_external_calls':imports['owners'],
   'canonical_profile_modified':False,'native_qualification':None}
  candidate['PROFILE.json']=enc(profile)
  put(OUT/'PARENT_PROFILE.json',prior['PROFILE.json'])
  put(OUT/'COMPLETE_PROFILE_INVERSE.json',enc({'before':{'whole_utf8':prior['PROFILE.json'].decode(),**pin(prior['PROFILE.json'])},'after':{'whole_utf8':candidate['PROFILE.json'].decode(),**pin(candidate['PROFILE.json'])}}))
  for p,raw in candidate.items():put(OUT/'package'/p,raw)
  source_root=OUT/'package'/rel
  def bind(p,sha):
   raw=p.read_bytes();need(pin(raw)['sha256']==sha,'complete source bound '+str(p));return raw
  _,units,summary=B['check_sources'](m,source_root,bind)
  need(summary['complete_core_bodies_matched']==4470 and len(units)==64,'full source graph')
  for p,pinrow in profile['files'].items():need(pin((OUT/'package'/p).read_bytes())==pinrow,'all110 current physical source readback '+p)
  need(pin(ARCHIVE.read_bytes())==ARCHIVE_PIN and CANON.read_bytes()==canonical,'all complete originals unchanged')
  report.update(status='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY',original_archive=ARCHIVE_PIN,original_profile=pin(prior['PROFILE.json']),profile=pin(candidate['PROFILE.json']),
    source_summary=summary,all14_original_limits=B['LIMITS'],all110_source_pins_verified=True,changed_files=changed,unchanged_source_files=107,
    exact_changed_functions=sorted(INVERSES),all4470_ABI_effects_unchanged=True,capacity_change_outside_original205_view_closure=True,
    view_closure_count=len(view_closure),whole_source_inverse=pin(relation_raw),whole_source_inverse_gzip=pin(relation_zip),
    all113_prepared_files={p:pin(raw)for p,raw in candidate.items()},canonical_inputs_unchanged=True)
 except BaseException as e:report.update(status='FAIL',error=repr(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0);report['elapsed_seconds']=time.monotonic()-start;raw=enc(report);put(OUT/'REPORT.json',raw);put(ROOT/'SOURCE_PREPARATION_REPORT.json',raw)
  print(json.dumps({'status':report['status'],'report':pin(raw),'source_summary':{k:v for k,v in report.get('source_summary',{}).items()if k!='module_dependencies'},'error':report.get('error')},sort_keys=True))
 return int(report['status']!='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY')
if __name__=='__main__':raise SystemExit(main())
