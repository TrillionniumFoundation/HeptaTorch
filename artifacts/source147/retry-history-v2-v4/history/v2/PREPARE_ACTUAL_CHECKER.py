#!/usr/bin/env python3
"""Derive the complete original installation checker for the exact v2 attempt."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before=(ROOT/'inputs/VERIFY_ACTUAL_SOURCE147.original.py').read_bytes()
assert pin(before)==dict(bytes=8836,sha256='5feac6e7016105ac684fc177aeb2a96d082a9d59da66ef3cfb7a5a3b2a3d9a58')
s=before.decode();edits=[]
def edit(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old))
 b=s.encode();offset=s.index(old);s=s[:offset]+new+s[offset+len(old):]
 edits.append(dict(offset=offset,old=old,new=new,before=pin(b),after=pin(s.encode())))
edit("out=ROOT/'actual-materialization';prepared=ROOT/'prepared'","out=ROOT/'actual-install';prepared=ROOT/'prepared'")
edit("dict(bytes=4752502,sha256='36897225f461b9bc84b104c367eea8fc054efb1132f5beccca151d77a557fe1e')","dict(bytes=4812964,sha256='2f974dc8fe6d981e0db1cfcbd39fddc94c1161991eb00601927d88312f609351')")
edit("dict(bytes=585215,sha256='319736beade69d97aad2c29bafcca66fe21a1c1716ed02660ea985d9444a7c6c')","dict(bytes=593336,sha256='30ea13931f3aaa97d36cea287af9724b18fef4730e61ca8dc299e9a553a86255')")
edit("prepared/'MATERIALIZATION_REQUEST.json'","prepared/'MATERIALIZATION_REQUEST.v2.json'")
edit("prepared/'MATERIALIZE_SOURCE147.py'","prepared/'MATERIALIZE_SOURCE147.v2.py'")
edit("(ROOT/'transport'/('BUNDLE.part%03d.bin'%i))","(Path('/tmp/heptatorch-source147-stage-repair-v2/transport')/('BUNDLE.part%03d.bin'%i))")
edit("values=ns['decode_bundle'](parts,q);spec,review=ns['preflight'](values,q)","values=ns['decode_bundle'](parts,q);values,retry_review=ns['derive_source147_retry'](values,q);assert pin(ns['enc'](retry_review))==q['retry_derivation'];spec,review=ns['preflight'](values,q);review['retry_derivation']=q['retry_derivation']")
edit("ns['H']+'/r56-current110-source147.REQUEST.json'","ns['H']+'/r56-current110-source147-v2.MATERIALIZATION_REQUEST.json'")
edit("+spec['fixed_inputs']+[spec['query_materialization_report']]","+spec['fixed_inputs']+[spec['previous_source147_failure']['report'],spec['previous_source147_failure']['handoff']]+[spec['query_materialization_report']]")
edit("len(calls)==len(expected_calls)==3965","len(calls)==len(expected_calls)==4025")
edit("len(unique)==1989","len(unique)==2018")
edit("len(spec['fixed_inputs'])==1974","len(spec['fixed_inputs'])==2003")
edit("len(expected_dirs)==28","len(expected_dirs)==29")
edit("out/'H_STATUS.raw.json'","out/'H_STATUS_00.raw.json'")
edit("out/'H_STREAMS.raw.json'","out/'H_STREAMS_00.raw.json'")
edit("job='1a2ca99fda7-13a23-1b48'","job='1a2cb1154ce-13a23-25eb'")
edit("all_ordered_reads=3965,all_unique_input_records=1989,fixed_inputs_read_twice=1974,complete_closed_directories=28","all_ordered_reads=4025,all_unique_input_records=2018,fixed_inputs_read_twice=2003,complete_closed_directories=29")
after=s.encode();back=s
for e in reversed(edits):
 assert pin(back.encode())==e['after'] and back[e['offset']:e['offset']+len(e['new'])]==e['new']
 back=back[:e['offset']]+e['old']+back[e['offset']+len(e['new']):]
 assert pin(back.encode())==e['before']
assert back.encode()==before
compile(after,'VERIFY_ACTUAL_SOURCE147.v2.py','exec')
out=ROOT/'VERIFY_ACTUAL_SOURCE147.v2.py';out.write_bytes(after)
proof=dict(schema='heptatorch.current110.source147.actual-checker-whole-inverse.v2',before=pin(before),after=pin(after),edits=edits,whole_inverse_verified=True,original_descriptor_and_publication_predicates_preserved=True,actual_SOURCE_executed=False)
(ROOT/'ACTUAL_CHECKER_WHOLE_INVERSE.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(checker=pin(after),edits=len(edits))))
