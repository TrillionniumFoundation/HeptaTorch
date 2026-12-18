#!/usr/bin/env python3
"""Read-only admission of the complete training/rank-n3271 cold pair with actual frozen image identities."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=10787059,sha256='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55')
NATIVE=None # actual identities are supplied only by an observed complete cold pair
PAIR=None # actual identities are supplied only by an observed complete cold pair
BUILDS=None # actual identities are supplied only by an observed complete cold pair
LOCK=dict(bytes=61718,sha256='35cab9de321a696f31ce1de92c008399e1b27da3f1344c46306fd39a4e08dc72')
BUILDER=dict(bytes=10354,sha256='b74538d9c79eeb3f62bd22e1a9339c5ea77082268a0d47b2e0c4494bb1c22839')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/tmp/HeptaTorch-training-rankn3271-paired-H-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def validate_inverse():
 here=Path(__file__).resolve().parent
 basis=read(here/'basis-admission3227.py');derived=read(Path(__file__).resolve());raw=read(here/'admission-inverse.json');d=json.loads(raw)
 need(pin(basis)==dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3') and pin(basis)==d['basis'] and pin(derived)==d['derived'],'entire original and current cold admission source')
 inverse=derived
 for e in reversed(d['edits']):
  before,after=e['before'].encode(),e['after'].encode();need(inverse.count(after)==e['count'],'whole original admission inverse context');inverse=inverse.replace(after,before)
 need(inverse==basis,'every original cold admission predicate retained by complete inverse')
 return {str(here/'basis-admission3227.py'):pin(basis),str(here/'admission-inverse.json'):pin(raw)}
def complete_sources(paired,a,bind):
 need(a['both_original_producers_regenerated'] is True and a['complete_training_parent_projection'] is True and a['all_complete_inputs_unchanged'] is True and a['native_executed'] is False and a['Torch_executed'] is False and a['previous_numerical_qualification_transferred'] is False,'complete original producer regeneration scope')
 for path,w in a['inputs'].items():bind(path,w)
 parents=(('training','training3168',3168,'PASS_COMPLETE_SOURCE_INVERSE',dict(bytes=10356583,sha256='d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09')),('rankn','rankn3227',3227,'PASS_COMPLETE_JOINT_SOURCE',dict(bytes=10640117,sha256='629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39')))
 for label,directory,functions,status,source in parents:
  p=paired/'composed'/directory;q=json.loads(bind(p/'source-admission.json',a['parent_reports'][label]));bind(p/'aggregate.hepta',source)
  need(q['status']==status and q['functions']==functions and q['source']==source and q['all_complete_inputs_unchanged'] is True,'entire actually regenerated original parent '+label)
 q=json.loads(bind(paired/'composed/join3271/source-admission.json',a['complete_graft_report']));bind(paired/'composed/join3271/aggregate.hepta',SOURCE)
 need(q['status']=='PASS_COMPLETE_TRAINING_RANKN3271_SOURCE_ONLY' and q['source']==SOURCE and q['functions']==3271 and q['all_complete_inputs_unchanged'] is True and q['graft']['high_parent_complete_inverse'] is True and q['graft']['training_parent_complete_ordered_projection'] is True and q['graft']['computed_backward_full_body_inverse'] is True and q['graft']['original_private_seed_and_saved_accumulation_retained'] is True,'whole new graft and both complete source inverses')
 need([x['stage'] for x in a['processes']]==['original-training3168','original-rankn3227','complete-join3271'],'all three complete original source phases')
 for row in a['processes']:
  r=row['receipt'];base=paired/'composed/processes'/row['stage'];request=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and request['argv']==r['argv'] and request['timeout_seconds']==r['timeout_seconds']==1800,'whole original source argv and terminal receipt')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'each complete source process finished under its original1800s limit')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
def _admit_observation(paired,frozen):
 inversion=validate_inverse()
 need(frozen['source']==SOURCE and frozen['functions']==3271 and frozen['math_profile']=='avx2_ha','explicit actual3271 image observations')
 NATIVE=frozen['native'];PAIR=frozen['paired_report'];BUILDS=frozen['builds'];UNITS=frozen['units'];PRODUCTS=frozen['products']
 need(type(UNITS) is int and 0<UNITS<=64 and PRODUCTS==3*UNITS+7,'whole original product population from actual partition')
 paired=Path(paired);ledger={}
 def bind(p,w=None):
  p=Path(p);b=read(p);v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire expected input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same bound input unchanged')
  ledger[str(p)]=v;return b
 bind(Path(__file__).resolve())
 for path,w in inversion.items():bind(path,w)
 p=json.loads(bind(paired/'report.json',PAIR))
 need(p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3271 and p['math_profile']=='avx2_ha' and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False,'exact new training/rankn3271 cold pair')
 package=REPO/'tools/current_runtime/f64_training_rankn_union_v1'
 bind(package/'build.py',BUILDER);bind(package/'process.py',SUPERVISOR)
 lock=json.loads(bind(package/'build-inputs-lock.json',LOCK));need(len(lock['files'])==309 and lock['schema']=='heptatorch.training-rankn3271.complete-builder-source-lock.v1','complete309 build source lock')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact source input');bind(REPO/rel,w)
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/source-admission.json',p['source_admission']))
 need(a['status']=='PASS_COMPLETE_JOINT_SOURCE' and a['source']==SOURCE and a['functions']==3271 and a['math_profile']=='avx2_ha' and a['whole_parent_inverse'] is True,'whole original joint source gate')
 complete_sources(paired,a,bind)
 part=json.loads(bind(paired/'source/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3271 and part['units_planned']==UNITS,'entire actual source partition')
 bind(paired/'source/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==UNITS and len(record['products'])==PRODUCTS,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3271 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==UNITS and len(b['processes'])==UNITS+1 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'entire actual cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'every complete successful compile unit')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0,'all actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  need(actual==record['products'],'all and only complete actual cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all actual products and modes identical')
 need([x['stage'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['stage'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=UNITS,products=PRODUCTS,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=PRODUCTS,units_per_build=UNITS,inputs=ledger,comparison=comparison,cold_builds_repeated=False)
def admit(paired,profile_path,profile_sha256):
 raw=read(profile_path);need(pin(raw)['sha256']==profile_sha256,'complete observed profile bytes')
 profile=json.loads(raw)
 need(profile['schema']=='heptatorch.training-rankn3271.observed-pair.v1' and profile['status']=='PASS_OBSERVED_COMPLETE_PAIR' and profile['native_application_executed'] is False and profile['numerical_qualification_transferred'] is False,'a completed full cold reader is required')
 result=_admit_observation(Path(paired),profile)
 need(read(profile_path)==raw,'complete frozen execution profile unchanged')
 result['execution_profile']=pin(raw)
 return result

