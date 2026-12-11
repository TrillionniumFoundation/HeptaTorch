#!/usr/bin/env python3
"""Source-only controls for actual1173 resource binding; never execute a native."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,sys,traceback
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
P=B/'HeptaTorch/tools/current_runtime/original35_activation1173_resources_templates'
O=B/'original35-1173-resource-binder-controls-v1'
CONTRACT='298919ef06c3fdcedece6cd847497539f47742bc67aeb4113c0257297b3bd33e'
BINDER='72e1505dde3727f94fcacf449dcc6f1896d4c1753f8d3607ad3e73a283a8b472'
O.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def refuse(label,call):
 try:call()
 except (ValueError,KeyError,TypeError,SyntaxError):checks.append(label);return
 raise AssertionError('control was accepted: '+label)
checks=[]
try:
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 raw=(P/'bind.py').read_bytes();assert sha(raw)==BINDER
 sp=importlib.util.spec_from_file_location('resource1173_binding_controls',P/'bind.py')
 m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;exec(compile(raw,str(P/'bind.py'),'exec',dont_inherit=True,optimize=0),m.__dict__)
 marker,contract,contract_raw,inputs=m.source_contract(CONTRACT)
 assert len(inputs)==16 and marker.IMAGE=='__ACTUAL1173_IMAGE_REQUIRED__'
 for name,data in inputs.items():
  if name.endswith('.py'):ast.parse(data,filename=name)
 assert sha(inputs['binder-parent.py'])=='11d752ddcdb92e1729169e494608fd689072f313acf069741bb551fd51375176'
 refuse('wrong external complete contract pin',lambda:m.source_contract('0'*64))
 # These records exercise predicates only. They are not a native terminal or
 # a physical prepared baseline and are never supplied to the binder main.
 terminal=dict(job_id=m.COLD_JOB,state='succeeded',exit_code=0,audit_recorded=True,
  output_complete=True,output_durable=True,terminal_publication_confirmed=True,
  timed_out=False,cancelled=False,automatic_retry=False,
  log_bytes={x:dict(seen=0,stored=0) for x in ('stdout','stderr')},
  log_synced=dict(stdout=True,stderr=True),log_truncated=dict(stdout=False,stderr=False),
  log_errors=dict(stdout=None,stderr=None))
 assert m.require_terminal(terminal)==terminal
 for field,bad in [('job_id','unrelated'),('state','running'),('exit_code',1),('exit_code',False),
  ('audit_recorded',False),('output_complete',False),('output_durable',False),('terminal_publication_confirmed',False),
  ('timed_out',True),('cancelled',True),('automatic_retry',True)]:
  x=copy.deepcopy(terminal);x[field]=bad
  refuse('terminal '+field+'='+repr(bad),lambda x=x:m.require_terminal(x))
 for channel in ('stdout','stderr'):
  for field,bad in [('log_synced',False),('log_truncated',True),('log_errors','missing')]:
   x=copy.deepcopy(terminal);x[field][channel]=bad
   refuse('terminal '+channel+' '+field,lambda x=x:m.require_terminal(x))
  for field,bad in [('seen',1),('stored',1),('seen',False)]:
   x=copy.deepcopy(terminal);x['log_bytes'][channel][field]=bad
   refuse('terminal '+channel+' '+field+'='+repr(bad),lambda x=x:m.require_terminal(x))
 x=copy.deepcopy(terminal);x['log_bytes']['stderr']=dict(seen=1,stored=1)
 refuse('nonempty actual cold stderr',lambda:m.require_terminal(x))
 native='a'*64
 baseline=dict(status='PREPARED_ALL206_SOURCE_INVERSES_ONLY',source_sha256=m.SOURCE,native_sha256=native,
  functions=1173,units=24,original_files=206,whole_file_inverse_files=206,original_groups=35,original_cases=16365,
  additional_f64_cases=1124,additional_f64_sessions=1175,native_execution_performed=False,
  reference_execution_performed=False,numerical_qualification_transferred=False,physical_profile_replayed=True)
 m.require_preparation(baseline,native,m.SOURCE)
 for field,bad in [('status','PASS'),('source_sha256','b'*64),('native_sha256','b'*64),('functions',1154),('units',21),
  ('original_files',205),('whole_file_inverse_files',205),('original_groups',34),('original_cases',16364),
  ('additional_f64_cases',1123),('additional_f64_sessions',1174),('native_execution_performed',True),
  ('reference_execution_performed',True),('numerical_qualification_transferred',True),('physical_profile_replayed',False)]:
  x=copy.deepcopy(baseline);x[field]=bad
  refuse('baseline '+field,lambda x=x:m.require_preparation(x,native,m.SOURCE))
 for bad in ['', 'g'*64,'A'*64,'a'*63,'a'*65,None,42,b'a'*64]:
  refuse('external digest '+repr(bad),lambda bad=bad:m.digest(bad))
 rendered,proof=m.exact_binding(inputs['marker_proof1173.template.py'],'__ACTUAL1173_IMAGE_REQUIRED__',native)
 assert rendered.replace(native.encode(),b'__ACTUAL1173_IMAGE_REQUIRED__',1)==inputs['marker_proof1173.template.py'] and proof['whole_file_inverse_exact']
 refuse('missing identity placeholder',lambda:m.exact_binding(b'v=1\n','missing',native))
 refuse('duplicate identity placeholder',lambda:m.exact_binding(b"v='missing';w='missing'\n",'missing',native))
 refuse('identity already present',lambda:m.exact_binding(("v='missing';w='"+native+"'\n").encode(),'missing',native))
 refuse('short actual identity',lambda:m.exact_binding(b"v='missing'\n",'missing','a'*63))
 refuse('incorrect physical input digest',lambda:m.read(P/'bind.py','0'*64))
 assert not any(k=='torch' or k.startswith('torch.') for k in sys.modules)
 for name,data in inputs.items():assert (P/name).read_bytes()==data
 assert (P/'template-contract.json').read_bytes()==contract_raw
 result=dict(status='PASS_RESOURCE_BINDER_COMPLETE_SOURCE_INVERSES_AND_REFUSALS_ONLY',
  template_contract_sha256=CONTRACT,binder_sha256=BINDER,complete_owned_inputs=16,
  whole_binder_parent_inverse=True,whole_original_resource_template_inverses=2,
  refusal_count=len(checks),refusals=checks,all_inputs_unchanged=True,
  synthetic_terminal_and_baseline_predicates_only=True,actual_cold_terminal_admitted=False,
  actual_native_image_bound=False,actual206_baseline_bound=False,prepared_baseline_modified=False,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(O/'complete-inputs.json',{name:dict(bytes=len(data),sha256=sha(data)) for name,data in inputs.items()})
 save(O/'report.json',result);print(json.dumps({k:v for k,v in result.items() if k!='refusals'},sort_keys=True),flush=True)
except BaseException:
 save(O/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),source_only=True,native_executed=False))
 raise
