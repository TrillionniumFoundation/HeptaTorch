#!/usr/bin/env python3
"""Read-only admission of the complete joint3294 cold pair with all source and product bytes."""
import hashlib,json,stat
from pathlib import Path
SOURCE=dict(bytes=10815705,sha256='3b2556395ae1c4d8c032ad79805ade8920a5815e5d909fe5eac31af8444805a3')
NATIVE=dict(bytes=12238848,sha256='a7ed4f19fc6de47c29b01635f1d54ee5e27248c4a2f681be0798f94520dbe584')
PAIR=dict(bytes=86365,sha256='8f5f7bee0b81d3ae792b70016db596e35e1d109c7d5efc886cf32831382ad043')
# Both whole build-report pins are read from the SHA-bound complete PAIR below.
LOCK=dict(bytes=3897,sha256='a53398371cb18d766125c222b16ccc87f8bce6d2c5fabe087b1cf3247e37ae0c')
BUILDER=dict(bytes=5827,sha256='e096fff38ac0e1d7be2e1669ae3723b46639da0d5f0aea30ac33d6e55d61b8cd')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-root-integrated3294-r129-v1')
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
 need(p['schema']=='heptatorch.integrated3294.paired-cold.r129.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and p['functions']==3294 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['actual_native_application_executed'] is False and p['numerical_qualification_transferred'] is False and p['error'] is None,'exact new joint3294 cold pair')
 need(paired.resolve()==REPO,'exact joint3294 capture root')
 bind(paired/'controller.py',BUILDER)
 lock=json.loads(bind(paired/'inputs.json',LOCK));need(len(lock)==19,'complete19 actual producer builder parent toolchain inputs')
 need(sum(w==SUPERVISOR for w in lock.values())==1,'one whole original supervisor in exact input map')
 for name,w in lock.items():
  rel=Path(name);need(rel.is_absolute() and '..' not in rel.parts,'explicit complete bound source input');bind(rel,w)
 bind(paired/'request.json')
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/report.json',p['source_admission']))
 need(a['schema']=='heptatorch.integrated3294.live-scan-source.r129.v1' and a['status']=='PASS_COMPLETE_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3294 and a['parent']==dict(bytes=10815061,sha256='e1bc4dc0bb93229d324dd370de67daa4ca50f428d53f6a2ec7e5a8b27215fef1') and a['whole_parent_inverse'] is True,'whole original joint source gate')
 for name,w in a['inputs'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained joint source package input');bind(paired/'source'/rel,w)
 need(a['changed']==['ranknmmad3128_held_plain_input'] and a['added']==['ranknheldplain3232_live_selected'] and a['all_other_3292_original_functions_unchanged'] is True,'one exact callsite and one helper')
 need(a['whole_function_inverse']['complete_original_inverse'] and a['whole_function_inverse']['count']==1 and a['all_nonzero_304_use_complete_original_selected'] and a['original_counts_saved_ownership_gc_and_backward_bodies_unchanged'] and a['original_error_word_not_cleared'],'complete original scanner and all live semantics preserved')
 part=json.loads(bind(paired/'partition/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3294 and part['units_planned']==63,'exact complete63 partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==63 and len(record['products'])==196,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3294 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==63 and len(b['processes'])==64 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual63-unit cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'all63 complete successful compile units')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0,'all64 actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  need(actual==record['products'],'all and only196 complete cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all196 products and modes identical')
 need([x['phase'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['phase'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL196_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=63,products=196,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=196,units_per_build=63,inputs=ledger,comparison=comparison,cold_builds_repeated=False)
