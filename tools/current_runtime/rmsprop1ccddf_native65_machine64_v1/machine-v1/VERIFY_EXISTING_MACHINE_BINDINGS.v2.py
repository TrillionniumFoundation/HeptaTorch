#!/usr/bin/env python3
"""Verify completed RMSprop bindings without regenerating controls or executing native."""
import ast,hashlib,json,os,stat,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path('/workspace/library-files/heptatorch-execution-cp175')
OLD=BASE/'machine38b5-mov32-v1'
WATCH={}
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not any(q.is_symlink() for q in (p,*p.parents))
 fields=tuple(getattr(a,k) for k in FIELDS);b=p.read_bytes()
 assert fields==tuple(getattr(p.lstat(),k) for k in FIELDS) and len(b)==a.st_size
 if w is not None:assert (len(b),hashlib.sha256(b).hexdigest())==w,(str(p),pin(b),w)
 WATCH[str(p)]={'physical_fields':fields,**pin(b)};return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {'path':str(p),**pin(b)}
def literal(text,name):
 n=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
 return ast.literal_eval(n.value)
def main():
 start=time.monotonic();cpu=time.process_time()
 basis={
 'RUN_MACHINE64_LOCAL.py':(15821,'718e6f1aa547d78d290d36a329a85eb6af26033bdbd69c6651541b9e68e5b356'),
 'ENTRY.py':(11421,'2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc'),
 'ORIGINAL_MACHINE64_CONTROLLER.py':(43046,'c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345'),
 'ORIGINAL_SUPERVISED65.py':(21943,'127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'),
 'CHECK_COMPLETE_ORIGINAL_HEADER.py':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
 for name,w in basis.items():assert read(ROOT/'basis'/name,w)==read(OLD/'basis'/name,w)
 prepared=read(ROOT/'PREPARE_MACHINE64.py',(9736,'2edce1d2929808320c0eeeddf3cefa311b470ad192b2696673ee830e915b0fad'))
 relation=json.loads(read(ROOT/'COMPLETE_PREPARER_INVERSE.json',(23539,'487055bc614e2b438851daeab23a5e6b3d743bbf61fd68c015fbde7efe3e0113')))
 original=read(OLD/'PREPARE_MACHINE64.py',(9658,'2be57885fe0ba1a6893f5b046cdae525151d9baed08099ae0023012fcef0f838'))
 assert relation['before_complete_utf8'].encode()==original and relation['after_complete_utf8'].encode()==prepared
 trial=original.decode()
 for e in relation['edits']:
  assert trial.count(e['before'])==e['count'];trial=trial.replace(e['before'],e['after'])
 assert trial.encode()==prepared
 for e in reversed(relation['edits']):
  assert trial.count(e['after'])==e['count'];trial=trial.replace(e['after'],e['before'])
 assert trial.encode()==original
 for name,w in {
 'parent-linker.hepta':(307129,'cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),
 'candidate-linker.hepta':(309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
 'page_stack_source.py':(7824,'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c')}.items():
  read(Path('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829/toolchain/build/sources')/name,w)
 preparation=json.loads(read(ROOT/'controls/PREPARATION_REPORT.json',(41230,'707527bb7be6dd553462c97fc3afb828c104a33fc39f4cc600c809ce67ea948b')))
 assert preparation['status']=='PASS_BINDINGS_ONLY' and preparation['new_machine_execution'] is False
 assert len(preparation['files'])==8 and not (ROOT/'controls/result').exists()
 for row in preparation['files']:
  assert Path(row['path']).parent==ROOT/'controls'
  read(Path(row['path']),(row['bytes'],row['sha256']))
 generated=read(ROOT/'controls/RUN_MACHINE64_LOCAL.py').decode()
 previous=read(OLD/'controls/RUN_MACHINE64_LOCAL.py').decode()
 assert literal(generated,'BLOCK_SPEC')==literal(previous,'BLOCK_SPEC')
 assert literal(generated,'EXPECTED_LIMITS')==literal(previous,'EXPECTED_LIMITS')
 for name in ('ORIGINAL_MACHINE64_CONTROLLER.py','ORIGINAL_SUPERVISED65.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'):
  assert read(ROOT/'controls'/name)==read(OLD/'controls'/name)
 current=previous;edits=[]
 def change(a,b,n=1):
  nonlocal current
  assert current.count(a)==n and b not in current,(a,current.count(a))
  current=current.replace(a,b);edits.append({'before':a,'after':b,'count':n})
 change(str(BASE/'integration38b5-mov32-v1/package'),str(BASE/'precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1/package'))
 change(str(BASE/'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'),str(ROOT.parent/'native1ccddf54-rmsprop-local-v1'))
 for name in ('EXPECTED_COUNTS','EXPECTED_ENTRY','EXPECTED_PROFILE','EXPECTED_REPORT','EXPECTED_BUILD','EXPECTED_IMAGE'):
  a=next(x for x in current.splitlines() if x.startswith(name+'='));b=next(x for x in generated.splitlines() if x.startswith(name+'='));change(a,b)
 change('new38compactimage','new1ccddf54rmsprop',5)
 change('profile["source_counts"]=={"functions":4540,"blocks":44504,"instructions":210332,"units_planned":64}','profile["source_counts"]=={"functions":4543,"blocks":44543,"instructions":210586,"units_planned":64}')
 change('J["complete_core_bodies_matched"]==4540','J["complete_core_bodies_matched"]==4543')
 change('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1','heptatorch.current1ccddf54-rmsprop-public-f32.new-local-original65-diagnostic.v1')
 assert current==generated
 for e in reversed(edits):
  assert current.count(e['after'])==e['count'];current=current.replace(e['after'],e['before'])
 assert current==previous
 inverse={'schema':'heptatorch.rmsprop1ccddf.generated-machine64.complete-inverse.v1','before_complete_utf8':previous,'after_complete_utf8':generated,'before':pin(previous.encode()),'after':pin(generated.encode()),'edits':edits,'complete_forward_reverse':True,'all5_extraction_specs_unchanged':True,'full_two_constant_compiler_linker_relation_unchanged':True,'original14caps_and600wall4GiB_nice19_unlimitedCPU_unchanged':True}
 ip=put(ROOT/'COMPLETE_EXECUTED_READER_INVERSE.v2.json',enc(inverse))
 for p,row in WATCH.items():
  b=Path(p).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
  assert tuple(getattr(Path(p).lstat(),k) for k in FIELDS)==tuple(row['physical_fields'])
 census=json.loads((ROOT/'controls/COMPLETE_IMPORTED_CALL_CENSUS.json').read_bytes())
 report={'schema':'heptatorch.rmsprop1ccddf.machine64.binding-and-algorithm-admission.v1','status':'PASS_EXACT_NEW_BINDINGS_ALL_ORIGINAL_ALGORITHMS','inputs':WATCH,'counts':census['counts'],'full_reader_inverse':ip,'original5blocks_and14caps_unchanged':True,'new_compiler_or_native_or_VM_executed':False,'machine_started':False,'hard_resource_qualification':False,'full_SOURCE_admission':None,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
 rp=put(ROOT/'BINDING_ADMISSION_REPORT.v2.json',enc(report));print(json.dumps({'status':report['status'],'report':rp,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))
if __name__=='__main__':main()
