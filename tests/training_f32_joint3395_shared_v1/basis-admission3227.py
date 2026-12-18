#!/usr/bin/env python3
"""Read-only admission of the exact already-completed combined3227 cold pair."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=10640117,sha256='629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39')
NATIVE=dict(bytes=12066816,sha256='2e27ad3afc9b72c7b845a9147ad743f310051fcd31ceee3367bc4cfbb0790636')
PAIR=dict(bytes=88309,sha256='8e569ce8e8ba59a52d8daaf8cc948f19c48a6b027ffc400c4dbc0e8cd35b37ce')
BUILDS={'native-first':dict(bytes=96349,sha256='d7231eb65e83440816061e9a467c7cd03b7113a57b1aecccc28805a8ef2dacab'),'native-second':dict(bytes=96356,sha256='46fee5b2fb30b26904a65fbe9979ca2fdbcd6913efd6d708f89c1fc7ceb3ee8a')}
LOCK=dict(bytes=118790,sha256='6173c3564e8e30ab40b4232db4af13ddcfcbc37e06223d892b7a9998d87824ff')
BUILDER=dict(bytes=8524,sha256='8a3f23bfaba1d59fb13a4e43ebe06be3bd57d9036ea4aa3814e9243b8f9abb0e')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-root-shared-profiles-r126-v1/repository')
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
 need(p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and p['functions']==3227 and p['math_profile']=='avx2_ha' and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['native_application_executed'] is False and p['Torch_executed'] is False and p['numerical_qualification_transferred'] is False,'exact new combined3227 cold pair')
 package=REPO/'tools/current_runtime/unified_profiles_r126_v1'
 bind(package/'build.py',BUILDER);bind(package/'process.py',SUPERVISOR)
 lock=json.loads(bind(package/'inputs-lock.json',LOCK));need(len(lock['files'])==633 and lock['original614_preserved'] is True,'complete633 source lock')
 for name,w in lock['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained exact source input');bind(REPO/rel,w)
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/source-admission.json',p['source_admission']))
 need(a['status']=='PASS_COMPLETE_JOINT_SOURCE' and a['source']==SOURCE and a['functions']==3227 and a['math_profile']=='avx2_ha' and a['whole_parent_inverse'] is True,'whole original joint source gate')
 part=json.loads(bind(paired/'source/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3227 and part['units_planned']==62,'exact complete62 partition')
 bind(paired/'source/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==62 and len(record['products'])==193,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3227 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==62 and len(b['processes'])==63 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual62-unit cold build')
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
