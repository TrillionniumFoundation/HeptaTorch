#!/usr/bin/env python3
"""One source-only derivation of fixed high-rank low-precision Adam fb49ad9f machine bindings; no native execution."""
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
 for name,w in basis.items():put(ROOT/'basis'/name,read(OLD/'basis'/name,w))
 prepared=read(ROOT/'PREPARE_MACHINE64.py',(9810,'d1734ded822a7c3d68cedda36ed7c984bd64d22918c4201aeebe75bef7d11b6d'))
 relation=json.loads(read(ROOT/'COMPLETE_PREPARER_INVERSE.json',(29225,'47f0231a86c080075c24f4b7580740f855c78ebc636cfdfc07b956a37a78fc91')))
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
 m=types.ModuleType('_lowpfb49ad9frankn_machine_preparer');m.__file__=str(ROOT/'PREPARE_MACHINE64.py')
 exec(compile(prepared,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__);m.main()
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
 change(str(BASE/'integration38b5-mov32-v1/package'),str(BASE/'owner/adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package'))
 change(str(BASE/'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'),str(ROOT.parent/'nativefb49ad9f-lowp-adam-rankn-local-v1'))
 for name in ('EXPECTED_COUNTS','EXPECTED_ENTRY','EXPECTED_PROFILE','EXPECTED_REPORT','EXPECTED_BUILD','EXPECTED_IMAGE'):
  a=next(x for x in current.splitlines() if x.startswith(name+'='));b=next(x for x in generated.splitlines() if x.startswith(name+'='));change(a,b)
 change('new38compactimage','newfb49ad9flowpadamrankn',5)
 change('profile["source_counts"]=={"functions":4540,"blocks":44504,"instructions":210332,"units_planned":64}','profile["source_counts"]=={"functions":4627,"blocks":44985,"instructions":212917,"units_planned":64}')
 change('J["complete_core_bodies_matched"]==4540','J["complete_core_bodies_matched"]==4627')
 change('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1','heptatorch.currentfb49ad9f-lowprecision-adam-rankn.new-local-original65-diagnostic.v1')
 assert current==generated
 for e in reversed(edits):
  assert current.count(e['after'])==e['count'];current=current.replace(e['after'],e['before'])
 assert current==previous
 inverse={'schema':'heptatorch.lowpfb49ad9frankn.generated-machine64.complete-inverse.v1','before_complete_utf8':previous,'after_complete_utf8':generated,'before':pin(previous.encode()),'after':pin(generated.encode()),'edits':edits,'complete_forward_reverse':True,'all5_extraction_specs_unchanged':True,'full_two_constant_compiler_linker_relation_unchanged':True,'original14caps_and600wall4GiB_nice19_unlimitedCPU_unchanged':True}
 ip=put(ROOT/'COMPLETE_EXECUTED_READER_INVERSE.json',enc(inverse))
 for p,row in WATCH.items():
  b=Path(p).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
  assert tuple(getattr(Path(p).lstat(),k) for k in FIELDS)==tuple(row['physical_fields'])
 census=json.loads((ROOT/'controls/COMPLETE_IMPORTED_CALL_CENSUS.json').read_bytes())
 report={'schema':'heptatorch.lowpfb49ad9frankn.machine64.binding-and-algorithm-admission.v1','status':'PASS_EXACT_NEW_BINDINGS_ALL_ORIGINAL_ALGORITHMS','inputs':WATCH,'counts':census['counts'],'full_reader_inverse':ip,'original5blocks_and14caps_unchanged':True,'new_compiler_or_native_or_VM_executed':False,'machine_started':False,'hard_resource_qualification':False,'full_SOURCE_admission':None,'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
 rp=put(ROOT/'BINDING_ADMISSION_REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':rp,'counts':report['counts'],'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True))
if __name__=='__main__':main()
