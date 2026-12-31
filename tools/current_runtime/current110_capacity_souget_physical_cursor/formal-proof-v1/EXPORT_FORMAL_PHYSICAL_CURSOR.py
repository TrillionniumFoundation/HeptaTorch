"""Export the complete independently checked physical-cursor formal endpoint."""
import ast,base64,gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORK=Path('/dev/shm/heptatorch-physical-cursor-formal-v1')
PACKAGE=WORK/'formal-combined/package'
CONTROL=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-recovery-v2')
PROOF='tools/current_runtime/current110_capacity_souget_physical_cursor/formal-proof-v1/'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 out=ROOT/'formal-delivery';need(not out.exists(),'create-only entire delivery');out.mkdir();rows=[];binary=[]
 def add(path,target,encoding='utf-8'):
  raw=path.read_bytes()
  if encoding=='utf-8':need(raw.decode().encode()==raw,'whole UTF8 deliverable')
  if target.endswith('.py'):ast.parse(raw);compile(raw,target,'exec')
  dest=out/target;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open('xb')as f:f.write(raw)
  need(dest.read_bytes()==raw,'entire exported byte identity')
  row=dict(name=target,path=str(dest),install_target=target,**pin(raw),git_blob_sha=gitsha(raw),encoding=encoding)
  (binary if encoding=='base64'else rows).append(row);return row
 prepared_raw=(ROOT/'ACTUAL_FORMAL_PREPARATION.json').read_bytes();prepared=json.loads(prepared_raw)
 need((WORK/'formal-combined/REPORT.json').read_bytes()==prepared_raw and len(prepared['files'])==25,'entire actual25 prepared overlay')
 for r in prepared['files']:
  p=PACKAGE/r['path'];raw=p.read_bytes();need(pin(raw)=={k:r[k]for k in('bytes','sha256')}and gitsha(raw)==r['git_sha'],'whole prepared output '+r['path']);add(p,r['path'],'base64'if r['path'].endswith('.gz')else'utf-8')
 add(PACKAGE/'tests/current110_capacity_souget_physical_cursor/CHECK_FORMAL.py','tests/current110_capacity_souget_physical_cursor/CHECK_FORMAL.py')
 proof_files=[
  'DERIVE_FORMAL_CONTROLLERS.py','PREPARE_FORMAL_PHYSICAL_CURSOR.py','CHECK_FORMAL_PHYSICAL_CURSOR.template.py','FINALIZE_FORMAL_PHYSICAL_CURSOR.py','RUN_LOCAL_BRIDGE_CHECKS.py','BIND_EXISTING_ROOT_DIAGNOSTIC.py',
  'COMPLETE_PREPARE_FORMAL_PHYSICAL_CURSOR_py_DERIVATION.json','COMPLETE_CHECK_FORMAL_PHYSICAL_CURSOR_template_py_DERIVATION.json','COMPLETE_FINALIZE_FORMAL_PHYSICAL_CURSOR_py_DERIVATION.json','COMPLETE_RUN_LOCAL_BRIDGE_CHECKS_py_DERIVATION.json','COMPLETE_BIND_EXISTING_ROOT_DIAGNOSTIC_py_DERIVATION.json',
  'RESTORE_FIXED_SOURCE_AND_NATIVE.py','ACTUAL_FIXED_SOURCE_NATIVE_RESTORATION.json','RESTORE_AFTER_RESET_2.py','restoration-after-reset-2/ACTUAL_FIXED_SOURCE_NATIVE_RESTORATION.json',
  'INSTALL_EXACT_FORMAL_PREREQUISITES.py','R54_FIXED_INPUTS.json','EXACT_FORMAL_INPUT_COPIES.json','RUN_FORMAL_READ_CHECKS.py','ACTUAL_LOCAL_READ_CHECKS.json','ACTUAL_FORMAL_PREPARATION.json','ACTUAL_SOURCE_MATERIALIZATION.json','ACTUAL_SOURCE_PREFLIGHT.json','ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json',
  'actual-original-bridge-checks/PROCESS.json','actual-original-bridge-checks/stdout.log','actual-original-bridge-checks/stderr.log','ROOT_SOURCE_DELIVERY_LEDGER.json','EARLY_GIT_READBACK_CUSTODY.json','README.md','EXPORT_FORMAL_PHYSICAL_CURSOR.py']
 for stage in ('materialization','preflight','existing-native-binding'):
  for n in ('PROCESS.json','stdout.log','stderr.log'):proof_files.append('actual-read-checks/'+stage+'/'+n)
 for n in proof_files:add(ROOT/n,PROOF+n)
 add(Path('/workspace/heptatorch-capacity-souget-compact-zero-formal-v1/DELIVERY_LEDGER.json'),PROOF+'PREDECESSOR_FORMAL_DELIVERY_LEDGER.json')
 for n,t in [('SOURCE_PREPARATION_REPORT.json','ROOT_ORIGINAL_SOURCE_PREPARATION_REPORT.json'),('NATIVE_BUILD_REPORT.json','ROOT_ORIGINAL_NATIVE_DIAGNOSTIC_REPORT.json'),('CANONICAL_FUNCTION_INVERSE.json','ROOT_CANONICAL_PHYSICAL_CURSOR_FUNCTION_RELATION.json'),('VIEW_COMPLETE_FUNCTION_INVERSE.json','ROOT_SEQUENTIAL_PHYSICAL_CURSOR_FUNCTION_RELATION.json')]:add(CONTROL/n,PROOF+t)
 root_ledger=(ROOT/'ROOT_SOURCE_DELIVERY_LEDGER.json').read_bytes();need(pin(root_ledger)==dict(bytes=108947,sha256='e98f76f5bface773f77a08a0e6072744c077950f7c658cd515ea61cd0406add7')and gitsha(root_ledger)=='dd38486c68092e865f5f2c762b79a9144a4773c4','entire published root candidate ledger')
 need(len(binary)==1,'one whole inverse binary')
 item=binary[0];raw=Path(item['path']).read_bytes();decoded=gzip.decompress(raw);d=json.loads(decoded)
 need(len(decoded)<=16000000 and len(d['files'])==14,'original complete bounded14 inverse chains')
 envelope=dict(schema='heptatorch.physical-cursor.formal-complete-inverse-envelope.v1',binary=pin(raw),binary_git_blob_sha=item['git_blob_sha'],decoded=pin(decoded),install_target=item['install_target'],encoding='base64',data_base64=base64.b64encode(raw).decode())
 ep=ROOT/'COMPLETE_OVERLAY_INVERSES.envelope.json'
 with ep.open('xb')as f:f.write(enc(envelope))
 item['envelope']=add(ep,PROOF+ep.name)
 need(len({x['install_target'].casefold()for x in rows+binary})==len(rows)+len(binary),'closed unique installed population')
 pre=json.loads((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes());bridge=json.loads((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes());binding=json.loads((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes());materialized=json.loads((ROOT/'ACTUAL_SOURCE_MATERIALIZATION.json').read_bytes())
 need(pre['status']=='PASS_SOURCE_AND_BINDINGS_ONLY'and len(pre['complete110'])==110 and pre['complete110_bytes']==33002167 and pre['complete_inverse_chains']==14 and pre['full_inverse_steps']==61,'complete actual source and inverse population')
 need(pre['machine_entry_condition_rehearsal']['positive']['components']==[True]*4 and len(pre['machine_entry_condition_rehearsal']['negative_controls'])==26 and len(pre['negative_controls'])==8,'complete real strict entry and inverse controls')
 need(bridge['status']=='PASS_ORIGINAL12_AND91_PURE_CHECKS_ONLY'and bridge['actual_test_report']['tests']==12 and bridge['actual_test_report']['checks_count']==91,'whole original12 and91 pure bridge checks')
 need(binding['status']=='PASS_EXISTING_DIAGNOSTIC_BYTES_AND_IDENTICAL_FORMAL_SOURCE'and binding['complete64_actual_object_bytes_read']and binding['complete_link_input_read']and binding['native_processes_executed_by_this_reader']==0,'whole recorded native objects and input')
 need(binding['native']==dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')and binding['image_headroom_bytes']==0,'original16MiB exactly')
 need(materialized['whole_source_files']==110 and materialized['complete_forward_steps']==materialized['complete_reverse_steps']==67 and materialized['complete_reverse_equals_original110'],'all original archive roundtrip')
 report=dict(schema='heptatorch.physical-cursor.formal-complete-local-delivery.v1',status='LOCAL_COMPLETE_CANDIDATE',files=rows,binary_installations=binary,source_candidate_published_head='cb6ed4ae94ed8a3fc5485878d17feebf37b3f232',source_candidate_ledger_git='dd38486c68092e865f5f2c762b79a9144a4773c4',all110_source_bytes=33002167,source_counts=dict(functions=4470,blocks=44444,instructions=210388,units_planned=64),external_calls=26596,aggregate_call_instructions=51403,owners_external_calls=66,complete_inverse_chains=14,full_inverse_steps=61,source_archive_forward_and_reverse_steps=67,all14_limits=pre['all14limits'],profile_byte_identical_to_root=True,local_materializer=pin((ROOT/'ACTUAL_SOURCE_MATERIALIZATION.json').read_bytes()),local_source_preflight=pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),local_bridge=pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),existing_root_binding=pin((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes()),workflow='.github/workflows/current110-capacity-souget-physical-cursor.yml',original3043_cases_per_client=3043,original3043_batches_per_client=24,original3043_children_per_client=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,canonical_modified=False,old_zero_or_compact_endpoint_modified=False,native_or_CI_executed=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
 with (ROOT/'LOCAL_DELIVERY.json').open('xb')as f:f.write(enc(report))
 print(json.dumps(dict(status=report['status'],UTF8_files=len(rows),binary_files=len(binary),total_bytes=sum(x['bytes']for x in rows+binary),report=pin(enc(report)),binary=binary),sort_keys=True))
if __name__=='__main__':main()
