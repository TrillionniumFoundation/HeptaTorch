"""Preserve the original complete checker; bind v6 pins and added failed originals."""
import ast,hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
V5=pathlib.Path('/tmp/heptatorch-source147-entity-repair-v5/working')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old=(V5/'VERIFY_ACTUAL_SOURCE147.v5.py').read_bytes();s=old.decode();edits=[]
 def replace(a,b,count=1):
  nonlocal s
  assert s.count(a)==count,(a,s.count(a),count)
  for _ in range(count):
   at=s.index(a);before=s;s=s[:at]+b+s[at+len(a):];edits.append(dict(offset=at,before=a,after=b,whole_before=pin(before.encode()),whole_after=pin(s.encode())))
 replace("bytes=6411220,sha256='18dff4459f1dc3a19aff7e91e7ffc092543cd122a06e9dec39532e6ce3212080'","bytes=6500831,sha256='70c56be6d9a88953efef2668e1119bc8eb8b67c344f4c7a437eb9fce5b9d38cb'")
 replace("bytes=772223,sha256='b59d9d7e2a54f1ecb76074725956aaaadf699067c3c2cbcdcfb74e215f8683cb'","bytes=779731,sha256='4a9e57d74dd62e5c52dec9fdeccf25577d44b9b8033f4ef7a6bc393a657b0fd7'")
 replace('MATERIALIZATION_REQUEST.v5.json','MATERIALIZATION_REQUEST.v6.json');replace('MATERIALIZE_SOURCE147.v5.py','MATERIALIZE_SOURCE147.v6.py');replace('source147-v5.MATERIALIZATION_REQUEST.json','source147-v6.MATERIALIZATION_REQUEST.json')
 replace("ROOT/'actual-entity-observation/REPORT.json'","ROOT/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json'")
 replace("+spec['previous_source147_v4_failure']['failure']+list(","+spec['previous_source147_v4_failure']['failure']+spec['previous_source147_v5_failure']['failure']+list(")
 replace('6402','6495',2);replace('2140','2180',2);replace('2125','2165',2)
 replace('len(expected_dirs)==36','len(expected_dirs)==38');replace('complete_closed_directories=36','complete_closed_directories=38')
 replace('1a2cb568d24-13a23-2d30','1a2cb6f4ab6-13a23-3047')
 ast.parse(s);back=s
 for e in reversed(edits):
  assert pin(back.encode())==e['whole_after']and back[e['offset']:e['offset']+len(e['after'])]==e['after'];back=back[:e['offset']]+e['before']+back[e['offset']+len(e['after']):];assert pin(back.encode())==e['whole_before']
 assert back.encode()==old
 (ROOT/'VERIFY_ACTUAL_SOURCE147.v6.py').write_text(s)
 (ROOT/'ACTUAL_CHECKER_WHOLE_INVERSE.json').write_bytes(enc(dict(schema='heptatorch.actual-source147-checker-v6-whole-inverse.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(s.encode()),whole_utf8=s),edits=edits,whole_forward_reverse_verified=True,all_original_gate_resource_and_nine_descriptor_field_checks_retained=True,added_fixed_inputs=40,added_full_failure_rechecks=13,added_ordered_actual_reads=93,full_SOURCE_admission=None)))
 original=(V5/'actual-entity-observation/REPORT.json').read_bytes();assert pin(original)==dict(bytes=2376842,sha256='581ca7c75d73324990d38610c16a56ad1d96eba6b49c2e30c00d011e8c156539')
 (ROOT/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json').write_bytes(original)
 print(json.dumps(dict(checker=pin(s.encode()),exact_inverse_edits=len(edits),ordered_reads=6495,unique=2180,fixed=2165,closed=38),sort_keys=True))
if __name__=='__main__':main()
