"""Retarget the complete executed source/reference controller with whole inverses."""
import ast,base64,gzip,hashlib,json
from pathlib import Path
W=Path('/tmp/HeptaTorch-retained96-native-source-v1')
N=Path('/tmp/HeptaTorch-retained96-rankn3271-source-v1')
NEW=Path('/tmp/HeptaTorch-retained96-joint3368-source-v1')
R=NEW/'repository'
P=R/'tests/training_joint3368_retained96_v1'
E=P/'evidence/H-source-request-v1'
E.mkdir(parents=True,exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+'\n')
def apply(raw,edits):
 text=raw.decode()
 for a,b,n in edits:
  assert text.count(a)==n and b not in text
  text=text.replace(a,b)
 back=text
 for a,b,n in reversed(edits):assert back.count(b)==n;back=back.replace(b,a)
 assert back.encode()==raw
 return text
old_path=N/'repository/tests/training_rankn3271_retained96_v1/evidence/H-source-request-v1/bootstrap.py'
old=old_path.read_bytes()
assert pin(old)==dict(bytes=311393,sha256='0396bc8f31f0a97e66d2a1f56348bb585154401b7eda0e4037831cf91cdb93b8')
text=old.decode();module=ast.parse(text)
assignments={n.targets[0].id:ast.get_source_segment(text,n) for n in module.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
values={n.targets[0].id:ast.literal_eval(n.value) for n in module.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('PAYLOAD','CHANGES','EXPECTED')}
original=W/'repository/tests/f64_retained_optimizer_v2/evidence/H-native-reader-source-v1/bootstrap.py'
raw=original.read_bytes();assert pin(raw)==dict(bytes=613906,sha256='3ee8bec24901cfee9ec76feac97fa464b7603bc7d4686db836c605bd2e9c119e')
proof=json.loads((NEW/'primary-source-v1/preflight/report.json').read_bytes())
assert proof['status']=='PASS_COMPLETE_SOURCE_ONLY' and proof['inputs_before']==proof['inputs_after'] and len(proof['inputs_before'])==347
all_inputs={str(Path(path).relative_to(R)):want for path,want in proof['inputs_before'].items()}
new_files={str(path.relative_to(R)):path.read_text() for path in sorted(P.iterdir()) if path.is_file()};assert len(new_files)==13
basis={path:want for path,want in all_inputs.items() if path not in new_files};assert len(basis)==334
previous=json.loads((N/'repository/tests/training_rankn3271_retained96_v1/evidence/actual-H-source-v2/complete-source-report.json').read_bytes())
assert len(previous['inputs_before'])==311 and previous['inputs_before']==previous['inputs_after']
HROOT=Path('/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository')
known={str(Path(path).relative_to(HROOT)):want for path,want in previous['inputs_before'].items()}
for path,want in all_inputs.items():assert pin((R/path).read_bytes())==want
assert set(known)<=set(basis)
for path,want in known.items():assert basis[path]==want
fixed={path:(R/path).read_text() for path in sorted(set(basis)-set(known))};assert len(fixed)==23
payload=dict(schema='heptatorch.retained96.training-joint3368.create-only-source-and-reference-reader.v1',source_commit='111fb562f6c21bfeebc184a2028edf5078dcec9f',shared_source_commit='41d02c723a5acd4dc4c97ced9847e1c2296c6805',prior_reference_source_commit='7df4cc62264e429a5712fd8c9e1b1f9009d00eec',basis_files=basis,fixed_dependency_files=fixed,files=new_files)
payload_raw=json.dumps(payload,separators=(',',':'),ensure_ascii=False)
changes=[]
for a,b,n in values['CHANGES']:
 b=b.replace('/tmp/HeptaTorch-retained96-rankn3271-native-source-v1','/tmp/HeptaTorch-retained96-joint3368-native-source-v1').replace('tests/training_rankn3271_retained96_v1','tests/training_joint3368_retained96_v1')
 changes.append((a,b,n))
original_text=raw.decode()
payload_line=next(x for x in original_text.splitlines() if x.startswith('payload_raw='))
expected_line=next(x for x in original_text.splitlines() if x.startswith('expected_payload='))
effective=apply(raw,[(payload_line,'payload_raw='+repr(payload_raw),1),(expected_line,'expected_payload='+repr(pin(payload_raw.encode())),1)]+changes)
compile(effective,'complete-original-retained96-source-controller','exec',dont_inherit=True,optimize=0)
wrapper_edits=[(assignments['PAYLOAD'],'PAYLOAD='+repr(payload_raw),1),(assignments['CHANGES'],'CHANGES='+repr(changes),1),(assignments['EXPECTED'],'EXPECTED='+repr(pin(effective.encode())),1),(assignments['OUT'],'OUT=Path("/tmp/HeptaTorch-retained96-joint3368-source-derivation-v1")',1)]
wrapper=apply(old,wrapper_edits)
compile(wrapper,'complete-previous-wrapper','exec',dont_inherit=True,optimize=0)
assert old_path.read_bytes()==old and original.read_bytes()==raw
(E/'bootstrap.py').write_text(wrapper)
compressed=gzip.compress(wrapper.encode(),compresslevel=9,mtime=0);assert gzip.decompress(compressed)==wrapper.encode()
loader="""import base64,gzip,hashlib,sys
from pathlib import Path
encoded=sys.stdin.read();compressed=base64.b64decode(encoded,validate=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(compressed)==COMPRESSED_PIN
raw=gzip.decompress(compressed);assert pin(raw)==SOURCE_PIN
path=Path('/tmp/HeptaTorch-retained96-joint3368-source-request-v1.py')
compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
with path.open('xb') as stream:stream.write(raw)
assert path.read_bytes()==raw
scope=dict(__name__='__main__',__file__=str(path))
exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),scope)
""".replace('COMPRESSED_PIN',repr(pin(compressed))).replace('SOURCE_PIN',repr(pin(wrapper.encode())))
compile(loader,'complete-bootstrap-transport','exec',dont_inherit=True,optimize=0)
(E/'transport.py').write_text(loader)
request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',loader],stdin=base64.b64encode(compressed).decode(),cwd=str(HROOT),cpu_quota_percent=100,memory_max_bytes=1<<30,nice=10,timeout_seconds=1200,idempotency_key='heptatorch-retained96-joint3368-full-source-reference-v1-111fb562')
assert len(request['stdin'].encode())<1<<20
save(E/'request.json',request)
save(E/'complete-inverses.json',dict(status='PASS_COMPLETE_ORIGINAL_CONTROLLER_AND_WRAPPER_INVERSES',original_controller=pin(raw),prior_wrapper=pin(old),effective_controller=pin(effective.encode()),bootstrap=pin(wrapper.encode()),gzip=pin(compressed),source_files=347,basis_files=334,new_consumer_files=13,new_shared_dependency_files=23,original_controller_edits=7,previous_wrapper_edits=4,whole_original_controller_inverse=True,whole_previous_wrapper_inverse=True,original_reference_location_and_all96_P8_predicates_unchanged=True,original_source_reference_timeouts_and_resource_limits_unchanged=True,native_or_Torch_executed=False))
paired=Path('/tmp/HeptaTorch-training-joint3368-paired-H-v1/build')
fields=dict(binary=str(paired/'native-first/heptatorch'),build_report=str(paired/'native-first/build.json'),aggregate=str(paired/'composed/aggregate.hepta'),paired_report=str(paired/'report.json'),build_repository='/tmp/HeptaTorch-training-joint3368-paired-H-v1/repository',execution_lock='/tmp/HeptaTorch-training-joint3368-observed-pair-v1/readback/execution-lock.json',execution_lock_sha256='c51f6c010f72e7afcd0370551ffce088d98b114f3af1536f0a15a1aaa0a87c35')
for mode,label in [('native','native'),('replay','pure')]:
 argv=['-I','-S','-B',str(HROOT/'tests/training_joint3368_retained96_v1/gate_stage.py')]
 for key,value in fields.items():argv+=['--'+key.replace('_','-'),value]
 argv+=['--mode',mode,'--reference','/tmp/HeptaTorch-f64-retained-optimizer96-reference-v2/reference','--output','/tmp/HeptaTorch-training-joint3368-retained96-'+label+'-v1']
 if mode=='replay':argv+=['--evidence','/tmp/HeptaTorch-training-joint3368-retained96-native-v1/execution']
 save(E/(label+'-plan.json'),dict(host='desktop',executable='/usr/bin/python3',args=argv,cwd=str(HROOT),cpu_quota_percent=100,memory_max_bytes=3<<30,nice=10,timeout_seconds=3750,idempotency_key='heptatorch-retained96-joint3368-complete-'+label+'-v1-8449ca1e'))
(E/'prepare.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(dict(status='PREPARED_COMPLETE_SOURCE_REFERENCE_AND_ORIGINAL_NUMERIC_REQUESTS',bootstrap=pin(wrapper.encode()),compressed=pin(compressed),inputs=347,new_files=13,new_dependencies=23)))
