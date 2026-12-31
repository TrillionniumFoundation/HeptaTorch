"""Recover pinned historical source from complete existing inverse records only."""
import base64,copy,hashlib,json,resource,signal,time,zlib
from pathlib import Path
R=Path('/tmp/heptatorch-source32-ci-recovery-v2')
O=Path('/dev/shm/heptatorch-source32-adjoint147-recovery-v1')
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
clock=time.monotonic();cpu=time.process_time();steps=[];reads=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(o):return{k:o[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,expected):
 b=p.read_bytes();assert pin(b)==expected,(str(p),pin(b),expected);reads.append(dict(path=str(p),**pin(b)));return b
def put(n,b):
 with(O/n).open('xb')as f:f.write(b)
 assert(O/n).read_bytes()==b
 return dict(path=str(O/n),**pin(b))
raw=read(R/'COMPLETE_CURRENT_STATIC_CONSTRUCTION.git09ac4c6f.zlib.base64',dict(bytes=1610469,sha256='b7998710894e049d50bb25d198d841ca3c8e06a6f52fd45d90bde6451894d6a9'))
z=base64.b64decode(raw);d=zlib.decompressobj();b=d.decompress(z,7223140)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==dict(bytes=7223139,sha256='59639eedd2e441852ae4a4d6d49db2b61a12857ef9c8f42e075e2275572a441c')
fact=json.loads(b);semantic=read(R/'owner-chain-recovered-v1/SEMANTIC70.original.hepta',dict(bytes=15708918,sha256='d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c'))
body=semantic
def once(a,b,label):
 global body
 assert body.count(a)==1,(label,body.count(a));old=body;at=body.index(a);body=body[:at]+b+body[at+len(a):]
 steps.append(dict(label=label,offset=at,before=pin(old),after=pin(body),removed=pin(a),inserted=pin(b)))
for row in fact['complete33_current_projections']:
 a=row['semantic']['text'].encode();b=row['current_physical']['text'].encode();assert pin(a)==ident(row['semantic'])and pin(b)==ident(row['current_physical']);once(a,b,'invert semantic projection '+row['function'])
assert pin(body)==fact['physical_runtime']
page=fact['complete_current_page_cursor_inverse']['whole_twelve_step_function_inverse'];p=fact['complete33_current_projections'][0]
assert p['function']=='native_f32_graph_external_owner_r46_v1'
new=p['current_physical']['text'].encode();old=p['previous_physical']['text'].encode();assert pin(new)==ident(page['candidate'])and pin(old)==ident(page['baseline'])
once(new,old,'exact twelve-edit page cursor endpoint inverse')
delta=fact['complete_e09_to_prior_whole_functions'];assert pin(body)==delta['new_runtime']and len(delta['changed'])==63 and len(delta['added'])==1 and delta['removed']==[]
for name,row in delta['changed'].items():
 a=row['after']['text'].encode();b=row['before']['text'].encode();assert pin(a)==ident(row['after'])and pin(b)==ident(row['before'])and row['ABI_unchanged']is True;once(a,b,'entire original e09 function '+name)
for name,row in delta['added'].items():
 a=row['text'].encode();assert pin(a)==ident(row);once(a,b'','remove exact later helper '+name)
assert pin(body)==delta['old_runtime']==dict(bytes=15651558,sha256='398b9458b8ed9e97ca68c08b5f288cd69d8ff2e07dfc7acbef99a7aa94cce96e')
old_physical=body
for row in fact['complete33_current_projections'][1:]:
 a=row['previous_physical']['text'].encode();b=row['semantic']['text'].encode();assert pin(a)==ident(row['previous_physical'])and pin(b)==ident(row['semantic']);once(a,b,'original32 complete getter projection '+row['function'])
query_before=p['previous_physical']['text'].encode();query_semantic=p['semantic']['text'].encode()
assert pin(query_before)==ident(p['previous_physical'])and pin(query_semantic)==ident(p['semantic'])
once(query_before,query_semantic,'distinct original whole Owner-query semantic projection')
assert pin(body)==dict(bytes=15668588,sha256='e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4')
old_semantic=body
adjdir=R/'adjoint147-originals';spec_raw=read(adjdir/'PRIOR_COMPOSED_SPEC.original.json',dict(bytes=24829,sha256='aafa9e42ef96715ef63bf733fbbdbb7b653481fe1eb5158210adc9d267698b25'));spec=json.loads(spec_raw)
for name,row in spec['functions'].items():
 a=row['after']['text'].encode();b=row['before']['text'].encode();assert pin(a)==ident(row['after'])and pin(b)==ident(row['before']);once(a,b,'entire original Adjoint main loop '+name)
assert pin(body)==spec['parent_runtime']==dict(bytes=15664357,sha256='c770909633f096f9b221da1a1c8fd66bb43e5edb27dc84371c5ba6ef190bf6a1')
old_model_base=body
prior_result_raw=read(adjdir/'PRIOR_COMPLETE_RESULT.original.json',dict(bytes=905979,sha256='2869885f3995bbdf86b6ac7b0fd95e92f19503efa8da58b3c62d0b0cb118197b'));prior_result=json.loads(prior_result_raw)
historical=copy.deepcopy(spec);historical['parent_runtime']=prior_result['original']['runtime'];historical_raw=enc(historical);assert pin(historical_raw)==prior_result['original']['spec']==dict(bytes=24829,sha256='fc0530a61fe218a288e0bc1979781a4b54047f59c053016d69b51117bb6f6ed6')
relation=enc(dict(before=dict(pin(old_model_base),whole_utf8=old_model_base.decode()),after=dict(pin(old_semantic),whole_utf8=old_semantic.decode()),original_spec=dict(pin(historical_raw),whole_utf8=historical_raw.decode()),current_spec=dict(pin(spec_raw),whole_utf8=spec_raw.decode()),original_two_exact_function_inverses=True,all4460_definitions_equal_current=True,verifier=dict(bytes=13314,sha256='c483c4b79704dc4729764b47062ba6f756df3ac22442130c86da6e492f1dd7ae')))
assert pin(relation)==dict(bytes=32709790,sha256='d41ab4bb7209945f243a9b210fb95ab01229c72cd3b30c2455f5610a7d34eaf5')
compressed=zlib.compress(relation,1);assert pin(compressed)==dict(bytes=7415199,sha256='3161f120c04b00d81c6db3f5b4bc9c94ee51e038ca47a445186892b4c0d6370c')
assert not O.exists();O.mkdir()
outputs=[put('E09_PHYSICAL.original.hepta',old_physical),put('E09_SEMANTIC.original.hepta',old_semantic),put('E09_ADJOINT_MODEL_BASE.original.hepta',old_model_base),put('PRIOR_COMPLETE_SOURCE_RELATION.original.json',relation),put('PRIOR_COMPLETE_SOURCE_RELATION.original.json.zlib',compressed),put('HISTORICAL_COMPOSED_SPEC.original.json',historical_raw)]
report=dict(schema='heptatorch.source32.original-adjoint-source-recovery.v1',status='PASS_EXACT_HISTORICAL_BYTES_RESTORED_FROM_COMPLETE_PRIOR_SOURCE_INVERSES_ONLY',inputs=reads,outputs=outputs,steps=steps,whole_original_runtime_and_relation_hashes_matched=True,original_compressed_stream_reproduced_exactly=True,prior_current_source_population=4460,current_models_executed=False,full_SOURCE_admission=None,original32_admission=None,elapsed_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
put('REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],steps=len(steps),outputs=len(outputs),cpu_seconds=report['cpu_seconds'],elapsed_seconds=report['elapsed_seconds'])))
