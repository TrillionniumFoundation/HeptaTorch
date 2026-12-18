from pathlib import Path
import hashlib,json
P=Path('/tmp')
original=(P/'HeptaTorch-current3271-strided-native-readback-v1.py').read_text()
text=original
edits=[]
def edit(old,new):
 global text
 assert text.count(old)==1,(old,text.count(old))
 offset=text.index(old)
 edits.append(dict(offset=offset,old=old,new=new))
 text=text[:offset]+new+text[offset+len(old):]
edit("INPUT=Path('/tmp/HeptaTorch-current3271-strided-native-publication-input.json')", "INPUT=Path('/tmp/HeptaTorch-current3271-strided-pure-publication-input.json')")
edit("OUT=Path('/tmp/HeptaTorch-current3271-strided-native-publication-v1')", "OUT=Path('/tmp/HeptaTorch-current3271-strided-pure-publication-v1')")
edit("PREFIX=Path('tests/current_training_rankn3271_strided_v1/evidence/actual-native-v1')", "PREFIX=Path('tests/current_training_rankn3271_strided_v1/evidence/actual-pure-v1')")
edit("assert a['job_id']==stream['job_id']=='1a286bc0fc4-774e-3ce8'", "assert a['job_id']==stream['job_id']=='1a286c4f3f2-774e-3d67'")
edit("assert lines[0]==summary==dict(status='PASS_56_NATIVE_F64_STRIDED_SGD_CASES',cases=56,failed_cases=0,frames=12254,owner_reads=33516)", "assert lines[0]==summary==dict(status='PASS_56_NATIVE_F64_STRIDED_SGD_CASES_FULL_RAW_REPLAY',cases=56,failed_cases=0,frames=12254,owner_reads=33516)")
edit("lines[1]['mode']==outer['mode']=='native'", "lines[1]['mode']==outer['mode']=='replay'")
edit("dict(bytes=42646503,sha256='814baded44ac931efc37061020e0b23b9f501a9c2a9e17ae641cb0f36859ef48')", "dict(bytes=42646520,sha256='04a18643a1918bfd420dfc308d1311a9388b884c5244b4b5acc1ff5b6bf7eae2')")
edit("schema='heptatorch.training-rankn3271.strided56.actual-native-small-readback.v1'", "schema='heptatorch.training-rankn3271.strided56.actual-pure-small-readback.v1'")
edit("status='PASS_ACTUAL56_NATIVE_AUTHORITY_FULL_STREAMS_RESOURCE_AND_WHOLE_REPORT_IDENTITY'", "status='PASS_ACTUAL56_PURE_AUTHORITY_FULL_STREAMS_RESOURCE_AND_WHOLE_REPORT_IDENTITY'")
edit("request_digest='550d2ff289f763d11f6484018c407265734a24930add0faa52f508850700140a'", "request_digest='791f2d0507a20e939a6fa75b981263de4acb7e6b9373f4b238387a85e82a3b6f'")
edit("full_raw_replay='Separate original request job1a286c4f3f2-774e-3d67 is launched; no result inferred here.'", "full_raw_replay='Actual original full 56-case replay succeeded; all 12254 frames and 33516 Owner endpoints passed the unchanged predicates. This small reader validates terminal streams, resource controls and the complete report file identity; the large report is not downloaded here.'")
edit("schema='heptatorch.training-rankn3271.strided56.actual-native-publication.v1',status='ACTUAL_NATIVE_PASS_PURE_SEPARATE'", "schema='heptatorch.training-rankn3271.strided56.actual-pure-publication.v1',status='ACTUAL_NATIVE_AND_FULL_RAW_REPLAY_PASS'")
start=text.index("launch=OUT/'tests/current_training_rankn3271_strided_v1/evidence/H-pure-request-v1/launch.json'")
end=text.index('print(json.dumps(dict(status=',start)
edit(text[start:end],'')
inverse=text
for e in reversed(edits):
 p=e['offset'];assert inverse[p:p+len(e['new'])]==e['new']
 inverse=inverse[:p]+e['old']+inverse[p+len(e['new']):]
assert inverse==original
compile(text,'derived-pure-readback','exec')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,raw):
 if path.exists():assert path.read_bytes()==raw
 else:path.write_bytes(raw)
save(P/'HeptaTorch-current3271-strided-pure-readback-v1.py',text.encode())
proof=dict(schema='heptatorch.strided56.pure-small-reader-complete-inverse.v1',status='PASS_COMPLETE_NATIVE_READER_INVERSE',original=pin(original.encode()),derived=pin(text.encode()),edits=edits,whole_original_recovered=pin(inverse.encode()),native_or_Torch_executed=False)
save(P/'HeptaTorch-current3271-strided-pure-reader-inverse-v1.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({k:v for k,v in proof.items() if k!='edits'},sort_keys=True))
