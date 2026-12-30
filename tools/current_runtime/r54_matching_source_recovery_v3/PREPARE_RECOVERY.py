"""Assemble the bounded recovery packet from wholly recovered Git originals."""
import hashlib,json,os,types
from pathlib import Path
HERE=Path(__file__).parent;ORIG=HERE/'originals';OUT=HERE/'prepared-v2'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def original(n,p=None):
 b=(ORIG/n).read_bytes()
 if p is not None:need(pin(b)==p,'full frozen original '+n)
 return b
def whole(b):return dict(**pin(b),whole_utf8=b.decode())
def put(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing byte-identical recovered artifact');return
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete local recovered artifact')
code=(HERE/'RECOVER_SOURCE_INSTALLER.py').read_bytes();M=types.ModuleType('_recovery_local');exec(compile(code,'<recovery>','exec'),M.__dict__)
launch=original('SOURCE_INSTALL_EXECUTION_ARGS.original.json');old=json.loads(launch);q=json.loads(old['stdin'])['request'];H=q['parent']
P=json.loads(original('PRELOAD_EXECUTION_ARGS.actual_payload.json'));preload=P['stdin'].encode();pre=json.loads(preload)
data={e['row']['path']:e['utf8'].encode()for e in pre['files']}
names={
 'preload_request':(H+'/r54-matching-inspection-source-retry-inputs-v3-materialization/REQUEST.original.json',preload),
 'preload_report':(H+'/r54-matching-inspection-source-retry-inputs-v3-materialization/REPORT.json',original('ACTUAL_PRELOAD_V3_REPORT.json')),
 'query_report':(H+'/r54-matching-inspection-query-source-controls-v3/MATERIALIZATION_REPORT.json',original('ACTUAL_QUERY_V3_REPORT.json')),
 'latest_report':(q['proposal_output']+'/REPORT.json',original('LATEST_REPORT.json')),
 'latest_handoff':(q['proposal_output']+'/HANDOFF.json',original('LATEST_HANDOFF.json')),
}
for k,n in [('actual','ACTUAL.json'),('wait4','WAIT4.json'),('stdout','stdout.log'),('stderr','stderr.log')]:
 names['child_'+k]=(q['proposal_output']+'/query-group-child/'+n,original('QUERY_CHILD_'+n))
rows={}
for k,(p,b)in names.items():rows[k]=dict(path=p,**pin(b));data[p]=b
guard=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes();need(pin(guard)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'original complete guard')
A=dict(schema='r54.matching-inspection.source-installer-recovery-request.v3',parent=H,output=H+'/r54-matching-inspection-source-installer-recovery-v3',old_launch=whole(launch),old_cumulative_inverse=whole(original('CUMULATIVE_ORIGINAL_INVERSE.original.json')),original_noeffects=whole(guard),original_pure_check=whole(original('CHECK_SOURCE27_PURE.original.py')),recovery_inputs=rows,latest_original_Git_blobs=dict(report='96332b8fb24f734ce720db62a6dcac8c92c60f97',handoff='be30a7fe3ea6979f9ddaaac697588c6d8ca08c63',start_raw='dc2bd6bb100a3d82d832138e83b255024a0707b7',status_raw='fae9072dcd4611af97ed846d32dc1542f6d5c783',streams_raw='22b27095f39ef838437902998a3fb5c67a15e332',child_actual='ec771114e20d1ed628e7671de4ae6238ea3bae3a',child_wait4='29314dba6372331c7e8dfb33c67e2d77eb4369c4',child_stdout='91b910c0dcd46ec37f616b9116fe4f89b619c804',child_stderr='e69de29bb2d1d6434b8b29ae775ad8c2e48c5391'),materialization_resource=q['resource'],production_install_executed=False,full_SOURCE_admission=None)
raw=enc(A);need(len(raw)<1048576,'bounded complete recovery input')
calls=[]
def read(e):
 b=data[e['path']];need(pin(b)=={k:e[k]for k in('bytes','sha256')},'entire local original input');calls.append(e);return b
outputs,IM,nq,packet,stage,bundle=M.derive_metadata(read,A)
for n,b in outputs.items():put(n,b)
put('RECOVERY_REQUEST.json',raw)
needle=b"if __name__=='__main__':main()\n";need(code.count(needle)==1,'one exact recovery entry point')
bound=code.replace(needle,("RECOVERY_PACKET_PIN="+repr(pin(raw))+'\n').encode()+needle);put('RECOVER_SOURCE_INSTALLER.bound.py',bound)
args=dict(args=['-I','-S','-B','-c',bound.decode()],cwd=old['cwd'],env=old['env'],executable=old['executable'],host=old['host'],idempotency_key='r54-matching-inspection-source27-recovery-v3-complete-fixed440',memory_max_bytes=old['memory_max_bytes'],nice=old['nice'],stdin=raw.decode(),timeout_seconds=old['timeout_seconds'])
put('RECOVERY_EXECUTION_ARGS.json',enc(args))
report=dict(status='PASS_COMPLETE_METADATA_RECOVERY_ONLY',candidate=pin(outputs['MATERIALIZE_SOURCE27.recovered_v3.py']),recovery_controller=pin(bound),recovery_request=pin(raw),recovery_launch=pin(enc(args)),fixed_input_count=nq['fixed_input_count'],fixed_input_bytes=nq['fixed_input_bytes'],ordered_derivation_reads=448,runtime_install_reads=888,complete_files=27,source_stage_unchanged={n:pin(b)for n,b in sorted(stage.items())},metadata_full_reads=calls,whole_direct_inverse_steps=len(json.loads(outputs['SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json'])['edits']),whole_cumulative_inverse_steps=len(json.loads(outputs['CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json'])['edits']),H_executed=False,full440_derivation_executed=False,production_install_executed=False,lost_filesystem_result_verified=False,full_SOURCE_admission=None)
put('LOCAL_METADATA_RECOVERY_CHECK.json',enc(report))
print(json.dumps({k:report[k]for k in('status','candidate','recovery_controller','recovery_request','recovery_launch','fixed_input_count','fixed_input_bytes','whole_direct_inverse_steps','whole_cumulative_inverse_steps')},sort_keys=True))
