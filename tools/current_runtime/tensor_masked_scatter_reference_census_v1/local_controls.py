#!/usr/bin/env python3
"""Local-only parser/identity controls using already closed small48 and 11a16 records."""
from pathlib import Path
import copy, hashlib, importlib.util, json, os, stat, sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('observation_census_under_review',HERE/'census.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
old=(HERE/'small48-existing-observations.jsonl').read_bytes()
assert len(old)==805974 and hashlib.sha256(old).hexdigest()=='e9fe5682f140582f37ec454bfb4bd9e7dfda877d3bc8a5a5362899c35dc50c281'
rows=[json.loads(line) for line in old.splitlines()]
tests=[]
def rejected(name,fn):
 try:fn()
 except (AssertionError,ValueError,RuntimeError) as error:
  tests.append(dict(name=name,rejected=True,type=type(error).__name__,message=str(error)))
 else:raise AssertionError('control accepted: '+name)

total=0
for row in rows:
 m.validate_row(row,row['spec']);total+=m.all_snapshots(row,set())
assert len(rows)==48 and total==1448
good=rows[0]['before']['self']
def snapshot_test(name,change):
 x=copy.deepcopy(good);change(x);rejected(name,lambda:m.validate_snapshot(x,set()))
snapshot_test('snapshot missing version',lambda x:x.pop('version'))
snapshot_test('snapshot extra field',lambda x:x.update(extra=1))
snapshot_test('snapshot bool-as-version',lambda x:x.update(version=True))
snapshot_test('snapshot negative extent',lambda x:x.update(numel=-1))
snapshot_test('snapshot dtype width mismatch',lambda x:x.update(element_width=8))
snapshot_test('snapshot offset is unaligned byte',lambda x:x.update(storage_offset=1))
snapshot_test('snapshot offset outside storage',lambda x:x.update(storage_offset=x['storage_bytes']+4))
snapshot_test('snapshot physical extent mismatch',lambda x:x.update(storage_bytes=x['storage_bytes']+4))
snapshot_test('snapshot logical extent mismatch',lambda x:x.update(logical_hex=x['logical_hex']+'00'))
snapshot_test('snapshot physical-to-logical mismatch',lambda x:x.update(logical_hex=('01' if x['logical_hex'][:2]!='01' else '02')+x['logical_hex'][2:]))
snapshot_test('snapshot unknown dtype',lambda x:x.update(dtype='torch.complex64'))
snapshot_test('snapshot bool flag wrong type',lambda x:x.update(is_leaf=1))
snapshot_test('snapshot AD forbidden',lambda x:x.update(requires_grad=1))
snapshot_test('snapshot invalid hex',lambda x:x.update(physical_hex='zz'))

def row_test(name,change):
 x=copy.deepcopy(rows[0]);original=copy.deepcopy(x['spec']);change(x)
 rejected(name,lambda:m.validate_row(x,original))
row_test('row missing original witness',lambda x:x.pop('input_version_witnesses'))
row_test('row extra output field',lambda x:x.update(extra=True))
row_test('row changes frozen input index',lambda x:x['spec'].update(index=999))
row_test('row wrong construction stage',lambda x:x.update(stage='construction:self'))
row_test('row before dtype changed',lambda x:x['before']['source'].update(dtype='torch.bool'))
row_test('row input modified by operator',lambda x:x['input_after']['self'].update(version=8))
row_test('row output aliases input Storage',lambda x:x['output_relationship']['source'].update(same_storage=True))
row_test('row output alias returns same Tensor',lambda x:x['output_alias_relationship'].update(same_tensor=True))
row_test('row missing Version increment',lambda x:x['output_after_mutation'].update(version=x['output']['version']))
row_test('row surviving output altered',lambda x:x['output_survivor'].update(version=999))
row_test('row wrong release order',lambda x:x.update(release_order='alias_then_output'))
row_test('row witness target changed',lambda x:x['input_version_witnesses'][0].update(target='source'))
row_test('row witness aliases nonempty',lambda x:x['input_version_witnesses'][0]['alias_before'].update(numel=1))
row_test('row witness skips shared Version',lambda x:x['input_version_witnesses'][0]['inputs_after']['self'].update(version=42))
row_test('row final release changes input',lambda x:x['inputs_after_all_witness_releases']['source'].update(version=900))

authority=json.loads((HERE/'actual-authority.json').read_text());cfg=json.loads((HERE/'census-inputs.json').read_text());report=json.loads((HERE/'actual-report.json').read_text())
authority_proof=m.validate_authority(authority,cfg,report)
def authority_test(name,change):
 x=copy.deepcopy(authority);change(x);rejected(name,lambda:m.validate_authority(x,cfg,report))
def terminal_change(x,fn):
 d=json.loads(x['terminal_raw']);fn(d);x['terminal_raw']=json.dumps(d)
def output_change(x,fn):
 d=json.loads(x['output_pages_raw'][0]);fn(d);x['output_pages_raw'][0]=json.dumps(d)
authority_test('H changed exact original request',lambda x:x['request'].update(idempotency_key='other'))
authority_test('H changed original job',lambda x:x.update(job_id='other'))
authority_test('H failed terminal',lambda x:terminal_change(x,lambda d:d.update(exit_code=1)))
authority_test('H truncated output',lambda x:terminal_change(x,lambda d:d['log_truncated'].update(stdout=True)))
authority_test('H output gap',lambda x:output_change(x,lambda d:d['stdout'].update(offset=1)))
authority_test('H whole stream wrong size',lambda x:output_change(x,lambda d:d['stdout'].update(size=7000)))
authority_test('H missing EOF',lambda x:output_change(x,lambda d:d['stdout'].update(eof=False)))
authority_test('H text differs from complete hex',lambda x:output_change(x,lambda d:d['stdout'].update(text='other')))

rejected('JSON duplicate member',lambda:m.strict_json('{"x":1,"x":2}'))
rejected('JSON NaN',lambda:m.strict_json('{"x":NaN}'))
rejected('JSON infinity',lambda:m.strict_json('{"x":Infinity}'))
assert m.message_category('unfamiliar actual message')=='unclassified_original_message'
assert m.message_category(rows[-1]['message'])=='canonical_stride_overflow'

out=HERE/'local-controls-output-v1';out.mkdir(mode=0o700)
f=out/'pinned-input.bin';f.write_bytes(b'actual bytes\n');f.chmod(0o600)
pin=dict(path=str(f),bytes=13,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),mode=0o600)
assert m.read_pin(pin,{})==b'actual bytes\n'
for key,value in [('bytes',12),('sha256','0'*64),('mode',0o644),('version','unknown')]:
 rejected('whole file wrong '+key,lambda key=key,value=value:m.read_pin({**pin,key:value},{}))
rejected('bounded whole file size',lambda:m.read_pin(pin,{},maximum=1))

# Install the production audit hook only after all local controls are loaded.
# These audit events must fail before any process, network, Torch or foreign write.
m.execution_guard(out,HERE/'cases.py')
for name,event,args in [
 ('audit subprocess','subprocess.Popen',('never',[],None,None)),
 ('audit shell','os.system',(b'never',)),
 ('audit socket','socket.__new__',(None,)),
 ('audit native load','ctypes.dlopen',('never',)),
 ('audit Torch import','import',('torch',None,None,None,None)),
 ('audit foreign code','exec',(compile('pass','unapproved.py','exec'),))]:
 rejected(name,lambda event=event,args=args:sys.audit(event,*args))
rejected('audit foreign write',lambda:open(HERE/'MUST-NOT-BE-CREATED','xb'))
assert not (HERE/'MUST-NOT-BE-CREATED').exists()
writer=m.Jsonl(out/'positive-created-output.jsonl');writer.add({'observation_only':True});positive=writer.finish()
result=dict(schema='heptatorch.masked-scatter161.observation-census.local-controls.v1',
 status='PASS_LOCAL_PARSER_AND_RECORD_CONTROLS_ONLY',existing_closed_small48_rows=48,
 existing_closed_small48_snapshots=total,original_11a16_H_proof=authority_proof,
 rejected_controls=tests,rejected_count=len(tests),allowed_output=positive,
 no_H_job_submitted=True,no_Torch_or_candidate_execution=True,
 full747MB_observation_census_executed=False,reference_not_rerun=True,
 source_sha256=hashlib.sha256((HERE/'census.py').read_bytes()).hexdigest(),
 local_controls_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
m.write_json(out/'report.json',result)
print(json.dumps({'status':result['status'],'rejects':len(tests),'existing_snapshots':total,
 'source_sha256':result['source_sha256']},sort_keys=True))
