from pathlib import Path
import ast,hashlib,json

r=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
old=(r/'CHECK_PHYSICAL_CACHE_V1.py').read_bytes()
assert pin(old)==dict(bytes=27092,sha256='54448bb41b49cb15e75f9b6aa36a450f4c1fab8df0194380f128bdcc23b47a08')
s=old.decode()
changes=[]
def replace_once(a,b,reason):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
    changes.append(dict(before=a,after=b,reason=reason))
replace_once("physical-cache-v1/model-v1'","physical-cache-v1/model-v2'",'Separate complete output directory from the actual failed first run.')
replace_once("'all-inactive-7-False'),\n               ('wrong-page-mask'","'actual-view-requires-0'),\n               ('wrong-page-mask'",'The physical cursor retains its own stride. The existing active view witness actually uses the corrupted logical cursor; the separately preserved probe rejected this mutant.')
replace_once("new.replace('branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit)','jump scan_advance(v17,v18,v19,sv_limit)')","new.replace('branch v29 b6(v17,v18,v19) scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)','jump scan_advance(v17,v18,v19,sv_limit,sv_active_logical,sv_active_physical)')",'Adapt the existing skip-active-view mutation to the actual six-argument block edge; the old four-argument edge no longer exists in the candidate.')
replace_once('heptatorch.view-sync-physical-cursor.complete-source-model-proof.v1','heptatorch.view-sync-physical-cursor.complete-source-model-proof.v2','Identify the corrected witness and edge mutation version.')
replace_once('heptatorch.view-sync-physical-cursor.actual-complete-source-model.v1','heptatorch.view-sync-physical-cursor.actual-complete-source-model.v2','Identify the corrected witness and edge mutation version.')
replace_once('PHYSICAL_CACHE_MODEL_V1_REPORT.json','PHYSICAL_CACHE_MODEL_V2_REPORT.json','Keep the failed first terminal records separate.')
new=s.encode();ast.parse(s)
back=s
for c in reversed(changes):
    assert back.count(c['after'])==1,c
    back=back.replace(c['after'],c['before'])
assert back.encode()==old
wrapper=(r/'RUN_MODEL_V1.py').read_bytes()
new_wrapper=wrapper.replace(b'CHECK_PHYSICAL_CACHE_V1.py',b'CHECK_PHYSICAL_CACHE_V2.py').replace(b'PHYSICAL_CACHE_MODEL_V1',b'PHYSICAL_CACHE_MODEL_V2')
assert new_wrapper.replace(b'CHECK_PHYSICAL_CACHE_V2.py',b'CHECK_PHYSICAL_CACHE_V1.py').replace(b'PHYSICAL_CACHE_MODEL_V2',b'PHYSICAL_CACHE_MODEL_V1')==wrapper
ast.parse(new_wrapper)
candidate=(r/'CANDIDATE.hepta').read_bytes()
assert pin(candidate)==dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')
inverse=dict(schema='heptatorch.physical-cursor-model-v2.complete-controller-inverse.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(new),whole_utf8=s),changes=changes,wrapper_before=dict(pin(wrapper),whole_utf8=wrapper.decode()),wrapper_after=dict(pin(new_wrapper),whole_utf8=new_wrapper.decode()),actual_candidate=pin(candidate),candidate_changed=False,all_original_279_cases_retained=True,all_original_9_fault_types_retained=True,additional_guard_fault_type_retained=True,original_cpu_seconds=60,original_wall_seconds=90,original_address_space_bytes=1<<30,actual_v1_failure=json.loads((r/'PHYSICAL_CACHE_MODEL_V1_PROCESS.json').read_bytes()),actual_wrong_stride_probe=json.loads((r/'WRONG_STRIDE_WITNESS_PROBE.json').read_bytes()),full_reverse_byte_equality=True)
for name,data in [('CHECK_PHYSICAL_CACHE_V2.py',new),('RUN_MODEL_V2.py',new_wrapper),('MODEL_V2_COMPLETE_CONTROLLER_INVERSE.json',enc(inverse))]:
    path=r/name
    assert not path.exists(),name
    path.write_bytes(data)
    assert path.read_bytes()==data
    print(json.dumps(dict(name=name,**pin(data)),sort_keys=True))
