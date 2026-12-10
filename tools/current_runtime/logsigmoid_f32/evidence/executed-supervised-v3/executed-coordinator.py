
from pathlib import Path
import hashlib,json,subprocess,sys,traceback
root=Path('/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch')
out=Path('/home/qq/heptatorch-work/20261210-96be4b2d/logsigmoid1029/supervised-v3')
pool=Path('/home/qq/heptatorch-work/20261210-96be4b2d/oracle-replicas/parallel-v2')
pair=out.parent/'two-cold-v1'
pins={"tools/current_runtime/activation_matrix_execution/run_local.py":"bb4676f10376cd086a3e7342d520bbb8813da68ec9aa35f598a48066078cd394","tools/current_runtime/activation_matrix_execution/read_main_local.py":"e2426da4ffff5659f4d0a15ad41e19135416818a52250d220731ec4c5b4ffb8a","tools/current_runtime/logsigmoid_f32/read_backward_resource.py":"43293ab78cb05d81f5d334e89b336646409954eb66042e610bab25cd422c95ff","tools/current_runtime/logsigmoid_f32/read_lifecycle_v3.py":"3541e6f9670be70ccbc7876e3e5c416f862c451100e42e3a7f0ab3de8d85da1e","tools/current_runtime/logsigmoid_f32/make_spec_v3.py":"7e76e76df57959afe91a6d95f4df7d3ffabf68bb59fb496ccdb2f4b347e4ca02"}
for relative,digest in pins.items():
 assert hashlib.sha256((root/relative).read_bytes()).hexdigest()==digest,relative
pool_report=json.loads((pool/'report.json').read_text())
assert pool_report['status']=='PREPARED_PHYSICALLY_INDEPENDENT_ORACLE_ONLY'
assert pool_report['original_and_replica_regular_inodes_disjoint'] and pool_report['all_private_regular_files_single_link']
out.mkdir()
core=[sys.executable,'-I','-S','-B']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
try:
 for kind,reader in [('lifecycle','tools/current_runtime/logsigmoid_f32/read_lifecycle_v3.py'),('backward-resource','tools/current_runtime/logsigmoid_f32/read_backward_resource.py'),('main','tools/current_runtime/activation_matrix_execution/read_main_local.py')]:
  live=out/('live-'+kind); process=out/('outer-'+kind); spec=out/(kind+'-spec.json')
  print(json.dumps(dict(stage=kind,status='PREPARING_REAL_LOCAL_PROCESS_CHAIN')),flush=True)
  subprocess.run(core+[str(root/'tools/current_runtime/logsigmoid_f32/make_spec_v3.py'),'--kind',kind,'--pair',str(pair),'--python',str(pool/'oracle/bin/python'),'--oracle-lock',str(pool/'strict-oracle.lock'),'--run-output',str(live),'--output',str(spec)],cwd=root,check=True)
  subprocess.run(core+[str(root/'tools/current_runtime/activation_matrix_execution/run_local.py'),'--spec',str(spec),'--expected-spec-sha256',sha(spec),'--output',str(live),'--process-output',str(process),'--expected-wrapper-sha256',pins['tools/current_runtime/activation_matrix_execution/run_local.py']],cwd=root,check=True)
  terminal=process/'process.json';record=json.loads(terminal.read_text())
  subprocess.run(core+[str(root/reader),'--directory',str(live),'--spec',str(spec),'--outer-terminal-status',str(terminal),'--outer-stdout',str(process/'stdout.log'),'--outer-stderr',str(process/'stderr.log'),'--output',str(out/('readback-'+kind)),'--expected-seal-sha256',sha(live/'seal.json'),'--expected-reader-sha256',pins[reader],'--expected-outer-run-id',record['run_id'],'--expected-outer-terminal-sha256',sha(terminal),'--expected-outer-stdout-sha256',sha(process/'stdout.log'),'--expected-outer-stderr-sha256',sha(process/'stderr.log')],cwd=root,check=True)
  result=json.loads((out/('readback-'+kind)/'report.json').read_text())
  rows.append(dict(kind=kind,status=result['status'],physical_report_sha256=sha(out/('readback-'+kind)/'report.json'),source_sha256=result.get('source_sha256'),native_sha256=result.get('native_sha256')))
  (out/'progress.json').write_text(json.dumps(dict(status='RUNNING',completed=rows,full_pytorch_rewrite_complete=False),sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status='PASS_THREE_ACTUAL_SUPERVISED_AND_PHYSICAL_GATES',rows=rows)),flush=True)
 (out/'report.json').write_text(json.dumps(dict(status='PASS_THREE_ACTUAL_SUPERVISED_AND_PHYSICAL_GATES',rows=rows,full_pytorch_rewrite_complete=False),sort_keys=True,indent=2)+'\n')
except BaseException:
 (out/'failure.json').write_text(json.dumps(dict(status='FAIL',stage=kind,completed=rows,traceback=traceback.format_exc()),sort_keys=True,indent=2)+'\n')
 raise
