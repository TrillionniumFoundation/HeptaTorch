from pathlib import Path
import json,hashlib,base64,zlib,ast
R=Path('/run/heptatorch-root-workbench');P=R/'wave49-evidence/checkout/tests/class_index_common3692_public192_generation3_pure_v1';Q=P/'evidence/H-source-request-v1';A=P/'evidence/actual-source-and-pure-request-v1';S=R/'nd-generation3-pure531-source'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def sdk(p):
 d=rd(p);assert not d.get('isError')
 return (d.get('structuredContent') or json.loads(''.join(x['text'] for x in d['content'] if x['type']=='text'))) if isinstance(d.get('content'),list) else d
def inverse(old,new,row):
 assert pin(old)==row['original'] and pin(new)==row['derived'] and row['whole_original_inverse']
 v=old.decode()
 for e in row['edits']:assert v.count(e['before'])==e['count'];v=v.replace(e['before'],e['after'])
 assert v.encode()==new
 for e in row['edits'][::-1]:assert v.count(e['after'])==e['count'];v=v.replace(e['after'],e['before'])
 assert v.encode()==old
 return len(row['edits'])
checks=[]
for old,new,inv in [('basis-bootstrap.py','basis-generation2-bootstrap.py','basis-generation2-bootstrap-inverse.json'),('basis-bootstrap.py','bootstrap.py','bootstrap-inverse.json'),('basis-generation2-bootstrap.py','bootstrap.py','generation3-bootstrap-inverse.json'),('basis-prepare.py','basis-generation2-prepare.py','basis-generation2-prepare-inverse.json'),('basis-prepare.py','prepare.py','prepare-inverse.json'),('basis-generation2-prepare.py','prepare.py','generation3-prepare-inverse.json'),('review-source/basis-generation2-source_check.py','review-source/source_check.py','review-source/generation3-source-check-inverse.json')]:
 checks.append({'original':old,'derived':new,'edits':inverse((P/old).read_bytes(),(P/new).read_bytes(),rd(P/inv))})
proof=(R/'wave49-evidence/nd-pure531-source-root-report.json').read_bytes();assert proof==(P/'actual-Primary-source-proof.json').read_bytes()
assert pin(proof)=={'bytes':544271,'sha256':'d2d98cf07981aa951c6f5caca634b1c486d2aec832d1fdf9db55fd1617783563'}
source_manifest=rd(S/'source/source-manifest.json');wrapper_manifest=rd(S/'wrapper/wrapper-manifest.json')
for directory,manifest,count,name in [(S/'source',source_manifest,518,'source-manifest.json'),(S/'wrapper',wrapper_manifest,13,'wrapper-manifest.json')]:
 files={str(x.relative_to(directory)):x for x in directory.rglob('*') if x.is_file()}
 assert set(files)==set(manifest['files'])|{name} and len(files)==count
 for n,want in manifest['files'].items():assert pin(files[n].read_bytes())==want
 assert all((x.stat().st_mode&0o777)==0o644 for x in files.values())
packed=base64.b64decode((Q/'source-preparation-payload.base64').read_bytes());m=rd(Q/'source-preparation-payload-pin.json');assert pin(packed)==m['compressed']
z=zlib.decompressobj(31);raw=z.decompress(packed,m['uncompressed']['bytes']+1);assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==m['uncompressed'];v=json.loads(raw)
for field,name in [('basis_preparer','basis-prepare.py'),('preparer','prepare.py')]:assert v[field].encode()==(P/name).read_bytes()
assert v['preparer_inverse']==rd(P/'prepare-inverse.json')
i=v['input']
for field,name in [('basis_bootstrap','basis-bootstrap.py'),('bootstrap','bootstrap.py'),('reference_successor_overlay','reference-successor-overlay.json')]:assert i[field].encode()==(P/name).read_bytes()
assert i['inverse']==rd(P/'bootstrap-inverse.json') and i['configuration']==rd(P/'configuration-template.json')
config=rd(A/'actual-H-config.json');assert set(config)==set(i['configuration'])
assert [k for k in config if config[k]!=i['configuration'][k]]==['capsule']
assert config['capsule']==rd(P/'complete-source-capsule/reassembly.json')['compressed']
request=rd(Q/'source-preparation-request.json');launch=sdk(A/'source-preparation-launch-sdk.json');authority=sdk(A/'source-preparation-authority-sdk.json')
for k in ['host','executable','args','cwd','idempotency_key']:assert request[k]==launch['job'][k]
assert request['args'][-1].encode()==(Q/'source-preparation-stage.py').read_bytes()
assert launch['job']['id']==authority['job_id']=='1a28c69b83e-774e-7345' and launch['launch']['ok'] and not launch['reused']
assert authority['state']=='succeeded' and authority['exit_code']==0 and authority['output_complete'] and authority['output_durable'] and authority['terminal_publication_confirmed']
assert not authority['timed_out'] and not authority['cancelled']
combined=b'';off=0
for name in ['source-preparation-stream-0-sdk.json','source-preparation-stream-16384-sdk.json']:
 page=sdk(A/name);assert page['job_id']==authority['job_id'];d=page['stdout'];b=bytes.fromhex(d['bytes_hex'])
 assert d['text'].encode()==b and d['offset']==off
 off+=len(b);assert d['next_offset']==off and d['size']==21331 and d['eof']==(off==21331)
 combined+=b;e=page['stderr'];assert e['bytes_hex']==e['text']=='' and e['offset']==e['next_offset']==e['size']==0 and e['eof']
assert combined==(A/'actual-H-source-stdout.txt').read_bytes() and len(combined)==21331 and (A/'actual-H-source-stderr.txt').read_bytes()==b''
for name,size in [('stdout',21331),('stderr',0)]:
 assert authority['log_bytes'][name]=={'seen':size,'stored':size} and authority['log_synced'][name] and not authority['log_truncated'][name] and authority['log_errors'][name] is None
for sdkname,name in [('H-report-read-sdk.json','actual-H-report.json'),('H-config-read-sdk.json','actual-H-config.json')]:
 x=sdk(A/sdkname);b=base64.b64decode(x['data_base64'],validate=True);assert b==(A/name).read_bytes() and hashlib.sha256(b).hexdigest()==x['chunk_sha256']
 assert x['offset']==0 and x['next_offset']==x['size']==len(b) and x['eof']
actual=rd(A/'actual-H-report.json');assert actual['source_admission']==pin(proof) and actual['configuration']==pin((A/'actual-H-config.json').read_bytes())
child=actual['source_process'];assert pin(combined[:child['stdout_bytes']])=={'bytes':child['stdout_bytes'],'sha256':child['stdout_sha256']}
assert child['stdout_bytes']==18602 and child['stderr_bytes']==0 and child['timeout_seconds']==300 and child['exit_code']==0 and child['stdout_EOF'] and child['stderr_EOF']
pure_request=rd(A/'pure-request.json');pure_launch=sdk(P/'evidence/actual-pure-launch-v1/launch-sdk.json');identity=rd(P/'evidence/actual-pure-launch-v1/identity.json')
for k in ['host','executable','args','cwd','idempotency_key']:assert pure_request[k]==pure_launch['job'][k]
assert pure_launch['job']['id']==identity['id']=='1a28c6aebcc-774e-7355' and pure_launch['job']['request_digest']==identity['request_digest']
assert pure_request['stdin'].encode()==(A/'actual-H-config.json').read_bytes() and pure_request['args'][-1].encode()==(P/'bootstrap.py').read_bytes()
assert pure_request['timeout_seconds']==3900 and pure_request['executable']=='/usr/bin/python3.12'
resource=(S/'wrapper/run_pure.py').read_bytes()
assert b"dict(bytes=1771,sha256='37c4554eecf7706e43019e9ae06bca299dc9147fe4fc0ec05d1551e78cc3b3cc')" in resource
out={'schema':'heptatorch.root-ND-generation3-pure531-review.v1','status':'PASS_COMPLETE_SOURCE_AND_ACTUAL7345_ONLY_V1_CONFIGURATION_BLOCKED','source_files':518,'wrapper_files':13,'complete_source_gate':pin(proof),'whole_source_inverses':checks,'whole_source_payload':m,'source_job':authority['job_id'],'full_actual_outer_stream_bytes':[21331,0],'full_actual_child_stdout_bytes':18602,'pure_job':identity['id'],'pure_launch_only_reviewed':True,'known_v1_configuration_blockers':['Python path differs from original native request','resource binds old1771 environment instead of new1837 environment'],'source_gate_console_capture_truncated':True,'source_gate_full_report_preserved':True,'numerical_qualification':False,'original14_qualification':False}
(R/'wave49-evidence/nd-pure531-root-review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
