"""Read the combined cold and freeze the unchanged original slice102 plan only."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys
ROOT=Path(__file__).resolve().parents[2];HERE=ROOT/'slice102-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def load(name):
 p=HERE/'qualification'/(name+'.py');s=importlib.util.spec_from_file_location('combined2393_slice102_'+name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
for p in (HERE/'qualification').glob('*.py'):ast.parse(p.read_bytes(),filename=str(p))
support=load('support')
inputs,lock=support.sources(ROOT/'repository',ROOT,'09a635731abcff68ac36399b0c320da599d87b9c11d9d0d3a7dd6c4705e6e951')
binder,bound=support.admit(ROOT/'repository',ROOT,ROOT/'own-cold-v1/native/build.json',ROOT/'own-cold-v1/native/heptatorch')
cases=load('cases');plan=cases.plan();assert json.loads(inputs.read(HERE/'qualification/plan.json'))==plan
assert len(plan['cases'])==37 and len(plan['controls'])==14 and plan['fixed_total_lifecycles']==102
inverse=json.loads((HERE/'review/whole-inverses.json').read_text())
for name in ['cases.py','native_core.py','plan.json','qualify.py','replay.py']:
 row=inverse['files'][name];assert row['byte_identical'] and row['before']==row['after']==(HERE/'qualification'/name).read_text()
assert len(bound['artifacts'])==135
inputs.recheck()
report=dict(schema='heptatorch.combined2393.slice102-source-preflight.v1',status='PASS_SOURCE_ONLY_AND_OWN_COLD_READ',source_lock=pin((HERE/'qualification/source-lock.json').read_bytes()),unchanged_original_five=['cases.py','native_core.py','plan.json','qualify.py','replay.py'],native_lifecycles_planned=102,source_inputs=inputs.rows,whole_original135_artifacts=bound,native_executed=False,Torch_executed=False,qualification_transferred=False)
support.save(HERE/'review/source-preflight-report.json',report)
print(json.dumps(dict(status=report['status'],source_lock=report['source_lock'],planned_lifecycles=102,source_inputs=len(inputs.rows),complete_artifacts=len(bound['artifacts'])),sort_keys=True))
