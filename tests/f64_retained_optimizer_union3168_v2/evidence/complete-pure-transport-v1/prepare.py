"""Prepare lossless report transport only after complete actual original gates pass."""
import argparse,hashlib,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('lane',choices=['union3168','joint3368']);ap.add_argument('mode',choices=['native','pure']);args=ap.parse_args()
lanes={
 'union3168':dict(work='/tmp/HeptaTorch-retained96-union3168-source-v1',namespace='tests/f64_retained_optimizer_union3168_v2',native='/tmp/HeptaTorch-union3168-retained96-native-v1',pure='/tmp/HeptaTorch-union3168-retained96-replay-v1'),
 'joint3368':dict(work='/tmp/HeptaTorch-retained96-joint3368-source-v1',namespace='tests/training_joint3368_retained96_v1',native='/tmp/HeptaTorch-training-joint3368-retained96-native-v1',pure='/tmp/HeptaTorch-training-joint3368-retained96-pure-v1')}
cfg=lanes[args.lane];W=Path(cfg['work']);R=W/'repository';P=R/cfg['namespace'];A=P/('evidence/actual-H-'+args.mode+'-v1')
N=Path('/tmp/HeptaTorch-retained96-rankn3271-source-v1/repository/tests/training_rankn3271_retained96_v1/evidence')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def norm(sdk):return sdk.get('structuredContent') or json.loads(''.join(x['text'] for x in sdk['content'] if x['type']=='text'))
def actual_gate(path,mode):
 outer=json.loads((path/'outer-report.json').read_bytes());status=norm(json.loads((path/'authority.json').read_bytes()));streams=norm(json.loads((path/'complete-streams-sdk.json').read_bytes()));control=json.loads((path/'control-runner.json').read_bytes())
 expected='PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS'+('_FULL_RAW_REPLAY' if mode=='pure' else '')
 assert outer['status']==expected and outer['mode']==('replay' if mode=='pure' else 'native') and outer['all_inputs_unchanged'] is True
 assert status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable'] and not status['timed_out'] and not status['cancelled'] and not status['automatic_retry']
 assert streams['stdout']['eof'] and streams['stderr']['eof'] and streams['stdout']['offset']==streams['stderr']['offset']==0 and streams['stderr']['size']==0
 assert streams['stdout']['next_offset']==streams['stdout']['size']==status['log_bytes']['stdout']['stored']
 assert outer['process']==control and control['exit_code']==0 and control['stdout_EOF'] and control['stderr_EOF'] and control['stderr_bytes']==0
 assert not any(control.get(k) for k in ['timed_out','resource_violation','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','execution_error'])
 return outer['report']
observed=actual_gate(A,args.mode)
basis=N/('complete-'+args.mode+'-transport-v1/pack.py');raw=basis.read_bytes()
expect=dict(native=dict(bytes=2277,sha256='24973b79311111197f8dbb36460345bcfb3f2f0ff7f2b4a613ce2f05dc78e754'),pure=dict(bytes=3520,sha256='468d06836d9a388d06b80c8d5820e791c55dd8b6d51c64f0e69420f58d0e3efd'))[args.mode]
assert pin(raw)==expect
text=raw.decode()
source_line=next(x for x in text.splitlines() if x.startswith('SOURCE = '))
output_line=next(x for x in text.splitlines() if x.startswith('OUTPUT = '))
expected_line=next(x for x in text.splitlines() if x.startswith('EXPECTED = '))
out='/tmp/HeptaTorch-retained96-'+args.lane+'-'+args.mode+'-complete-transport-v1'
edits=[(source_line,'SOURCE = Path('+repr(cfg[args.mode]+'/execution/report.json')+')',1),(output_line,'OUTPUT = Path('+repr(out)+')',1),(expected_line,'EXPECTED = '+repr(observed),1)]
if args.mode=='pure':
 native=actual_gate(P/'evidence/actual-H-native-v1','native')
 native_path_line=next(x for x in text.splitlines() if x.startswith('native_path='))
 native_pin_line=next(x for x in text.splitlines() if x.startswith('assert pin(native_raw)=='))
 edits += [(native_path_line,'native_path=Path('+repr(cfg['native']+'/execution/report.json')+')',1),(native_pin_line,'assert pin(native_raw)=='+repr(native),1)]
for before,after,n in edits:
 assert text.count(before)==n and after not in text
 text=text.replace(before,after)
back=text
for before,after,n in reversed(edits):assert back.count(after)==n;back=back.replace(after,before)
assert back.encode()==raw and basis.read_bytes()==raw
compile(text,'complete-original-lossless-report-transport','exec',dont_inherit=True,optimize=0)
E=P/('evidence/complete-'+args.mode+'-transport-v1');E.mkdir(parents=True,exist_ok=False)
(E/'pack.py').write_text(text)
inverse=dict(schema='heptatorch.retained96.complete-report-transport.whole-inverse.v1',status='PASS_WHOLE_ORIGINAL_TRANSPORT_INVERSE',basis_source=str(basis),basis=pin(raw),derived=pin(text.encode()),edits=[dict(before=a,after=b,count=n) for a,b,n in edits],whole_original_inverse=True,observed_report=observed,numerical_gates_unchanged=True,all_raw_report_bytes_preserved=True,original_native_pure_four_metadata_rule_unchanged=True,original_source_reports_not_modified=True,transport_not_yet_executed=True)
(E/'whole-inverse.json').write_text(json.dumps(inverse,sort_keys=True,indent=2)+'\n')
request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',text],cwd='/tmp',cpu_quota_percent=100,memory_max_bytes=1<<30,nice=10,timeout_seconds=180,idempotency_key='heptatorch-retained96-'+args.lane+'-complete-'+args.mode+'-transport-v1-'+observed['sha256'][:8])
(E/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
(E/'prepare.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(dict(status='PREPARED_ONLY_AFTER_ACTUAL_ORIGINAL_GATES_PASS',lane=args.lane,mode=args.mode,request=str(E/'request.json'),whole_report=observed,pack=pin(text.encode()),output=out)))
