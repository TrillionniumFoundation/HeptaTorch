"""Whole-input refusal and actual local atomic no-replace checks; no H."""
import ast,copy,hashlib,json,pathlib,types
P=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
setup=(P/'PREPARE_SOURCE110.py').read_text();assert setup.count('\nbody=')==1
n={'__file__':str(P/'PREPARE_SOURCE110.py'),'__name__':'_inputs'};exec(compile(setup.split('\nbody=')[0],'local_inputs','exec'),n)
data,packet=n['data'],n['packet'];source=(P/'MATERIALIZE_SOURCE110.v2.py').read_bytes();m=types.ModuleType('_check110');exec(compile(source,'materializer','exec'),m.__dict__)
guard={};exec(compile((P.parent/'ORIGINAL_NO_EFFECTS.py').read_bytes(),'guard','exec'),guard)
def defs(s):return {x.name:ast.get_source_segment(s,x)for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
a,b=defs((P/'ORIGINAL_original_installer.py').read_text()),defs(source.decode());helpers=('need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded');assert all(a[k]==b[k]for k in helpers)
checks=[]
def reject(label,q,change=None):
 calls={};effects=guard['NoEffects']()
 def read(r):
  p=r['path'];calls[p]=calls.get(p,0)+1;b=data[p];return change(p,calls[p],b)if change else b
 with effects:
  try:m.derive(read,q)
  except (ValueError,AssertionError):pass
  else:raise AssertionError(label)
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==''
 checks.append(dict(name=label,rejected=True,reads=sum(calls.values()),effects=[]))
q=copy.deepcopy(packet);q['extra']=True;reject('extra-packet-role',q)
q=copy.deepcopy(packet);q['request']['limits']['objects']=65;reject('changed-original64-limit',q)
q=copy.deepcopy(packet);q['request']['native']['bytes']+=1;reject('changed-native-target',q)
q=copy.deepcopy(packet);q['request']['output']+='-other';reject('different-output-root',q)
q=copy.deepcopy(packet);q['patch_inverse_utf8']+=' ';reject('altered-whole-patch-proof',q)
q=copy.deepcopy(packet);q['patch_manifest_utf8']+=' ';reject('altered-whole-client-manifest',q)
target=n['old']['client14']['heptatorch/_tensor.py']['path']
reject('changed-original-client',packet,lambda p,i,b:b+b' 'if p==target else b)
reject('changed-final-input-reread',packet,lambda p,i,b:b+b' 'if p==target and i==2 else b)
inv=json.loads((P/'SOURCE_ADDITIVE_WHOLE_INVERSE.v2.json').read_bytes());assert m.inverse(inv,source)==dict(before=pin(b''),after=pin(source),edits=1)
base=P/'atomic_publication_test_v2';assert not base.exists();base.mkdir()
old=base/'existing';old.mkdir();(old/'sentinel').write_bytes(b'original')
stage=base/'blocked';stage.mkdir();(stage/'sentinel').write_bytes(b'candidate')
try:m.publish(stage,old)
except ValueError:pass
else:raise AssertionError('existing target overwritten')
assert (old/'sentinel').read_bytes()==b'original'and(stage/'sentinel').read_bytes()==b'candidate';checks.append(dict(name='real-local-noreplace-refusal',passed=True))
fresh=base/'fresh';m.publish(stage,fresh);assert not stage.exists()and(fresh/'sentinel').read_bytes()==b'candidate';checks.append(dict(name='real-local-atomic-publish',passed=True))
v=dict(schema='r54.matching-inspection.local-materialization-checks.v1',status='PASS_LOCAL_PREPARATION_REFUSALS_AND_ATOMIC_PUBLISH_ONLY',source=pin(source),packet=pin((P/'PACKET.json').read_bytes()),retained_helpers=list(helpers),additive_whole_source_inverse=True,checks=checks,H_operations=0,native_processes=0,full_SOURCE_admission=None,full3043_qualification=None)
raw=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();out=P/'LOCAL_MATERIALIZATION_CHECKS.v2.json';assert not out.exists();out.write_bytes(raw);assert out.read_bytes()==raw
print(json.dumps(dict(report=pin(raw),checks=len(checks),retained_helpers=len(helpers)),sort_keys=True))
