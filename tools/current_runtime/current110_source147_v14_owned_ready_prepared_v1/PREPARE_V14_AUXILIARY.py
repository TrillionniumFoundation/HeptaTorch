"""Bind v14 controls; release only the verified, already terminated v13 unit."""
from pathlib import Path
import ast,hashlib,json
W=Path(__file__).resolve().parent
OLD=Path('/tmp/heptatorch-source147-v13-live-recovery/working')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
def transform(old,changes,name):
 raw=old;edits=[]
 for a,b in changes:
  a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));at=raw.index(a);new=raw[:at]+b+raw[at+len(a):];edits.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
 ast.parse(raw);back=raw
 for e in reversed(edits):
  a,b=e['before'].encode(),e['after'].encode();at=e['offset'];assert pin(back)==e['whole_after']and back[at:at+len(b)]==b;back=back[:at]+a+back[at+len(b):];assert pin(back)==e['whole_before']
 assert back==old;save(W/name,raw);save(W/(name+'.WHOLE_INVERSE.json'),enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_predicates_preserved=True)));return raw
old=(OLD/'RELEASE_TERMINATED_V12_UNIT.py').read_bytes()
changes=[('r56-current110-source147-controls-v12','r56-current110-source147-controls-v13'),('r56-current110-source147-actual-v12/receipts/r56-current110-source147-ci-v1/REQUEST.json','r56-current110-source147-actual-v13/receipts/r56-current110-source147-ci-v1/REQUEST.json'),('r56-current110-source147-actual-v12/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json','r56-current110-source147-actual-v13/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json'),('032cea1e88784d8091ba300bd7b05aef','dc43ad79a575497ea53349cbd889239c'),('exact_dead_original_v12_unit_verified','exact_dead_original_v13_unit_verified'),('PASS_EXACT_TERMINATED_V12_UNIT_NAME_RELEASED','PASS_EXACT_TERMINATED_V13_UNIT_NAME_RELEASED')]
raw=transform(old,changes,'RELEASE_TERMINATED_V13_UNIT.py')
q=json.loads((OLD/'unit-release/LAUNCH.json').read_bytes());q['args']=['-I','-S','-B','-c',raw.decode()];q['idempotency_key']='heptatorch-r56-source147-release-exact-terminated-v13-oom-unit';save(W/'unit-release/LAUNCH.json',enc(q))
old=(OLD/'VERIFY_COMPLETE_BINDING.v13.py').read_bytes();text=old.decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='EXPECTED_MANIFEST'for x in n.targets));before=ast.get_source_segment(text,node);after='EXPECTED_MANIFEST='+repr(pin((W.parent/'derived-values/stage/CONTROL_MANIFEST.json').read_bytes()))
transform(old,[('r56-current110-source147-controls-v13','r56-current110-source147-controls-v14'),('r56-current110-source147-binding-preflight-v13','r56-current110-source147-binding-preflight-v14'),('complete-original-source-prelaunch-binding.v13','complete-original-source-prelaunch-binding.v14'),(before,after)],'VERIFY_COMPLETE_BINDING.v14.py')
q=json.loads((OLD/'prepared/BINDING_LAUNCH.json').read_bytes());q['args'][-1]=q['args'][-1].replace('.v13.py','.v14.py');q['idempotency_key']=q['idempotency_key'].replace('-v13','-v14');save(W/'prepared/BINDING_LAUNCH.json',enc(q))
def defs(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a=(OLD.parent/'derived-values/stage/RUN_SOURCE_CURRENT.py').read_text();b=(W.parent/'derived-values/stage/RUN_SOURCE_CURRENT.py').read_text();aa,bb=defs(a),defs(b);assert aa.keys()==bb.keys()
changes=[]
for variable,name in [('helper_row','AI_SOURCE_IO.py'),('settings_row','IO_BINDINGS.json')]:
 left=variable+'='+repr(dict(path=H+'/r56-current110-source147-controls-v13/'+name,**pin((OLD.parent/'derived-values/stage'/name).read_bytes())))
 right=variable+'='+repr(dict(path=H+'/r56-current110-source147-controls-v14/'+name,**pin((W.parent/'derived-values/stage'/name).read_bytes())))
 changes.append((left,right))
changes.append(('Path("'+H+'/r56-current110-source147-controls-v13")','Path("'+H+'/r56-current110-source147-controls-v14")'))
current=aa['bind_ai_io']
for left,right in changes:assert current.count(left)==1;current=current.replace(left,right)
assert current==bb['bind_ai_io']and {k:v for k,v in aa.items()if k!='bind_ai_io'}=={k:v for k,v in bb.items()if k!='bind_ai_io'}
for left,right in reversed(changes):assert current.count(right)==1;current=current.replace(right,left)
assert current==aa['bind_ai_io']
save(W/'COMPLETE_OUTER_BINDING_ALGORITHM_INVERSE.json',enc(dict(before=dict(pin(aa['bind_ai_io'].encode()),whole_utf8=aa['bind_ai_io']),after=dict(pin(bb['bind_ai_io'].encode()),whole_utf8=bb['bind_ai_io']),only_three_current_control_literals=[dict(before=x,after=y)for x,y in changes],complete_forward_reverse=True,all_other_original_function_and_class_bodies_byte_identical=True)))
for name,count in [('ACTUAL_LOCAL_CHECKS_ORIGINAL26.json',26),('QUERY_CONTEXT_LIFETIME_CHECKS.json',18),('CHILD_PREPARED_LIFETIME_CHECKS.json',12),('PARENT_PREPARED_LIFETIME_CHECKS.json',2),('QUERY_CORE_SCHEDULE_CHECKS.json',3),('PRE_FORK_GC_SHARING_CHECKS.json',4),('OWNED_READY_WAIT_CHECKS.json',8)]:
 result=json.loads((W/name).read_bytes());assert result['check_count']==count and all(x['pass_']for x in result['checks'])
print(json.dumps(dict(status='PASS_EXACT_V14_BINDINGS_AND_DEAD_V13_UNIT_CONTROL',original26_checks=True,release=pin(raw),binding=pin((W/'VERIFY_COMPLETE_BINDING.v14.py').read_bytes()),source_not_executed=True)))
