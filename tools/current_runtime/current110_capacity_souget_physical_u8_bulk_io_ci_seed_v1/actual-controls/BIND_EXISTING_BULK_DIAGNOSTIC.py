"""Read the existing root diagnostic bytes and bind identical formal source110."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5/package')
RECORDED_SOURCE=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/source-v5/package')
NATIVE_ROOT=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-io-v1/native-build-v2')
CONTROL=Path('/workspace/heptatorch-physical-cursor-u8-bulk-io-v1')
FORMAL=Path('/dev/shm/heptatorch-physical-cursor-u8-bulk-formal-v1/formal-combined/package/runtime/current110_capacity_souget_physical_u8_bulk_io')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old_raw=(SOURCE/'PROFILE.json').read_bytes();new_raw=(FORMAL/'PROFILE.json').read_bytes();old=json.loads(old_raw);new=json.loads(new_raw)
 assert pin(old_raw)==dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')
 assert pin(new_raw)==dict(bytes=28635,sha256='1ad8afb0c5d8c41fd9d8b4b39b6d671ff8e4158aa641a393c78fc4692571b263')
 assert old_raw==new_raw and old['files']==new['files']and old['builder']==new['builder']and old['original14_limits']==new['original14_limits']and len(old['files'])==110
 report_raw=(CONTROL/'NATIVE_BUILD_REPORT_V2.json').read_bytes();r=json.loads(report_raw)
 assert pin(report_raw)==dict(bytes=388885,sha256='9dcd160bccdd6345ebcddc57f0349b4046423d3dadd4299b55a70b60df0ffcba')
 prep_raw=(CONTROL/'SOURCE_PREPARATION_REPORT_V5.json').read_bytes();assert pin(prep_raw)==r['source_preparation']
 assert r['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and r['all_inputs_unchanged']and r['all14_original_limits']==new['original14_limits']
 assert len(r['processes'])==2 and all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr']['bytes']==0 for x in r['processes'])
 watched={x['path']:x for x in r['watched_inputs']};rows=[]
 for n,expected in sorted(old['files'].items()):
  a=(SOURCE/n).read_bytes();b=(FORMAL/n).read_bytes();assert a==b and pin(a)==expected
  row=watched[str(RECORDED_SOURCE/n)];assert {k:row[k]for k in('bytes','sha256')}==expected
  rows.append(dict(path=n,**expected))
 assert len(r['parent64_objects'])==len(r['complete64_objects'])==64 and r['reused_original_objects']==63
 assert sum(x['fresh_compilation']is True for x in r['complete64_objects'])==1
 original_objects={x['name']:x for x in r['parent64_objects']}
 for x in r['complete64_objects']:
  assert pin((NATIVE_ROOT/'objects'/(x['name']+'.o')).read_bytes())==x['object']
  assert x['source']==old['files']['source82/tools/current_runtime/source/units/'+x['name']+'.hepta']
  if x['fresh_compilation']:
   assert x['name']=='owners'and x['source']==r['processes'][0]['input']and x['object']==r['processes'][0]['stdout']
  else:assert x['source']==original_objects[x['name']]['source']and x['object']==original_objects[x['name']]['object']
 assert len(r['complete_source_reads'])==65
 for row in r['complete_source_reads']:assert {k:row[k]for k in('bytes','sha256')}==old['files']['source82/tools/current_runtime/source/'+row['logical']]
 for item in(old['builder'],old['stack_inspector']):
  a=(SOURCE/item['path']).read_bytes();b=(FORMAL/item['path']).read_bytes();assert a==b and pin(a)=={k:item[k]for k in('bytes','sha256')}
 native=(NATIVE_ROOT/'heptatorch').read_bytes();np=pin(native)
 assert pin((NATIVE_ROOT/'linker.input').read_bytes())==r['processes'][1]['input'] and (NATIVE_ROOT/'linker.stdout').read_bytes()==native
 assert np==dict(bytes=16773120,sha256='951c2c4c36cd2530b650d775b24971465854ce72ba43639ace2a623ac8422a69')=={k:r['native'][k]for k in('bytes','sha256')}
 assert len(native)+4096==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==4096 and r['complete64_stack']['maximum_path_bytes']==468608
 output=dict(schema='heptatorch.capacity-souget-physical-u8-bulk-io.root-diagnostic-source-binding.v1',status='PASS_EXISTING_DIAGNOSTIC_BYTES_AND_IDENTICAL_FORMAL_SOURCE',root_build_report=pin(report_raw),root_source_preparation_report=pin(prep_raw),root_original_profile=pin(old_raw),formal_identical_profile=pin(new_raw),source110=rows,source_files=110,root_actual_source_reads=65,native=np,image_headroom_bytes=4096,complete64_actual_object_bytes_read=True,complete_link_input_read=True,recorded_native_path=r['native']['path'],restored_native_path=str(NATIVE_ROOT/'heptatorch'),original_temporary_entity_continuity_claimed=False,all14_limits=new['original14_limits'],original_actual_native_processes=2,reused_original_objects=63,fresh_original_provider_objects=1,native_processes_executed_by_this_reader=0,maximum_stack_path_bytes=468608,root_full65_qualification=r['fresh65_qualification'],root_original3043_qualification=r['original3043_qualification'],formal_source_qualification='PASS_SOURCE_AND_BINDINGS_ONLY',formal_fresh65_qualification=None,formal_machine64_qualification=None,formal_original3043_qualification=None)
 dest=ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json'
 with dest.open('xb')as f:f.write(enc(output))
 assert dest.read_bytes()==enc(output);print(json.dumps(dict(status=output['status'],report=pin(enc(output))),sort_keys=True))
if __name__=='__main__':main()
