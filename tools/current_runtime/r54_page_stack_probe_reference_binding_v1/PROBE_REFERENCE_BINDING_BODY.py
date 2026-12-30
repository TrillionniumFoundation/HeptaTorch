"""Read-only binding of actual probe references to the five native requests.

The exact production runner's reference validator, physical reads and immutable
installation validator are invoked. No worker, comparator or native process is
launched, and no output is written by derive().
"""
import ast,copy,hashlib,json
from pathlib import Path

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise ValueError(message)
def check_request(q):
 need(type(q)is dict and set(q)=={'schema','controls','references','output'},'closed exact two-reference binding request')
 need(q['schema']=='r54.page-stack.probe-reference-binding.v1'and q['controls']==FIXED['controls'],'whole exact actual probe controls')
 need(q['output']==FIXED['output'],'one fresh exact binding output')
 need(type(q['references'])is dict and set(q['references'])=={'copy112-torch','fixed208-torch'},'both complete original reference roles')
 for role,row in q['references'].items():
  need(type(row)is dict and set(row)=={'path','bytes','sha256'},'genuine reference remains unbound: '+role)
  need(row['path']==FIXED['bindings']['roles'][role]['output']+'/REPORT.json','exact original actual producer location: '+role)
  need(type(row['bytes'])is int and 0<row['bytes']<=16<<20 and type(row['sha256'])is str and len(row['sha256'])==64
   and set(row['sha256'])<=set('0123456789abcdef'),'complete bounded actual reference identity: '+role)
 return True

def whole_inverse(before,after,label):
 return dict(schema='r54.page-stack.probe-ready-data-inverse.v1',label=label,
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  steps=[dict(offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())])

def derive(read,q):
 check_request(q);outer_reads={}
 def whole(row):
  need(type(row)is dict and set(row)=={'path','bytes','sha256'},'complete exact factory input row')
  raw=read(row);need(type(raw)is bytes and pin(raw)=={k:row[k]for k in('bytes','sha256')},'whole factory input: '+row['path'])
  need(row['path']not in outer_reads or outer_reads[row['path']]==row,'one physical byte identity per input')
  outer_reads[row['path']]=dict(row);return raw
 manifest_raw=whole(q['controls']);manifest=json.loads(manifest_raw)
 need(manifest_raw==encode(manifest)and manifest==FIXED['manifest'],'entire frozen manifest and closed39 payload')
 root=Path(FIXED['bindings']['root']);payload=root/'payload'
 runner=whole(dict(path=str(payload/'RUN_PROBE.py'),**manifest['files']['RUN_PROBE.py']))
 need(pin(runner)==FIXED['runner'],'complete frozen production runner')
 marker=b'q=json.load(sys.stdin);manifest_raw='
 need(runner.count(marker)==1,'one production execution boundary')
 prefix=runner[:runner.index(marker)]
 parsed=ast.parse(prefix)
 need(all(isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.FunctionDef))for n in parsed.body),'production prefix has only imports, declarations and fixed data')
 ns={'__file__':str(payload/'RUN_PROBE.py'),'__name__':'bound_original_probe_reference_only'}
 exec(compile(prefix,str(payload/'RUN_PROBE.py'),'exec'),ns)
 need(ns['K']==FIXED['bindings']and ns['CHILD_ENV']=={'PATH':'','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'},'every original runner constant unchanged')
 prefix_globals=dict(ns)
 original_read=ns['read']
 def observed_read(path,expected=None):
  raw=original_read(path,expected)
  need(whole(dict(path=str(Path(path)),**pin(raw)))==raw,'same complete physical and outer read bytes')
  return raw
 ns['read']=observed_read
 ns['tree'](payload,manifest['files'])
 proofs={}
 for reference_role in('copy112-torch','fixed208-torch'):
  native_role=reference_role.removesuffix('-torch')+'-current'
  template_row=FIXED['native_requests'][native_role]
  template_raw=whole(template_row);template=json.loads(template_raw)
  need(template==FIXED['requests'][native_role]and template['ready']is False and template['reference']is None,'whole original unbound native request')
  current=copy.deepcopy(template);current['ready']=True;current['reference']=q['references'][reference_role]
  ns['q']=current;role=ns['exact_request'](current,manifest)
  # The actual production validator checks all physical identities, every
  # recorded input/output, actual argv/executable/CPU and the full installation.
  record,actual,installation=ns['validate_reference'](payload,q['references'][reference_role],role)
  proofs[reference_role]=dict(report=q['references'][reference_role],record=record,
   complete_actual_report=record['actual'],complete_original_installation=installation,
   cases=len(actual['cases']),actual_argv_and_environment_verified=True,
   complete_original_reference_validator_executed=True)
 outputs={};inverses={}
 for role in FIXED['native_roles']:
  rraw=whole(FIXED['native_requests'][role]);lraw=whole(FIXED['native_launches'][role]);rq=json.loads(rraw);launch=json.loads(lraw)
  need(rq==FIXED['requests'][role]and launch==FIXED['launches'][role],'entire previously frozen request and launch')
  need(rq['ready']is False and rq['reference']is None and launch['stdin']==rraw.decode(),'explicit unbound native endpoint')
  reference_role=FIXED['bindings']['roles'][role]['reference_role']
  ready=copy.deepcopy(rq);ready['ready']=True;ready['reference']=q['references'][reference_role]
  ready_raw=encode(ready);new_launch=copy.deepcopy(launch);new_launch['stdin']=ready_raw.decode()
  need({k:v for k,v in new_launch.items()if k!='stdin'}=={k:v for k,v in launch.items()if k!='stdin'},'all actual entry, role, output and resources unchanged')
  need({k:v for k,v in ready.items()if k not in('ready','reference')}=={k:v for k,v in rq.items()if k not in('ready','reference')},'only two ready data fields change')
  ns['q']=ready;ns['exact_request'](ready,manifest)
  outputs[role+'.REQUEST.ready.json']=ready_raw
  outputs[role+'.LAUNCH.ready.json']=encode(new_launch)
  inverses['requests/'+role]=whole_inverse(rraw,ready_raw,'exact actual reference binding only')
  inverses['launches/'+role]=whole_inverse(lraw,encode(new_launch),'stdin data only; full original resource profile retained')
 ns['finish_watch']()
 need(all(ns[name]is value for name,value in prefix_globals.items()if name!='read'),'every executed prefix global identity except the explicit read wrapper retained')
 for row in list(outer_reads.values()):whole(row)
 outputs['COMPLETE_REFERENCE_BINDING.json']=encode(dict(schema='r54.page-stack.probe-reference-binding.actual.v1',
  status='PASS_COMPLETE_ORIGINAL_REFERENCE_READBACK_ONLY',controls=q['controls'],references=proofs,
  physical_inputs=ns['watch'],all_outer_inputs=outer_reads,full_production_runner=FIXED['runner'],
  full_original_validate_reference_used=True,no_worker_or_comparator_or_native_invoked=True,
  all_executed_prefix_global_identities_except_read_preserved=True,
  original330_30_10_and_new420_4GiB_nice19_unchanged=True,qualification=None))
 outputs['READY_WHOLE_INVERSES.json']=encode(inverses)
 outputs['HANDOFF.json']=encode(dict(schema='r54.page-stack.probe-ready-handoff.v1',
  status='READY_FOR_FIVE_INDEPENDENT_NATIVE_PROBES',native_roles=FIXED['native_roles'],
  files={name:pin(raw)for name,raw in outputs.items()},all_native_qualification=None))
 return outputs
