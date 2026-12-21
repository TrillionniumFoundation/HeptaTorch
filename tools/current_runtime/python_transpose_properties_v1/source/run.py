"""Capture native transpose84 or replay every saved frame through the same frozen observer."""
import argparse,hashlib,importlib.util,json,os,stat,struct,sys,time
from pathlib import Path
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--profile',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--observer',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--replay',type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);seen={}
 def read(path):
  path=path.resolve(strict=True);s=path.lstat();assert stat.S_ISREG(s.st_mode)
  before={k:getattr(s,k)for k in FIELDS};raw=path.read_bytes();assert before=={k:getattr(path.lstat(),k)for k in FIELDS}
  row={**pin(raw),'physical':before};assert str(path)not in seen or seen[str(path)]==row;seen[str(path)]=row;return raw
 def save(path,value):
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('xb')as out:raw=enc(value);assert out.write(raw)==len(raw);out.flush();os.fsync(out.fileno())
 profile=json.loads(read(a.profile));plan=json.loads(read(a.plan));observer_raw=read(a.observer);read(Path(__file__))
 assert pin(read(a.plan))==profile['plan'] and pin(observer_raw)==profile['observer']
 assert len(plan['cases'])==84 and len({x['id']for x in plan['cases']})==84
 binding=Path(profile['bindings']).resolve(strict=True)
 assert {p.name for p in binding.glob('*.py')}==set(profile['modules'])and len(profile['modules'])==12
 for name,want in profile['modules'].items():assert pin(read(binding/name))==want,name
 if not a.replay:
  for product in profile['products'].values():assert pin(read(Path(product['path'])))=={k:product[k]for k in ('bytes','sha256')}
 sys.path.insert(0,str(binding.parent));import heptatorch as api;import heptatorch._tensor as tensor_module;import heptatorch._native as native_module
 for name in profile['modules']:
  module=sys.modules['heptatorch'if name=='__init__.py'else 'heptatorch.'+name[:-3]]
  assert Path(module.__file__).resolve()==(binding/name).resolve()
 scope={'__name__':'frozen_transpose_observer'};exec(compile(observer_raw,str(a.observer),'exec'),scope)
 if a.replay:
  original_class=native_module.NativeSession
  class ReplayNative(original_class):
   current=None
   def __init__(self,binary,**options):
    self._closed=False;self.source=type(self).current;self.request_bytes=read(self.source/'requests.frames.bin');self.response_bytes=read(self.source/'responses.frames.bin')
    self.events=[json.loads(line)for line in read(self.source/'frames.jsonl').splitlines()];self.transport=json.loads(read(self.source/'transport.json'))
    assert self.transport['exit_code']==0 and self.transport['clean_eof'] and self.transport['process_stopped']
    assert not self.transport['cleanup_errors']and self.transport['error']is None
    assert not read(self.source/'stderr.bin') and not read(self.source/'stdout-after-responses.bin')
    assert self.transport['attempted_frames']==self.transport['completed_frames']==len(self.events)
    for name,raw in [('requests.frames.bin',self.request_bytes),('responses.frames.bin',self.response_bytes),('frames.jsonl',read(self.source/'frames.jsonl'))]:
     assert pin(raw)=={k:self.transport[name][k]for k in ('bytes','sha256')}
    self.q=self.r=self.n=0
   def exchange(self,body,*,expected_opcodes=None):
    assert not self._closed
    body=bytes(body);request=b'HTOWNR01'+struct.pack('<Q',len(body))+body
    assert self.request_bytes[self.q:self.q+len(request)]==request,('request',self.n+1)
    self.q+=len(request)
    header=self.response_bytes[self.r:self.r+16];assert len(header)==16
    magic,length=struct.unpack('<8sQ',header);assert magic==b'HTOWNS01'and 32<=length<=native_module.MAX_BODY_BYTES
    response=self.response_bytes[self.r:self.r+16+length];assert len(response)==16+length
    self.r+=len(response);event=self.events[self.n];self.n+=1
    assert event['frame']==self.n and event['request']==pin(request)and event['response']==pin(response)
    try:rows=native_module._parse_response(response[16:])
    except native_module.NativeError as error:
     assert event['status']==error.status;raise
    assert event['status']==0
    if expected_opcodes is not None:assert tuple(x.opcode for x in rows)==tuple(native_module._word(x)for x in expected_opcodes)
    return rows
   def close(self):
    if self._closed:return
    assert self.q==len(self.request_bytes)and self.r==len(self.response_bytes)and self.n==len(self.events)
    self._closed=True
   def __enter__(self):return self
   def __exit__(self,kind,error,tb):self.close();return False
  tensor_module.NativeSession=ReplayNative
  def forbidden(*args,**kwargs):raise AssertionError('offline reader forbids native/subprocess creation')
  native_module.subprocess.Popen=forbidden
 save(a.output/'inputs-before.json',seen);results=[];frames=0;started=time.monotonic()
 for case in plan['cases']:
  case_dir=a.output/'cases'/case['id'];case_dir.mkdir(parents=True,exist_ok=False)
  if a.replay:ReplayNative.current=a.replay/'cases'/case['id']/'trace'
  with api.TensorSession(profile['products']['image']['path'],expected_sha256=profile['products']['image']['sha256'],trace_directory=case_dir/'trace')as session:
   observation=scope['observe'](api,session,case)
  assert observation['native_audits'] and all(row.get('status')=='RETURNED'and row.get('value')is True for row in observation['native_audits']),case['id']
  if a.replay:
   original_observation=json.loads(read(a.replay/'cases'/case['id']/'observation.json'))
   observation['warning_diagnostics']=original_observation['warning_diagnostics']
   assert enc(observation)==enc(original_observation),case['id']
   transport=session.native.transport
  else:
   transport=json.loads((case_dir/'trace/transport.json').read_bytes())
   assert transport['exit_code']==0 and transport['clean_eof']and transport['process_stopped']and not transport['cleanup_errors']
   assert transport['stderr']['bytes']==0 and transport['stdout_after_responses']['bytes']==0 and transport['error']is None
   assert transport['attempted_frames']==transport['completed_frames']
  save(case_dir/'observation.json',observation)
  frames+=transport['completed_frames'];results.append(observation)
 for path,before in list(seen.items()):read(Path(path));assert seen[path]==before
 save(a.output/'inputs-after.json',seen);save(a.output/'case-results.json',results)
 report={'status':'PASS_COMPLETE_TRANSPOSE84_WIRE_REPLAY'if a.replay else 'CAPTURED_NATIVE_TRANSPOSE84','cases':len(results),'sessions':len(results),'frames':frames,
 'operation_returned':sum(x['semantic'].get('operation',{}).get('status')=='RETURNED'for x in results),
 'operation_raised':sum(x['semantic'].get('operation',{}).get('status')=='RAISED'for x in results),
 'body_failure_cases':[x['case_id']for x in results if 'body_failure'in x['semantic']],
 'all_inputs_unchanged':True,'all_sessions_clean':True,'native_executed':not bool(a.replay),'Torch_executed':False,
 'source33':False,'original35':False,'default_changed':False,'elapsed_seconds':time.monotonic()-started}
 save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
