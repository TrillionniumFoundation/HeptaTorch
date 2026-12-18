"""Actual supervisor evidence controls; no Torch, native or numerical task."""
import hashlib,json,os,sys,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'repository/tools/current_runtime/f64_factory3485_noalias_numerical_execution_v1'
OUT=ROOT/'consumer-controls-v1'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
assert not OUT.exists();OUT.mkdir();os.umask(0o022)
consumer=module(PACKAGE/'execute.py','actual_e48_numerical_consumer_controls')
runner=module(PACKAGE/'basis/current_runtime_process.py','actual_e48_original_process_controls')
assert sha((PACKAGE/'basis/current_runtime_process.py').read_bytes())==consumer.PINS['current_runtime_process.py']
stages=[]
for name,program,wanted in [('ordinary-success','print("COMPLETE_ORDINARY_CHILD")',True),
 ('actual-nonzero','raise SystemExit(3)',False),
 ('actual-stderr','import sys;sys.stderr.write("ACTUAL_CONTROL_DIAGNOSTIC\\n")',False)]:
 directory=OUT/name;directory.mkdir()
 argv=[sys.executable,'-I','-S','-B','-c',program]
 terminal=runner.execute(argv,directory,30,cwd=ROOT,mirror_stderr=False)
 assert consumer.clean(terminal) is wanted
 for channel in ('stdout','stderr'):
  raw=(directory/('runner.'+channel)).read_bytes()
  assert len(raw)==terminal[channel+'_bytes'] and sha(raw)==terminal[channel+'_sha256']
 assert json.loads((directory/'runner.json').read_bytes())==terminal
 stages.append(dict(name=name,argv=argv,actual_original_terminal=terminal,accepted_as_clean=consumer.clean(terminal)))
success=stages[0]['actual_original_terminal'];refusals=[]
for key,value in [('stdout_EOF',False),('stderr_EOF',False),('exit_code',False),
 ('forced_cleanup',True),('timed_out',True),('running_descendants_after_cleanup',[777]),
 ('cleanup_errors',[{'explicit_control':True}]),('terminated_process_groups',[777]),
 ('execution_error',{'explicit_control':True})]:
 changed=dict(success);changed[key]=value
 assert not consumer.clean(changed)
 refusals.append(dict(field=key,rejected=True,receipt_is_explicit_mutation=True))
old=(PACKAGE/'basis/profile_preserve.py').read_bytes()
derivation=json.loads((PACKAGE/'archive-derivation.json').read_bytes())
new=old
for row in derivation['replacements']:
 before,after=row['before'].encode(),row['after'].encode();assert new.count(before)==1
 new=new.replace(before,after,1)
assert new==(PACKAGE/'preserve.py').read_bytes() and sha(new)==derivation['derived_sha256']
for row in reversed(derivation['replacements']):
 before,after=row['before'].encode(),row['after'].encode();assert new.count(after)==1
 new=new.replace(after,before,1)
assert new==old and sha(old)==derivation['original_sha256']
lock=json.loads((PACKAGE/'inputs.json').read_bytes())
for name,row in lock['files'].items():
 raw=(PACKAGE/name).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
report=dict(schema='heptatorch.noalias3485.original-numerical-consumer-controls.v1',
 status='PASS_ORIGINAL_SUPERVISOR_EVIDENCE_CONTROLS_ONLY',actual_python_processes=3,
 actual_positive_processes=1,actual_rejected_processes=2,mutated_receipt_refusals=refusals,
 actual_original_stages=stages,whole_archive_parent_source_inverse_verified=True,
 complete_consumer_lock_sha256=sha((PACKAGE/'inputs.json').read_bytes()),
 original_f64_coordinator_executed=False,original35_coordinator_executed=False,
 native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False)
(OUT/'report.json').write_bytes(encoded(report))
print(json.dumps(dict(status=report['status'],actual_processes=3,mutated_refusals=len(refusals),
 report_bytes=(OUT/'report.json').stat().st_size,report_sha256=sha((OUT/'report.json').read_bytes())),sort_keys=True))
