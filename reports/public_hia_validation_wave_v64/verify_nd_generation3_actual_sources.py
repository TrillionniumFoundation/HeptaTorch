from pathlib import Path
import base64,hashlib,json
R=Path('/run/heptatorch-root-workbench');C=R/'wave49-evidence/checkout'
V=C/'tests/class_index_common3692_public192_generation3_pure_v2'
P=V/'evidence/actual-source-and-pure-request-v2';L=V/'evidence/actual-pure-launch-v2'
Q=C/'tests/class_index_common3692_reference_generation3_admission_v1/evidence/actual-H-source88-v1'
S=R/'nd-generation3-pure534-source'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def sdk(p):
 d=rd(p);assert not d.get('isError')
 return (d.get('structuredContent') or json.loads(''.join(x['text'] for x in d['content'] if x['type']=='text'))) if isinstance(d.get('content'),list) else d
def authority(p,job,size):
 a=sdk(p);assert a['job_id']==job and a['state']=='succeeded' and a['exit_code']==0
 assert a['output_complete'] and a['output_durable'] and a['terminal_publication_confirmed'] and not a['timed_out'] and not a['cancelled']
 for k,n in [('stdout',size),('stderr',0)]:
  assert a['log_bytes'][k]=={'seen':n,'stored':n} and a['log_synced'][k] and not a['log_truncated'][k] and a['log_errors'][k] is None
 return a
def streams(paths,job,size,original):
 result=b'';offset=0
 for p in paths:
  s=sdk(p);assert s['job_id']==job;d=s['stdout'];b=bytes.fromhex(d['bytes_hex']);assert b==d['text'].encode() and d['offset']==offset
  offset+=len(b);assert d['next_offset']==offset and d['size']==size and d['eof']==(offset==size);result+=b
  e=s['stderr'];assert e['text']==e['bytes_hex']=='' and e['offset']==e['next_offset']==e['size']==0 and e['eof']
 assert len(result)==size and result==original.read_bytes()
 return result
def binary(p,raw):
 d=sdk(p);assert base64.b64decode(d['data_base64'],validate=True)==raw and d['offset']==0 and d['next_offset']==d['size']==len(raw) and d['eof'] and d['chunk_sha256']==pin(raw)['sha256']
def launch(p,request,job,digest):
 d=sdk(p);assert d['job']['id']==job and d['job']['request_digest']==digest and d['job']['launch_state']=='launched'
 for k in ('host','executable','args','cwd','idempotency_key'):assert request[k]==d['job'][k]
def terminal(t):
 assert t['started'] and t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0 and t['timeout_seconds']==300
 assert not any(t.get(k) for k in ('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
a=authority(Q/'source88-authority-sdk.json','1a28c5b384a-774e-72aa',34716)
s=streams([Q/f'streams/source88-stream-{n:05d}-sdk.json' for n in (0,16384,32768)],a['job_id'],34716,Q/'original/stdout')
assert (Q/'original/stderr').read_bytes()==b''
req=rd(Q/'request-source88.json');launch(Q/'source88-launch-sdk.json',req,a['job_id'],'944d143ea54e4687c8531ce8485547b73d229f01f6dcf38f462f7ca1999a79cb')
assert req['timeout_seconds']==1200
report=rd(Q/'original/report.json');proof=(Q/'original/source-admission.json').read_bytes()
binary(Q/'source88-report-sdk.json',(Q/'original/report.json').read_bytes());binary(Q/'source88-proof-sdk.json',proof)
assert pin(proof)==report['source_proof']=={'bytes':39960,'sha256':'741c11ce6fdfc59e1625ead8ded26f3296750d1a7be31e6e7b1fe1c21f35e459'}
t=report['process'];terminal(t)
child=(Q/'original/source-process.stdout').read_bytes();assert s[:len(child)]==child and pin(child)=={'bytes':t['stdout_bytes'],'sha256':t['stdout_sha256']}
assert json.loads(s.splitlines()[-1])['report']==pin((Q/'original/report.json').read_bytes())
d=json.loads(proof);assert d['files']==88 and len(d['negative_controls'])==6 and all(x['status']=='REJECTED' for x in d['negative_controls'])
a2=authority(P/'source-authority-sdk.json','1a28c754a88-774e-73c9',21444)
s2=streams([P/f'readback/H-stream-{n:05d}-sdk.json' for n in (0,16384)],a2['job_id'],21444,P/'original/source.stdout')
assert (P/'original/source.stderr').read_bytes()==b''
request=rd(P/'source-request.json');launch(P/'source-launch-sdk.json',request,a2['job_id'],'c926e8b25f26b56f6aede95f3d9a5a297492f3f29017736c8a47923d6273e2da')
assert (P/'source-request.json').read_bytes()==(V/'evidence/H-source-request-v2/source-preparation-request.json').read_bytes()
assert request['executable']=='/usr/bin/python3' and request['timeout_seconds']==1200
for name,sdkname in [('source-preparation-report.json','H-report-read-sdk.json'),('binding-preflight.json','H-preflight-read-sdk.json')]:binary(P/'readback'/sdkname,(P/'original'/name).read_bytes())
config_raw=(P/'config.json').read_bytes();binary(P/'readback/H-config-read-success-sdk.json',config_raw)
report2=rd(P/'original/source-preparation-report.json');preflight=rd(P/'original/binding-preflight.json');cfg=json.loads(config_raw)
assert report2['configuration']==pin(config_raw) and report2['binding_preflight']==pin((P/'original/binding-preflight.json').read_bytes())
assert report2['source_admission']==pin((V/'actual-Primary-source-proof.json').read_bytes())=={'bytes':544271,'sha256':'d2d98cf07981aa951c6f5caca634b1c486d2aec832d1fdf9db55fd1617783563'}
assert (P/'bootstrap.py').read_bytes()==(V/'bootstrap.py').read_bytes() and report2['bootstrap']==pin((P/'bootstrap.py').read_bytes())
template=rd(V/'configuration-template.json');assert template['capsule'] is None;template['capsule']=report2['capsule'];assert cfg==template
t2=report2['source_process'];terminal(t2);assert pin(s2[:t2['stdout_bytes']])=={'bytes':18602,'sha256':t2['stdout_sha256']}
assert json.loads(s2.splitlines()[-1])==report2 and report2['files']==534 and report2['source_files']==518 and report2['wrapper_files']==16
assert preflight['status']=='PASS_ALL_EIGHT_ORIGINAL_ARGV_AND_NEW_ENVIRONMENT_CONSUMERS' and preflight['requests']==8 and preflight['interpreter']=='/usr/bin/python3'
assert preflight['all_source300_phase1200_resource3600_budgets_unchanged'] and preflight['whole_original_worker_and_native_readers_unchanged']
root='/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/pure-source-v2/'
native='/tmp/HeptaTorch-common3692-nd192-native-H-v1/';cold='/tmp/HeptaTorch-combined-core3692-v6-native-H-v1/native-sampled-v1/'
names={native+'source-process-request.json':'native-source-request.json',native+'observation-process-request.json':'native-observation-request.json',native+'observed/request.json':'native-public-request.json',cold+'native-request.json':'cold-outer-request.json'}
for phase in ('source','partition','native-first','native-second'):names[cold+'build/processes/'+phase+'/request.json']='cold-'+phase+'-request.json'
checked=0
for path,want in preflight['inputs'].items():
 if path.startswith(root):p=S/path[len(root):]
 elif path in names:p=V/'argv-preaudit/original'/names[path];checked+=1
 else:
  assert path==cfg['comparison']['reference_environment_successor']['environment'];p=S/'source/reference-successor/new-environment.json'
 assert pin(p.read_bytes())==want,path
assert checked==8 and preflight['new_environment']==pin((S/'source/reference-successor/new-environment.json').read_bytes())=={'bytes':1837,'sha256':'b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'}
pure=rd(P/'request.json');identity=rd(L/'identity.json')
launch(L/'launch-sdk.json',pure,'1a28c7b28f5-774e-7402','365c03223e31f1b3aba9db0d0474c7e15f8b98679eefae226ddcbbace1f59033')
assert pure['executable']=='/usr/bin/python3' and pure['timeout_seconds']==3900 and pure['args']==['-I','-S','-B','-c',(P/'bootstrap.py').read_text()] and pure['stdin']==config_raw.decode()
assert identity['request']['sha256']==pin((P/'request.json').read_bytes())['sha256'] and identity['request']['bytes']==len((P/'request.json').read_bytes())
for obj in (report,report2,preflight):assert obj['numerical_qualification_granted'] is False
out={'schema':'heptatorch.root-NDgeneration3-complete-actual-source-receipts.v1','status':'PASS_ACTUAL_SOURCE88_SOURCE534_PREFLIGHT_AND_UNIQUE7402_REQUEST','source88_job':a['job_id'],'source88_streams':[34716,0],'source88_child_stdout':pin(child),'source88_proof':pin(proof),'source534_job':a2['job_id'],'source534_streams':[21444,0],'source534_child_stdout':pin(s2[:t2['stdout_bytes']]),'source534_proof':report2['source_admission'],'complete_preflight':pin((P/'original/binding-preflight.json').read_bytes()),'all_preflight_input_files_joined':len(preflight['inputs']),'all_original_requests_joined':checked,'actual_config':pin(config_raw),'unique_pure_job':identity['job_id'],'unique_pure_digest':identity['request_digest'],'whole_actual_bootstrap_and_stdin_configuration_match':True,'source_timeout_seconds':300,'source_outer_seconds':1200,'pure_resource_seconds':3600,'pure_outer_seconds':3900,'actual_native_reader_environment_and_worker_unchanged':True,'source_readback_failures_retained':True,'numeric_result_qualified_by_this_review':False,'original14_and_full35':'OPEN'}
(R/'wave49-evidence/nd-generation3-actual-sources-root-review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
