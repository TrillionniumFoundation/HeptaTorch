"""Source-only complete legacy launcher inverse and hook controls."""
import ast,copy,hashlib,importlib.util,json,os,types
from pathlib import Path
R=Path(__file__).resolve().parent
C=Path('/workspace/scratch/c10d27f434b9/build-integration-recovery-v8/original33-execution-source-projection-v1/candidate')
H=Path('/dev/shm/heptatorch-full35-legacy-identities-c10d-v3/repository/tools/current_runtime/successor_image16_v1/full35_legacy_process_identity.py')
L=Path('/dev/shm/heptatorch-full35-legacy-identities-c10d-v3/original-live32/current32')
O=R/'source-controls-v2';O.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def load(p,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
A=load(R/'full35_legacy_process_sources.py','legacy_adapter')
W=load(C/'tools/current_runtime/canonical972_admission/metadata/rewrite.py','original_rewrite')
profile=dict(functions=2831,units=54,source_sha256=A.SOURCE,native_sha256=A.IMAGE)
capture=R/'capture-not-executed'
proofs={};derived={};positive=[];refusals=[]
def reject(label,call):
 try:call()
 except (ValueError,AssertionError,FileNotFoundError) as e:refusals.append(dict(control=label,rejected=True,error=repr(e)))
 else:raise AssertionError('negative accepted '+label)
for relative in A.TARGETS:
 original=(C/relative).read_bytes();raw,proof=A.derive(original,relative,W,profile=profile,identity_path=H,capture_root=capture)
 inv=raw
 for row in reversed(proof['replacements']):
  old,new=row['before'].encode(),row['after'].encode();assert inv.count(new)==1;inv=inv.replace(new,old,1)
 assert inv==original
 p=O/'derived'/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 proofs[relative]=proof;derived[relative]=raw
 positive.append(dict(control='whole fixed launcher inverse',target=relative,changed=proof['changed_definitions']))
 reject('changed complete launcher '+relative,lambda: A.derive(original+b'\n',relative,W,profile=profile,identity_path=H,capture_root=capture))
for label,key,value in [('Boolean functions','functions',True),('wrong function count','functions',2832),('wrong unit count','units',55),('different image','native_sha256','0'*64),('different source','source_sha256','0'*64)]:
 p=dict(profile);p[key]=value
 reject(label,lambda p=p:A.derive((C/A.CURRENT).read_bytes(),A.CURRENT,W,profile=p,identity_path=H,capture_root=capture))
reject('capture inside producer inputs',lambda:A.derive((C/A.CURRENT).read_bytes(),A.CURRENT,W,profile=profile,identity_path=H,capture_root=H.parent/'capture'))
reject('capture enclosing producer inputs',lambda:A.derive((C/A.CURRENT).read_bytes(),A.CURRENT,W,profile=profile,identity_path=H,capture_root=H.parent.parent))
link=R/'source-link';link.symlink_to(H.parent)
reject('producer path through symlink',lambda:A.derive((C/A.CURRENT).read_bytes(),A.CURRENT,W,profile=profile,identity_path=link/H.name,capture_root=capture))
link.unlink()
def module_scope(raw):
 wanted={'definitions','transform','inventory_edits','runner_source'}
 tree=ast.parse(raw);body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
 consts=[n for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {'RUNNER_SHA','ADMISSION_OLD_SOURCE','ADMISSION_OLD_IMAGE'}]
 ns=dict(ast=ast,Path=Path,sha=sha,require=A.need,SOURCE=A.SOURCE,IMAGE=A.IMAGE,FUNCTIONS=2831,UNITS=54)
 exec(compile(ast.fix_missing_locations(ast.Module(body=consts+body,type_ignores=[])),'<whole original source-generator functions>','exec',dont_inherit=True,optimize=0),ns)
 return ns
class Inputs:
 def __init__(self):self.rows={}
 def bind(self,p,digest=None):
  p=Path(p);b=p.read_bytes()
  if digest is not None:assert sha(b)==digest
  self.rows[str(p)]=dict(bytes=len(b),sha256=sha(b));return b
inp=Inputs();ns=module_scope(derived[A.LIVE]);generated,gproof=ns['runner_source'](L,inp)
base=module_scope((C/A.LIVE).read_bytes());base_raw,base_proof=base['runner_source'](L,Inputs())
inverse=generated
for row in reversed(gproof['edits']):
 before,after=bytes.fromhex(row['before_hex']),bytes.fromhex(row['after_hex'])
 assert inverse.count(after)==1;inverse=inverse.replace(after,before,1)
assert inverse==(L/'run.py').read_bytes()
only_extra=generated
for label,old,new in reversed(A.live_generated_rows(H,capture)):
 assert only_extra.count(new.encode())==1;only_extra=only_extra.replace(new.encode(),old.encode(),1)
assert only_extra==base_raw
olddefs,newdefs=W.definitions(base_raw),W.definitions(generated)
assert olddefs.keys()==newdefs.keys() and {n for n in olddefs if olddefs[n]!=newdefs[n]}=={'main'}
assert olddefs['check_actual']==newdefs['check_actual']
gp=O/'generated-run.py';gp.write_bytes(generated)
gm=load(gp,'generated_original_live32_source_only')
assert gm.IMAGE==A.IMAGE and gm.SOURCE==A.SOURCE and gm.HERE==L
assert len(gm.PLAN)==32
assert not capture.exists()
positive.append(dict(control='complete original30229 generated-run inverse and every original class/function outside main',original_bytes=30229,profile_changed_definitions=base_proof['changed_definitions'],additional_changed_definitions=['main'],actual_generated_module_loaded=True,native_processes=0))
# Execute only the additional nested-install wrapper with explicit fake observers.
node=next(n for n in ast.walk(ast.parse(derived[A.CURRENT])) if isinstance(n,ast.FunctionDef) and n.name=='install')
setup=ast.parse('def probe():\n    _original35_legacy_binding = None\n    pass\n').body[0]
setup.body=setup.body[:-1]+[node]+ast.parse('return install').body
events=[];returned=object()
class Observer:
 LEGACY=Path('/explicit-synthetic/legacy.py');__file__='/explicit-synthetic/observer.py'
 def install(self,*args):events.append('original-install');return returned
class Identity:
 def bind_current35(self,*args,**kwargs):events.append('identity-bind');return object()
paths={k:Path('/explicit-synthetic')/k for k in ['bridge.py','lifecycle.py','pytorch_owned_tensor_oracle.py','pytorch_session_oracle.py','pytorch_oracle.py','pytorch_tensor_objects_oracle.py']}
ns=dict(observer=Observer(),original_install=object(),profile=profile,output=Path('/explicit-synthetic/output'),
        original_args=[],_original35_legacy_identity=Identity(),original_paths=paths,Path=Path,hashlib=hashlib,__file__='/explicit-synthetic/launcher.py')
exec(compile(ast.fix_missing_locations(ast.Module(body=[setup],type_ignores=[])),'<explicit synthetic wrapper control>','exec',dont_inherit=True,optimize=0),ns)
f=ns['probe']();assert f({},None,None,None,Path('/explicit-synthetic/image'),Path('/explicit-synthetic/trace')) is returned and events==['original-install','identity-bind']
reject('duplicate original observer installation',lambda:f({},None,None,None,Path('/explicit-synthetic/image'),Path('/explicit-synthetic/trace')))
events.clear();ns['original_args']=['--prepare-only'];f=ns['probe']();assert f({},None,None,None,Path('/explicit-synthetic/image')) is returned and events==['original-install']
positive.append(dict(control='synthetic installation hook preserves exact return, original-before-observer order and prepare-only no capture',actual_numerical_execution=False))
# The original main cleanup/report blocks remain byte-present; finish is after them.
current=derived[A.CURRENT].decode()
assert current.index('_original35_legacy_binding.finish(inner_report')>current.index('args.observer_report.resolve().write_text')
assert generated.index(b'_original35_legacy_binding.finish(args.output')>generated.index(b"save(args.output / 'report.json', report)")
assert generated.count(b'audit.cleanup()')==base_raw.count(b'audit.cleanup()')==1
assert generated.count(b'            check_actual(original, children)\n')==base_raw.count(b'            check_actual(original, children)\n')==1
positive.append(dict(control='both original finally/report/close and original check_actual remain before final identity conjunction'))
dump(O/'source-proofs.json',proofs);dump(O/'generated-run-proof.json',gproof)
report=dict(schema='heptatorch.original35.legacy-process-source-controls.v1',status='PASS_COMPLETE_SOURCE_INVERSES_AND_EXPLICIT_SYNTHETIC_HOOK_CONTROLS_ONLY',
positive=positive,refusals=refusals,positive_count=len(positive),refusal_count=len(refusals),original_targets=list(A.TARGETS),original_generated_runner_bytes=30229,
native_processes=0,Torch_processes=0,original35_executed=False,original32_executed=False,all_original_predicates_and_cleanup_retained=True,
producer=dict(bytes=len((R/'full35_legacy_process_sources.py').read_bytes()),sha256=sha((R/'full35_legacy_process_sources.py').read_bytes())))
dump(O/'report.json',report);print(json.dumps({k:report[k] for k in ['status','positive_count','refusal_count','native_processes','Torch_processes']}))
