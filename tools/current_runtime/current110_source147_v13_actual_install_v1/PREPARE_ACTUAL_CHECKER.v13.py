"""Derive v13's complete installation reviewer from the exact v12 reviewer."""
from pathlib import Path
import ast,hashlib,json
w=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def lit(r):return "dict(bytes=%d,sha256='%s')"%(r['bytes'],r['sha256'])
def save(p,b):
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
old=(w/'VERIFY_ACTUAL_SOURCE147.v12.py').read_bytes()
assert hashlib.sha1(b'blob '+str(len(old)).encode()+b'\0'+old).hexdigest()=='16a3398335428220c9257759138452439107bbfe'
current=json.loads(json.loads((w/'actual-install/H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
spec=json.loads((w/'derived-values/metadata/INSTALL_SPEC.json').read_bytes())
history=spec['previous_source147_v12_failure'];added=sum(len(history[k])for k in['controls','failure','memory','partial_children']);verified=sum(len(history[k])for k in['failure','memory','partial_children'])
assert added==54 and verified==27 and len(spec['fixed_inputs'])==2456+added==2510 and len(spec['closed_directories'])==52
changes=[
("dict(bytes=7168717,sha256='4f20650ee40ced4ab50f416a9c2bae0fa8a3d0d7953ad861275d6bf8dfd540d5')",lit(current['report'])),
("dict(bytes=842092,sha256='c7e792d4a87740c4d43b534baccbebefae139fabf6b48ee85d2284b41b4bc4b5')",lit(current['report_compressed'])),
('MATERIALIZATION_REQUEST.v12.json','MATERIALIZATION_REQUEST.v13.json'),
('MATERIALIZE_SOURCE147.v12.py','MATERIALIZE_SOURCE147.v13.py'),
('r56-current110-source147-v12.REQUEST.json','r56-current110-source147-v13.REQUEST.json'),
("+spec['previous_source147_v11_failure']['partial_children']+","+spec['previous_source147_v11_failure']['partial_children']+spec['previous_source147_v12_failure']['failure']+spec['previous_source147_v12_failure']['memory']+spec['previous_source147_v12_failure']['partial_children']+"),
('len(expected_calls)==7205','len(expected_calls)==7340'),
('len(unique)==2471','len(unique)==2525'),
("len(spec['fixed_inputs'])==2456","len(spec['fixed_inputs'])==2510"),
('len(expected_dirs)==50','len(expected_dirs)==52'),
("job='1a2cc13e641-13a23-4651'","job='1a2cc64ffda-13a23-4c02'"),
('all_ordered_reads=7205','all_ordered_reads=7340'),
('all_unique_input_records=2471','all_unique_input_records=2525'),
('fixed_inputs_read_twice=2456','fixed_inputs_read_twice=2510'),
('complete_closed_directories=50','complete_closed_directories=52')]
assert 7205+2*added+verified==7340 and 2471+added==2525
raw=old;edits=[]
for a,b in changes:
 a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));i=raw.index(a);new=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
back=raw
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();i=e['offset'];assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old;ast.parse(raw)
save(w/'VERIFY_ACTUAL_SOURCE147.v13.py',raw)
save(w/'VERIFY_ACTUAL_SOURCE147.v13.py.WHOLE_INVERSE.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_ordered_nine_POSIX_field_and_resource_predicates_preserved=True)))
print(json.dumps(dict(checker=pin(raw),expected_ordered_reads=7340,unique=2525,fixed=2510,dirs=52,edits=len(edits))))
