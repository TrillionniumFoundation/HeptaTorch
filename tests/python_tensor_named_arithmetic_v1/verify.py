"""Re-run the exact focused case bodies against all recorded native wire bytes."""
import argparse,ast,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 return {'physical':[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns],**pin(p.read_bytes())}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ['records','bindings','output']:ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 records=a.records.resolve();bindings=a.bindings.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 paths=[p for p in records.rglob('*') if p.is_file()]+[p for p in HERE.glob('*.py')]+[p for p in (HERE/'inputs').glob('*') if p.is_file()]+[HERE/'profile.json']+[p for p in (bindings/'heptatorch').glob('*.py')]
 before={str(p):identity(p) for p in paths};profile=json.loads((HERE/'profile.json').read_bytes());image=profile['image']
 for p in (bindings/'heptatorch').glob('*.py'):assert pin(p.read_bytes())==profile['bindings'][p.name]
 primitive=HERE/'inputs/record_primitives.py';assert pin(primitive.read_bytes())=={'bytes':10098,'sha256':'b94e2bbadc498f1e0a9e54da0f1f51772ee116a131fc8d0ec7d185433c6dd079'}
 m=load('named_arithmetic_original_record_primitives',primitive);sys.addaudithook(m.deny_execution)
 ht=m.package(bindings/'heptatorch');N=sys.modules['heptatorch._native'];T=sys.modules['heptatorch._tensor'];sessions=[];saved=[]
 class Replay(N.NativeSession):
  def __init__(self,binary,*,expected_sha256,trace_directory,**kwargs):
   assert expected_sha256==image['sha256'] and not kwargs
   self.directory=Path(trace_directory);self.directory.relative_to(records);self.original=m.complete_trace(self.directory,N,image)
   self._closed=False;self._attempted=0;self._completed=0;self.count=0
   self.events=(self.directory/'frames.jsonl').open();self.q=(self.directory/'requests.frames.bin').open('rb');self.r=(self.directory/'responses.frames.bin').open('rb');sessions.append(self)
  def exchange(self,body,*,expected_opcodes=None):
   assert not self._closed and isinstance(body,(bytes,bytearray,memoryview)) and len(body)<=N.MAX_BODY_BYTES
   event=json.loads(next(self.events));self.count+=1;self._attempted+=1;assert event['frame']==self.count
   q=self.q.read(event['request']['bytes']);r=self.r.read(event['response']['bytes']);assert pin(q)==event['request'] and pin(r)==event['response']
   assert q==b'HTOWNR01'+struct.pack('<Q',len(body))+bytes(body),(str(self.directory),self.count,'outgoing frame mismatch')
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
 def saved_record(p,b):
  old=p.read_bytes();assert json.loads(b)==json.loads(old),str(p)
  saved.append({'path':p.relative_to(records).as_posix(),'original':pin(old),'whole_observation_recreated':True})
 selection=json.loads((HERE/'inputs/selection.json').read_bytes());fixture=json.loads((HERE/'inputs/binary32-cases.json').read_bytes())
 source=(HERE/'run_real.py').read_bytes();tree=ast.parse(source);top=ast.Module(body=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef))],type_ignores=[])
 env={'__name__':'named_real_record_case_body','__file__':str(HERE/'run_real.py')};exec(compile(top,str(HERE/'run_real.py'),'exec',dont_inherit=True,optimize=0),env)
 start=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='rows' for t in n.targets))
 end=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='after' for t in n.targets));body=ast.Module(body=tree.body[start:end],type_ignores=[])
 env.update(R=HERE,B=bindings,OUT=records/'real',IMAGE_PATH=Path('/not-executed-recorded-image'),ht=ht,image=image,fixture=fixture,selection=selection,selected=set(selection['real_binary_ids']),positional=set(selection['positional_ids']),save=saved_record)
 exec(compile(body,str(HERE/'run_real.py'),'exec',dont_inherit=True,optimize=0),env)
 real=json.loads((records/'real/report.json').read_bytes());assert real['status']=='PASS' and real['cases']==real['passed_cases']==8 and real['controls']==0
 assert env['terminals']==real['terminals'] and len(env['rows'])==8 and all(x['status']=='PASS' for x in env['rows'])
 extras=load('named_extras_record_case_body',HERE/'run_extras.py');extras.save=saved_record;oracle=load('named_matmul_original_oracle',HERE/'matmul_oracle.py')
 rows,controls,terminals=extras.cases(ht,Path('/not-executed-recorded-image'),records/'extras',image,selection,json.loads((HERE/'inputs/matmul48-cases.json').read_bytes()),json.loads((HERE/'inputs/matmul-selected-expectations.json').read_bytes()),oracle)
 er=json.loads((records/'extras/report.json').read_bytes());assert er['status']=='PASS' and er['passed_matmul']==2 and er['passed_controls']==36 and terminals==er['terminals']
 assert len(sessions)==real['sessions']+er['sessions']==11 and all(s.closed for s in sessions)
 assert sum(s.count for s in sessions)==real['frames']+er['frames']
 # Compare selected actual records to the already executed fixed Torch observations.
 reference_raw=(HERE/'inputs/binary32-Torch-records.json').read_bytes();reference={x['id']:x for x in json.loads(reference_raw)}
 historical=json.loads((HERE/'inputs/binary32-Torch-report.json').read_bytes());assert historical['cases_result']==pin(reference_raw) and historical['passed_cases']==32
 comparisons=[];whole_equal=0;tensors=0;numeric_values=0
 for row in env['rows']:
  expected=reference[row['id']];assert expected['status']=='PASS'
  for label in ['output','input_gradient','other_gradient','output_gradient']:
   if label not in expected:assert label not in row;continue
   got,wanted=row[label],expected[label];tensors+=1
   for key in ['shape','strides','dtype','requires_grad','is_leaf']:
    assert got[key]==wanted[key],(row['id'],label,key,got[key],wanted[key]);comparisons.append({'id':row['id'],'tensor':label,'field':key,'equal':True})
   width={'float32':4,'float64':8}[got['dtype']];assert got['storage_offset_bytes']==wanted['storage_offset']*width
   tol=3e-6 if got['dtype']=='float32' else 1e-13;assert len(got['values'])==len(wanted['values'])
   for value,expected_value in zip(got['values'],wanted['values']):assert math.isclose(value,expected_value,rel_tol=tol,abs_tol=tol);numeric_values+=1
   assert len(bytes.fromhex(got['words']))==len(got['values'])*width
   whole_equal+=got['words']==wanted['words']
 assert len(before)==len({str(p):identity(p) for p in paths}) and before=={str(p):identity(p) for p in paths}
 (out/'input-identities.json').write_bytes(enc(before));(out/'comparison.json').write_bytes(enc(comparisons));(out/'recreated-observations.json').write_bytes(enc(saved))
 report={'status':'PASS_COMPLETE_FOCUSED_NAMED_METHOD_RECORD_REPLAY','sessions':len(sessions),'frames':sum(s.count for s in sessions),'real_cases':8,'matmul_cases':2,'parameter_controls':36,'whole_wire_requests_equal':True,'all_responses_parsed':True,'exact_case_body_replayed':True,'all_asserted_observations_recreated':True,'all_inputs_physically_unchanged':True,'fixed_Torch_tensor_observations':tensors,'fixed_Torch_value_comparisons':numeric_values,'fixed_Torch_metadata_checks':len(comparisons)+tensors,'whole_tensor_bytes_equal':whole_equal,'matmul_reference':'existing exact integer coordinate/Jacobian oracle','native_executed':False,'Torch_executed':False,'source33_qualified':False,'default_promoted':False}
 (out/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
