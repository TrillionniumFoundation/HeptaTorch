#!/usr/bin/env python3
"""Read-only admission of the exact completed rank-N detach3232 cold pair."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=10648133,sha256='24e809918852cf2a3374bf31710e521aff52c25a77848782bfd782a729535111')
NATIVE=dict(bytes=12075008,sha256='16175dcbbd28f41bc48a94a49cf98bc74e24af41d8e3b7c1ffa1152a6999ca95')
PAIR=dict(bytes=87074,sha256='e66e2a72d682a84d64db1fe225a3ee7927b16f101e980bc0fc0b5da9a77760fc')
# Both whole build-report pins are read from the SHA-bound complete PAIR below.
LOCK=dict(bytes=3374,sha256='918ffb8344d8146b9b4bba4d4a8868a9a00305db26b5cf41269c9775745af492')
BUILDER=dict(bytes=8424,sha256='31955f4625375d5fa1755e57b50155b083a3aefa39683cb8879a9e15e744b01d')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-rankn-detach-r128-v1/cold3232-v1/repository')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def admit(paired):
 paired=Path(paired);ledger={}
 def bind(p,w=None):
  p=Path(p);b=read(p);v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire expected input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same bound input unchanged')
  ledger[str(p)]=v;return b
 bind(Path(__file__).resolve())
 p=json.loads(bind(paired/'report.json',PAIR))
 BUILDS={label:p['builds'][label]['build'] for label in ('native-first','native-second')}
 need(p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3232 and p['math_profile']=='avx2_ha' and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False,'exact new detach3232 cold pair')
 package=REPO/'tools/current_runtime/rankn_detach3232_r128_v2'
 bind(package/'build.py',BUILDER);bind(package/'process.py',SUPERVISOR)
 lock=json.loads(bind(package/'inputs-lock.json',LOCK));need(len(lock['files'])==18 and lock['schema']=='heptatorch.rankn-detach-builder.complete-input-lock.r128.v1','complete18 new producer and original builder inputs')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact source input');bind(REPO/rel,w)
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/source-admission.json',p['source_admission']))
 need(a['status']=='PASS_COMPLETE_SOURCE_INVERSE' and a['source']==SOURCE and a['functions']==3232 and a['parent']==dict(bytes=10640117,sha256='629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39') and a['whole_parent_inverse'] is True,'whole original joint source gate')
 for name,w in a['inputs'].items():bind(name,w)
 need(a['changed_functions']==['command_argument','detach','int64mm2962_publish'] and len(a['added_functions'])==5 and a['unchanged_parent_functions']==3224,'complete bounded detach delta')
 part=json.loads(bind(paired/'source/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3232 and part['units_planned']==62,'exact complete62 partition')
 bind(paired/'source/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==62 and len(record['products'])==193,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3232 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==62 and len(b['processes'])==63 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual62-unit cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'all62 complete successful compile units')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0,'all63 actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  need(actual==record['products'],'all and only193 complete cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all193 products and modes identical')
 need([x['stage'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['stage'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL193_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=62,products=193,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=193,units_per_build=62,inputs=ledger,comparison=comparison,cold_builds_repeated=False)
