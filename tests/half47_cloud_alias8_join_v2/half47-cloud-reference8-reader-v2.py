"""Read all new physical alias4/view4 evidence and recheck complete custody.

No process or Torch import. Original Tensor/numerical/lifetime observations
remain the actual fixed-Torch child results; installed bytes are checked again.
"""
import hashlib,importlib.util,json,stat,struct
from pathlib import Path
ROOT=Path('/home/agent/heptatorch-build-integration-r3-recovery')
ACTUAL=ROOT/'half47-cloud-reference8-actual-v1'
PRODUCER=ROOT/'half47-cloud-reference8-source-v1'
REPOSITORY=ROOT/'fixed-reference-repository-v1'
CUSTODY=ROOT/'fixed-reference-environment-v1/custody.py'
PREFIX=Path('/home/agent/heptatorch-fixed-torch215-cloud-v1/private')
CONTROLLER_SHA='9a37d6b89b7c8cbf9e7b2a34579772e5d98dc7cc4293f14429e2ad4a9471f046'
PINS={'alias4':dict(bytes=55228,sha256='9b4240552c3139d39a470b952f0e19ee661c0dbca467d3b66a9dbb28b001cc83'),
      'view4':dict(bytes=71927,sha256='d301312229384c4987e65b5cdd806bb11de109e95f2985986871935dac85952a')}
PRIVATE_SHA='210f1e58a569665174d14d66e93f9a08026d7d91cca868e127f9f5698b61559f'
PYTHON_SHA='e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def require(value,message):
 if not value:raise AssertionError(message)
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def complete(receipt):
 return (receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
   and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out')
   and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors']
   and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'])
def read_all(pins,inputs):
 require(pins==PINS,'exact complete new actual alias4/view4 report pins')
 inputs.bind(Path(__file__).resolve())
 paths=sorted(ACTUAL.rglob('*'));require(all(not p.is_symlink() for p in paths),'only original actual physical files')
 raw={p.relative_to(ACTUAL).as_posix():inputs.bind(p) for p in paths if p.is_file()}
 require(sha(raw['report.json'])==CONTROLLER_SHA,'whole actual new reference controller')
 controller=json.loads(raw['report.json'])
 require(controller['status']=='PASS_ACTUAL_ALIAS4_VIEW4_AND_COMPLETE_NEW17467_CUSTODY' and controller['cases']==8
  and controller['repository']==str(REPOSITORY) and controller['prefix']==str(PREFIX)
  and controller['source']==str(PRODUCER) and controller['Torch_executed'] is True
  and controller['native_executed'] is False and controller['new_physical_reference_environment'] is True
  and controller['original_desktop_prefix_or_PID_claimed'] is False
  and controller['complete_original17467_and_official12567_unchanged'] is True,
  'actual new physical reference environment and complete original source identity')
 require(raw['private-before.json']==raw['private-after.json'] and sha(raw['private-before.json'])==PRIVATE_SHA,
         'entire original before/after17467+12567 actual custody bytes')
 require(json.loads(raw['sources-before.json'])==json.loads(raw['sources-after.json'])==controller['sources_before']==controller['sources_after'],
         'entire actual producer source inventory')
 for name,pin in controller['sources_before'].items():
  body=inputs.bind(name,pin['sha256'],pin['bytes'],pin['mode'])
  require(pin['path']==name and identity(body)=={k:pin[k] for k in ('bytes','sha256')},'all complete real producer source bytes and original modes')
 spec=importlib.util.spec_from_file_location('new_reference_complete_private_custody',CUSTODY)
 custody=importlib.util.module_from_spec(spec);spec.loader.exec_module(custody)
 current=custody.verify()
 require(current==json.loads(raw['private-before.json']),'every complete original installed/wheel/source byte remains equal now')
 for name,pin in current['whole_private_installation'].items():inputs.bind_stream(PREFIX/name,pin['sha256'],pin['bytes'],pin['mode'])
 # Keep the independent restoration proofs and original source inputs in the
 # caller's immutable input set as well as inside the complete custody proof.
 for name,digest in [('complete-private17467-manifest.json',custody.MANIFEST_SHA),
                     ('official-wheel12567-members.json',custody.WHEEL_MEMBERS_SHA),
                     ('restore-report.json',custody.RESTORE_SHA),('complete-source-inputs.json',custody.SOURCE_INPUTS_SHA)]:
  inputs.bind(custody.ROOT/name,digest)
 for name,pin in json.loads(inputs.bind(custody.ROOT/'complete-source-inputs.json',custody.SOURCE_INPUTS_SHA)).items():
  inputs.bind_stream(name,pin['sha256'],pin['bytes'],pin['mode'])
 result={}
 for kind in ('alias4','view4'):
  root=ACTUAL/kind;group=controller['groups'][kind]
  require(json.loads(raw[kind+'/report.json'])==group and group['status']=='PASS_FOUR_ACTUAL_FIXED_TORCH_REFERENCES_AT_NEW_PHYSICAL_PREFIX'
      and group['cases']==4,'whole original per-group controller result')
  rraw=raw[kind+'/reference/report.json'];require(identity(rraw)==pins[kind],'whole actual fixed reference report')
  report=json.loads(rraw);receipt=json.loads(raw[kind+'/process/process.json'])
  command=[str(PREFIX/'bin/python3.12'),'-B',str(PRODUCER/(kind+'.py')),'--output',str(root/'reference')]
  require(receipt==group['process']==json.loads(raw[kind+'/process/runner.json']) and complete(receipt)
      and receipt['argv']==command and json.loads(raw[kind+'/process/request-intent.json'])==dict(argv=command,cwd=str(REPOSITORY)),
      'actual child command, cwd, full authoritative terminal and both EOF')
  for channel in ('stdout','stderr'):
   require(identity(raw[kind+'/process/runner.'+channel])==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
           'all actual original reference process stream bytes')
  expected_status=('OBSERVED_FOUR_ORIGINAL_HALF47_ALIAS_INPUTS_AND_ACTUAL_LIFECYCLES' if kind=='alias4' else
                   'OBSERVED_FOUR_ORIGINAL_HALF47_VIEW_INPUTS_AND_ACTUAL_BASE_LIFECYCLES')
  require(report['status']==expected_status and report['observed_cases']==4 and report['Torch_executed'] is True
    and report['native_executed'] is False and report['expected_values_computed_on_host'] is False
    and report['inputs_unchanged'] is True and report['rng_unchanged'] is True and not report['failures'] and not report.get('error')
    and report['cpu_capability']=='AVX2' and report['requested_cpu_capability']=='avx2' and report['torch_threads']==1,
    'all original actual reference acceptance and deterministic CPU scope')
  actual=report['actual_process']
  require(actual['argv']==command and actual['pid']==receipt['pid'] and actual['cwd']==str(REPOSITORY)
    and actual['python']['path']==command[0] and actual['python']['sha256']==PYTHON_SHA
    and actual['flags']==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),'new real physical Python and actual unmodified flags')
  oracle=report['oracle_provenance'];require(oracle['status']=='PASS' and len(oracle['checks'])==11
    and all(value is True for value in oracle['checks'].values()) and oracle['lock_sha256']=='ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944',
    'all eleven unchanged original fixed-wheel predicates')
  for name,pin in report['inputs'].items():inputs.bind(name,pin['sha256'],pin['bytes'],pin['mode'])
  def blob(pin,kind=kind):
   require(pin['path']=='blobs/'+pin['sha256']+'.bin','canonical whole original actual blob')
   value=raw[kind+'/reference/'+pin['path']]
   require(identity(value)=={k:pin[k] for k in ('bytes','sha256')},'every actual original Torch blob byte')
   return value
  def visit(value):
   if isinstance(value,dict):
    if set(value)=={'bytes','sha256','path'} and value['path'].startswith('blobs/'):blob(value)
    else:
     for v in value.values():visit(v)
   elif isinstance(value,list):
    for v in value:visit(v)
  require(len(report['cases'])==len(report['rows'])==4 and sha(encoded(report['cases']))==report['case_sha256'],'all actual original cases in order')
  labels=[]
  for index,row in enumerate(report['rows']):
   require(row['index']==index and row['spec']==report['cases'][index]
    and json.loads(raw[kind+'/reference/case-%03d.json'%index])==row
    and row['accepted'] is True and row['all_tensor_python_objects_released'] is True
    and row['rng_unchanged'] is True and row['input_unchanged_after_alias'] is True,'whole standalone actual numerical and lifetime row')
   item=row['spec'];require(item['dtype'] in (5,6) and item['shape']==[2] and item['strides']==[1] and item['offset']==0
      and blob(row['input']['logical'])==blob(row['input']['storage'])==struct.pack('<2H',*item['words']),
      'all exact original literal input bits and complete four-byte Storage')
   require([m['label'] for m in row['marks']]==['after-alias','after-alias-write','after-source-write','after-source-release']
      and row['marks'][0]['source']==row['input'] and row['marks'][0]['result']==row['result'],
      'all four actual ordered lifetime endpoints')
   require(row['relation']['same_Tensor'] is False and row['relation']['same_Storage'] is True
      and row['relation']['source_base_absent'] is True and row['relation']['result_base_absent'] is (kind=='alias4')
      and row['marks'][3]['source'] is None and row['marks'][3]['result_python_object_alive'] is True
      and row['marks'][3]['source_python_object_alive'] is (kind=='view4'),'actual observed alias/base lifetime semantics')
   if kind=='view4':
    require(item['operation']=='as_strided' and item['opcode']==111 and row['relation']['result_base_is_source'] is True
      and row['marks'][3]['base']==row['marks'][2]['source'],'exact actual retained base after source release')
   else:require(item['opcode'] in (19,55),'only exact original alias4 opcodes')
   visit(row);labels.append(item['label'])
  visit(report['rng']);require(len(labels)==len(set(labels))==4,'all four distinct original slots')
  result[kind]=dict(report=report,rows={r['spec']['label']:r for r in report['rows']},blob=blob,
    proof=dict(kind=kind,root=str(root),report=pins[kind],process_pid=receipt['pid'],new_physical_prefix=str(PREFIX),
     complete_private17467_and_official12567_currently_rechecked=True,actual_new_reference_source_inverse=str(PRODUCER/'reference-source-inverse.json'),
     native_executed=False,Torch_executed=False,processes_started=0,all_reference_files_read_in_full=True))
 return result
