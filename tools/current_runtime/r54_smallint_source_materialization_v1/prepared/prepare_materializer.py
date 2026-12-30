import ast,copy,hashlib,json,tarfile,time
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8');HERE=Path(__file__).resolve().parent
OLD=W/'sgd-original3043-performance-audit-v1/integration';SOURCE=W/'r54-smallint-classify-v1/prepared-v2'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def need(ok,why):
 if not ok:raise ValueError(why)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def body(raw,name):
 lines=raw.splitlines(keepends=True);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return ''.join(lines[node.lineno-1:node.end_lineno])
def assignment(raw,name):
 lines=raw.splitlines(keepends=True);node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets))
 return ''.join(lines[node.lineno-1:node.end_lineno])
def change(raw,a,b,steps):
 need(raw.count(a)==1,'one complete edit');at=raw.index(a);out=raw[:at]+b+raw[at+len(a):]
 steps.append(dict(offset=at,before=a,after=b,whole_before=pin(raw.encode()),whole_after=pin(out.encode())))
 need(out[:at]+a+out[at+len(b):]==raw,'whole source inverse');return out
def save(name,raw):
 path=HERE/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
started=time.monotonic();original=(OLD/'MATERIALIZE_SOURCE110.v2.py').read_bytes()
need(pin(original)==dict(bytes=39823,sha256='5e4e68f8c2f1d6f882a73ba001749259a90799a84a09341703e8fa0ace48208f'),'whole original materializer')
original_scope=dict(__name__='smallint_original_materializer',__file__=str(OLD/'MATERIALIZE_SOURCE110.v2.py'))
exec(compile(original,'original-materializer','exec'),original_scope)
keep={'parent','source_index','origin_index','member_map','index_keys','limits','counts'}
q={k:copy.deepcopy(original_scope['FROZEN'][k])for k in keep}
patch_raw=(SOURCE/'PATCH_WITH_WHOLE_INVERSES.json').read_bytes();patch=json.loads(patch_raw)
q.update(schema='r54.smallint-classify.complete110-materialization-request.v1',output=H+'/r54-smallint-classify-source-v1',staging=H+'/r54-smallint-classify-source-v1.staging',patch=pin(patch_raw),builder=patch['all110_before']['source82/tools/current_runtime/build.py'],after_counts={'functions':4470,'blocks':44363,'instructions':211358})
packet={'request':q,'patch_utf8':patch_raw.decode()};packet_raw=enc(packet)
source=original.decode();steps=[]
source=change(source,body(source,'derive').rstrip('\n'),(HERE/'materialize_derive.py').read_text().rstrip('\n'),steps)
source=change(source,' resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)',' resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)',steps)
source=change(source,'materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)','materialization_resource=dict(cpu_seconds=60,alarm_seconds=90,timeout_seconds=95,memory_max_bytes=2147483648)',steps)
source=change(source,'schema="r54.matching-inspection.complete110-materialization-handoff.v1"','schema="r54.smallint-classify.complete110-materialization-handoff.v1"',steps)
source=change(source,'source_members=110,changed_members=1,full_SOURCE_admission=None)','source_members=110,changed_members=4,full_SOURCE_admission=None)',steps)
source=change(source,assignment(source,'FROZEN'),'FROZEN=json.loads('+repr(json.dumps(q,separators=(',',':'),allow_nan=False))+')\n',steps)
source=change(source,assignment(source,'PACKET_PIN'),'PACKET_PIN=json.loads('+repr(json.dumps(pin(packet_raw),separators=(',',':')))+')\n',steps)
scope=dict(__name__='smallint_local_pure_derive',__file__=str(HERE/'MATERIALIZE_SOURCE110.py'));exec(compile(source,'smallint-local-pure-derive','exec'),scope)
metadata={}
for name,key in [('SOURCE_INDEX','source_index'),('ORIGIN_SOURCE_INDEX','origin_index'),('MEMBER_PATH_MAP','member_map')]:
 v=json.loads((OLD/'expected'/f'{name}_WHOLE_METADATA_INVERSE.json').read_bytes())['before'];raw=v['whole_utf8'].encode()
 need(pin(raw)=={k:q[key][k]for k in('bytes','sha256')},'exact original metadata');metadata[q[key]['path']]=raw
archive=W/'type54-static/SOURCE.tar.xz';need(pin(archive.read_bytes())==patch['baseline_archive'],'same complete source archive')
with tarfile.open(archive,'r:xz')as ar:
 members=ar.getmembers();need(len(members)==110 and all(m.isfile()for m in members),'complete110 regular members')
 inputs={m.name:ar.extractfile(m).read()for m in members}
need({n:pin(b)for n,b in inputs.items()}==patch['all110_before'],'all110 local bytes equal prior actual identity')
lookup=dict(metadata);index=json.loads(metadata[q['source_index']['path']])
for g,d,c in scope['GROUPS']:
 for n,r in index[g].items():lookup[r['path']]=inputs[d+'/'+n]
need(len(lookup)==113,'complete113 fixtures')
reads=[]
def read(r):
 need(r['path']in lookup,'known exact fixture');raw=lookup[r['path']];need(pin(raw)=={k:r[k]for k in('bytes','sha256')},'whole fixture');reads.append(r['path']);return raw
files,proof=scope['derive'](read,packet)
need(len(files)==120 and proof['source_members']==110 and proof['changed_members']==4 and proof['unchanged_members']==106,'exact outputs and full population')
expected={n:pin(b)for n,b in files.items()}
source=change(source,assignment(source,'EXPECTED_OUTPUTS'),'EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(expected,separators=(',',':')))+')\n',steps)
compile(source,'complete-current-materializer','exec');inverse=source
for e in reversed(steps):
 at=e['offset'];need(pin(inverse.encode())==e['whole_after']and inverse[at:at+len(e['after'])]==e['after'],'whole reverse step')
 inverse=inverse[:at]+e['before']+inverse[at+len(e['after']):];need(pin(inverse.encode())==e['whole_before'],'whole reverse identity')
need(inverse.encode()==original,'complete original controller restored')
preserved={}
for name in ('need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','write','publish','closed_tree'):
 a,b=body(original.decode(),name),body(source,name);need(a==b,'preserved helper '+name);preserved[name]=pin(a.encode())
negatives=[]
def reject(name,operation):
 try:operation()
 except Exception as e:negatives.append(dict(name=name,error_type=type(e).__name__,error=str(e)))
 else:raise ValueError('accepted negative: '+name)
for key,value in [('output',q['output']+'-other'),('after_counts',dict(q['after_counts'],functions=4469)),('limits',dict(q['limits'],image_bytes=33554432))]:
 bad=copy.deepcopy(packet);bad['request'][key]=value;reject('request-'+key,lambda bad=bad:scope['derive'](read,bad))
bad=copy.deepcopy(packet);bad['patch_utf8']+=' ';reject('patch-byte-change',lambda:scope['derive'](read,bad))
for key in ['source_index','origin_index','member_map']:
 target=q[key]['path'];reject('whole-metadata-'+key,lambda target=target:scope['derive'](lambda r:lookup[r['path']]+(b' 'if r['path']==target else b''),packet))
for target in [index['source82']['tools/current_runtime/source/runtime.hepta']['path'],index['source82']['tools/current_runtime/source/units/scan3920v1_07.hepta']['path'],index['client14']['heptatorch/_tensor.py']['path'],index['canonical_client14']['heptatorch/_tensor.py']['path']]:
 reject('whole-source-'+target,lambda target=target:scope['derive'](lambda r:lookup[r['path']]+(b' 'if r['path']==target else b''),packet))
reject('input-wrong-type',lambda:scope['derive'](lambda r:bytearray(lookup[r['path']]),packet))
for name in ['../escape','/absolute','a/../b','']:
 reject('relative-'+repr(name),lambda name=name:scope['relative'](name))
need(len(negatives)==16,'all16 bounded refusals')
original_launch=json.loads((OLD/'MATERIALIZATION_EXECUTION_ARGS.v2.json').read_bytes())
launch=copy.deepcopy(original_launch);launch['args']=['-I','-S','-B','-c',source];launch['stdin']=packet_raw.decode();launch['timeout_seconds']=95;launch['memory_max_bytes']=2147483648;launch['idempotency_key']='r54-smallint-classify-source110-materialize-v1'
need({k:launch[k]for k in('cwd','env','executable','host','nice')}=={k:original_launch[k]for k in('cwd','env','executable','host','nice')},'same host/interpreter/environment/Nice19')
save('MATERIALIZE_SOURCE110.py',source.encode());save('REQUEST.json',enc(q));save('PACKET.json',packet_raw);save('LAUNCH.json',enc(launch));save('EXPECTED_OUTPUTS.json',enc(expected))
save('COMPLETE_CONTROLLER_INVERSE.json',enc(dict(schema='r54.smallint-classify.materializer-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(source.encode()),whole_utf8=source),edits=steps,whole_forward_equal=True,whole_reverse_equal=True,preserved_helpers=preserved)))
save('COMPLETE_REQUEST_INVERSE.json',enc(scope['metadata_inverse'](enc(original_scope['FROZEN']),enc(q))))
save('COMPLETE_LAUNCH_INVERSE.json',enc(scope['metadata_inverse'](enc(original_launch),enc(launch))))
save('LOCAL_PURE_DERIVE_REPORT.json',enc(dict(status='PASS_LOCAL_PURE_FULL110_DERIVATION_ONLY',local_original64_gate_passed=True,original_limits=q['limits'],before_counts=proof['before_counts'],after_counts=proof['after_counts'],original_inputs=113,whole_reads=proof['whole_reads'],source_members=110,changed_members=4,unchanged_members=106,output_members=len(files),python_output_asts=len(proof['python_syntax_rows']),controller_asts=1,whole_inverse_steps=len(steps),preserved_helpers=preserved,negative_controls=negatives,native_executed=False,H_process_executed=False,local_filesystem_publication_executed=False,qualification=None,elapsed_seconds=time.monotonic()-started)))
for n,b in files.items():
 if not n.startswith('candidate/'):save('expected/'+n,b)
save('LOCAL_FULL_DERIVATION_PROOF.json',enc(proof))
print(json.dumps(dict(status='PASS_LOCAL_PURE_FULL110_DERIVATION_ONLY',controller=pin(source.encode()),packet=pin(packet_raw),launch=pin(enc(launch)),outputs=len(files),negatives=len(negatives),inverse_steps=len(steps),elapsed_seconds=time.monotonic()-started),sort_keys=True))
