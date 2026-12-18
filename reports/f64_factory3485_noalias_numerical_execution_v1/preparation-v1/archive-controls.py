"""Exercise complete archival and rejection using an explicitly failed fixture."""
import hashlib,json,os,stat,sys,types
from pathlib import Path
R=Path(__file__).resolve().parent
PACKAGE=R/'repository/tools/current_runtime/f64_factory3485_noalias_numerical_execution_v1'
OUT=R/'archive-controls-v1'
RUNNER=Path('/tmp/heptatorch-noalias-original35-components-c10d-v1/repository/tools/current_runtime/f64_factory3485_noalias_profile_v1/basis/source_runner.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def module(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
assert not OUT.exists();OUT.mkdir(mode=0o755);os.umask(0o022)
assert sha(RUNNER.read_bytes())=='4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e'
archive=module(PACKAGE/'preserve.py','complete_e48_archive_controls')
runner=module(RUNNER,'complete_e48_archive_original_process')
fixture=OUT/'explicit-failed-fixture';fixture.mkdir()
payload=bytes(range(256))*4097
for name in ['payload-a.bin','payload-b.bin']:(fixture/name).write_bytes(payload)
failure=dict(status='FAIL_ACTUAL_E48_ORIGINAL_NUMERICAL_EXECUTION',explicit_test_fixture=True,
 complete_traceback='Explicit source-only archive fixture; no native, source admission or numerical coordinator was executed.',
 native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False)
(fixture/'report.json').write_bytes(enc(failure))
lock_sha=sha((PACKAGE/'inputs.json').read_bytes())
argv=[str(Path(sys.executable).resolve(strict=True)),'-I','-S','-B',str(PACKAGE/'preserve.py'),
 '--execution-root',str(fixture),'--output',str(OUT/'complete-archive'),
 '--expected-report-sha256',sha((fixture/'report.json').read_bytes()),'--expected-consumer-lock-sha256',lock_sha]
terminal=runner.process(argv,R,OUT/'process')
proof=json.loads((OUT/'complete-archive/report.json').read_bytes())
assert proof['status']=='PASS_COMPLETE_ORIGINAL_NUMERICAL_EXECUTION_ARCHIVE_ONLY'
assert proof['original_execution_status']=='FAIL_ACTUAL_E48_ORIGINAL_NUMERICAL_EXECUTION'
assert proof['unique_payloads']<proof['original_files']
assert proof['all_full_member_crc_eof_sha256_verified'] is True
assert proof['all_original_physical_identities_modes_and_complete_bytes_verified'] is True
refusals=[]
def refuse(label,action):
 try:action()
 except ValueError as error:refusals.append(dict(label=label,rejected=True,message=str(error)))
 else:raise AssertionError('accepted invalid original: '+label)
wrong=OUT/'negative-wrong-bytes.bin';wrong.write_bytes(b'complete original A\n')
before=archive.record(wrong);wrong.write_bytes(b'complete original B\n')
refuse('same length but changed complete bytes',lambda:archive.record(wrong,before))
mode=OUT/'negative-wrong-mode.bin';mode.write_bytes(b'unchanged complete bytes\n');mode.chmod(0o644)
before_mode=archive.record(mode);mode.chmod(0o600)
refuse('same complete bytes but changed original mode',lambda:archive.record(mode,before_mode))
report=dict(schema='heptatorch.noalias3485.actual-numerical-archive-controls.v1',
 status='PASS_ARCHIVE_INTEGRITY_CONTROLS_ONLY',explicit_failed_fixture=True,
 positive_archival_cases=1,refusals=refusals,actual_process=terminal,complete_archive_proof=proof,
 original_failure_retained_as_failure=True,complete_duplicate_payloads_deduplicated=True,
 consumer_lock_sha256=lock_sha,profile_cli_executed=False,cold_build_executed=False,
 native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False)
(OUT/'report.json').write_bytes(enc(report))
print(json.dumps(dict(status=report['status'],positive=1,refusals=len(refusals),
 report_bytes=(OUT/'report.json').stat().st_size,report_sha256=sha((OUT/'report.json').read_bytes()),
 archive_bytes=proof['archive']['bytes'],archive_sha256=proof['archive']['sha256']),sort_keys=True))
