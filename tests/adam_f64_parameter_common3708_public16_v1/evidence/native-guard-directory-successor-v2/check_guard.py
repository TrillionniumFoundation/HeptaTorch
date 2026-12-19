#!/usr/bin/env python3
"""Verify the exact guard inverse and the original supervisor's directory precondition."""
import ast,hashlib,importlib.util,json,os,sys
from pathlib import Path
ROOT=Path('/run/heptatorch-optimizer-f64-workbench-v3')
OUT=ROOT/'guard-directory-regression-v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
old=(ROOT/'consumer-preparation-v1/native_guard.py').read_bytes()
new=(ROOT/'consumer-preparation-v2/native_guard.py').read_bytes()
record=json.loads((ROOT/'consumer-preparation-v2/native-guard-inverse.json').read_bytes())
assert pin(old)==record['original'] and pin(new)==record['derived'] and len(record['changes'])==4
value=old.decode()
for e in record['changes']:
 assert value.count(e['before'])==e['count']==1;value=value.replace(e['before'],e['after'])
assert value.encode()==new
for e in reversed(record['changes']):
 assert value.count(e['after'])==e['count']==1;value=value.replace(e['after'],e['before'])
assert value.encode()==old
def calls(raw):
 return [ast.dump(x,include_attributes=False) for x in ast.walk(ast.parse(raw)) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and isinstance(x.func.value,ast.Name) and (x.func.value.id,x.func.attr) in (('P','execute'),('os','execv'))]
assert calls(old)==calls(new)
supervisor=ROOT/'original16-source123/native/basis-process.py';raw=supervisor.read_bytes()
assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
spec=importlib.util.spec_from_file_location('original_process_directory_check',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
os.umask(0o022);OUT.mkdir(exist_ok=False);control=OUT/'source-control';control.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B','-c',"print('PASS_ORIGINAL_SUPERVISOR_DIRECTORY_PRECONDITION')"]
terminal=P.execute(argv,control,1200,cwd=OUT)
assert terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200
assert not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
streams={}
for name in ('stdout','stderr'):
 data=(control/('runner.'+name)).read_bytes();assert pin(data)==dict(bytes=terminal[name+'_bytes'],sha256=terminal[name+'_sha256']);streams[name]=pin(data)
assert supervisor.read_bytes()==raw
report=dict(status='PASS_WHOLE_GUARD_INVERSE_AND_ACTUAL_ORIGINAL_SUPERVISOR_DIRECTORY_PRECONDITION',original_guard=pin(old),successor_guard=pin(new),complete_four_edit_inverse=True,original_execute_and_execv_calls_identical=True,original_supervisor=pin(raw),terminal=terminal,streams=streams,native_executed=False,Torch_executed=False,original_cases_resampled=False,original_budget_seconds=1200)
(OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],report=pin((OUT/'report.json').read_bytes())),sort_keys=True))
