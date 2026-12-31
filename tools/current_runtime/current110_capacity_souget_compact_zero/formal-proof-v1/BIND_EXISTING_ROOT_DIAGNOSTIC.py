"""Read the existing root diagnostic bytes and bind identical formal source110."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-compact-zero-v2/source/package')
CONTROL=Path('/workspace/heptatorch-root-capacity-souget-compact-zero-v2')
FORMAL=Path('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1/formal-combined/package/runtime/current110_capacity_souget_compact_zero')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old_raw=(SOURCE/'PROFILE.json').read_bytes();new_raw=(FORMAL/'PROFILE.json').read_bytes();old=json.loads(old_raw);new=json.loads(new_raw)
 assert pin(old_raw)==dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')
 assert pin(new_raw)==dict(bytes=25880,sha256='1feeb8993cebc2bef0603185d6b9ed93085c4f3320ab0dcb958a4955291bffee')
 assert old_raw==new_raw and old['files']==new['files']and old['builder']==new['builder']and old['original14_limits']==new['original14_limits']and len(old['files'])==110
 report_raw=(CONTROL/'NATIVE_BUILD_V3_REPORT.json').read_bytes();r=json.loads(report_raw)
 assert pin(report_raw)==dict(bytes=428936,sha256='96f8ec6169670a912591a8d2e89dae2e2d91a11ca8d42f4ecf6e088e2a6bcb5a')
 prep_raw=(CONTROL/'SOURCE_PREPARATION_REPORT.json').read_bytes();assert pin(prep_raw)==r['source_preparation']
 assert r['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and r['all_inputs_unchanged']and r['all14_original_limits']==new['original14_limits']
 assert len(r['processes'])==2 and all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr']['bytes']==0 for x in r['processes'])
 watched={x['path']:x for x in r['watched_inputs']};rows=[]
 for n,expected in sorted(old['files'].items()):
  a=(SOURCE/n).read_bytes();b=(FORMAL/n).read_bytes();assert a==b and pin(a)==expected
  row=watched[str(SOURCE/n)];assert {k:row[k]for k in('bytes','sha256')}==expected
  rows.append(dict(path=n,**expected))
 assert len(r['original64_objects'])==len(r['complete64_objects'])==64 and r['reused_original_objects']==63
 assert sum(x['fresh_compilation']is True for x in r['complete64_objects'])==1
 original_objects={x['name']:x for x in r['original64_objects']}
 for x in r['complete64_objects']:
  assert x['source']==old['files']['source82/tools/current_runtime/source/units/'+x['name']+'.hepta']
  if x['fresh_compilation']:
   assert x['name']=='scan3920v1_25'and x['source']==r['processes'][0]['input']and x['object']==r['processes'][0]['stdout']
  else:assert x['source']==original_objects[x['name']]['source']and x['object']==original_objects[x['name']]['object']
 assert len(r['complete_source_reads'])==65
 for row in r['complete_source_reads']:assert {k:row[k]for k in('bytes','sha256')}==old['files']['source82/tools/current_runtime/source/'+row['logical']]
 for item in(old['builder'],old['stack_inspector']):
  a=(SOURCE/item['path']).read_bytes();b=(FORMAL/item['path']).read_bytes();assert a==b and pin(a)=={k:item[k]for k in('bytes','sha256')}
 native=Path(r['native']['path']).read_bytes();np=pin(native)
 assert np==dict(bytes=16773120,sha256='f8098b82879f2259edb98a256c5ba598a12a5d63d93fa8ca2e66b697290babcd')=={k:r['native'][k]for k in('bytes','sha256')}
 assert len(native)+4096==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==4096 and r['complete64_stack']['maximum_path_bytes']==468608
 output=dict(schema='heptatorch.capacity-souget-compact-zero.root-diagnostic-source-binding.v1',status='PASS_EXISTING_DIAGNOSTIC_BYTES_AND_IDENTICAL_FORMAL_SOURCE',root_build_report=pin(report_raw),root_source_preparation_report=pin(prep_raw),root_original_profile=pin(old_raw),formal_identical_profile=pin(new_raw),source110=rows,source_files=110,root_actual_source_reads=65,native=np,image_headroom_bytes=4096,all14_limits=new['original14_limits'],original_actual_native_processes=2,reused_original_objects=63,fresh_original_provider_objects=1,native_processes_executed_by_this_reader=0,maximum_stack_path_bytes=468608,root_full65_qualification=r['fresh65_qualification'],root_original3043_qualification=r['original3043_qualification'],formal_source_qualification='PASS_SOURCE_AND_BINDINGS_ONLY',formal_fresh65_qualification=None,formal_machine64_qualification=None,formal_original3043_qualification=None)
 dest=ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json'
 with dest.open('xb')as f:f.write(enc(output))
 assert dest.read_bytes()==enc(output);print(json.dumps(dict(status=output['status'],report=pin(enc(output))),sort_keys=True))
if __name__=='__main__':main()
