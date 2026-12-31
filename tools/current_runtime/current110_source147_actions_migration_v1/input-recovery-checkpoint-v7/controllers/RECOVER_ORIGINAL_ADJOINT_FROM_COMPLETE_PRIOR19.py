"""Recover pinned historical source from complete existing inverse records only."""
import base64,copy,hashlib,json,resource,signal,time,zlib
from pathlib import Path
R=Path('/tmp/heptatorch-source147-archive-recovery-v7')
O=R/'adjoint-original-recovered-v1'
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
archive_raw=read(R/'prior-owner-complete-v1/COMPLETE_DECODED.json',dict(bytes=34053785,sha256='b52254cf46554507b9ed3530a55624d62b8669fdbf6f35f1fed5fe082e01b35d'))
archive=json.loads(archive_raw);endpoint=archive['complete_current_semantic_runtime'];semantic=endpoint['whole_utf8'].encode()
assert pin(semantic)==ident(endpoint)==dict(bytes=15668588,sha256='e110fa73816c710b41e857ef2c949936905446083f14287cbfa9d5ea41d36fa4')
assert sum(line.startswith(b'fn ')for line in semantic.splitlines())==4460
body=semantic
def once(a,b,label):
 global body
 assert body.count(a)==1,(label,body.count(a));old=body;at=body.index(a);body=body[:at]+b+body[at+len(a):]
 steps.append(dict(label=label,offset=at,before=pin(old),after=pin(body),removed=pin(a),inserted=pin(b)))
old_semantic=body
adjdir=R/'adjoint147-originals';spec_raw=read(adjdir/'PRIOR_COMPOSED_SPEC.original.json',dict(bytes=24829,sha256='aafa9e42ef96715ef63bf733fbbdbb7b653481fe1eb5158210adc9d267698b25'));spec=json.loads(spec_raw)
for name,row in spec['functions'].items():
 a=row['after']['text'].encode();b=row['before']['text'].encode();assert pin(a)==ident(row['after'])and pin(b)==ident(row['before']);once(a,b,'entire original Adjoint main loop '+name)
assert pin(body)==spec['parent_runtime']==dict(bytes=15664357,sha256='c770909633f096f9b221da1a1c8fd66bb43e5edb27dc84371c5ba6ef190bf6a1')
old_model_base=body
historical_raw=read(adjdir/'HISTORICAL_COMPOSED_SPEC.original.json',dict(bytes=24829,sha256='fc0530a61fe218a288e0bc1979781a4b54047f59c053016d69b51117bb6f6ed6'))
historical=json.loads(historical_raw);effective=copy.deepcopy(historical);effective['parent_runtime']=spec['parent_runtime'];assert enc(effective)==spec_raw
relation=enc(dict(before=dict(pin(old_model_base),whole_utf8=old_model_base.decode()),after=dict(pin(old_semantic),whole_utf8=old_semantic.decode()),original_spec=dict(pin(historical_raw),whole_utf8=historical_raw.decode()),current_spec=dict(pin(spec_raw),whole_utf8=spec_raw.decode()),original_two_exact_function_inverses=True,all4460_definitions_equal_current=True,verifier=dict(bytes=13314,sha256='c483c4b79704dc4729764b47062ba6f756df3ac22442130c86da6e492f1dd7ae')))
assert pin(relation)==dict(bytes=32709790,sha256='d41ab4bb7209945f243a9b210fb95ab01229c72cd3b30c2455f5610a7d34eaf5')
compressed=zlib.compress(relation,1);assert pin(compressed)==dict(bytes=7415199,sha256='3161f120c04b00d81c6db3f5b4bc9c94ee51e038ca47a445186892b4c0d6370c')
assert not O.exists();O.mkdir()
outputs=[put('E09_SEMANTIC.original.hepta',old_semantic),put('E09_ADJOINT_MODEL_BASE.original.hepta',old_model_base),put('PRIOR_COMPLETE_SOURCE_RELATION.original.json',relation),put('PRIOR_COMPLETE_SOURCE_RELATION.original.json.zlib',compressed),put('HISTORICAL_COMPOSED_SPEC.original.json',historical_raw)]
report=dict(schema='heptatorch.source32.original-adjoint-source-recovery.v1',status='PASS_EXACT_HISTORICAL_BYTES_RESTORED_FROM_COMPLETE_PRIOR_SOURCE_INVERSES_ONLY',inputs=reads,outputs=outputs,steps=steps,direct_complete_prior19_source_used=True,original_complete_historical_spec_used=True,original_projection_chain_not_reexecuted=True,historical_record_fields_reproduced_as_data=True,whole_original_runtime_and_relation_hashes_matched=True,original_compressed_stream_reproduced_exactly=True,prior_current_source_population=4460,current_models_executed=False,full_SOURCE_admission=None,original32_admission=None,elapsed_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
put('REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],steps=len(steps),outputs=len(outputs),cpu_seconds=report['cpu_seconds'],elapsed_seconds=report['elapsed_seconds'])))
