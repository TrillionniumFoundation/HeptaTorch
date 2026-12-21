"""Offline recreation of every preserved alpha/default-int64 case and frame."""
import argparse,hashlib,importlib.util,json,os,stat,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
GROUPS=[
 ('baseline-v1','alpha','run.py'),('candidate-actual-v1','alpha','run.py'),
 ('candidate-actual-v2','alpha','run_v2.py'),('candidate-actual-v3','alpha','run_v2.py'),('candidate-actual-v4','alpha','run_v2.py'),
 ('default-baseline-v1','default','run_default_v1.py'),('default-candidate-v3','default','run_default_v1.py'),('default-candidate-v4','default','run_default_v1.py'),
 ('extras-candidate-v3','extras','run_extras_v1.py'),('extras-candidate-v4','extras','run_extras_v1.py'),
 ('candidate-actual-v5','alpha','run_v2.py'),('default-candidate-v5','default','run_default_v1.py'),('extras-candidate-v5','extras','run_extras_v1.py')]
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return {'physical':[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns],**pin(p.read_bytes())}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def replay(root,name,kind,filename,primitive):
 actual=root/name/'actual';report=json.loads((actual/'report.json').read_bytes())
 assert (actual/'inputs-before.json').read_bytes()==(actual/'inputs-after.json').read_bytes()
 assert report['inputs_physically_unchanged'] and not report.get('Torch_executed',report.get('new_Torch_executed',False))
 assert not report['default_promoted'] and not report['source33_qualified']
 source=actual/'executed-source/inputs';bindings=actual/'executed-source/bindings'
 profile_files=list(source.glob('*profile.json'));assert len(profile_files)==1
 profile=json.loads(profile_files[0].read_bytes());image=report['image'];assert profile['image']==image
 assert {p.name:pin(p.read_bytes()) for p in bindings.glob('*.py')}==profile['binding_files']
 for row in json.loads((actual/'inputs-before.json').read_bytes()):
  path=Path(row['path'])
  if path.name=='heptatorch':assert {k:row[k] for k in ('bytes','sha256')}==image;continue
  p=(bindings if path.name in profile['binding_files'] else source)/path.name
  assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')},(name,path,p)
 ht=primitive.package(bindings);N=sys.modules['heptatorch._native'];T=sys.modules['heptatorch._tensor'];sessions=[]
 class Replay(N.NativeSession):
  def __init__(self,binary,*,expected_sha256,trace_directory,**kwargs):
   assert not kwargs and expected_sha256==image['sha256']
   self.directory=Path(trace_directory);self.directory.relative_to(actual);self.original=primitive.complete_trace(self.directory,N,image)
   self._closed=False;self._attempted=0;self._completed=0;self.count=0
   self.events=(self.directory/'frames.jsonl').open();self.q=(self.directory/'requests.frames.bin').open('rb');self.r=(self.directory/'responses.frames.bin').open('rb');sessions.append(self)
  def exchange(self,body,*,expected_opcodes=None):
   assert not self._closed and isinstance(body,(bytes,bytearray,memoryview)) and len(body)<=N.MAX_BODY_BYTES
   event=json.loads(next(self.events));self.count+=1;self._attempted+=1;assert event['frame']==self.count
   q=self.q.read(event['request']['bytes']);r=self.r.read(event['response']['bytes']);assert pin(q)==event['request'] and pin(r)==event['response']
   assert q==b'HTOWNR01'+struct.pack('<Q',len(body))+bytes(body),(name,self.directory.name,self.count,'request mismatch')
   try:rows=N._parse_response(r[16:])
   except N.NativeError as e:assert e.status==event['status'];raise
   assert event['status']==0;self._completed+=1
   if expected_opcodes is not None:assert tuple(x.opcode for x in rows)==tuple(map(N._word,expected_opcodes))
   return rows
  def close(self):
   assert not self._closed and self.count==self.original['completed_frames']
   assert not self.events.read(1) and not self.q.read(1) and not self.r.read(1)
   self.events.close();self.q.close();self.r.close();self._closed=True
  def __exit__(self,kind,error,tb):self.close();return False
 T.NativeSession=Replay
 runner=load('recorded_'+name.replace('-','_'),source/filename);M=runner if kind=='alpha' else runner.M
 if kind=='alpha':
  fixture=json.loads((source/'cases-v1.json').read_bytes());reference={x['id']:x for x in json.loads((source/'binary32-Torch-records.json').read_bytes())};cases=fixture['cases']
 elif kind=='default':fixture=json.loads((source/'default-integer-v1.json').read_bytes());cases=fixture['cases']
 else:fixture=json.loads((source/'extras-v1.json').read_bytes());cases=fixture['cases']+fixture['ieee']
 rows=[];controls=[];terms=[];binary=Path('/not-executed-recorded-native')
 for c in cases:
  d=actual/'cases'/c['id'];row={'id':c['id'],'status':'PASS'}
  if kind=='alpha':row.update(family=c['family'],alpha=c['alpha'])
  with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=d) as s:
   try:
    if kind=='alpha':row.update(runner.real_case(ht,s,c,reference[c['reference_id']]) if c['family']=='real' else runner.integer_case(ht,s,c))
    elif kind=='default':row.update(runner.run_case(ht,s,c))
    else:row.update(runner.ieee(c,ht,s) if c['family']=='ieee' else M.integer_case(ht,s,c))
   except Exception as e:row.update(status='FAIL',exception=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   try:assert s.audit();row['audit']=True
   except Exception as e:row.update(status='FAIL',audit=False,audit_error=str(e))
  terms.append(M.terminal(d,image));rows.append(row)
  old=json.loads((d/'observation.json').read_bytes());assert primitive.normalize(row)==primitive.normalize(old),(name,c['id'],'case observation mismatch',primitive.normalize(row),primitive.normalize(old))
 for c in fixture['controls']:
  d=actual/'controls'/c['id'];row={'id':c['id'],'status':'PASS'}
  if kind=='alpha':row['expected_exception']=c['exception']
  with ht.TensorSession(binary,expected_sha256=image['sha256'],trace_directory=d) as s:
   try:row.update(runner.control(ht,s,c,binary,image,d,terms) if kind=='default' else M.control(ht,s,c))
   except Exception as e:row.update(status='FAIL',exception=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   try:assert s.audit();row['audit']=True
   except Exception as e:row.update(status='FAIL',audit=False,audit_error=str(e))
  terms.append(M.terminal(d,image));controls.append(row)
  old=json.loads((d/'observation.json').read_bytes());assert primitive.normalize(row)==primitive.normalize(old),(name,c['id'],'control observation mismatch',primitive.normalize(row),primitive.normalize(old))
 assert primitive.normalize(rows)==primitive.normalize(json.loads((actual/'cases-result.json').read_bytes()))
 assert primitive.normalize(controls)==primitive.normalize(json.loads((actual/'controls-result.json').read_bytes()))
 failures=[x['id'] for x in rows+controls if x['status']!='PASS']
 assert failures==report['failures'] and len(rows)==report['cases'] and len(controls)==report['controls']
 assert sum(x['status']=='PASS' for x in rows)==report['passed_cases'] and sum(x['status']=='PASS' for x in controls)==report['passed_controls']
 assert all(s.closed for s in sessions) and len(sessions)==report['sessions'] and sum(s.count for s in sessions)==report['frames']
 assert [{k:v for k,v in x.items() if k!='directory'} for x in terms]==[{k:v for k,v in x.items() if k!='directory'} for x in report['terminals']]
 return {'group':name,'original_status':report['status'],'cases':len(rows),'passed_cases':report['passed_cases'],'controls':len(controls),'passed_controls':report['passed_controls'],'failures':failures,'sessions':len(sessions),'frames':sum(s.count for s in sessions),'image':image,'whole_wire_requests_equal':True,'all_responses_parsed':True,'all_original_case_assertions_reexecuted':True,'all_asserted_observations_recreated':True,'historical_failures_preserved':bool(failures)}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 root=a.root.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 primitive_path=HERE/'record_primitives.py';assert pin(primitive_path.read_bytes())=={'bytes':10098,'sha256':'b94e2bbadc498f1e0a9e54da0f1f51772ee116a131fc8d0ec7d185433c6dd079'}
 primitive=load('original_record_primitives',primitive_path);sys.addaudithook(primitive.deny_execution)
 paths=[Path(__file__).resolve(),primitive_path]+[p for name,_,_ in GROUPS for p in (root/name).rglob('*') if p.is_file()]
 before={str(p):identity(p) for p in paths};results=[replay(root,*group,primitive) for group in GROUPS]
 assert before=={str(p):identity(p) for p in paths}
 save(out/'input-identities.json',enc(before));save(out/'groups.json',enc(results))
 report={'status':'PASS_ALL_ORIGINAL_EXECUTIONS_AND_FAILURES_REPLAYED','groups':len(results),'sessions':sum(x['sessions'] for x in results),'frames':sum(x['frames'] for x in results),
  'whole_requests_equal':True,'all_responses_parsed':True,'all_case_assertions_reexecuted':True,'original_failures_preserved':True,'inputs_physically_unchanged':True,'native_executed':False,'Torch_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
 save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())

