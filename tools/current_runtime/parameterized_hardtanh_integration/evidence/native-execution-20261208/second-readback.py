import hashlib,json,pathlib,collections
root=pathlib.Path('/home/qq/heptatorch-cbbf7222-20261208/native927-all31-v1')
SOURCE='e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b';ELF='7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d'
expected_names=["unary","half-scalar","half-rank2","half-transpose","qualify","mixed","retain","seed_layouts","square","square-seed-layouts","reciprocal-autograd","reciprocal-strided","reciprocal-seed-layouts","half-rounding","half-sign","half-square","half-reciprocal","half-sqrt","empty-f32-view","direct-half-view","half-view-arithmetic","half-view-unary","half-view-sqrt","half-view-abs","half-sigmoid","half-tanh","half-exp","half-log","leaky-relu-f32","clamp-activations-f32"]
expected_controls={"preserved-round-opcode27":4,"preserved-leaky-selector65537":2,"saved-version":2,"retained-input-and-strided-seeds":2,"fanout-owned-contributions":1,"composed-and-mutated-output":2,"unsupported-dtype":10,"noncanonical-operation-word":4,"stale-handle":2,"actual-allocation-refusal":4,"predecessor-refusal":4,"predecessor-terminal":1}
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
run=read(root/'inherited30.json');r29=read(root/'inherited29.json');r27=read(root/'inherited27.json');r19=read(root/'inherited19.json')
print(json.dumps({'phase':'report_chain_loaded','top_keys':list(run),'inherited29_keys':list(r29),'inherited27_keys':list(r27),'inherited19_keys':list(r19)},sort_keys=True),flush=True)
assert run['status']=='SCOPED_PASS' and run['full_candidate_qualified'] and run['all_suites_same_image'] and run['inputs_unchanged']
assert run['functions']==927 and run['units']==17 and run['two_cold_builds_identical']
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
 assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==927 and b['source_sha256']==SOURCE and b['native_sha256']==ELF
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
print(json.dumps({'status':'PASS_INHERITED30_ON927_READBACK','run_sha256':sha(root/'inherited30.json'),'inherited_report_chain':chain,'suite_count':30,'suite_reports':reports,'clamp_cases':852,'clamp_backwards':622,'clamp_view_backwards':282,'clamp_direct_leaf_cases':368,'clamp_geometries':101,'clamp_runtime_controls':38,'clamp_oracle_checks':11,'native_objects':17,'source_sha256':SOURCE,'native_sha256':ELF,'source_inputs_rehashed':len(run['source_inputs']),'clamp_inputs_rehashed':len(q['input_pins']),'process_stream_pairs_verified':process_count,'new_native_execution_performed':False,'canonical_credit':False,'full_pytorch_rewrite_complete':False},sort_keys=True),flush=True)

# The full new matrix is checked in addition to every preserved original30 predicate.
expected_inherited_cases=[{"suite":"unary","cases":970},{"suite":"half-scalar","cases":4422},{"suite":"half-rank2","cases":394},{"suite":"half-transpose","cases":36},{"suite":"qualify","cases":None},{"suite":"mixed","cases":None},{"suite":"retain","cases":None},{"suite":"seed_layouts","cases":None},{"suite":"square","cases":194},{"suite":"square-seed-layouts","cases":28},{"suite":"reciprocal-autograd","cases":390},{"suite":"reciprocal-strided","cases":194},{"suite":"reciprocal-seed-layouts","cases":16},{"suite":"half-rounding","cases":1524},{"suite":"half-sign","cases":302},{"suite":"half-square","cases":4604},{"suite":"half-reciprocal","cases":4604},{"suite":"half-sqrt","cases":4604},{"suite":"empty-f32-view","cases":2130},{"suite":"direct-half-view","cases":1843},{"suite":"half-view-arithmetic","cases":844},{"suite":"half-view-unary","cases":2184},{"suite":"half-view-sqrt","cases":422},{"suite":"half-view-abs","cases":336},{"suite":"half-sigmoid","cases":916},{"suite":"half-tanh","cases":1120},{"suite":"half-exp","cases":871},{"suite":"half-log","cases":844},{"suite":"leaky-relu-f32","cases":2220},{"suite":"clamp-activations-f32","cases":852}]
parameter_metrics={"view_backward_cases":564,"direct_leaf_cases":2176,"backward_cases":1784,"backward_attempts":1828,"forward_refusals":288,"backward_refusals":44,"retained_view_gradient_cases":564,"bound_direct_cases":1440,"delayed_view_cases":16,"bound_pairs":40,"geometry_count":101,"resource_controls":8,"predecessor_refusals":8}
parameter_controls={"preserved-round-opcode27":4,"preserved-leaky-selector65537":2,"preserved-fixed-activations":4,"request-local-parameter-words":2,"forward-error-atomic-rollback":4,"backward-error-atomic-recovery":2,"saved-version":4,"retained-input-and-strided-seeds":4,"fanout-owned-contributions":1,"composed-and-mutated-output":2,"unsupported-dtype":20,"noncanonical-operation-word":4,"stale-handle":4,"actual-allocation-refusal":8,"predecessor-refusal":8,"predecessor-terminal":1}
complete=read(root/'run.json')
assert complete['status']=='SCOPED_PASS' and complete['full_candidate_qualified'] is True and complete['all_suites_same_image'] is True and complete['inputs_unchanged'] is True
assert complete['functions']==927 and complete['units']==17 and complete['two_cold_builds_identical'] is True
assert complete['source_sha256']==SOURCE and complete['native_sha256']==ELF
assert complete['canonical_credit'] is False and complete['full_pytorch_rewrite_complete'] is False
assert complete['inherited30_report_sha256']==sha(root/'inherited30.json')
assert complete['suites'][:30]==run['suites'] and len(complete['suites'])==len({x['suite'] for x in complete['suites']})==31
assert [{'suite':x['suite'],'cases':x.get('cases')} for x in complete['suites'][:30]]==expected_inherited_cases
pfile=root/'observers/parameterized-hardtanh-f32/report.json';param=read(pfile)
assert complete['suites'][-1]['suite']=='parameterized-hardtanh-f32' and complete['suites'][-1]['report_sha256']==sha(pfile)
assert param['status']=='PASS' and param['cases']==3160 and all(param[k]==v for k,v in parameter_metrics.items())
assert param['source_sha256']==SOURCE and param['native_sha256']==ELF and param['native_executed'] is True and param['pytorch_executed'] is True and param['all_inputs_unchanged'] is True
assert dict(collections.Counter(x['name'] for x in param['controls']))==parameter_controls and len(param['controls'])==74
assert len(param['oracle_checks'])==11 and all(v is True for v in param['oracle_checks'].values())
for path,digest in complete['source_inputs'].items():assert sha(pathlib.Path(path))==digest,('full31 input changed',path)
for path,digest in param['input_pins'].items():assert sha(pathlib.Path(path))==digest,('parameterized input changed',path)
controls=read(root/'source-controls.json')
assert controls['functions']==927 and controls['parameterized_component_source_controls']['controls']==83
assert controls['original154_controls_preserved'] is True and len(controls['integration_rejections'])==10
result={'schema':'heptatorch.native927-full31-second-readback.v1','status':'PASS_FULL31_READBACK','run_sha256':sha(root/'run.json'),'inherited30_report_sha256':sha(root/'inherited30.json'),'inherited_report_chain':chain,'suite_count':31,'inherited_case_denominators':expected_inherited_cases,'parameterized_cases':3160,'parameterized_metrics':parameter_metrics,'parameterized_runtime_controls':parameter_controls,'parameterized_source_controls':83,'source_sha256':SOURCE,'native_sha256':ELF,'native_objects':17,'source_inputs_rehashed':len(complete['source_inputs']),'parameterized_inputs_rehashed':len(param['input_pins']),'clamp_inputs_rehashed':len(q['input_pins']),'process_stream_pairs_verified':process_count,'new_native_execution_performed':False,'canonical_credit':False,'full_pytorch_rewrite_complete':False}
out=root.parent/'audit/full927-all31-second-readback.json'
with out.open('x') as f:f.write(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)
