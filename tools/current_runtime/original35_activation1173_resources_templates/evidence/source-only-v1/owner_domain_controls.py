#!/usr/bin/env python3
"""Check all original resource predicates and new full-Owner source obligations."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys,traceback
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch';T=R/'tools/current_runtime'
P=T/'original35_activation1173_resources_templates';O=B/'original35-1173-resource-template-controls-v1'
O.mkdir(exist_ok=False);inputs={}
def sha(b):return hashlib.sha256(b).hexdigest()
def bind(p,h=None):
 p=Path(p);b=p.read_bytes();v=dict(bytes=len(b),sha256=sha(b),mode=p.stat().st_mode&511)
 assert h is None or sha(b)==h,(str(p),sha(b),h)
 assert str(p) not in inputs or inputs[str(p)]==v
 inputs[str(p)]=v;return b
def load(p,h,name):
 b=bind(p,h);sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(b,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
try:
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)
 marker=load(P/'marker_proof1173.template.py','97af3fdd9112d222096dee5623026da3a7b7198afd5304ded773d8bf73344bc7','resource1173_marker_template')
 assert marker.IMAGE=='__ACTUAL1173_IMAGE_REQUIRED__'
 old=load(P/'source_controls.py','02d3b90896971327d748a6112d4ea96073a7f46ba0f965240a6f2be3e89aa21c','resource1173_original10_controls')
 extra=load(P/'marker_controls.py','ac86dbf8c9594409626aee42c6918664f0a6cc20d0c8127ebce9bcaef177ad20','resource1173_extra52_controls')
 physical=load(P/'physical_controls.py','cdf54451f09063ca3b89e0d5905153962c1c5ce2205f638c098c46d12f0547b1','resource1173_physical32_controls')
 source=bind(B/'integrated-activation1173/source-only-v1/sealed/aggregate.hepta',marker.SOURCE)
 canonical=bind(T/'source/runtime.hepta',marker.CANONICAL)
 actual,historical=marker.functions(source),marker.functions(canonical)
 proof=marker.verify_source(actual,historical);save(O/'marker-source-proof.json',proof)
 a=old.run(marker,actual[marker.ALIAS],historical[marker.ALIAS]);assert len(a['controls'])==10;save(O/'original10-controls.json',a)
 e=extra.run(marker,actual,historical);assert e['refusal_count']==52;save(O/'additional52-controls.json',e)
 original_owner=bind(P/'original-owner-state.py','e6459b9545b416a95a42b894094754d617c9b6abf5c20c4e4693fc2351674fb1')
 f=physical.run(marker,original_owner);assert f['refusal_count']==32;save(O/'complete-owner32-controls.json',f)
 inverse=json.loads(bind(P/'resource-template-derivations.json'))
 for name,row in inverse.items():
  changed=bind(P/name,row['after_sha256']);original=bind(P/row['original'],row['before_sha256'])
  ast.parse(changed);text=changed.decode()
  for ed in reversed(row['edits']):
   assert text.count(ed['after'])==ed['count'];text=text.replace(ed['after'],ed['before'],ed['count'])
  assert text.encode()==original
 assert set(inverse)=={'patch_adapter1173.template.py','prepare_resources1173.template.py'}
 assert sha(bind(P/'patch_adapter1173.template.py'))=='2354d425d1ea004e5e62a605c26efadecdfae1bec990f406a2419ac7b07e9de8'
 assert sha(bind(P/'prepare_resources1173.template.py'))=='f6457bc209b03d5bb9e8b93ffbbbd049e6628a226fecb63c44ebff010fcb789d'
 assert bind(P/'marker_proof1173.template.py')[:16074]==bind(B/'continuation-inputs/original35-marker-domain1173-v2.py','93d450d545deb5b44cacbb2ca2cb4ad275bd8b64c2055d7ab1b6c82b9432c2f9')
 result=dict(status='PASS_SOURCE_ONLY_94_ORIGINAL_AND_COMPLETE_OWNER_REFUSALS',source_sha256=marker.SOURCE,functions=1173,units=24,
  original_refusals=10,additional_domain_refusals=52,full_owner_and_actual_request_refusals=32,
  all_previous_source_domain_bytes_unchanged=True,complete_template_file_inverses=2,
  native_executed=False,Torch_executed=False,actual_native_image_bound=False,actual206_baseline_bound=False,
  original_resource_budgets_or_numeric_predicates_modified=False,synthetic_inputs_grant_no_runtime_PASS=True,
  full_pytorch_rewrite_complete=False)
 for p,row in list(inputs.items()):bind(p,row['sha256'])
 save(O/'complete-inputs.json',inputs);save(O/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(O/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),native_executed=False,Torch_executed=False,automatic_retry=False));raise
