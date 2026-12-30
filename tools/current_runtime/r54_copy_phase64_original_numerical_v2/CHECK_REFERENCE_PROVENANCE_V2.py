import ast,base64,copy,hashlib,importlib.util,json,os,pathlib,shutil,types,zlib
from pathlib import Path
W=Path(__file__).resolve().parent;D=W/'native-original'
P=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2')
F=Path('/tmp/heptatorch-copy-phase64-reference-provenance-fixtures-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(p,n):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
Q=json.loads((P/'REQUEST.json').read_bytes());paths=json.loads((D/'ORIGINAL_LOCAL_MAP.json').read_bytes())
before={n:Path(v).read_bytes()for n,v in paths.items()};after=dict(before)
for n,r in{**Q['metadata'],**Q['extra_files']}.items():after[n]=r['whole_utf8'].encode();assert pin(after[n])=={k:r[k]for k in('bytes','sha256')}
assert len(before)==92 and len(after)==93 and sum(before[n]!=after[n]for n in before)==3
F.mkdir(exist_ok=False)
for role,files in [('old',before),('current',after)]:
 for n,b in files.items():
  p=F/role/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
root=F/'current/repository';agg=load(root/'tests/r54_smallint_classify_v1/native_compare.py','actual_whole_aggregate_static')
runtime=agg.module(agg.HERE/'runtime_support.py','actual_runtime_static')
repository,strict,cases,scopes,original_manifest=runtime.load()
added=agg.module(agg.HERE/'reference_readback.py','actual_additive_reader_static')
relation=agg.module(agg.HERE/'REFERENCE_PROVENANCE.py','actual_provenance_relation_static')
assert len(cases.legacy)==731 and len(cases.added)==1068
original_global_before={role:dict(fn.__globals__)for role,fn in [('original731',scopes.original_run.read_reference),('additional1068',added.read_reference)]}
K=copy.deepcopy(relation.K)
prefixes={K['original_repository']:F/'old/repository'}
direct={K['original_installation']['path']:D/'COMPARISON_INSTALL_REPORT.original.json'}
for role,label in [('original731','ORIGINAL731'),('additional1068','ADDITIONAL1068')]:
 c=K['roles'][role];directory=c['endpoint']['directory'];dest=F/'captured-fixture'/role;dest.mkdir(parents=True)
 prefixes[directory]=dest
 (dest/'report.json').write_bytes((D/(label+'_REPORT.json')).read_bytes());(dest/'process.json').write_bytes((D/(role+'.process.json')).read_bytes())
 for rel in c['captured_source_files']:
  p=dest/'producer'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(before['repository/'+rel])
def local(value):
 s=str(value)
 if s in direct:return direct[s]
 for remote,folder in prefixes.items():
  if s==remote or s.startswith(remote+'/'):return folder/s[len(remote):].lstrip('/')
 return Path(s)
class VirtualPath:
 def __init__(self,v):self.value=str(v)
 def __str__(self):return self.value
 def __fspath__(self):return self.value
 def __truediv__(self,v):return VirtualPath(str(Path(self.value)/str(v)))
 def __eq__(self,v):return str(self)==str(v)
 def __hash__(self):return hash(self.value)
 def resolve(self,strict=False):local(self).resolve(strict=strict);return self
 def is_absolute(self):return Path(self.value).is_absolute()
 def lstat(self):return local(self).lstat()
relation.Path=VirtualPath
base_read=strict.read
def perform(q,overrides=None,constants=None,original=None):
 overrides=overrides or {};relation.K=copy.deepcopy(constants or K);reads=[]
 def read(p,e=None):
  s=str(p)
  if s in overrides:
   b=overrides[s]
   if e is not None:strict.need(pin(b)=={k:e[k]for k in('bytes','sha256')},'fixture exact pin')
  else:b=base_read(local(p),e)
  reads.append(dict(path=s,**pin(b)));return b
 adapted=types.SimpleNamespace(need=strict.need,read=read,pin=strict.pin,identity=strict.identity)
 readers,proof=relation.bind(adapted,root,q,original or scopes.original_run,added)
 for role,fn in [('original731',scopes.original_run.read_reference),('additional1068',added.read_reference)]:
  rebound=readers[role];assert rebound.__code__ is fn.__code__
  assert all(rebound.__globals__[k]is v for k,v in fn.__globals__.items()if k not in ('HERE','ROOT'))
  assert rebound.__globals__['__file__']is fn.__globals__['__file__']
  assert all(fn.__globals__[k]is v for k,v in original_global_before[role].items())
 relation.final_read(adapted,proof)
 return readers,proof,reads
readers,proof,reads=perform(copy.deepcopy(Q['new_request']))
# Actual report/process bytes and every original/current source byte are real.
# Captured producer files in this LOCAL fixture are copied original source bytes;
# they are not represented as a new physical H capture or reader execution.
negatives=[]
def reject(name,q=None,overrides=None,constants=None,original=None):
 try:perform(copy.deepcopy(q or Q['new_request']),overrides,constants,original)
 except (ValueError,AssertionError,KeyError,FileNotFoundError)as e:negatives.append(dict(name=name,rejected=True,type=type(e).__name__,message=str(e)))
 else:raise AssertionError(('accepted bad provenance',name))
q=copy.deepcopy(Q['new_request']);q['legacy_reference']['directory']+='/wrong';reject('wrong-reference-directory',q)
q=copy.deepcopy(Q['new_request']);q['added_reference']['report']['sha256']='0'*64;reject('wrong-genuine-report-pin',q)
c=copy.deepcopy(K);c['original_repository']+='/wrong';reject('wrong-original-producer-root',constants=c)
for role in ['original731','additional1068']:
 c=copy.deepcopy(K);p=c['roles'][role]['process']['path'];v=json.loads((D/(role+'.process.json')).read_bytes());v['argv'][3]+='.wrong';b=enc(v);c['roles'][role]['process'].update(pin(b));c['roles'][role]['actual_argv']=v['argv'];reject(role+'-wrong-actual-source-argv-after-dependent-repin',overrides={p:b},constants=c)
 c=copy.deepcopy(K);v=json.loads((D/(role+'.process.json')).read_bytes());v['argv'][0]+='.wrong';b=enc(v);c['roles'][role]['process'].update(pin(b));c['roles'][role]['actual_argv']=v['argv'];reject(role+'-wrong-executable-after-dependent-repin',overrides={p:b},constants=c)
 c=copy.deepcopy(K);c['roles'][role]['reader_body']['sha256']='0'*64;reject(role+'-wrong-full-reader-body',constants=c)
 c=copy.deepcopy(K);relative=c['roles'][role]['relative_directory']+'/collect_reference.py';p=K['original_repository']+'/'+relative;reject(role+'-wrong-original-collector-byte',overrides={p:before['repository/'+relative]+b' '})
 p=str(root/relative);reject(role+'-wrong-current-collector-byte',overrides={p:before['repository/'+relative]+b' '})
 p=c['roles'][role]['endpoint']['directory']+'/producer/'+relative;reject(role+'-wrong-captured-collector-byte',overrides={p:before['repository/'+relative]+b' '})
 c=copy.deepcopy(K);v=json.loads((D/(role+'.process.json')).read_bytes());v['collector_sha256']='0'*64;b=enc(v);p=c['roles'][role]['process']['path'];c['roles'][role]['process'].update(pin(b));reject(role+'-wrong-process-collector-identity-after-repin',overrides={p:b},constants=c)
 c=copy.deepcopy(K);c['roles'][role]['captured_source_files'].pop(next(iter(c['roles'][role]['captured_source_files'])));reject(role+'-missing-captured-source-row',constants=c)
for role,label in [('original731','ORIGINAL731'),('additional1068','ADDITIONAL1068')]:
 c=copy.deepcopy(K);p=c['roles'][role]['process']['path'];v=json.loads((D/(role+'.process.json')).read_bytes());v['argv'][-1]+='.wrong';b=enc(v);c['roles'][role]['process'].update(pin(b));reject(role+'-wrong-installation-argument',overrides={p:b},constants=c)
def verify_inverse(inv):
 b=inv['before']['whole_utf8'].encode();a=inv['after']['whole_utf8'].encode();assert pin(b)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(a)=={k:inv['after'][k]for k in('bytes','sha256')};w=b
 for s in inv['steps']:
  x,y=s['removed'].encode(),s['inserted'].encode();o=s['offset'];assert pin(w)==s['before']and w[o:o+len(x)]==x;w=w[:o]+y+w[o+len(x):];assert pin(w)==s['after']
 assert w==a
 for s in inv['steps'][::-1]:
  x,y=s['removed'].encode(),s['inserted'].encode();o=s['offset'];assert w[o:o+len(y)]==y;w=w[:o]+x+w[o+len(y):]
 assert w==b
for inv in Q['whole_inverses'].values():verify_inverse(inv)
for name in ['NATIVE_COMPARE_WHOLE_INVERSE.json','MATERIALIZER_BODY_V1_TO_V2_WHOLE_INVERSE.json','MATERIALIZER_V1_TO_V2_WHOLE_INVERSE.json','INSTALL_LAUNCH_WHOLE_INVERSE.json']:verify_inverse(json.loads((P/name).read_bytes()))
manifest=json.loads(after['repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json'])
assert len(manifest['files'])==89 and manifest['files']=={n.removeprefix('repository/'):pin(b)for n,b in after.items()if n.startswith('repository/')and not n.endswith('/COMPLETE_SOURCE_INPUTS.json')}
original66=json.loads(after['repository/tests/r54_smallint_classify_v1/ORIGINAL_INPUTS.json']);assert len(original66)==66
for n,r in original66.items():assert pin(after['repository/'+n])==r
py={}
for n,b in after.items():
 if n.endswith('.py'):ast.parse(b,filename=n);compile(b,n,'exec');py[n]=pin(b)
assert len(py)==74
assert Q['cold']==json.loads(Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v1/REQUEST.json').read_bytes())['cold']
payload=enc(dict(schema='r54.copy-phase64.exact93-numerical-input-payload.v2',files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in after.items()}));compressed=zlib.compress(payload,9);z=zlib.decompressobj();d=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and d==payload
(P/'COMPLETE93_CURRENT_PAYLOAD.zlib.json').write_bytes(enc(dict(schema='r54.complete-utf8-zlib-envelope.v1',compressed=pin(compressed),decoded=pin(payload),data_base64=base64.b64encode(compressed).decode())))
result=dict(schema='r54.copy-phase64.reference-provenance.local-fixtures.v2',status='PASS_LOCAL_BINDING_AND_REJECTION_FIXTURES_ONLY',original92=92,current93=93,unchanged_original89=89,changed_original3=3,added_helper1=1,original66_unchanged=True,all74_AST=py,full_original731_main_code_retained=True,source_populations=dict(original=731,original_calls=2193,additional=1068,additional_calls=3204),positive_binding=proof,read_calls=reads,negative_controls=negatives,original_reader_code_objects_identical=True,all_other_global_identities_preserved=True,original___file___identities_preserved=True,native_source_and_image_unchanged=Q['cold'],captured_fixture_copies_are_not_actual_H_reads=True,actual_reader_invocation_executed=False,actual_H_preflight_and_native_qualification=None)
(P/'LOCAL_PROVENANCE_CHECK.json').write_bytes(enc(result));print(json.dumps(dict(status=result['status'],positive=1,negatives=len(negatives),files=93,original_unchanged=89,AST=74,reads=len(reads),proof=pin(enc(result)),whole_payload=pin(payload)),sort_keys=True))
