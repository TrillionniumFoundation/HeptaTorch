"""Adapt only attempt identities/populations in the complete successful v2 checker."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
V2=pathlib.Path('/workspace/heptatorch-source147-stage-repair-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
before=(V2/'VERIFY_ACTUAL_SOURCE147.v2.py').read_bytes()
assert pin(before)==dict(bytes=9162,sha256='94105bd20d51e6f936cccf921c08d7c8dea80ba8cdc315ce209bd067cf00464b')
(ROOT/'inputs/VERIFY_ACTUAL_SOURCE147.v2.py').write_bytes(before)
s=before.decode();edits=[]
def change(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 old=s.encode();at=old.index(a.encode());s=s.replace(a,b);edits.append(dict(offset=at,before=a,after=b,whole_before=pin(old),whole_after=pin(s.encode())))
change("dict(bytes=4812964,sha256='2f974dc8fe6d981e0db1cfcbd39fddc94c1161991eb00601927d88312f609351')","dict(bytes=4902464,sha256='ca7ba17de9b300dbeff3d0c5aca11cc0efaa0fb0be9305c544b8bd17eac90657')")
change("dict(bytes=593336,sha256='30ea13931f3aaa97d36cea287af9724b18fef4730e61ca8dc299e9a553a86255')","dict(bytes=602438,sha256='46d79d19aa632d5d9074b6ed48369358843b12650ca4a4254fc080c421853459')")
change("prepared/'MATERIALIZATION_REQUEST.v2.json'","prepared/'MATERIALIZATION_REQUEST.v3.json'")
change("prepared/'MATERIALIZE_SOURCE147.v2.py'","prepared/'MATERIALIZE_SOURCE147.v3.py'")
change("ns['H']+'/r56-current110-source147-v2.MATERIALIZATION_REQUEST.json'","ns['H']+'/r56-current110-source147-v3.MATERIALIZATION_REQUEST.json'")
change("[spec['previous_source147_failure']['report'],spec['previous_source147_failure']['handoff']]+[spec['query_materialization_report']]","[spec['previous_source147_failure']['report'],spec['previous_source147_failure']['handoff']]+spec['previous_source147_v2_failure']['failure']+[spec['query_materialization_report']]")
change('len(calls)==len(expected_calls)==4025','len(calls)==len(expected_calls)==4118')
change('len(unique)==2018','len(unique)==2058')
change("len(spec['fixed_inputs'])==2003","len(spec['fixed_inputs'])==2043")
change('len(expected_dirs)==29','len(expected_dirs)==31')
change("job='1a2cb1154ce-13a23-25eb'","job='1a2cb203ccc-13a23-278c'")
change('all_ordered_reads=4025,all_unique_input_records=2018,fixed_inputs_read_twice=2003,complete_closed_directories=29','all_ordered_reads=4118,all_unique_input_records=2058,fixed_inputs_read_twice=2043,complete_closed_directories=31')
after=s.encode();value=after
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();at=e['offset'];assert pin(value)==e['whole_after']and value[at:at+len(b)]==b;value=value[:at]+a+value[at+len(b):];assert pin(value)==e['whole_before']
assert value==before
compile(after,'VERIFY_ACTUAL_SOURCE147.v3.py','exec')
(ROOT/'VERIFY_ACTUAL_SOURCE147.v3.py').write_bytes(after)
proof=dict(schema='heptatorch.current110.source147.actual-checker-whole-inverse.v3',before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=after.decode()),edits=edits,whole_inverse_verified=True,original_descriptor_and_publication_predicates_preserved=True,actual_SOURCE_executed=False)
(ROOT/'ACTUAL_CHECKER_WHOLE_INVERSE.json').write_bytes(enc(proof))
print(json.dumps(dict(checker=pin(after),edits=len(edits))))
