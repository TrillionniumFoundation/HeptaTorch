import ast,base64,copy,hashlib,json,pathlib,stat,zlib
from pathlib import Path

W=Path(__file__).resolve().parent
P=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v1')
D=W/'native-original'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
qraw=(P/'REQUEST.json').read_bytes();Q=json.loads(qraw)
code=(P/'MATERIALIZE_NUMERICAL_RERUN.py').read_bytes();T=ast.parse(code)
old=json.loads((D/'COMPARISON_INSTALL_REPORT.original.json').read_bytes())
paths=json.loads((D/'ORIGINAL_LOCAL_MAP.json').read_bytes())
assert set(paths)==set(old['files']) and len(paths)==92
before={n:Path(p).read_bytes()for n,p in paths.items()}
assert sum(map(len,before.values()))==3064906
for n,b in before.items():assert pin(b)=={k:old['files'][n][k]for k in('bytes','sha256')}
after=dict(before)
for n,r in Q['metadata'].items():after[n]=r['whole_utf8'].encode();assert pin(after[n])=={k:r[k]for k in('bytes','sha256')}
assert len(after)==92 and sum(before[n]!=after[n]for n in before)==2
assert sum(n.endswith('.py')for n in after)==73
for n,b in after.items():
 if n.endswith('.py'):ast.parse(b,filename=n);compile(b,n,'exec')
mapping={old['files'][n]['path']:Path(paths[n])for n in paths}
mapping[Q['original_installation']['path']]=D/'COMPARISON_INSTALL_REPORT.original.json'
mapping[Q['source_index']['path']]=W/'materialization-v2-actual/SOURCE_INDEX.json'
mapping[Q['source_preparation']['path']]=W/'materialization-v2-actual/REPORT.json'
mapping[Q['cold']['source_index']['path']]=Path('/tmp/heptatorch-copy-materialization-prepared-v2/expected/COMPOSITION_INDEX.json')
mapping[Q['cold']['supervised_report']['path']]=W/'supervised65-actual-v1/REPORT.json'
mapping[Q['cold']['build_report']['path']]=W/'supervised65-actual-v1/build.json'
mapping[Q['machine']['report']['path']]=W/'machine-actual-v1/REPORT.json'
mapping[Q['machine']['proof']['compressed']['path']]=W/'machine-actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib'
mapping[Q['old_binding_report']['path']]=D/'OLD_BINDING_REPORT.json'
mapping[Q['old_ready']['path']]=P/'NATIVE_REQUEST.previous-actual.json'
for key,name in [('legacy_reference','ORIGINAL731'),('added_reference','ADDITIONAL1068')]:mapping[Q['new_request'][key]['report']['path']]=D/(name+'_REPORT.json')
S=json.loads(mapping[Q['source_index']['path']].read_bytes())
for group,prefix in [('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')]:
 for n,r in S[group].items():mapping[r['path']]=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate')/prefix/n

def funcs(raw):
 lines=raw.decode().splitlines(keepends=True)
 return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
f=funcs(code);of=funcs((P/'ORIGINAL_HARDSWISH_RUNNER.py').read_bytes());bf=funcs((P/'ORIGINAL_PURE_BINDING_RUNNER.py').read_bytes())
for n in ('pin','enc','read','put','tree','finish_watch'):assert f[n]==of[n]
for n in ('allowed_path','audit'):assert f[n]==bf[n]
assert Q['new_launch']['timeout_seconds']==1200 and Q['new_launch']['memory_max_bytes']==4<<30 and Q['new_launch']['nice']==19
assert Q['new_launch']['executable']==json.loads((D/'native_args.txt').read_bytes())['executable']
assert (P/'INSTALL_LAUNCH.json').read_bytes()==enc(dict(json.loads((P/'INSTALL_LAUNCH.json').read_bytes())))
IL=json.loads((P/'INSTALL_LAUNCH.json').read_bytes());assert IL['args']==['-I','-S','-B','-c',code.decode()]and IL['stdin'].encode()==qraw

# Run every production metadata/source/proof predicate, in its original AST order.
# The one actual image read cannot run on this host. It is recorded separately,
# not stubbed with synthetic image bytes and not counted as a full physical gate.
start=next(i for i,n in enumerate(T.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='original'for t in n.targets))
stop=next(i for i,n in enumerate(T.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='phase'for t in n.targets)and isinstance(n.value,ast.Constant)and n.value.value=='publish')
production=T.body[start:stop]
excluded=[n for n in production if isinstance(n,ast.Expr)and ast.get_source_segment(code.decode(),n)=="read(CR['native']['path'],CR['native'])"]
assert len(excluded)==1
metadata_ast=ast.Module(body=[n for n in production if n is not excluded[0]],type_ignores=[])
program=compile(ast.fix_missing_locations(metadata_ast),'exact-production-metadata-predicates','exec')
def run(q):
 ns={'ast':ast,'hashlib':hashlib,'json':json,'zlib':zlib,'Path':Path,'pin':pin,'enc':enc,'q':q,'OUTPUT_ACTUAL':Q['new_request']['output'],'O':Path(Q['output'])}
 reads=[];seen={}
 def rd(p,e=None):
  p=str(p);local=mapping[p];s=local.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(local,*local.parents));before_s=tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns'))
  b=local.read_bytes();assert before_s==tuple(getattr(local.lstat(),k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns'))
  if isinstance(e,str):assert pin(b)['sha256']==e
  elif e:assert pin(b)=={k:e[k]for k in('bytes','sha256')}
  assert p not in seen or seen[p]==(pin(b),before_s);seen[p]=(pin(b),before_s);reads.append(dict(path=p,local=str(local),**pin(b)));return b
 def finish():
  for p,(pp,_)in list(seen.items()):rd(p,pp)
 ns['read']=rd;ns['finish_watch']=finish
 exec(program,ns)
 return dict(input_files=len(seen),read_calls=len(reads),complete_reads=reads,all92={n:pin(b)for n,b in ns['after'].items()},all110=ns['sources'],all73_AST=ns['syntax'])
positive=run(copy.deepcopy(Q))
mutations=[
 ('ready-false',lambda q:q['new_request'].__setitem__('ready',False)),
 ('wrong-native-path',lambda q:q['cold']['native'].__setitem__('path',q['cold']['native']['path']+'.wrong')),
 ('wrong-build-pin',lambda q:q['cold']['build_report'].__setitem__('sha256','0'*64)),
 ('wrong-source-pin',lambda q:q['source_index'].__setitem__('sha256','0'*64)),
 ('missing-original-file',lambda q:q['original_files'].pop(next(iter(q['original_files'])))),
 ('wrong-old-ready-pin',lambda q:q['old_ready'].__setitem__('sha256','0'*64)),
 ('changed-reference-directory',lambda q:q['new_request']['legacy_reference'].__setitem__('directory','/wrong')),
 ('wrong-machine-pin',lambda q:q['machine']['report'].__setitem__('sha256','0'*64)),
 ('wrong-proof-decoded-pin',lambda q:q['machine']['proof']['decoded'].__setitem__('sha256','0'*64)),
 ('wrong-metadata-bytes',lambda q:q['metadata']['repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'].__setitem__('bytes',1)),
 ('wrong-fresh-output',lambda q:q['new_request'].__setitem__('output',q['new_request']['output']+'-other')),
 ('changed-outer-budget',lambda q:q['new_launch'].__setitem__('timeout_seconds',1201)),
 ('changed-memory-budget',lambda q:q['new_launch'].__setitem__('memory_max_bytes',8<<30)),
 ('changed-native-entry',lambda q:q['new_launch']['args'].__setitem__(3,'/wrong.py')),
 ('wrong-inverse-preimage',lambda q:q['whole_inverses']['native_request']['before'].__setitem__('sha256','0'*64)),
 ('changed-expected-source-qualification',lambda q:q['metadata']['repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'].__setitem__('whole_utf8',q['metadata']['repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json']['whole_utf8']+' ')),
]
negative=[]
for label,mutate in mutations:
 q=copy.deepcopy(Q);mutate(q)
 try:run(q)
 except (AssertionError,KeyError,ValueError)as e:negative.append(dict(name=label,rejected=True,error=type(e).__name__))
 else:raise AssertionError(('mutation accepted',label))
inv=json.loads((P/'MATERIALIZER_WHOLE_INVERSE.json').read_bytes())
assert inv['before']['whole_utf8'].encode()==(P/'ORIGINAL_HARDSWISH_RUNNER.py').read_bytes()and inv['after']['whole_utf8'].encode()==code
for inv in [inv,*Q['whole_inverses'].values()]:
 b=inv['before']['whole_utf8'].encode();a=inv['after']['whole_utf8'].encode();assert pin(b)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(a)=={k:inv['after'][k]for k in('bytes','sha256')};w=b
 for s in inv['steps']:
  off=s['offset'];old,new=s['removed'].encode(),s['inserted'].encode();assert pin(w)==s['before']and w[off:off+len(old)]==old;w=w[:off]+new+w[off+len(old):];assert pin(w)==s['after']
 assert w==a
 for s in inv['steps'][::-1]:
  off=s['offset'];old,new=s['removed'].encode(),s['inserted'].encode();assert w[off:off+len(new)]==new;w=w[:off]+old+w[off+len(new):]
 assert w==b
payload=enc(dict(schema='r54.copy-phase64.exact92-numerical-input-payload.v1',files={n:dict(**pin(b),whole_utf8=b.decode('utf-8'))for n,b in after.items()}))
c=zlib.compress(payload,9);z=zlib.decompressobj();d=z.decompress(c)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and d==payload
envelope=enc(dict(schema='r54.complete-utf8-zlib-envelope.v1',compressed=pin(c),decoded=pin(payload),data_base64=base64.b64encode(c).decode()))
(P/'COMPLETE92_CURRENT_PAYLOAD.zlib.json').write_bytes(envelope)
result=dict(schema='r54.copy-phase64.exact92-preparation.local-check.v1',status='PASS_LOCAL_EXACT_SOURCE_AND_METADATA_PREDICATES_ONLY',original92_bytes=3064906,current92_bytes=sum(map(len,after.values())),unchanged90=[n for n in before if before[n]==after[n]],changed2=[n for n in before if before[n]!=after[n]],source110=positive['all110'],python73=positive['all73_AST'],positive=positive,negatives=negative,reused6_helpers_and2_audits=True,five_whole_inverses=True,excluded_local_physical_read=ast.get_source_segment(code.decode(),excluded[0]),local_native_image_available=False,full_physical_gate_executed=False,H_materialization_executed=False,numerical_qualification=None,payload=pin(payload),compressed_payload=pin(c))
(P/'LOCAL_CHECK.json').write_bytes(enc(result))
print(json.dumps(dict(status=result['status'],positives=1,negatives=len(negative),files=92,unchanged=90,changed=2,source=110,AST=73,reads=positive['read_calls'],input_files=positive['input_files'],local_native_image_available=False,report=pin(enc(result)),payload_envelope=pin(envelope)),sort_keys=True))
