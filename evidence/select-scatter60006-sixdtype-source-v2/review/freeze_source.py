from pathlib import Path
import hashlib,json,re,stat,importlib.util
root=Path('/tmp/heptatorch_select_scatter60006_sixdtype_v2')
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def save(path,obj):
 b=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb') as f:f.write(b)
 assert path.read_bytes()==b
 return pin(b)
s=importlib.util.spec_from_file_location('own_six',root/'compose.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
parent=(root/'inputs/aggregate2387-f32.hepta').read_bytes()
candidate=(root/'generated-v1/aggregate.hepta').read_bytes()
_,old,order=m.functions(parent.decode());_,new,neworder=m.functions(candidate.decode())
changed=[n for n in order if old[n]!=new[n]]
assert changed==['rankn_select_scatter60006_base_admit','rankn_select_scatter60006_tensor']
assert order==neworder and len(new)==2387
assert all(old[n].splitlines()[0]==new[n].splitlines()[0] for n in order)
deps=['dtype_width','tensor_dtype','rankn_lookup','rankn_descriptor_valid','rankn_views_admit',
'tosgd_previous_descriptor_valid','tosgd_descriptor_extension','tmv_previous_views_admit',
'u1542_rankn_adview_or_original_descriptor_valid','tosgd_typed_node','rankn_make_descriptor',
'rankn_index_select_admit','ua2019_rankn_descriptor_valid','ua2077_rankn_descriptor_valid',
'tb220_previous_descriptor_valid','u1555_rankn_descriptor_valid','rankn_views_geometry_valid',
'rankn_views_metadata_valid','rankn_copy_contiguous','rankn_copy_same_buffer_bytes',
'rankn_select_backward60003_scatter_element','rankn_clone_common_available','typed_load','typed_store']
assert len(set(deps))==len(deps) and all(n in old for n in deps)
assert all(old[n]==new[n] for n in deps)
body=lambda n:dict(**pin(old[n]),text=old[n])
audit=dict(schema='heptatorch.select-scatter60006.sixdtype-dependency-audit.v2',parent=pin(parent),candidate=pin(candidate),
 functions=2387,unchanged_bodies=2385,changed=changed,all_original_abis_unchanged=True,command=body('command'),
 complete_dependencies={n:body(n) for n in deps},
 exact_public_dtype_codes=[0,1,2,4,5,6],excluded_code=3,widths={'0':4,'1':1,'2':8,'4':8,'5':2,'6':2},
 base_capacity_maximum=262144*8,original_maximum_block_parameters=16,
 mechanisms={'copy_base':'rankn_copy_contiguous copies each logical base element at dtype_width',
 'overwrite_selected':'rankn_select_backward60003_scatter_element retains dynamic width and Bool normalization',
 'descriptor':'unchanged rankn_descriptor_valid and all underlying six-dtype geometry/metadata paths',
 'empty':'unchanged no-read early return before selected scatter; base/source metadata retains actual dtype',
 'inputs':'unchanged public lookup and noAD admission; no input writes introduced'},
 boundaries={'official_sixdtype':None,'official_Version':None,'official_is_view':None,'official_bool_raw_bytes':None,
 'noncanonical_base':'still candidate-domain refusal','dtype_conversion':'not implemented'})
ap=save(root/'review/dependency-audit.json',audit)
files=['compose.py','source_gate.py','inputs/aggregate2387-f32.hepta','inputs/compose-f32.py','inputs/source-gate-f32.py',
'review/generator-whole-inverse.json','review/dependency-audit.json']
files.extend(str(p.relative_to(root)) for p in sorted((root/'generated-v1').rglob('*')) if p.is_file())
files.extend(str(p.relative_to(root)) for p in sorted((root/'repository').rglob('*')) if p.is_file())
assert len(files)==len(set(files))
pins={}
for rel in files:
 p=root/rel;t=p.lstat();assert stat.S_ISREG(t.st_mode) and t.st_nlink==1
 pins[rel]=pin(p.read_bytes())
lock=dict(schema='heptatorch.select-scatter60006.sixdtype-source-lock.v2',parent=pin(parent),candidate=pin(candidate),
 files=pins,wire=60006,functions=2387,changed_functions=changed,unchanged_full_bodies=2385,
 qualification={'source_parse':None,'cold':None,'native':None,'pure':None,'official':None})
lp=save(root/'source-lock.json',lock)
for rel in pins:
 if rel.endswith('.py'):compile((root/rel).read_bytes(),str(root/rel),'exec',dont_inherit=True,optimize=0)
print(json.dumps(dict(status='PASS_TWO_BODY_ABI_AND_SOURCE_FREEZE',candidate=pin(candidate),lock=lp,audit=ap,files=len(files)),sort_keys=True))
