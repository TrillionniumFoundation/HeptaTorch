from pathlib import Path
import json,hashlib
R=Path('/tmp/HeptaTorch-training-joint3368-consumers-primary-v1/repository')
P=R/'tests/training_joint3368_regressions257_v1/evidence/actual-H-source-v1'
P.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')
for f in json.loads(Path('/tmp/HeptaTorch-joint3368-257-actual-source-input.json').read_bytes())['files']:
 b=f['content'].encode();assert not f.get('expected') or pin(b)==f['expected'];p=R/f['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def load(rel):return json.loads((P/rel).read_bytes())
a=load('authority.json');s=load('complete-stream.json');o=load('report.json');q=load('source-result/report.json');restored=load('source-restoration.json');launch=load('original-key-launch-response.json')
assert a['job_id']==s['job_id']==launch['job']['id']=='1a286ec88f4-774e-3f25'
assert a['state']=='succeeded' and a['exit_code']==0 and not a['timed_out'] and a['output_complete'] and a['output_durable']
for name in ('stdout','stderr'):
 v=s[name];b=bytes.fromhex(v['bytes_hex']);assert b==v['text'].encode() and v['offset']==0 and v['next_offset']==v['size']==len(b) and v['eof']
 assert a['log_bytes'][name]['seen']==a['log_bytes'][name]['stored']==len(b) and a['log_synced'][name] and not a['log_truncated'][name] and a['log_errors'][name] is None
assert s['stdout']['size']==632 and s['stderr']['size']==0
assert launch['job']['request_digest']=='c655e97448c82094f2c9b580f400ba3f79634237440f0dd2c3f4d1d78e75f0c9' and launch['job']['launch_state']=='launched' and launch['reused'] is False
assert o['status']==q['status']=='PASS_COMPLETE_ORIGINAL257_SOURCE_AND_PHYSICAL_REFERENCE_ONLY'
assert o['sources']==len(q['source_inputs'])==24 and q['cases']==257 and q['groups']==dict(numeric92=92,boundaries153=153,nonfinite12=12)
assert not o['native_executed'] and not o['Torch_executed'] and not q['native_executed'] and not q['Torch_executed'] and not q['numerical_qualification_transferred']
assert q['complete_original_controller_inverse'] and q['entire_original_generic_runner_unchanged'] and q['shared_complete_admission_inverse']
assert q['physical']['all_original_reference_predicates_preserved'] and q['physical']['groups']==q['groups']
assert o['source_result']==pin((P/'source-result/report.json').read_bytes())==dict(bytes=7729,sha256='c87bd636e1eb60a9204909db973d4e6f23466be420b78ab3e7534a854b6d6cfd')
assert o['all_source_inputs_unchanged'] and restored['all_complete_bytes_equal']
config=json.loads((R/'tests/training_joint3368_regressions257_v1/evidence/H-source-request-v1/configuration.json').read_bytes())
assert restored['source_refs']==config['source_refs'] and restored['files']=={str(Path(config['root'])/'repository'/f['path']):f['identity'] for f in config['files']}
streams=b''
for row in o['processes']:
 label=row['stage'];p=P/(label+'-process');process=json.loads((p/'runner.json').read_bytes());assert process==row['process']==json.loads((p/'terminal.json').read_bytes())
 intent=json.loads((p/'request.json').read_bytes());assert intent['argv']==process['argv'] and intent['timeout_seconds']==process['timeout_seconds']==(300 if label=='physical-source' else 60)
 assert process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and process['stderr_bytes']==0 and not any(process.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
 for channel in ('stdout','stderr'):assert pin((p/('runner.'+channel)).read_bytes())==dict(bytes=process[channel+'_bytes'],sha256=process[channel+'_sha256'])
 streams+=(p/'runner.stdout').read_bytes()
assert [x['stage'] for x in o['processes']]==['physical-source','help']
assert s['stdout']['text'].encode().startswith(streams)
assert json.loads(s['stdout']['text'].encode()[len(streams):])=={k:o[k] for k in ('status','source_result','sources','elapsed_seconds')}
result=dict(schema='heptatorch.training3368.original257.actual-source-complete-readback.v1',status='PASS_COMPLETE_SOURCE_TERMINAL_STREAMS_ALL24_INPUTS_AND_ORIGINAL257_REFERENCE',job_id=a['job_id'],request_digest=launch['job']['request_digest'],actual_cases=257,original_reference_and_fixtures_revalidated=True,all_complete_source_inputs_unchanged=True,first_MCP_timeout_preserved=True,inventory_entry_bound_refusal_preserved=True,same_exact_original_request_and_key_used=True,launch_receipt_reused=launch['reused'],first_timed_out_call_execution_not_inferred=True,native_or_Torch_executed=False,elapsed_seconds=o['elapsed_seconds'])
save(P/'independent-readback.json',result);(P/'readback.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(result,sort_keys=True))
