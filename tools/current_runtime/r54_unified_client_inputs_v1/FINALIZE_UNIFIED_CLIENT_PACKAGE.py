"""Freeze the complete, source-only Client delivery and original launch inverse."""
import ast,base64,copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;D=P/'client-inputs-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def gi(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
oldraw=(P/'client-inputs-parent/CLIENT_MATERIALIZATION_LAUNCH.original.json').read_bytes();old=json.loads(oldraw)
assert pin(oldraw)==dict(bytes=161147,sha256='f5823601a62725be14e7de0a416ca6f097af2ef9a2cf517b900c10a80cb8172f')
source=(D/'MATERIALIZE_CLIENT_INPUTS.py').read_bytes();request=(D/'CLIENT_INPUT_REQUEST.json').read_bytes()
assert pin(source)==dict(bytes=143545,sha256='de1a02fde3062b41377a9b9ae569579bdac5f062fab3999fdc70bccc0865545a')
assert pin(request)==dict(bytes=165137,sha256='e5f2c6d28d95d57f23471966d0b3e97f1064abb9296bf6fa52cb5a76973933d6')
new=copy.deepcopy(old);new['args'][-1]=source.decode();new['stdin']=request.decode();new['idempotency_key']='r54-unified-matching-copy-phase64-client-inputs-materialize-v1'
assert new['args'][:-1]==old['args'][:-1]==['-I','-S','-B','-c']
assert len(request)<1048576 and new['memory_max_bytes']==268435456 and new['timeout_seconds']==35 and new['nice']==19
assert all(new[k]==old[k]for k in old if k not in('args','stdin','idempotency_key'))
changes=[dict(path=['args',4],before=old['args'][4],after=new['args'][4]),dict(path=['stdin'],before=old['stdin'],after=new['stdin']),dict(path=['idempotency_key'],before=old['idempotency_key'],after=new['idempotency_key'])]
restored=copy.deepcopy(new)
for e in reversed(changes):
 target=restored
 for k in e['path'][:-1]:target=target[k]
 key=e['path'][-1];assert target[key]==e['after'];target[key]=e['before']
assert enc(restored)==oldraw
newraw=enc(new);put(D/'MATERIALIZATION_LAUNCH.json',newraw)
relation=dict(schema='r54.unified-client.exact-launch-whole-metadata-inverse.v1',before=dict(**pin(oldraw),whole_utf8=oldraw.decode()),after=dict(**pin(newraw),whole_utf8=newraw.decode()),changes=changes,whole_forward_equal=True,whole_reverse_equal=True,unchanged_fields=sorted(set(old)-{'args','stdin','idempotency_key'}))
put(D/'LAUNCH_WHOLE_METADATA_INVERSE.json',enc(relation))
test=json.loads((D/'LOCAL_MAIN_FILESYSTEM_VERIFICATION.json').read_bytes());resource=test['resource_observation']
assert len(test['cases'])==5 and test['actual_reads']==2038 and test['input_versions']==505 and test['actual_published_files']==20
assessment=dict(schema='r54.unified-client.local-resource-observation-scope.v1',observation=resource,reported_cpu_seconds=resource['user_cpu_seconds']+resource['system_cpu_seconds'],reported_cpu_within_15_seconds=(resource['user_cpu_seconds']+resource['system_cpu_seconds']<=15),production_configured_cpu_seconds=15,production_configured_alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456,production_resource_configuration_unchanged=True,reported_limit_is_not_an_independent_enforcement_proof=True,H_execution_required_for_actual_host_materialization=True,local_filesystem_and_identity_checks_passed=True,H_executed=False,full_SOURCE_admission=None)
put(D/'LOCAL_RESOURCE_SCOPE.json',enc(assessment))
q=json.loads(request);expected=json.loads((D/'EXPECTED_CLIENT_OUTPUTS.json').read_bytes());proof=json.loads((D/'DERIVATION_VERIFICATION.local.json').read_bytes())
contract=dict(schema='r54.unified-client.materializer-producer-contract.v1',status='PREPARED_COMPLETE_CLIENT_MATERIALIZATION_ONLY',controller=pin(source),request=pin(request),launch=pin(newraw),output=q['output'],staging=q['staging'],input_rows=q['input_plan'],input_count=len(q['input_plan']),input_bytes=sum(r['bytes']for r in q['input_plan']),pure_reads=proof['whole_reads'],expected_runtime_reads=2038,output_rows={n:dict(path=q['output']+'/'+n,**v)for n,v in expected.items()},prepared_payloads=17,actual_expected_files=20,resource=q['resources'],whole_factory_inverse=pin((D/'CLIENT_FACTORY_WHOLE_INVERSE.json').read_bytes()),whole_materializer_inverse=pin((D/'CLIENT_MATERIALIZER_WHOLE_INVERSE.json').read_bytes()),whole_launch_inverse=pin(enc(relation)),local_fs_test=pin((D/'LOCAL_MAIN_FILESYSTEM_VERIFICATION.json').read_bytes()),local_resource_scope=pin(enc(assessment)),actual_report=None,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,H_executed=False,model_executed=False,native_executed=False)
put(D/'PRODUCER_CONTRACT.json',enc(contract))
readme='''# Unified Client input materializer

This package derives the complete canonical and matching Client inputs for the actual unified 110-file source endpoint. It first reruns the entire immutable prior Client derivation and checks its actual 248-input / 860-read report, then reruns the unified source producer and checks all 115 inputs / 345 actual reads. It reads every current source payload and every prior Client payload. Both complete Tensor modules differ from the prior matching endpoint only by the 33-byte requires_grad protocol-version selector. All 26 sibling modules and all original model observations remain unchanged.

The executable launch uses the original ai395 interpreter, cwd, isolated flags, environment, nice value, 35-second outer timeout, and 256 MiB limit. The production main retains the original 15-second CPU and 30-second alarm configuration. Only the complete controller, stdin, and create-only idempotency key change; the full original/new launch inverse is included.

The actual local filesystem fixture exercised the complete production main in five separate processes: successful 20-file publication, unchanged rejection of an existing target, rejection of a changed complete input before creation, rejection of an extra historical directory member before creation, and retained 17-file staging plus FAILURE.json after a final-input-read failure. It observed all 2,038 reads, 505 stable input versions, and all 17 exact payloads. The only fixture adapters map fixed logical paths and attach those filesystem aliases to the original loaded modules. No model, native program, or H process ran.

The local resource record is preserved verbatim. It reports CPU usage above 15 seconds despite reporting RLIMIT_CPU=(15,15). This record proves the configured limits and filesystem behavior, not host enforcement of the CPU limit. The H launch does not increase the limit; actual host execution and its outcome remain required.

The complete request has 505 fixed input paths. Five source and historical Client trees must match their exact full inventories before creation and again before atomic publication. Original no-follow, single-link, fsync, create-only atomic publication, and failure-retention helpers remain intact. Every declared input is read and checked again before publication.

All SOURCE, cold, original32, and original3043 qualifications remain null. Prepared outputs cannot be substituted for an actual materialization report. The CURRENT_ASSETS client layer has separately been supplied to the independent Owner/Core producer.
'''
put(D/'README.md',readme.encode())
paths=[]
for f in sorted(D.rglob('*')):
 if f.is_file() and f.name not in('CLIENT_ASSET_LAYER_LEDGER.json','LOCAL_FILE_LEDGER.json','DELIVERY_LEDGER.json') and not f.name.endswith('.zlib'):
  paths.append(f)
paths.extend(P/n for n in('ADAPT_UNIFIED_CLIENT_DERIVE.py','PREPARE_UNIFIED_CLIENT_INPUTS.py','CHECK_UNIFIED_CLIENT_MAIN.v1.py','FINALIZE_UNIFIED_CLIENT_PACKAGE.py','RECONSTRUCT_PARENT_CLIENT_INPUTS.py'))
paths.extend(P/'client-filesystem-tests-v1'/n for n in('RESOURCE_ACTUAL.json','positive.stdout.log','positive.stderr.log','existing-target.stdout.log','existing-target.stderr.log','changed-first-input.stdout.log','changed-first-input.stderr.log','extra-historical-member.stdout.log','extra-historical-member.stderr.log','postwrite-final-read-change.stdout.log','postwrite-final-read-change.stderr.log'))
paths.append(P/'client-filesystem-tests-v1/positive-published/REPORT.json')
paths.append(P/'client-inputs-parent/CLIENT_MATERIALIZATION_LAUNCH.original.json')
paths.append(P/'client-inputs-parent/reconstructed/RECONSTRUCTION_REPORT.json')
rows=[]
for f in paths:
 b=f.read_bytes();b.decode();rows.append(dict(name=f.relative_to(P).as_posix(),local_path=str(f),**pin(b),git_sha=gi(b)))
assert len({r['name']for r in rows})==len(rows)
ledger=dict(schema='r54.unified-client.complete-prepared-local-file-list.v1',files=rows,total_files=len(rows),total_bytes=sum(r['bytes']for r in rows),H_executed=False,full_SOURCE_admission=None)
put(D/'LOCAL_FILE_LEDGER.json',enc(ledger));print(json.dumps(dict(files=len(rows),bytes=ledger['total_bytes'],launch=pin(newraw),controller=pin(source),input_count=len(q['input_plan']),actual_filesystem_cases=len(test['cases']),local_cpu_within15=assessment['reported_cpu_within_15_seconds']),sort_keys=True))
