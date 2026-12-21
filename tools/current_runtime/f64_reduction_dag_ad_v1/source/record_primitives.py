"""Replay complete recorded reduction requests using the unchanged test bodies and native parser."""
import argparse,ast,hashlib,importlib.util,json,math,os,stat,struct,sys,traceback,types
from pathlib import Path
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def deny_execution(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.exec','os.posix_spawn'):raise RuntimeError('record replay cannot execute a tensor process')
 if event=='import' and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('record replay cannot import Torch')
def package(root):
 for name in list(sys.modules):
  if name=='heptatorch' or name.startswith('heptatorch.'):del sys.modules[name]
 p=root/'__init__.py';sp=importlib.util.spec_from_file_location('heptatorch',p,submodule_search_locations=[str(root)])
 m=importlib.util.module_from_spec(sp);sys.modules['heptatorch']=m;sp.loader.exec_module(m)
 return m
def normalize(x):
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items() if k!='traceback'}
 if isinstance(x,list):return [normalize(v) for v in x]
 return x
def complete_trace(directory,N,image=None):
 t=json.loads((directory/'transport.json').read_bytes())
 assert t['exit_code']==0 and t['clean_eof'] and t['process_stopped'] and not t['cleanup_errors'] and t['error'] is None
 assert t['attempted_frames']==t['completed_frames'] and not t['automatic_request_retry']
 assert t['binary_before']==t['binary_after']
 if image is not None:assert t['binary_before']==image
 for name,key in [('frames.jsonl','frames.jsonl'),('requests.frames.bin','requests.frames.bin'),('responses.frames.bin','responses.frames.bin'),('stderr.bin','stderr'),('stdout-after-responses.bin','stdout_after_responses')]:
  b=(directory/name).read_bytes();assert pin(b)==t[key]
  if key in ('stderr','stdout_after_responses'):assert b==b''
 events=[json.loads(x) for x in (directory/'frames.jsonl').read_text().splitlines()]
 assert len(events)==t['completed_frames']
 with (directory/'requests.frames.bin').open('rb') as qf,(directory/'responses.frames.bin').open('rb') as rf:
  for number,row in enumerate(events,1):
   assert row['frame']==number and 'transport_error' not in row
   q=qf.read(row['request']['bytes']);r=rf.read(row['response']['bytes'])
   assert pin(q)==row['request'] and pin(r)==row['response']
   assert q[:8]==b'HTOWNR01' and struct.unpack_from('<Q',q,8)[0]==len(q)-16
   assert len(q)-16<=N.MAX_BODY_BYTES
   magic,length=struct.unpack_from('<8sQ',r);assert magic==b'HTOWNS01' and length==len(r)-16 and 32<=length<=N.MAX_BODY_BYTES
   try:N._parse_response(r[16:])
   except N.NativeError as e:assert e.status==row['status'] and row['status']!=0
   else:assert row['status']==0
  assert not qf.read(1) and not rf.read(1)
 return t
def replay_group(actual,bindings,output,label):
 report=json.loads((actual/'report.json').read_bytes())
 assert (actual/'inputs-before.json').read_bytes()==(actual/'inputs-after.json').read_bytes()
 assert report['all_complete_inputs_physically_unchanged'] is True and report['Torch_executed'] is False
 sources=actual/'executed-source'
 runner=next(p for p in sources.glob('run_native*.py'))
 fixture_paths=[p for p in sources.glob('cases*.json')];assert len(fixture_paths)==1
 fixture=json.loads(fixture_paths[0].read_bytes())
 ht=package(bindings);N=sys.modules['heptatorch._native'];T=sys.modules['heptatorch._tensor']
 image=report['image'];sessions=[];saved=[]
 class Replay(N.NativeSession):
  def __init__(self,binary,*,expected_sha256,trace_directory,**kwargs):
   assert expected_sha256==image['sha256'] and not kwargs
   self.directory=Path(trace_directory);self.directory.relative_to(actual)
   self.original=complete_trace(self.directory,N,image)
   self._closed=False;self.count=0
   self.events=(self.directory/'frames.jsonl').open()
   self.q=(self.directory/'requests.frames.bin').open('rb')
   self.r=(self.directory/'responses.frames.bin').open('rb')
   sessions.append(self)
  def exchange(self,body,*,expected_opcodes=None):
   assert not self._closed and isinstance(body,(bytes,bytearray,memoryview)) and len(body)<=N.MAX_BODY_BYTES
   event=json.loads(next(self.events));self.count+=1;assert event['frame']==self.count
   q=self.q.read(event['request']['bytes']);r=self.r.read(event['response']['bytes'])
   assert pin(q)==event['request'] and pin(r)==event['response']
   assert q==b'HTOWNR01'+struct.pack('<Q',len(body))+bytes(body),(label,self.directory.name,self.count,'outgoing frame mismatch')
   try:rows=N._parse_response(r[16:])
   except N.NativeError as e:
    assert e.status==event['status'];raise
   assert event['status']==0
   if expected_opcodes is not None:assert tuple(x.opcode for x in rows)==tuple(map(N._word,expected_opcodes))
   return rows
  def close(self):
   assert not self._closed and self.count==self.original['completed_frames']
   assert not self.events.read(1) and not self.q.read(1) and not self.r.read(1)
   self.events.close();self.q.close();self.r.close();self._closed=True
  def __exit__(self,kind,error,tb):
   self.close();return False
 T.NativeSession=Replay
 source=runner.read_bytes();tree=ast.parse(source,filename=str(runner))
 main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 start=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='formats' for t in n.targets))
 end=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='after' for t in n.targets))
 selected=main.body[start:end]
 assert selected and isinstance(selected[-1],ast.Expr) and isinstance(selected[-1].value,ast.Call)
 assert 'probes-result.json' in ast.get_source_segment(source.decode(),selected[-1])
 top=ast.Module(body=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.Import,ast.ImportFrom)) and not (isinstance(n,ast.FunctionDef) and n.name=='main')],type_ignores=[])
 env={'__name__':'recorded_test_body','__file__':str(runner)}
 exec(compile(top,str(runner),'exec'),env)
 def saved_record(p,b):
  old=p.read_bytes();new=json.loads(b);original=json.loads(old)
  assert normalize(new)==normalize(original),(label,str(p),normalize(new),normalize(original))
  saved.append({'path':p.relative_to(actual).as_posix(),'original':pin(old),'same_asserted_observations':True,
                'traceback_text_preserved_as_original_not_recreated':new!=original})
 env.update(ht=ht,fixture=fixture,args=types.SimpleNamespace(baseline_subset=False),out=actual,
            binary=Path('/not-executed-recorded-native'),image=image,save=saved_record)
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(runner),'exec'),env)
 assert all(s.closed for s in sessions)
 assert len(sessions)==report['sessions'] and sum(s.count for s in sessions)==report['frames']
 assert env['terminals']==report['terminals']
 actual_rows=env['rows'];probes=env['probes']
 failures=[x['id'] for x in actual_rows+probes if x['status']!='PASS']
 assert failures==report['failures'] and sum(x['status']=='PASS' for x in actual_rows)==report['passed_cases']
 assert len(actual_rows)==report['cases'] and len(probes)==report['probes']
 row={'label':label,'image':image,'cases':len(actual_rows),'passed_cases':report['passed_cases'],
 'probes':len(probes),'sessions':len(sessions),'frames':sum(s.count for s in sessions),'failures':failures,
 'all_full_requests_equal':True,'all_original_responses_parsed':True,'all_original_case_assertions_executed':True,
 'saved_observations':saved,'runner':pin(source),'body_ast_sha256':hashlib.sha256(ast.dump(ast.Module(body=selected,type_ignores=[]),include_attributes=False).encode()).hexdigest(),
 'body_start_line':selected[0].lineno,'body_end_line':selected[-1].end_lineno,
 'case_assertion_nodes':sum(isinstance(n,ast.Assert) for n in ast.walk(ast.Module(body=selected,type_ignores=[]))),
 'old_failed_cases_still_failed':bool(failures),'native_executed':False,'torch_executed':False}
 (output/(label+'.json')).write_bytes(enc(row))
 return {k:v for k,v in row.items() if k!='saved_observations'}
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--originals',type=Path,required=True);a.add_argument('--merged-bindings',type=Path,required=True);a.add_argument('--output',type=Path,required=True);v=a.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 sys.addaudithook(deny_execution);v.output.mkdir(parents=True,exist_ok=False)
 R=v.originals.resolve();remote=R/'remote-archive-v1/restored-originals'
 groups=[('old7cf5-first',R/'candidate-actual-v1'),('old7cf5-second',R/'candidate-actual-v2'),('oldd200',remote/'native-d200/actual'),('current4fac',remote/'native-4fac/actual')]
 results=[replay_group(actual,actual/'executed-source/bindings',v.output,label) for label,actual in groups]
 results.append(replay_group(remote/'native-4fac/actual',v.merged_bindings.resolve(),v.output,'merged4fac'))
 ht=package(v.merged_bindings.resolve());N=sys.modules['heptatorch._native']
 all_traces=[]
 for p in sorted(R.rglob('transport.json')):
  t=complete_trace(p.parent,N)
  all_traces.append({'path':p.parent.relative_to(R).as_posix(),'frames':t['completed_frames'],'image':t['binary_before']})
 result={'schema':'heptatorch.functional-reductions.record-replay.v1','status':'PASS_COMPLETE_RECORD_REPLAY',
 'groups':results,'raw_transport_sessions':len(all_traces),'raw_transport_frames':sum(x['frames'] for x in all_traces),
 'complete_transport_records':all_traces,'new_merged_bindings_same_current1902_requests':results[-1]['frames']==1902,
 'native_executed':False,'torch_executed':False,'default_promoted':False,'source33_qualified':False,'original35_qualified':False,'full_rewrite_complete':False}
 (v.output/'report.json').write_bytes(enc(result))
 print(json.dumps({k:v for k,v in result.items() if k not in ('groups','complete_transport_records')},sort_keys=True))
 return 0
if __name__=='__main__':raise SystemExit(main())
