"""Check complete local bytes and full Git readbacks before handing off this route."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/current110_capacity_souget_zero/formal-proof-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,message):
 if not ok:raise AssertionError(message)
def row(path,target):
 b=path.read_bytes();return dict(name=path.name,path=str(path),**pin(b),git_blob_sha=gitsha(b),install_target=target,encoding='utf-8')
def put(name,j):
 b=enc(j);p=ROOT/name
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete ledger output readback')
 return row(p,('tools/current_runtime/current110_capacity_souget_zero/'if name=='DELIVERY_LEDGER.json'else PREFIX+'/')+name)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('mode',choices=['checkpoint','ledger']);args=ap.parse_args()
 formal=json.loads((ROOT/'LOCAL_DELIVERY.json').read_bytes())
 extras=[row(ROOT/n,PREFIX+'/'+n)for n in('FINALIZE_DELIVERY_LEDGER.py','LOCAL_DELIVERY.json','BINARY_COMPLETE_GIT_READBACK.json')]
 files=formal['files']+formal['binary_installations']+extras
 need(len({r['install_target'].casefold()for r in files})==len(files),'unique installation paths including casefold')
 checked=[]
 for r in files:
  b=Path(r['path']).read_bytes();need(pin(b)=={k:r[k]for k in('bytes','sha256')}and gitsha(b)==r['git_blob_sha'],'whole local installation '+r['install_target'])
  if r.get('encoding')=='base64':
   rp=ROOT/'BINARY_COMPLETE_GIT_READBACK.json';receipt=json.loads(rp.read_bytes())
   need(receipt['created_blob_sha']==r['git_blob_sha']and receipt['whole_decoded_bytes_equal']and receipt['canonical_base64_equal_after_whitespace_removal']and receipt['ref_updated']is False,'whole binary Git readback')
  else:
   rp=ROOT/'git-receipts'/(r['git_blob_sha']+'.json');receipt=json.loads(rp.read_bytes())
   need(receipt['whole_utf8_equal']and receipt['fetched_blob_sha']==r['git_blob_sha']and receipt['row']['bytes']==r['bytes']and receipt['row']['sha256']==r['sha256'],'complete UTF8 Git readback')
  checked.append(dict(install_target=r['install_target'],**pin(b),git_blob_sha=r['git_blob_sha'],whole_Git_readback_equal=True,receipt=pin(rp.read_bytes())))
 if args.mode=='checkpoint':
  doc=dict(schema='heptatorch.capacity-souget-zero.complete-git-custody.v1',status='PASS_ALL_COMPLETE_FROZEN_INSTALLATIONS',files=checked,files_count=len(files),total_bytes=sum(r['bytes']for r in files),all_whole_files_checked=True,all_whole_Git_readback_receipts_checked=True,ref_updated=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None)
  result=put('COMPLETE_GIT_CUSTODY_CHECK.json',doc)
 else:
  p=ROOT/'COMPLETE_GIT_CUSTODY_CHECK.json';custody=json.loads(p.read_bytes());need(custody['files']==checked and custody['status']=='PASS_ALL_COMPLETE_FROZEN_INSTALLATIONS','whole completed custody check')
  cr=row(p,PREFIX+'/COMPLETE_GIT_CUSTODY_CHECK.json');receipt=json.loads((ROOT/'git-receipts'/(cr['git_blob_sha']+'.json')).read_bytes());need(receipt['whole_utf8_equal']and receipt['fetched_blob_sha']==cr['git_blob_sha'],'whole custody report Git readback');files.append(cr)
  source=json.loads((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes());bridge=json.loads((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes());binding=json.loads((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes());material=json.loads((ROOT/'ACTUAL_SOURCE_MATERIALIZATION.json').read_bytes())
  need(source['status']=='PASS_SOURCE_AND_BINDINGS_ONLY'and len(source['negative_controls'])==8 and source['measured_external_calls']==26596 and source['aggregate_call_instructions']==51403,'actual complete source preflight')
  need(bridge['status']=='PASS_ORIGINAL12_AND91_PURE_CHECKS_ONLY'and bridge['exit_code']==0 and not bridge['timed_out'],'actual original pure bridge checks')
  need(material['whole_source_files']==110 and material['whole_source_bytes']==33003090 and material['complete_forward_steps']==material['complete_reverse_steps']==67,'actual complete source materialization')
  need(binding['source_files']==110 and binding['native_processes_executed_by_this_reader']==0,'existing root build source binding only')
  doc=dict(schema='heptatorch.capacity-souget-zero.complete-formal-delivery.v1',status='READY_FOR_ROOT_PUBLICATION_AND_ORIGINAL3043',install_target_for_this_ledger='tools/current_runtime/current110_capacity_souget_zero/DELIVERY_LEDGER.json',files=files,files_count=len(files),total_bytes=sum(r['bytes']for r in files),all_complete_Git_readbacks_equal=True,complete_custody_check=cr,workflow='.github/workflows/current110-capacity-souget-zero.yml',workflow_trigger='main exact workflow path',source_files=110,source_bytes=33003090,changed_canonical_source_files=6,unchanged_canonical_source_files=104,source_counts=formal['source_counts'],all64_external_calls=26596,owners_external_calls=66,aggregate_call_instructions=51403,root_profile_metadata_correction='complete original and corrected profile bytes retained; all110 source and builder bytes identical',archive_forward_and_reverse_steps=67,cumulative_changed_archive_members=16,cumulative_unchanged_archive_members=94,source_preflight=dict(pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),status=source['status'],negative_controls=8,whole_adapter_inverse_chains=source['complete_inverse_chains']),original_bridge=dict(pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),status=bridge['status'],tests=12,checks=91,elapsed_seconds=bridge['elapsed_seconds']),existing_root_diagnostic_build=dict(report=binding['root_build_report'],native=binding['native'],fresh_provider_objects=2,reused_complete_objects=62,linked_objects=64,complete_stack_maximum_path_bytes=468608,image_headroom_bytes=0,full_actual_build_owned_by_root=True,independent_source_binding=pin((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes()),native_processes_executed_by_this_formal_delivery=0),original14_limits=binding['all14_limits'],original3043_cases_per_client=3043,original3043_batches_per_client=24,original3043_native_processes_per_client=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,original_numerical_algorithms_unchanged=True,original_clients_unchanged=28,so_uput_included=False,whole_run_speedup_claimed=False,canonical_adoption=False,ref_updated_by_this_agent=False,fresh65_qualification=None,machine64_CI_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
  result=put('DELIVERY_LEDGER.json',doc)
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
