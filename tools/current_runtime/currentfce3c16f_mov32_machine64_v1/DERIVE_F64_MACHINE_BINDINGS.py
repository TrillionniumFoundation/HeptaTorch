#!/usr/bin/env python3
"""Create a new exact F64 binding of the unchanged complete MOV32 MACHINE64 reader."""
import ast,hashlib,json,os,stat,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
OLD=BASE/'machine38b5-mov32-v1'
PACKAGE=BASE/'owner/adam-f64-state-v1/source-v1/package'
NATIVE=BASE/'owner/adam-f64-state-v1/nativefce3c16f-f64-inline-local-v1'
WATCH={}
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,expected):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 v=tuple(getattr(a,k) for k in FIELDS);b=p.read_bytes()
 assert v==tuple(getattr(p.lstat(),k) for k in FIELDS) and (len(b),hashlib.sha256(b).hexdigest())==expected
 WATCH[str(p)]={'physical_fields':v,**pin(b)}
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {'path':str(p),**pin(b)}
def replace_all(text,changes):
 after=text;edits=[]
 for left,right,wanted in changes:
  assert after.count(left)==wanted and right not in after,(left,after.count(left))
  after=after.replace(left,right);edits.append({'before':left,'after':right,'count':wanted})
 inverse=after
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==text
 return after,edits
def main():
 start=time.monotonic()
 before=read(OLD/'PREPARE_MACHINE64.py',(9658,'2be57885fe0ba1a6893f5b046cdae525151d9baed08099ae0023012fcef0f838')).decode()
 after,edits=replace_all(before,[
 ('distinct 38b5a8b2 Adam held-view native result','distinct fce3c16f low-rank F64 native result',1),
 ("PACKAGE = ROOT / 'integration38b5-mov32-v1/package'","PACKAGE = ROOT / 'owner/adam-f64-state-v1/source-v1/package'",1),
 ("NATIVE = ROOT / 'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'","NATIVE = ROOT / 'owner/adam-f64-state-v1/nativefce3c16f-f64-inline-local-v1'",1),
 ("'new 38b5a8b2 reader identity'","'new fce3c16f reader identity'",1),
 ("(118015, '9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3')","(123645, '67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6')",1),
 ("(214467, '471acd6563618060c6c603e8819f2ba9ad14ef1abeafab74e36c71c7a0f8e4c5')","(217081, '9bfd12a7445b9619f89e756d0aa76b60bf6a63485e4bd4cae1aaff76787780a3')",1),
 ("(106816, '4ebf72ca78469505060a342732b0ede4cb1a731a762955e79f9d13a36df8ed7d')","(107424, 'f68fcf8a484db365e43fb7636be43e10dfd96f7b0280556a0b5f618211a05888')",1),
 ("(16441344, '0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d')","(16445440, 'c414114764ee30c3d9bd547b535aa69c0c8cf548c158aaae96c9defa08c9b439')",1),
 ("'blocks': 44504","'blocks': 44506",2),
 ("'instructions': 210332","'instructions': 210354",2),
 ('"blocks":44504','"blocks":44506',1),
 ('"instructions":210332','"instructions":210354',1),
 ('new38compactimage','newfce3c16f',7),
 ('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1','heptatorch.currentfce3c16f-adam-f64-inline-state.new-local-original65-diagnostic.v1',1),
 ])
 ast.parse(after)
 basis={
 'RUN_MACHINE64_LOCAL.py':(15821,'718e6f1aa547d78d290d36a329a85eb6af26033bdbd69c6651541b9e68e5b356'),
 'ENTRY.py':(11421,'2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc'),
 'ORIGINAL_MACHINE64_CONTROLLER.py':(43046,'c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345'),
 'ORIGINAL_SUPERVISED65.py':(21943,'127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'),
 'CHECK_COMPLETE_ORIGINAL_HEADER.py':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
 for name,wanted in basis.items():put(ROOT/'basis'/name,read(OLD/'basis'/name,wanted))
 runtime=read(PACKAGE/'source82/tools/current_runtime/source/runtime.hepta',(15868752,'fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac'))
 path=ROOT/'PREPARE_MACHINE64.py';put(path,after.encode())
 relation={'schema':'heptatorch.fce3c16f-machine64.explicit-control-derivation.v1','before_complete_utf8':before,'after_complete_utf8':after,'before':pin(before.encode()),'after':pin(after.encode()),'edits':edits,'whole_forward_and_reverse_equal':True,'basis_complete_bytes_unchanged':basis,'runtime':pin(runtime),'original_four_computational_blocks_and_two_constant_relation_unchanged':True,'resource_policy_unchanged':{'wall_seconds':600,'RLIMIT_AS_bytes':4294967296,'RLIMIT_CPU':[-1,-1],'nice':19},'native_executed':False,'application_models_executed':False,'machine_executed':False}
 put(ROOT/'COMPLETE_PREPARER_INVERSE.json',enc(relation))
 m=types.ModuleType('_fce3c16f_machine_preparer');m.__file__=str(path);exec(compile(after,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);m.main()
 generated=(ROOT/'controls/RUN_MACHINE64_LOCAL.py').read_text()
 original=(OLD/'controls/RUN_MACHINE64_LOCAL.py').read_text()
 # All five extraction specifications, including the already-admitted two-tool block, remain exact.
 def constant(text,name):
  node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
  return ast.literal_eval(node.value)
 assert constant(generated,'BLOCK_SPEC')==constant(original,'BLOCK_SPEC')
 assert constant(generated,'EXPECTED_LIMITS')==constant(original,'EXPECTED_LIMITS')
 for name in ('ORIGINAL_MACHINE64_CONTROLLER.py','ORIGINAL_SUPERVISED65.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'):
  assert (ROOT/'controls'/name).read_bytes()==(OLD/'controls'/name).read_bytes()
 # Any algorithmic difference in the executable wrapper must be an explicit binding substitution.
 runtime_edits=[]
 candidate=original
 pairs=[('Whole new38compactimage','Whole newfce3c16f'),
        (str(BASE/'integration38b5-mov32-v1/package'),str(PACKAGE)),
        (str(BASE/'integration38b5-mov32-v1/native38b5a8b2-mov32-local-v1'),str(NATIVE))]
 for left,right in pairs:
  assert candidate.count(left)==1 and right not in candidate
  candidate=candidate.replace(left,right);runtime_edits.append({'before':left,'after':right,'count':1})
 names=('EXPECTED_COUNTS','EXPECTED_ENTRY','EXPECTED_PROFILE','EXPECTED_REPORT','EXPECTED_BUILD','EXPECTED_IMAGE')
 for name in names:
  old=next(x for x in candidate.splitlines() if x.startswith(name+'='))
  new=next(x for x in generated.splitlines() if x.startswith(name+'='))
  assert candidate.count(old)==1 and old!=new
  candidate=candidate.replace(old,new);runtime_edits.append({'before':old,'after':new,'count':1})
 for left,right,count in [('new38compactimage','newfce3c16f',4),('"blocks":44504','"blocks":44506',1),('"instructions":210332','"instructions":210354',1),('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1','heptatorch.currentfce3c16f-adam-f64-inline-state.new-local-original65-diagnostic.v1',1)]:
  assert candidate.count(left)==count and right not in candidate,(left,candidate.count(left))
  candidate=candidate.replace(left,right);runtime_edits.append({'before':left,'after':right,'count':count})
 assert candidate==generated
 inverse=generated
 for edit in reversed(runtime_edits):assert inverse.count(edit['after'])==edit['count'];inverse=inverse.replace(edit['after'],edit['before'])
 assert inverse==original
 put(ROOT/'COMPLETE_PREVIOUS_EXECUTED_READER_INVERSE.json',enc({'before_complete_utf8':original,'after_complete_utf8':generated,'before':pin(original.encode()),'after':pin(generated.encode()),'edits':runtime_edits,'complete_forward_reverse':True,'original600_4GiB_nice19_unlimitedCPU_and14caps':True}))
 for p,row in WATCH.items():
  st=Path(p).lstat();assert tuple(getattr(st,k) for k in FIELDS)==tuple(row['physical_fields'])
  assert pin(Path(p).read_bytes())=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
 put(ROOT/'DERIVATION_REPORT.json',enc({'status':'PASS_EXACT_F64_BINDINGS_ONLY','inputs':WATCH,'wall_seconds':time.monotonic()-start,'native_executed':False,'machine_executed':False,'all5_extraction_specs_and14caps_unchanged':True,'full_SOURCE_admission':None,'hard_resource_qualification':False}))
 print(json.dumps({'status':'PASS_EXACT_F64_BINDINGS_ONLY','preparer':pin(after.encode()),'reader':pin(generated.encode()),'machine_started':False},sort_keys=True),flush=True)
if __name__=='__main__':main()
