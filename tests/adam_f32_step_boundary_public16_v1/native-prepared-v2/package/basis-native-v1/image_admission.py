#!/usr/bin/env python3
"""Bind the complete scalar67 source, derivation, original tools and both cold images."""
import hashlib,importlib.util,json,stat
from pathlib import Path
SOURCE=dict(bytes=12532492,sha256='bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406')
NATIVE=dict(bytes=13320192,sha256='0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd')
PAIR=dict(bytes=14926,sha256='b472a557290e52bf5c369169c7acee7ad9c56afeda5e27ecea96861eae218676')
PARENT=dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def admit(root,read):
 root=Path(root);B=root/'native-v2/build';source=read(root/'source-v3/aggregate.hepta',SOURCE)
 composer=root/'compose-v3.py';read(composer,dict(bytes=15140,sha256='eb7e5fea8752d7d1efcc498460f750816f04e89b7865a93f458fc97d977f3914'))
 spec=importlib.util.spec_from_file_location('f32step_complete_scalar67_composer',composer);C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 parent=read(Path('/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta'),PARENT)
 candidate,old,new,inverses=C.build(parent.decode());assert candidate.encode()==source and len(old)==3811 and len(new)==14
 proof=json.loads(read(root/'source-v3/source-proof.json',dict(bytes=625827,sha256='d44d74df9ac32b948a3d38bdc50258f4105a61272856b6e3acd5f3deba2cc246')))
 assert proof['source']==SOURCE and proof['parent']==PARENT and proof['functions']==3825 and proof['entire_parent_reverse_equal'] and proof['whole_inverse']==inverses
 assert proof['complete_parent_function_index']==[dict(name=n,**pin(b.encode()))for n,b in old.items()]
 assert proof['complete_new_function_index']==[dict(name=n,**pin(b.encode()))for n,b in new.items()]
 assert json.loads(read(root/'source-v3/function-inverses.json',dict(bytes=10180,sha256='d481d9236c64bacbc4e7f4dc063f91b07bf84954cd1badc5c1b7cd8e4415e957')))==inverses
 pair=json.loads(read(B/'paired.json',PAIR));assert pair['source']==SOURCE and pair['native']==NATIVE and pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'
 assert pair['all_inputs_unchanged']and pair['all_products_whole_bytes_and_modes_identical']and pair['products_count']==len(pair['products'])==66 and pair['original_native_image_limit_bytes']==16777216 and pair['original_phase_timeout_seconds']==1200
 for path,want in pair['inputs'].items():read(Path(path),want)
 projected=read(B/'reachable/aggregate.hepta',pair['projected_source']);definitions=C.functions(projected.decode());current=C.functions(source.decode())
 assert all(current[n]==body for n,body in definitions.items())
 expected_limits=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
 processes=0
 for side,receipt in zip(('native-first','native-second'),pair['build_reports'],strict=True):
  assert receipt['path']==side+'/build.json';D=B/side;report=json.loads(read(B/receipt['path'],{k:receipt[k]for k in('bytes','sha256')}))
  assert report['status']=='PASS_NATIVE_BUILD_ONLY'and report['all_inputs_unchanged']and not report['objects_reused']and report['link_exit']==0
  assert report['native_sha256']==NATIVE['sha256']and report['native_bytes']==NATIVE['bytes']and report['source_sha256']==pair['projected_source']['sha256']
  assert report['limits']==expected_limits and report['units_planned']==len(report['units'])==31 and len(report['processes'])==32
  for path,want in report['inputs'].items():read(Path(path),want)
  for proc in report['processes']:
   assert proc['started']and proc['exit_code']==0 and proc['stdout_EOF']and proc['stderr_EOF']and proc['stderr_bytes']==0
   ins,outs,errs=('link.request.bin','heptatorch','link.stderr')if proc['name']=='link'else tuple(proc['name']+s for s in('.hepta','.o','.stderr'))
   for name,prefix in((ins,'input'),(outs,'stdout'),(errs,'stderr')):read(D/name,dict(bytes=proc[prefix+'_bytes'],sha256=proc[prefix+'_sha256']))
   processes+=1
  for row in pair['products']:
   path=D/row['path'];read(path,{k:row[k]for k in('bytes','sha256')});assert stat.S_IMODE(path.stat().st_mode)==row['mode']
 phases=json.loads(read(B/'phases-through-native-second.json'));assert [p['name']for p in phases]==['project','partition','native-first','native-second']
 for p in phases:
  assert p['returncode']==0 and p['both_eof']and p['timeout_seconds']==1200 and 0<=p['seconds']<=1200
  for channel in('stdout','stderr'):read(B/(p['name']+'-control')/(channel+'.bin'),p[channel])
 return dict(status='PASS_COMPLETE_SCALAR67_SOURCE_AND_COLD_IMAGE_ADMISSION',source=SOURCE,native=NATIVE,parent=PARENT,pair=PAIR,functions=3825,original_functions_preserved_or_aliased=3811,new_functions=14,paired_products=66,units=31,compiler_linker_processes=processes,complete_composition_reproduced=True,complete_product_bytes_and_modes_rechecked=True,original_limits_unchanged=True,native_executed=False,Torch_executed=False,original35_qualified=False)
