"""Read the existing root diagnostic bytes and bind identical formal source110."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-root-capacity-souget-zero-v1/source/package')
CONTROL=Path('/workspace/heptatorch-root-capacity-souget-zero-v1')
FORMAL=Path('/dev/shm/heptatorch-capacity-souget-zero-formal-v1/formal-combined/package/runtime/current110_capacity_souget_zero')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 old_raw=(SOURCE/'PROFILE.json').read_bytes();new_raw=(FORMAL/'PROFILE.json').read_bytes();old=json.loads(old_raw);new=json.loads(new_raw)
 assert pin(old_raw)==dict(bytes=24537,sha256='4c8afe84c23298b3c329158a2b0e9f57e6587125be3b2ff4bf96a6140bd25f95')
 assert pin(new_raw)==dict(bytes=24579,sha256='6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee')
 assert old['files']==new['files']and old['builder']==new['builder']and old['original14_limits']==new['original14_limits']and len(old['files'])==110
 report_raw=(CONTROL/'NATIVE_BUILD_REPORT.json').read_bytes();r=json.loads(report_raw)
 assert pin(report_raw)==dict(bytes=428417,sha256='a79a41723ef0c2b507cacd1e5b1ca2321b1ce14fbfe4f5414d8a086ef2096b41')
 prep_raw=(CONTROL/'SOURCE_PREPARATION_REPORT.json').read_bytes();assert pin(prep_raw)==r['source_preparation']
 assert r['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and r['all_inputs_unchanged']and r['all14_original_limits']==new['original14_limits']
 assert len(r['processes'])==3 and all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr']['bytes']==0 for x in r['processes'])
 watched={x['path']:x for x in r['watched_inputs']};rows=[]
 for n,expected in sorted(old['files'].items()):
  a=(SOURCE/n).read_bytes();b=(FORMAL/n).read_bytes();assert a==b and pin(a)==expected
  row=watched[str(SOURCE/n)];assert {k:row[k]for k in('bytes','sha256')}==expected
  rows.append(dict(path=n,**expected))
 assert len(r['complete_source_reads'])==65
 for row in r['complete_source_reads']:assert {k:row[k]for k in('bytes','sha256')}==old['files']['source82/tools/current_runtime/source/'+row['logical']]
 for item in(old['builder'],old['stack_inspector']):
  a=(SOURCE/item['path']).read_bytes();b=(FORMAL/item['path']).read_bytes();assert a==b and pin(a)=={k:item[k]for k in('bytes','sha256')}
 native=Path(r['native']['path']).read_bytes();np=pin(native)
 assert np==dict(bytes=16777216,sha256='ae0a748365284e71d93f7c49d4720d47fcd59c3fed6b8c9063e38e1d883cff9b')=={k:r['native'][k]for k in('bytes','sha256')}
 assert len(native)==new['original14_limits']['image_bytes']and r['image_headroom_bytes']==0 and r['complete64_stack']['maximum_path_bytes']==468608
 output=dict(schema='heptatorch.capacity-souget-zero.root-diagnostic-source-binding.v1',status='PASS_EXISTING_DIAGNOSTIC_BYTES_AND_IDENTICAL_FORMAL_SOURCE',root_build_report=pin(report_raw),root_source_preparation_report=pin(prep_raw),root_original_profile=pin(old_raw),formal_corrected_profile=pin(new_raw),source110=rows,source_files=110,root_actual_source_reads=65,native=np,image_headroom_bytes=0,all14_limits=new['original14_limits'],original_actual_native_processes=3,native_processes_executed_by_this_reader=0,maximum_stack_path_bytes=468608,root_full65_qualification=r['fresh65_qualification'],root_original3043_qualification=r['original3043_qualification'],formal_source_qualification='PASS_SOURCE_AND_BINDINGS_ONLY',formal_fresh65_qualification=None,formal_machine64_qualification=None,formal_original3043_qualification=None)
 dest=ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json'
 with dest.open('xb')as f:f.write(enc(output))
 assert dest.read_bytes()==enc(output);print(json.dumps(dict(status=output['status'],report=pin(enc(output))),sort_keys=True))
if __name__=='__main__':main()
