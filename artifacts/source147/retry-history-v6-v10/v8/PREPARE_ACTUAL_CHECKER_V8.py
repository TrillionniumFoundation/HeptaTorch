from pathlib import Path
import ast,json,hashlib
w=Path('/tmp/heptatorch-source147-physical-transfer-repair-v8/working')
old=Path('/tmp/heptatorch-source147-query-context-repair-v6/working/VERIFY_ACTUAL_SOURCE147.v6.py').read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
raw=old;edits=[]
def change(a,b,repeat=1):
 global raw
 a,b=a.encode(),b.encode();assert raw.count(a)==repeat,(a,raw.count(a))
 for unused in range(repeat):
  i=raw.index(a);after=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(after)));raw=after
change("dict(bytes=6500831,sha256='70c56be6d9a88953efef2668e1119bc8eb8b67c344f4c7a437eb9fce5b9d38cb')","dict(bytes=6684714,sha256='45b0ea8f908ab1a667a15d9134f76f76f3cd7b545177eada280597f301eacda6')")
change("dict(bytes=779731,sha256='4a9e57d74dd62e5c52dec9fdeccf25577d44b9b8033f4ef7a6bc393a657b0fd7')","dict(bytes=795354,sha256='fb596f7496269ad1e5a3bda5df230c1f143da2b62c3accd8de852b56a7d2728e')")
change("MATERIALIZATION_REQUEST.v6.json","MATERIALIZATION_REQUEST.v8.json")
change("MATERIALIZE_SOURCE147.v6.py","MATERIALIZE_SOURCE147.v8.py")
change("r56-current110-source147-v6.MATERIALIZATION_REQUEST.json","r56-current110-source147-v8.REQUEST.json")
change("+spec['previous_source147_v5_failure']['failure']+","+spec['previous_source147_v5_failure']['failure']+spec['previous_source147_v6_failure']['failure']+spec['previous_source147_v7_failure']['failure']+[spec['previous_source147_v7_failure']['complete_static_verification']]+")
for a,b in [('len(expected_calls)==6495','len(expected_calls)==6686'),('len(unique)==2180','len(unique)==2262'),("len(spec['fixed_inputs'])==2165","len(spec['fixed_inputs'])==2247"),('len(expected_dirs)==38','len(expected_dirs)==42'),("job='1a2cb6f4ab6-13a23-3047'","job='1a2cbafd830-13a23-38cf'"),('all_ordered_reads=6495','all_ordered_reads=6686'),('all_unique_input_records=2180','all_unique_input_records=2262'),('fixed_inputs_read_twice=2165','fixed_inputs_read_twice=2247'),('complete_closed_directories=38','complete_closed_directories=42')]:change(a,b)
ast.parse(raw);back=raw
for e in reversed(edits):
 i=e['offset'];a,b=e['before'].encode(),e['after'].encode();assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old
(w/'VERIFY_ACTUAL_SOURCE147.v8.py').write_bytes(raw)
(w/'ACTUAL_CHECKER_WHOLE_INVERSE.json').write_bytes(enc(dict(schema='source147-actual-install-checker-v6-to-v8-entire-inverse-v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_nine_field_and_ordered_predicates_preserved=True)))
print(json.dumps(dict(checker=pin(raw),edits=len(edits))))
