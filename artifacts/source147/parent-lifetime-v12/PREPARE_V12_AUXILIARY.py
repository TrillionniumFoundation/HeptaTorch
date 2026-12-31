"""Bind v12 controls; release only the verified, already terminated v11 unit."""
from pathlib import Path
import ast,hashlib,json
W=Path(__file__).resolve().parent
OLD=Path('/tmp/heptatorch-source147-core-lifetime-v11/working')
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
old=(OLD/'RELEASE_TERMINATED_V10_UNIT.py').read_bytes()
changes=[('r56-current110-source147-controls-v10','r56-current110-source147-controls-v11'),('r56-current110-source147-actual-v10/receipts/r56-current110-source147-ci-v1/REQUEST.json','r56-current110-source147-actual-v11/receipts/r56-current110-source147-ci-v1/REQUEST.json'),('r56-current110-source147-actual-v10/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json','r56-current110-source147-actual-v11/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json'),('46e521f499614872b29fae410c65ee19','2a9bda2f71a348a2a2939af82fa4812d'),('exact_dead_original_v10_unit_verified','exact_dead_original_v11_unit_verified'),('PASS_EXACT_TERMINATED_V10_UNIT_NAME_RELEASED','PASS_EXACT_TERMINATED_V11_UNIT_NAME_RELEASED')]
raw=transform(old,changes,'RELEASE_TERMINATED_V11_UNIT.py')
q=json.loads((OLD/'unit-release/LAUNCH.json').read_bytes());q['args']=['-I','-S','-B','-c',raw.decode()];q['idempotency_key']='heptatorch-r56-source147-release-exact-terminated-v11-oom-unit';save(W/'unit-release/LAUNCH.json',enc(q))
old=(OLD/'VERIFY_COMPLETE_BINDING.v11.py').read_bytes();text=old.decode();node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=='EXPECTED_MANIFEST'for x in n.targets));before=ast.get_source_segment(text,node);after='EXPECTED_MANIFEST='+repr(pin((W.parent/'derived-values/stage/CONTROL_MANIFEST.json').read_bytes()))
transform(old,[('r56-current110-source147-controls-v11','r56-current110-source147-controls-v12'),('r56-current110-source147-binding-preflight-v11','r56-current110-source147-binding-preflight-v12'),('complete-original-source-prelaunch-binding.v11','complete-original-source-prelaunch-binding.v12'),(before,after)],'VERIFY_COMPLETE_BINDING.v12.py')
q=json.loads((OLD/'prepared/BINDING_LAUNCH.json').read_bytes());q['args'][-1]=q['args'][-1].replace('.v11.py','.v12.py');q['idempotency_key']=q['idempotency_key'].replace('-v11','-v12');save(W/'prepared/BINDING_LAUNCH.json',enc(q))
def defs(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a=(OLD.parent/'derived-values/stage/RUN_SOURCE_CURRENT.py').read_text();b=(W.parent/'derived-values/stage/RUN_SOURCE_CURRENT.py').read_text();aa,bb=defs(a),defs(b);assert aa.keys()==bb.keys()
changes=[]
for variable,name in [('helper_row','AI_SOURCE_IO.py'),('settings_row','IO_BINDINGS.json')]:
 left=variable+'='+repr(dict(path=H+'/r56-current110-source147-controls-v11/'+name,**pin((OLD.parent/'derived-values/stage'/name).read_bytes())))
 right=variable+'='+repr(dict(path=H+'/r56-current110-source147-controls-v12/'+name,**pin((W.parent/'derived-values/stage'/name).read_bytes())))
 changes.append((left,right))
changes.append(('Path("'+H+'/r56-current110-source147-controls-v11")','Path("'+H+'/r56-current110-source147-controls-v12")'))
current=aa['bind_ai_io']
for left,right in changes:assert current.count(left)==1;current=current.replace(left,right)
assert current==bb['bind_ai_io']and {k:v for k,v in aa.items()if k!='bind_ai_io'}=={k:v for k,v in bb.items()if k!='bind_ai_io'}
for left,right in reversed(changes):assert current.count(right)==1;current=current.replace(right,left)
assert current==aa['bind_ai_io']
save(W/'COMPLETE_OUTER_BINDING_ALGORITHM_INVERSE.json',enc(dict(before=dict(pin(aa['bind_ai_io'].encode()),whole_utf8=aa['bind_ai_io']),after=dict(pin(bb['bind_ai_io'].encode()),whole_utf8=bb['bind_ai_io']),only_three_current_control_literals=[dict(before=x,after=y)for x,y in changes],complete_forward_reverse=True,all_other_original_function_and_class_bodies_byte_identical=True)))
for name,count in [('ACTUAL_LOCAL_CHECKS_ORIGINAL26.json',26),('QUERY_CONTEXT_LIFETIME_CHECKS.json',16),('CHILD_PREPARED_LIFETIME_CHECKS.json',12),('PARENT_PREPARED_LIFETIME_CHECKS.json',2),('QUERY_CORE_SCHEDULE_CHECKS.json',3)]:
 result=json.loads((W/name).read_bytes());assert result['check_count']==count and all(x['pass_']for x in result['checks'])
print(json.dumps(dict(status='PASS_EXACT_V12_BINDINGS_AND_DEAD_V11_UNIT_CONTROL',original26_checks=True,release=pin(raw),binding=pin((W/'VERIFY_COMPLETE_BINDING.v12.py').read_bytes()),source_not_executed=True)))
