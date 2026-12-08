import hashlib,json,pathlib,collections
root=pathlib.Path('/home/qq/heptatorch-cbbf7222-20261208/native919-all30-v1')
SOURCE='04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb';ELF='d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b'
expected_names=["unary","half-scalar","half-rank2","half-transpose","qualify","mixed","retain","seed_layouts","square","square-seed-layouts","reciprocal-autograd","reciprocal-strided","reciprocal-seed-layouts","half-rounding","half-sign","half-square","half-reciprocal","half-sqrt","empty-f32-view","direct-half-view","half-view-arithmetic","half-view-unary","half-view-sqrt","half-view-abs","half-sigmoid","half-tanh","half-exp","half-log","leaky-relu-f32","clamp-activations-f32"]
expected_controls={"preserved-round-opcode27":4,"preserved-leaky-selector65537":2,"saved-version":2,"retained-input-and-strided-seeds":2,"fanout-owned-contributions":1,"composed-and-mutated-output":2,"unsupported-dtype":10,"noncanonical-operation-word":4,"stale-handle":2,"actual-allocation-refusal":4,"predecessor-refusal":4,"predecessor-terminal":1}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
run=read(root/'run.json');r29=read(root/'inherited29.json');r27=read(root/'inherited27.json');r19=read(root/'inherited19.json')
print(json.dumps({'phase':'report_chain_loaded','top_keys':list(run),'inherited29_keys':list(r29),'inherited27_keys':list(r27),'inherited19_keys':list(r19)},sort_keys=True),flush=True)
assert run['status']=='SCOPED_PASS' and run['full_candidate_qualified'] and run['all_suites_same_image'] and run['inputs_unchanged']
assert run['functions']==919 and run['units']==17 and run['two_cold_builds_identical']
assert run['source_sha256']==SOURCE and run['native_sha256']==ELF
assert run['canonical_credit'] is False and run['full_pytorch_rewrite_complete'] is False
assert len(run['suites'])==len({x['suite'] for x in run['suites']})==30 and {x['suite'] for x in run['suites']}==set(expected_names)
chain=[]
for n,r in [(29,r29),(27,r27),(19,r19)]:
 assert r['status']=='SCOPED_PASS' and len(r['suites'])==n and len({x['suite'] for x in r['suites']})==n
 assert r['source_sha256']==SOURCE and r['native_sha256']==ELF
 for x in r['suites']:assert x['source_sha256']==SOURCE and x['native_sha256']==ELF and x['status'] in ('PASS','SCOPED_PASS')
 chain.append({'name':'inherited%d.json'%n,'sha256':sha(root/('inherited%d.json'%n)),'suites':n})
assert run['inherited29_report_sha256']==chain[0]['sha256']
assert r29['inherited27_report_sha256']==chain[1]['sha256']
assert r27['inherited19_report_sha256']==chain[2]['sha256']
assert run['suites'][:29]==r29['suites'] and r29['suites'][:27]==r27['suites']
assert {x['suite'] for x in r27['suites'][:19]}=={x['suite'] for x in r19['suites']}
json_index={}
for p in root.rglob('*.json'):
 digest=sha(p);json_index.setdefault(digest,[]).append(p)
reports=[]
for x in run['suites']:
 assert x['source_sha256']==SOURCE and x['native_sha256']==ELF and x['status'] in ('PASS','SCOPED_PASS')
 digest=x['report_sha256'];assert digest in json_index,('missing suite raw report',x['suite'])
 paths=json_index[digest]
 if 'report' in x:assert pathlib.Path(x['report']) in paths
 data=read(paths[0])
 for k,want in [('source_sha256',SOURCE),('native_sha256',ELF)]:
  if k in data:assert data[k]==want,(x['suite'],k)
 reports.append({'suite':x['suite'],'report_sha256':digest,'raw_reports':[str(p.relative_to(root)) for p in paths]})
qpath=root/'observers/clamp-activations-f32/report.json';q=read(qpath)
assert q['status']=='PASS' and sha(qpath)==run['suites'][-1]['report_sha256']
assert (q['cases'],q['backward_cases'],q['view_backward_cases'],q['direct_leaf_cases'],q['geometry_count'])==(852,622,282,368,101)
assert q['source_sha256']==SOURCE and q['native_sha256']==ELF and q['native_executed'] is True and q['pytorch_executed'] is True
assert dict(collections.Counter(x['name'] for x in q['controls']))==expected_controls and len(q['controls'])==38
assert len(q['oracle_checks'])==11 and all(v is True for v in q['oracle_checks'].values())
assert q['resource_controls']==q['predecessor_refusals']==4
first,second=[read(root/name/'native/build.json') for name in ('first','second')]
assert first['units']==second['units'] and len(first['units'])==17
for name,b in [('first',first),('second',second)]:
 d=root/name/'native'
 assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==919 and b['source_sha256']==SOURCE and b['native_sha256']==ELF
 assert sha(d/'runtime.hepta')==SOURCE and sha(d/'heptatorch')==ELF
 for u in b['units']:assert sha(d/(u['name']+'.o'))==u['object_sha256'] and sha(d/(u['name']+'.hepta'))==u['source_sha256']
for path,digest in run['source_inputs'].items():assert sha(pathlib.Path(path))==digest,('top input changed',path)
for path,digest in q['input_pins'].items():assert sha(pathlib.Path(path))==digest,('clamp input changed',path)
process_count=0
for p in (root/'logs').glob('*.process.json'):
 data=read(p);name=data.get('name',data.get('stage'))
 assert data['exit_code']==0 and not data['timed_out'] and data['stdout_EOF'] and data['stderr_EOF'],str(p)
 for stream in ('stdout','stderr'):assert sha(root/'logs'/(name+'.'+stream))==data[stream+'_sha256']
 process_count+=1
print(json.dumps({'status':'PASS_INDEPENDENT_FULL30_READBACK','run_sha256':sha(root/'run.json'),'inherited_report_chain':chain,'suite_count':30,'suite_reports':reports,'clamp_cases':852,'clamp_backwards':622,'clamp_view_backwards':282,'clamp_direct_leaf_cases':368,'clamp_geometries':101,'clamp_runtime_controls':38,'clamp_oracle_checks':11,'native_objects':17,'source_sha256':SOURCE,'native_sha256':ELF,'source_inputs_rehashed':len(run['source_inputs']),'clamp_inputs_rehashed':len(q['input_pins']),'process_stream_pairs_verified':process_count,'new_native_execution_performed':False,'canonical_credit':False,'full_pytorch_rewrite_complete':False},sort_keys=True),flush=True)
