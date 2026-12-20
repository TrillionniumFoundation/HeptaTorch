"""Exercise exact old/new stage functions with synthetic return/IO controls."""
import argparse,ast,collections.abc,contextlib,hashlib,inspect,json,operator,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes();t=p.lstat()
 fields=lambda a:[str(x) for x in (a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)]
 assert fields(s)==fields(t)
 return dict(bytes=len(b),sha256=sha(b),physical=fields(s))
def write(p,data):p.write_bytes(encode(data))
class ShortWritePath(type(Path())):
 def write_bytes(self,data):
  if self.name=='result.json':return super().write_bytes(data[:len(data)//2])
  return super().write_bytes(data)
def extract(source):
 tree=ast.parse(source);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 stage=next(n for n in main.body if isinstance(n,ast.FunctionDef) and n.name=='stage')
 defs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('save','_require_completed_result')]
 return compile(ast.fix_missing_locations(ast.Module(body=[*defs,stage],type_ignores=[])),'<exact-stage-source>','exec'),ast.dump(stage,include_attributes=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 files=[R/'run_controls.py',R/'cases.json',R/'source-change.json',R/'source/before.py',R/'source/after.py']
 before={str(p):identity(p) for p in files};write(out/'inputs-before.json',before)
 fixture=json.loads((R/'cases.json').read_bytes());change=json.loads((R/'source-change.json').read_bytes())
 programs={}
 for version,side in (('old','before'),('new','after')):
  raw=(R/'source'/f'{side}.py').read_bytes()
  assert dict(bytes=len(raw),sha256=sha(raw))==change[side];programs[version]=extract(raw)
 rows=[];started=time.monotonic()
 for version in ('old','new'):
  for case in fixture['cases']:
   directory=out/version/case['id'];directory.mkdir(parents=True);events=dict(action_calls=0,lazy_body=0,lazy_exit=0)
   created=[];objects={}
   @contextlib.contextmanager
   def lazy_context():
    events['lazy_body']+=1
    try:yield {'completed':True}
    finally:events['lazy_exit']+=1
   def lazy_generator():
    events['lazy_body']+=1;yield {'completed':True}
   async def lazy_coroutine():
    events['lazy_body']+=1;return {'completed':True}
   async def lazy_async_generator():
    events['lazy_body']+=1;yield {'completed':True}
   def deferred_callable():
    events['lazy_body']+=1;return {'completed':True}
   def action():
    events['action_calls']+=1;k=case['kind']
    if k=='dict':value={'completed':True,'count':3}
    elif k=='tuple':value=(1,'done',{'count':3})
    elif k=='text':value='completed'
    elif k=='none':value=None
    elif k=='bytes_tuple':value=(b'\x00hia\xff',{'units':[1,2]},b'manifest')
    elif k=='context':value=lazy_context()
    elif k=='generator':value=lazy_generator();created.append(value)
    elif k=='coroutine':value=lazy_coroutine();created.append(value)
    elif k=='async_generator':value=lazy_async_generator()
    elif k=='iterator':value=iter([1,2])
    elif k=='callable':value=deferred_callable
    elif k=='nested_context':value={'result':[1,lazy_context()]}
    elif k=='nested_generator':
     g=lazy_generator();created.append(g);value=(b'synchronous-bytes',{'deferred':g})
    elif k=='cycle_with_context':
     value=[];value.extend([value,lazy_context()])
    elif k=='action_error':raise RuntimeError('explicit callback failure control')
    else:raise AssertionError(k)
    objects['returned']=value;return value
   result=dict(stages=[],failures=[])
   output=ShortWritePath(directory) if case['family']=='short_write' else directory
   if case['family']=='write_error':(directory/'result.json').mkdir()
   scope=dict(time=time,traceback=traceback,json=json,hashlib=hashlib,Path=Path,output=output,result=result,inspect=inspect,contextlib=contextlib,collections=collections)
   exec(programs[version][0],scope)
   scope['stage']('result',action)
   assert len(result['stages'])==1
   stage=result['stages'][0]
   assert stage['status']==case[version+'_expected_status'],(version,case['id'],stage)
   assert bool(result['failures']) is case[version+'_expected_failed_ledger']
   assert events==dict(action_calls=1,lazy_body=0,lazy_exit=0),(version,case['id'],events)
   pending=[]
   for obj in created:
    if inspect.isgenerator(obj):assert inspect.getgeneratorstate(obj)=='GEN_CREATED';pending.append('GEN_CREATED');obj.close()
    elif inspect.iscoroutine(obj):assert inspect.getcoroutinestate(obj)=='CORO_CREATED';pending.append('CORO_CREATED');obj.close()
   if case['kind']=='iterator':assert operator.length_hint(objects['returned'])==2
   if case['kind']=='async_generator':assert not objects['returned'].ag_running and objects['returned'].ag_frame is not None
   if case['kind']=='bytes_tuple':assert stage['return_value_serialized'] is False and objects['returned']==(b'\x00hia\xff',{'units':[1,2]},b'manifest')
   artifact=directory/'result.json';artifact_bytes=artifact.read_bytes() if artifact.is_file() else None
   if case['family']=='short_write':
    complete=(json.dumps(objects['returned'],indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    assert artifact_bytes==complete[:len(complete)//2]
   if stage['status']=='PASS_SOURCE_ADMISSION_ONLY' and stage.get('return_value_serialized'):
    if case['family']!='short_write':assert len(artifact_bytes)==stage['result_bytes'] and sha(artifact_bytes)==stage['result_sha256']
   row=dict(version=version,id=case['id'],family=case['family'],events=dict(events),stage=stage,failures=result['failures'],deferred_objects_not_consumed=pending,synthetic_control=True,short_write_injection=case['family']=='short_write',result_file_bytes=None if artifact_bytes is None else len(artifact_bytes),result_file_sha256=None if artifact_bytes is None else sha(artifact_bytes))
   rows.append(row);write(directory/'control.json',row)
 after={str(p):identity(p) for p in files};assert before==after;write(out/'inputs-after.json',after)
 report=dict(status='PASS_EXACT_OLD_NEW_STAGE_CONTRACT_CONTROLS',cases=len(fixture['cases']),executed_callbacks=len(rows),old_pass_rows=sum(r['version']=='old' and r['stage']['status']=='PASS_SOURCE_ADMISSION_ONLY' for r in rows),new_pass_rows=sum(r['version']=='new' and r['stage']['status']=='PASS_SOURCE_ADMISSION_ONLY' for r in rows),deferred_cases=sum(c['family']=='deferred' for c in fixture['cases']),all_original_numeric_assertions_unchanged=True,all_inputs_physically_unchanged=True,synchronous_bytes_tuple_preserved=True,no_deferred_body_entered=True,short_write_is_fault_injection=True,actual_historical_generator_work_executed=False,native_executed=False,Torch_executed=False,full33_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-started,results=rows)
 write(out/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k!='results'},sort_keys=True),flush=True)
if __name__=='__main__':main()
