"""Exercise the original production AliasIO constructor/location/read on exact metadata."""
import copy,hashlib,json,types,tempfile
from pathlib import Path

OLD=Path('/tmp/heptatorch-unified-source-retry-v2')
NEW=Path('/dev/shm/heptatorch-unified-source-retry-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 before={p.name:p.read_bytes()for p in(OLD/'original-stage').iterdir()}
 after={p.name:p.read_bytes()for p in(NEW/'stage').iterdir()}
 code=before['AI_SOURCE_IO.py'];assert code==after['AI_SOURCE_IO.py']and pin(code)==dict(bytes=44871,sha256='2255e20c36234da6e90d74dc073c2ea2848b1213c6cd591c8679374c29a199c1')
 m=types.ModuleType('actual_original_AliasIO_local_regression');m.__file__='/immutable/AI_SOURCE_IO.py';exec(compile(code,m.__file__,'exec'),m.__dict__)
 aliases=(OLD/'original-io/READ_ALIASES.json').read_bytes();dirs=(OLD/'original-io/DIRECTORY_ALIASES.json').read_bytes()
 assert pin(aliases)==dict(bytes=871023,sha256='1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442')
 assert pin(dirs)==dict(bytes=189465,sha256='3e807535114af9462dc6d5d943c6c4d8de29bdcfae8b4e2573084778376e3764')
 packet=json.loads(before['CURRENT_INPUTS.json'])['query_inputs'];calls=[];fault=False
 # Keep every production method intact. Only Path filesystem probes are redirected
 # into a local directory fixture; all path strings and PurePath operations remain original.
 temporary=tempfile.TemporaryDirectory(prefix='source-alias-io-real-directories-')
 physical_root=Path(temporary.name)
 for scope in json.loads(dirs)['closed_scopes']:
  (physical_root/scope['actual'].lstrip('/')).mkdir(parents=True,exist_ok=True)
 class PhysicalFixturePath(type(Path())):
  def is_dir(self):return (physical_root/str(self).lstrip('/')).is_dir()
  def is_symlink(self):return (physical_root/str(self).lstrip('/')).is_symlink()
 m.Path=PhysicalFixturePath
 def instance(files):
  settings=json.loads(files['IO_BINDINGS.json']);stage=settings['stage_root'];manifest=json.loads(files['CONTROL_MANIFEST.json'])
  bodies={stage+'/'+n:b for n,b in files.items()};bodies[packet['path']]=files['PAGE_CURSOR_QUERY_INPUTS.json']
  def strict(path,expected=None):
   p=str(path);calls.append(dict(path=p,expected=expected))
   if fault and p==packet['path']:return b'wrong whole bytes'
   assert p in bodies,'fixture strict backend has only exact stage bytes and the one exact existing packet'
   b=bodies[p]
   if expected is not None:assert pin(b)=={k:expected[k]for k in('bytes','sha256')}
   return b
  obj=m.AliasIO(strict,settings,dict(path=stage+'/IO_BINDINGS.json',**pin(files['IO_BINDINGS.json'])),aliases,dirs,manifest,dict(path=stage+'/CONTROL_MANIFEST.json',**pin(files['CONTROL_MANIFEST.json'])))
  return obj
 old=instance(before);new=instance(after);cases=[]
 def refuse(name,call,fragment,backend_unchanged=True):
  count=len(calls);error=None
  try:call()
  except AssertionError as e:error=str(e)
  assert error is not None and fragment in error,(name,error)
  if backend_unchanged:assert len(calls)==count
  cases.append(dict(name=name,rejected=True,error=error,before_strict_backend=backend_unchanged))
 refuse('actual-old-missing-query-packet',lambda:old.read(packet['path'],packet),'unknown input path is not an owned output')
 count=len(calls);b=new.read(packet['path'],packet)
 assert b==before['PAGE_CURSOR_QUERY_INPUTS.json']and len(calls)==count+1
 cases.append(dict(name='new-exact-existing-packet-allowed',passed=True,result=pin(b),strict_backend_called_once=True))
 assert new.read(packet['path'])==b and new.query_path(packet['path'])==Path(packet['path'])
 cases.append(dict(name='same-original-implicit-authority-and-query-path',passed=True))
 oldrows=json.loads(before['IO_BINDINGS.json'])['current_inputs'];newrows=json.loads(after['IO_BINDINGS.json'])['current_inputs']
 assert newrows==sorted(oldrows+[packet],key=lambda r:r['path'])and len(oldrows)==1191 and len(newrows)==1192
 for r in oldrows:assert m.ident(new.location(r['path']))==m.ident(old.location(r['path']))==m.ident(r)
 cases.append(dict(name='all1191-original-declarations-retained-with-exact-location-identities',passed=True,count=1191))
 wrong=dict(packet,sha256='0'*64)
 refuse('wrong-whole-expected-hash',lambda:new.read(packet['path'],wrong),'expected bytes match alias')
 wrong=dict(packet,bytes=packet['bytes']+1)
 refuse('wrong-whole-expected-size',lambda:new.read(packet['path'],wrong),'expected bytes match alias')
 fault=True
 refuse('wrong-whole-returned-bytes',lambda:new.read(packet['path'],packet),'whole original delegated read result',False)
 fault=False
 unknowns={
  'query-parent-directory':str(Path(packet['path']).parent),
  'undeclared-sibling':packet['path']+'.not-declared',
  'historical-provenance-manifest':json.loads(before['CONTROL_MANIFEST.json'])['prior_ai_stage_manifest']['path'],
  'historical-native-reference':'/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch',
 }
 for name,p in unknowns.items():refuse(name,lambda p=p:new.read(p),'unknown input path is not an owned output')
 for p in(new.settings['input_root'],str(Path(packet['path']).parent)):
  refuse('no-new-directory-allowance:'+p,lambda p=p:new.query_path(p),'unknown input path is not an owned output')
 assert new.location(new.settings['source_output']+'/future-original-proof.json')=={'path':new.settings['source_output']+'/future-original-proof.json'}
 cases.append(dict(name='unchanged-original-owned-output-rule-under-fresh-root',passed=True))
 result=dict(schema='r54.unified.source-retry-v2.actual-AliasIO-local-regression.v1',status='PASS_COMPLETE_REAL_CLASS_CONSTRUCTION_LOCATION_AND_READ_CHECKS_ONLY',original_AliasIO=pin(code),actual_original_aliases=pin(aliases),actual_original_directories=pin(dirs),all_original_source_and_namespace_guards_executed=True,all1191_original_inputs_retained=True,new_current_count=1192,new_current_bytes=365524717,added_row=packet,cases=cases,strict_backend='explicit exact-byte local fixture; not an H filesystem read',physical_directory_scan_executed=False,constructor_directory_guards_executed=True,local_directory_fixture='Path filesystem probes alone map to ten actual local ordinary directories; exact H logical names and all production methods unchanged',H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 out=NEW/'ALIAS_IO_REGRESSION.json'
 with out.open('xb')as f:f.write(encoded(result))
 print(json.dumps(dict(path=str(out),**pin(encoded(result)),git_sha=hashlib.sha1(b'blob '+str(len(encoded(result))).encode()+b'\0'+encoded(result)).hexdigest(),case_count=len(cases))))
if __name__=='__main__':main()
