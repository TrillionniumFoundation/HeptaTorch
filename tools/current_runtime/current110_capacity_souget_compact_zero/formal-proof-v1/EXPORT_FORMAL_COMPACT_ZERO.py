"""Export exact compact formal inputs and complete local proofs without qualification transfer."""
import ast,base64,gzip,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'formal-combined/package'
PROOF='tools/current_runtime/current110_capacity_souget_compact_zero/formal-proof-v1/'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 out=ROOT/'formal-delivery';need(not out.exists(),'create-only full delivery');out.mkdir();rows=[];binary=[]
 def add(path,target,encoding='utf-8'):
  raw=path.read_bytes()
  if encoding=='utf-8':need(raw.decode().encode()==raw,'complete UTF8 deliverable')
  dest=out/target;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);need(dest.read_bytes()==raw,'whole exported deliverable')
  row=dict(name=target,path=str(dest),install_target=target,**pin(raw),git_blob_sha=gitsha(raw),encoding=encoding,receipt_root=str(ROOT/'git-receipts'))
  (binary if encoding=='base64'else rows).append(row);return row
 prepared=json.loads((ROOT/'formal-combined/REPORT.json').read_bytes());need(len(prepared['files'])==25,'entire25 formal overlay')
 for row in prepared['files']:
  path=PACKAGE/row['path'];raw=path.read_bytes();need(pin(raw)=={k:row[k]for k in ('bytes','sha256')},'whole prepared input '+row['path']);add(path,row['path'],'base64'if row['path'].endswith('.gz')else'utf-8')
 checker='tests/current110_capacity_souget_compact_zero/CHECK_FORMAL.py';add(PACKAGE/checker,checker)
 proof_files=['DERIVE_FORMAL_CONTROLLERS.py','PREPARE_FORMAL_COMPACT_ZERO.py','CHECK_FORMAL_COMPACT_ZERO.template.py','FINALIZE_FORMAL_COMPACT_ZERO.py','COMPLETE_PREPARE_FORMAL_COMPACT_ZERO_py_DERIVATION.json','COMPLETE_CHECK_FORMAL_COMPACT_ZERO_template_py_DERIVATION.json','COMPLETE_FINALIZE_FORMAL_COMPACT_ZERO_py_DERIVATION.json','ADD_MACHINE_ENTRY_REHEARSAL.py','COMPLETE_MACHINE_ENTRY_REHEARSAL_DERIVATION.json','EXACT_FORMAL_INPUT_COPIES.json','ACTUAL_SOURCE_PREFLIGHT.json','RUN_LOCAL_BRIDGE_CHECKS.py','COMPLETE_BRIDGE_RUNNER_DERIVATION.json','actual-original-bridge-checks/PROCESS.json','actual-original-bridge-checks/stdout.log','actual-original-bridge-checks/stderr.log','DERIVE_EXISTING_DIAGNOSTIC_BINDING.py','BIND_EXISTING_ROOT_DIAGNOSTIC.py','COMPLETE_DIAGNOSTIC_BINDING_DERIVATION.json','ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json','ROOT_PUBLISHED_COMPLETE_DELIVERY_LEDGER.json','README.md','EXPORT_FORMAL_COMPACT_ZERO.py']
 for name in proof_files:add(ROOT/name,PROOF+name)
 add(ROOT/'formal-combined/REPORT.json',PROOF+'ACTUAL_FORMAL_PREPARATION.json')
 add(ROOT/'actual-materialization/SOURCE_TRANSPLANT_REPORT.json',PROOF+'ACTUAL_SOURCE_MATERIALIZATION.json')
 control=Path('/workspace/heptatorch-root-capacity-souget-compact-zero-v2')
 for name,target in [('SOURCE_PREPARATION_REPORT.json','ROOT_ORIGINAL_SOURCE_PREPARATION_REPORT.json'),('NATIVE_BUILD_V3_REPORT.json','ROOT_ORIGINAL_NATIVE_DIAGNOSTIC_REPORT.json'),('VIEW_COMPLETE_FUNCTION_INVERSE.json','ROOT_SEQUENTIAL_COMPACT_FUNCTION_RELATION.json')]:add(control/name,PROOF+target)
 root_ledger=(ROOT/'ROOT_PUBLISHED_COMPLETE_DELIVERY_LEDGER.json').read_bytes();need(pin(root_ledger)==dict(bytes=351564,sha256='79644ed1e6acb2885b2e6a722a6a1cbf79f5ae4df1b14b9348c8fd4e1eb6d143')and gitsha(root_ledger)=='409aa81ef6bb3413f3bfef84e84fb290a92f5cb6','entire published root semantic and native delivery')
 need(len(binary)==1,'single native inverse gzip');item=binary[0];raw=Path(item['path']).read_bytes();decoded=gzip.decompress(raw);need(len(decoded)<=16000000 and len(json.loads(decoded)['files'])==14,'complete bounded14 inverse chain gzip')
 envelope=dict(schema='heptatorch.compact-zero.formal-complete-inverse-envelope.v1',binary=pin(raw),binary_git_blob_sha=item['git_blob_sha'],decoded=pin(decoded),install_target=item['install_target'],encoding='base64',data_base64=base64.b64encode(raw).decode())
 ep=ROOT/'COMPLETE_OVERLAY_INVERSES.envelope.json';ep.write_bytes(enc(envelope));item['envelope']=add(ep,PROOF+ep.name)
 need(len({x['install_target'].casefold()for x in rows+binary})==len(rows)+len(binary),'unique ordinary installation paths')
 pre=json.loads((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes());bridge=json.loads((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes());binding=json.loads((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes())
 need(pre['status']=='PASS_SOURCE_AND_BINDINGS_ONLY'and len(pre['complete110'])==110 and pre['machine_entry_condition_rehearsal']['positive']['accepted']and len(pre['machine_entry_condition_rehearsal']['negative_controls'])==26,'complete actual formal preflight')
 need(bridge['status']=='PASS_ORIGINAL12_AND91_PURE_CHECKS_ONLY'and binding['status']=='PASS_EXISTING_DIAGNOSTIC_BYTES_AND_IDENTICAL_FORMAL_SOURCE','complete actual original bridge and root diagnostic readback')
 report=dict(schema='heptatorch.compact-zero.formal-complete-local-delivery.v1',status='LOCAL_COMPLETE_CANDIDATE',files=rows,binary_installations=binary,all110_source_bytes=32999990,source_counts=dict(functions=4470,blocks=44442,instructions=210380,units_planned=64),external_calls=26596,aggregate_call_instructions=51403,owners_external_calls=66,complete_inverse_chains=14,full_inverse_steps=61,source_archive_forward_and_reverse_steps=67,all14_limits=pre['all14limits'],profile_byte_identical_to_root=True,local_materializer=pin((ROOT/'actual-materialization/SOURCE_TRANSPLANT_REPORT.json').read_bytes()),local_source_preflight=pin((ROOT/'ACTUAL_SOURCE_PREFLIGHT.json').read_bytes()),local_bridge=pin((ROOT/'actual-original-bridge-checks/PROCESS.json').read_bytes()),existing_root_binding=pin((ROOT/'ACTUAL_EXISTING_ROOT_DIAGNOSTIC_BINDING.json').read_bytes()),workflow='.github/workflows/current110-capacity-souget-compact-zero.yml',original3043_cases_per_client=3043,original3043_batches_per_client=24,original3043_children_per_client=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,canonical_modified=False,old_zero_route_modified=False,native_or_CI_executed=False,fresh65_qualification=None,machine64_qualification=None,original3043_qualification=None,full_pytorch_rewrite_complete=False)
 (ROOT/'LOCAL_DELIVERY.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],UTF8_files=len(rows),binary_files=len(binary),total_bytes=sum(x['bytes']for x in rows+binary),report=pin(enc(report))),sort_keys=True))
if __name__=='__main__':main()
