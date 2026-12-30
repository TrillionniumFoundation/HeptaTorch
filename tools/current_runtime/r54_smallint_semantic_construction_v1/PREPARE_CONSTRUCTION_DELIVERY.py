"""Freeze and locally check the real-input preparation wrapper; never execute derive."""
import ast,copy,hashlib,io,json,tarfile,tempfile,types,zlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(name,raw):
 p=HERE/name
 with p.open('xb')as f:f.write(raw)
 assert p.read_bytes()==raw
 return dict(path=str(p),**pin(raw),computed_git_blob_sha1=git(raw))
def load(path,name):
 b=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path)
 ast.parse(b);exec(compile(b,str(path),'exec'),m.__dict__);return m,b
def main():
 C,controller=load(HERE/'RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py','_current_construction_control')
 F,factory=load(HERE/'SMALLINT_COMPLETE_SEMANTIC_UNION_FACTORY.py','_complete_fixed_factory')
 B,binder=load(HERE/'inputs/SMALLINT_PHYSICAL_SOURCE_BINDING.py','_complete_fixed_physical_binder')
 original=(HERE/'inputs/R54_C8FD_COMPLETE_SEMANTIC_UNION_FACTORY.v1.py').read_bytes()
 assert pin(factory)=={k:C.FACTORY[k]for k in('bytes','sha256')}
 assert pin(binder)=={k:C.BINDER[k]for k in('bytes','sha256')}
 assert factory[:len(original)]==original and pin(original)==F.SMALLINT_ORIGINAL_FACTORY
 assert pin((HERE/'RECOVER_COMPLETE_ORIGINAL_INPUTS.py').read_bytes())=={k:C.READER[k]for k in('bytes','sha256')}
 resource_block=b'resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)'
 assert original.count(resource_block)==controller.count(resource_block)==1
 controller_row=dict(path=C.CONTROL+'/RUN_SMALLINT_SEMANTIC_CONSTRUCTION.py',**pin(controller))
 request=dict(schema='r54.smallint.complete-semantic-construction-request.v1',ready=True,
  controller=controller_row,factory=C.FACTORY,physical_binder=C.BINDER,reader=C.READER,
  prior_index=C.PRIOR,recovery_report=C.RECOVERY,output=C.OUT,resource=C.RESOURCE)
 request_raw=enc(request);request_record=write('CONSTRUCTION_REQUEST.json',request_raw)
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',controller_row['path']],
  cwd=C.ROOT,stdin=request_raw.decode(),timeout_seconds=95,memory_max_bytes=2147483648,nice=19,
  idempotency_key='r54-smallint-complete-semantic-construction-v1')
 launch_raw=enc(launch);launch_record=write('CONSTRUCTION_LAUNCH.json',launch_raw)
 files=[dict(row=controller_row,whole_utf8=controller.decode()),
  dict(row=C.FACTORY,whole_utf8=factory.decode()),dict(row=C.BINDER,whole_utf8=binder.decode())]
 assert len(files)==3 and len({f['row']['path']for f in files})==3
 assert all(pin(f['whole_utf8'].encode())=={k:f['row'][k]for k in('bytes','sha256')}for f in files)
 assert all(Path(f['row']['path']).parent.as_posix()==C.CONTROL for f in files)
 tree=[n for n in ast.parse(controller).body if isinstance(n,ast.FunctionDef)]
 main_node=next(n for n in tree if n.name=='main')
 derive_calls=[n for n in ast.walk(main_node)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='derive_smallint']
 assert len(derive_calls)==1
 effects=[]
 def denied_effect(*a,**k):effects.append('effect');raise RuntimeError('unexpected effect before fixed request refusal')
 C.bootstrap_reader=denied_effect
 C.resource=types.SimpleNamespace(setrlimit=denied_effect,RLIMIT_CPU=1,RLIMIT_AS=2)
 C.signal=types.SimpleNamespace(alarm=denied_effect)
 cases=[]
 def reject(label,path,value,expected):
  q=copy.deepcopy(request);target=q
  for name in path[:-1]:target=target[name]
  before=copy.deepcopy(target.get(path[-1]));target[path[-1]]=value
  try:C.main(q)
  except AssertionError as e:
   assert str(e)==expected and effects==[]
   cases.append(dict(label=label,path=path,before=before,after=value,error=dict(type=type(e).__name__,text=str(e)),before_reader_and_resource_effects=True))
  else:raise AssertionError('mutation accepted: '+label)
 shape='complete exact construction request';ready='genuine fixed recovery request';fixed='fixed original resources and every endpoint';running='one fixed running controller path'
 reject('schema',['schema'],'other',ready)
 reject('unbound',['ready'],False,ready)
 reject('extra-field',['extra'],0,shape)
 reject('cpu-budget',['resource','cpu_seconds'],61,fixed)
 reject('wall-budget',['resource','wall_seconds'],91,fixed)
 reject('memory-budget',['resource','memory_bytes'],2147483649,fixed)
 reject('output-path',['output'],request['output']+'-other',fixed)
 reject('factory-whole-hash',['factory','sha256'],'0'*64,fixed)
 reject('physical-binder-whole-size',['physical_binder','bytes'],13334,fixed)
 reject('original-reader-whole-hash',['reader','sha256'],'0'*64,fixed)
 reject('prior-index-path',['prior_index','path'],request['prior_index']['path']+'-other',fixed)
 reject('recovery-report-path',['recovery_report','path'],request['recovery_report']['path']+'-other',fixed)
 reject('recovery-report-whole-hash',['recovery_report','sha256'],'0'*64,fixed)
 reject('controller-path',['controller','path'],controller_row['path']+'-other',running)
 reject('controller-extra-field',['controller'],dict(controller_row,extra=0),running)
 assert len(cases)==15 and effects==[]
 duplicate=b'{"a":1,"a":2}'
 try:C.parse(duplicate)
 except AssertionError as e:assert str(e)=='duplicate JSON key'
 else:raise AssertionError('duplicate JSON key accepted')
 try:C.module('_bad',dict(path='/fixed',bytes=0,sha256='0'*64),b'raise RuntimeError("should never execute")')
 except AssertionError as e:assert str(e)=='complete executable module identity'
 else:raise AssertionError('mismatched executable accepted')
 with tempfile.TemporaryDirectory(prefix='semantic-pack-check-',dir=HERE)as temp:
  path=Path(temp)/'record.json.zlib'
  value=dict(stat=[66306,95595688,1798605835811102400,1798605835811102400],text='full UTF8 \u4e2d\U0001f600',negative=-9223372036854775808)
  observed=C.packed(F,path,value);raw=C.enc(value);compressed=path.read_bytes()
  assert observed['decoded']==pin(raw) and C.parse(zlib.decompress(compressed))==value
  try:C.packed(F,path,value)
  except FileExistsError:pass
  else:raise AssertionError('existing output overwritten')
  assert path.read_bytes()==compressed
 actual=dict(schema='r54.smallint.semantic-construction-prepared-check.v1',
  status='PASS_PREPARED_WRAPPER_BINDINGS_AND_FAIL_CLOSED_CHECKS_ONLY',controller=controller_row,
  factory=C.FACTORY,physical_binder=C.BINDER,entire_original_factory_prefix=pin(original),
  full_original_resource_block=pin(resource_block),resource=C.RESOURCE,launch_outer_seconds=95,
  three_complete_modules_AST_and_imported=True,named_module_import_does_not_execute_original_main=True,
  one_complete_derive_smallint_call=True,request=pin(request_raw),launch=pin(launch_raw),
  fifteen_request_mutations=cases,all_refusals_before_reader_or_resource_effects=True,
  duplicate_JSON_rejected=True,wrong_executable_hash_rejected_before_compile=True,
  strict_zlib_complete_roundtrip=True,large_integer_lexemes_preserved=True,
  existing_output_refused_without_replacement=True,
  derive_executed=False,original8_current8_controls_executed=False,
  semantic_models_executed=False,H_process_executed=False,full_SOURCE_admission=None)
 actual_record=write('CONSTRUCTION_PREPARED_CHECK.json',enc(actual))
 delivery=dict(schema='r54.smallint.semantic-construction-create-only-delivery.v1',
  control_root=C.CONTROL,control_root_expected_absent=True,files=files,
  all_destination_files_expected_absent=True,total_files=3,total_bytes=sum(f['row']['bytes']for f in files),
  require_entire_created_file_readback=True,request=dict(row=request_record,whole_utf8=request_raw.decode()),
  launch=dict(row=launch_record,value=launch),prepared_check=actual_record,
  actual_execution_pending=True,semantic_models_executed=False,full_SOURCE_admission=None)
 delivery_record=write('CONSTRUCTION_CREATE_ONLY_DELIVERY.json',enc(delivery))
 print(json.dumps(dict(delivery=delivery_record,controller=controller_row,request=request_record,launch=launch_record,prepared_check=actual_record,total_files=3,total_bytes=delivery['total_bytes']),sort_keys=True))
if __name__=='__main__':main()
