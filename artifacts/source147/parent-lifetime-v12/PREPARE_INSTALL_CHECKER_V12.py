from pathlib import Path
import json,hashlib,ast
w=Path(__file__).resolve().parent;oldroot=Path('/tmp/heptatorch-source147-core-lifetime-v11/working')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def lit(r):return "dict(bytes=%d,sha256='%s')"%(r['bytes'],r['sha256'])
def save(p,b):
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
old=(oldroot/'VERIFY_ACTUAL_SOURCE147.v11.py').read_bytes()
prev=json.loads((oldroot/'actual-install/HANDOFF.json').read_bytes());current=json.loads(json.loads((w/'actual-install/H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
spec=json.loads((w.parent/'derived-values/metadata/INSTALL_SPEC.json').read_bytes());oldspec=json.loads((oldroot.parent/'derived-values/metadata/INSTALL_SPEC.json').read_bytes())
history=spec['previous_source147_v11_failure'];added=sum(len(history[k])for k in ['controls','failure','memory','partial_children']);verified=sum(len(history[k])for k in ['failure','memory','partial_children'])
assert added==54 and verified==27 and len(spec['fixed_inputs'])==len(oldspec['fixed_inputs'])+54==2456 and len(spec['closed_directories'])==50
changes=[(lit(prev['report']),lit(current['report'])),(lit(prev['report_compressed']),lit(current['report_compressed'])),('MATERIALIZATION_REQUEST.v11.json','MATERIALIZATION_REQUEST.v12.json'),('MATERIALIZE_SOURCE147.v11.py','MATERIALIZE_SOURCE147.v12.py'),('r56-current110-source147-v11.REQUEST.json','r56-current110-source147-v12.REQUEST.json'),("+spec['previous_source147_v10_failure']['partial_children']+","+spec['previous_source147_v10_failure']['partial_children']+spec['previous_source147_v11_failure']['failure']+spec['previous_source147_v11_failure']['memory']+spec['previous_source147_v11_failure']['partial_children']+"),('len(expected_calls)==7070','len(expected_calls)==7205'),('len(unique)==2417','len(unique)==2471'),("len(spec['fixed_inputs'])==2402","len(spec['fixed_inputs'])==2456"),('len(expected_dirs)==48','len(expected_dirs)==50'),("job='1a2cbf82356-13a23-4307'","job='1a2cc13e641-13a23-4651'"),('all_ordered_reads=7070','all_ordered_reads=7205'),('all_unique_input_records=2417','all_unique_input_records=2471'),('fixed_inputs_read_twice=2402','fixed_inputs_read_twice=2456'),('complete_closed_directories=48','complete_closed_directories=50')]
raw=old;edits=[]
for a,b in changes:
 a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));i=raw.index(a);new=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
back=raw
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();i=e['offset'];assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old;ast.parse(raw)
save(w/'VERIFY_ACTUAL_SOURCE147.v12.py',raw)
save(w/'VERIFY_ACTUAL_SOURCE147.v12.py.WHOLE_INVERSE.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_ordered_nine_POSIX_field_and_resource_predicates_preserved=True)))
print(json.dumps(dict(checker=pin(raw),expected_ordered_reads=7205,unique=2471,fixed=2456,dirs=50)))
