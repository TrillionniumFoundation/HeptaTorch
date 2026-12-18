import ast,hashlib,json
from pathlib import Path
R=Path('/dev/shm/heptatorch-root-v26');OUT=R/'typed-overlap108-v2';OUT.mkdir(exist_ok=False)
basis=(R/'typed-overlap108/executed.py').read_text();source=basis;edits=[]
def change(old,new):
 global source
 assert source.count(old)==1,(old,source.count(old))
 at=source.index(old);source=source.replace(old,new);edits.append(dict(offset=at,old=old,new=new))
change('/tmp/heptatorch-typed-overlap108-reference-c10d-v1','/tmp/heptatorch-typed-overlap108-reference-c10d-v2')
old="      need(all(t['shape']==shape and t['stride']==canonical(shape)and t['storage_offset']==0 and t['storage_bytes']==2*count for t in clone_before),'actual clone produces complete fresh contiguous geometry from overlapping source')"
new="""      report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,route=route,pattern=name,clones=clone_before)
      for t in clone_before:
       clone_addresses=[sum(i*s for i,s in zip(coords,t['stride']))for coords in itertools.product(*(range(n)for n in shape))]
       need(t['shape']==shape and t['storage_offset']==0 and t['storage_bytes']==2*count and sorted(clone_addresses)==list(range(count)) and t['words']==leaf_before['words'] and [t['physical_words'][address]for address in clone_addresses]==t['words'],'actual preserve-format clone is independently stored, nonoverlapping dense and a complete exact logical copy; its strides are observed')"""
change(old,new);ast.parse(source);inverse=source
for e in reversed(edits):
 at=e['offset'];assert inverse[at:at+len(e['new'])]==e['new'];inverse=inverse[:at]+e['old']+inverse[at+len(e['new']):]
assert inverse==basis
def pin(s):
 b=s.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
(OUT/'executed.py').write_text(source);(OUT/'failed-v1-basis.py').write_text(basis)
(OUT/'source-inverse.json').write_text(json.dumps(dict(status='PASS_COMPLETE_DIAGNOSTIC_SOURCE_CORRECTION_INVERSE_ONLY',basis=pin(basis),source=pin(source),complete_inverse_equal=True,edits=edits,original_v1_verdict='FAIL',same_case_population=108,same_backward_population=324,actual_Torch_executed=False,reason='The first diagnostic assumed preserve_format clones of every overlapping input have canonical strides. The new diagnostic captures actual strides and checks complete nonoverlapping dense copy semantics instead. It retains the original failure and all actual old observations.'),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE_DIAGNOSTIC_SOURCE_CORRECTION_INVERSE_ONLY',source=pin(source),edits=len(edits)),sort_keys=True))
