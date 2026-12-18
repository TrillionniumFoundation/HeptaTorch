from pathlib import Path
import hashlib,json
old=Path('/tmp/HeptaTorch-current-training-union-gate-source-v1/check_source.py').read_bytes()
root=Path('/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1')
edits=[
 ('/tmp/HeptaTorch-current-training-union-gate-source-v1/repository','/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1/repository',1),
 ('tests/current_training_union_strided_v1','tests/current_training_rankn3271_strided_v1',4),
 ('tests/current3168_native_v1/check.py','tests/training_rankn3271_shared_v1/check.py',1),
 ('str(OUT/"shared-source")','str(OUT/"shared-source.json")',1),
 ('(OUT/"shared-source/report.json").read_bytes()','(OUT/"shared-source.json").read_bytes()',1),
 ('heptatorch.current3168.strided56.actual-source-preflight.v1','heptatorch.training-rankn3271.strided56.actual-source-preflight.v1',1),
 ('for before,after,count in reversed(deriv["edits"]):','for edit in reversed(deriv["edits"]):\n   before,after,count=edit["before"],edit["after"],edit["count"]',1),
 ('shared_sources=len(shared["sources"]),production=len(shared["production"])','shared_sources=shared["files"],shared_profile_rejections=len(shared["rejected_profile_controls"])',1),
 ('"shared_sources","production","elapsed_seconds"','"shared_sources","shared_profile_rejections","elapsed_seconds"',1),
]
text=old.decode()
for before,after,count in edits:
 assert text.count(before)==count,(before,text.count(before),count)
 text=text.replace(before,after)
inverse=text
for before,after,count in reversed(edits):
 assert inverse.count(after)==count
 inverse=inverse.replace(after,before)
assert inverse.encode()==old
compile(text,'<complete-source-only-supervisor>','exec')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
proof=dict(original=pin(old),successor=pin(text.encode()),edits=[dict(before=a,after=b,count=n) for a,b,n in edits],whole_original_source_inverse=True,all_original_process_and_90_second_limits_unchanged=True)
(root/'source_check_original.py').write_bytes(old)
(root/'source_check_control.py').write_text(text)
(root/'source-check-control-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_CONTROL_INVERSE',**proof['successor'])))
