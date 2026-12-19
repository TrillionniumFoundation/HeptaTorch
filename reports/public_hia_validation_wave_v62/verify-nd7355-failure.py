from pathlib import Path
import json,hashlib,base64
R=Path('/run/heptatorch-root-workbench');B=R/'wave49-evidence/checkout/tests/class_index_common3692_public192_generation3_pure_v1';P=B/'evidence/actual-7355-argv-precondition-failure-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def sdk(p):
 d=rd(p);assert not d.get('isError')
 return (d.get('structuredContent') or json.loads(''.join(x['text'] for x in d['content'] if x['type']=='text'))) if isinstance(d.get('content'),list) else d
authority=sdk(P/'pure-authority-read1-sdk.json');launch=sdk(P/'pure-launch-sdk.json');request=rd(P/'pure-request.json')
assert authority['job_id']==launch['job']['id']=='1a28c6aebcc-774e-7355' and authority['state']=='failed' and authority['exit_code']==1
assert not authority['timed_out'] and not authority['cancelled'] and authority['output_complete'] and authority['output_durable'] and authority['terminal_publication_confirmed']
for k in ['host','executable','args','cwd','idempotency_key']:assert request[k]==launch['job'][k]
assert request==rd(B/'evidence/actual-source-and-pure-request-v1/pure-request.json')
stdout=b'';off=0
for n in [0,16384,32768]:
 page=sdk(P/f'pure-first-stream-final-{n}-sdk.json');assert page['job_id']==authority['job_id'];d=page['stdout'];b=bytes.fromhex(d['bytes_hex']);assert b==d['text'].encode() and d['offset']==off
 off+=len(b);assert d['next_offset']==off and d['size']==40150 and d['eof']==(off==40150);stdout+=b
 e=page['stderr'];assert e['text']==e['bytes_hex']=='' and e['offset']==e['next_offset']==e['size']==0 and e['eof']
assert stdout==(P/'complete-original-stdout.txt').read_bytes() and len(stdout)==40150 and (P/'complete-original-stderr.txt').read_bytes()==b''
for name,size in [('stdout',40150),('stderr',0)]:
 assert authority['log_bytes'][name]=={'seen':size,'stored':size} and authority['log_synced'][name] and not authority['log_truncated'][name] and authority['log_errors'][name] is None
reports={}
for name in ['worker','resource','controller']:
 p=P/f'pure-first-{name}.json';raw=p.read_bytes();x=sdk(P/f'pure-first-{name}-sdk.json')
 assert base64.b64decode(x['data_base64'],validate=True)==raw and x['chunk_sha256']==pin(raw)['sha256'] and x['offset']==0 and x['size']==x['next_offset']==len(raw) and x['eof']
 d=json.loads(raw);assert d['status']=='FAIL_RETAINED';reports[name]=d
worker=reports['worker'];resource=reports['resource'];controller=reports['controller']
assert worker['audit']=={'Torch_import_attempts':0,'process_attempts':0}
for name in ['Torch_executed','native_executed','public_numerical_qualification_granted','process_memory_accessed','reference_recollected','original_fourteen_field_qualification']:assert worker[name] is False
assert worker['complete_pure_source_gate']=={'bytes':544271,'sha256':'d2d98cf07981aa951c6f5caca634b1c486d2aec832d1fdf9db55fd1617783563'}
assert worker['error'].endswith('ValueError: whole actual original controller request\n')
assert resource['independent_reference_join'] is False and resource['process']['exit_code']==1 and resource['process']['timeout_seconds']==3600
assert controller['source-process']['exit_code']==0 and controller['pure-process']['exit_code']==1 and not controller['public_numerical_qualification_granted']
assert json.loads(stdout.splitlines()[-1])==controller
assert set(controller['source-process']['terminal'])==set(controller['pure-process']['terminal'])=={'bytes','sha256'}
native_raw=(P/'actual-original-native-source-request.json').read_bytes();x=sdk(P/'actual-original-native-source-request-sdk.json')
assert base64.b64decode(x['data_base64'],validate=True)==native_raw and x['chunk_sha256']==pin(native_raw)['sha256'] and x['eof']
original=json.loads(native_raw);assert original['argv'][0]=='/usr/bin/python3' and request['executable']=='/usr/bin/python3.12'
reader=(P/'whole-original-native-admission.py').read_bytes();assert reader==(R/'nd-generation3-pure531-source/source/basis-source/native_admission.py').read_bytes()
assert pin(reader)=={'bytes':16240,'sha256':'5eb037d72a9ba5736aba8a7b0c886568bb82888ea0cef576c2aa601a7723513b'}
assert b"'whole actual original controller request'" in reader and b"[sys.executable," in reader
out={'schema':'heptatorch.root-ND7355-complete-failure-review.v1','status':'CONFIRMED_ACTUAL_FAIL_BEFORE_MATHEMATICAL_COMPARISON','actual_job':authority['job_id'],'exit_code':1,'complete_outer_streams':[40150,0],'complete_original_reports':{k:pin((P/f'pure-first-{k}.json').read_bytes()) for k in reports},'all_actual_read_pages_joined':True,'final_outer_result_exact':True,'whole_child_terminal_records_present':False,'whole_child_stdout_segments_qualified':False,'original_native_interpreter':original['argv'][0],'failed_comparison_interpreter':request['executable'],'whole_original_native_reader':pin(reader),'original_source_gate_pass_preserved':True,'separate_static_resource_environment_bug_reached':False,'numeric_qualification':False,'original14_qualification':False}
(R/'wave49-evidence/nd7355-root-review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
