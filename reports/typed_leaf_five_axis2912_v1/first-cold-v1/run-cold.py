#!/usr/bin/env python3
"""First independent2912 cold build after full hosted source admission; no Torch or application cases."""
import hashlib,importlib.util,json,os,resource,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution')
PRODUCER=SOURCE/'candidate-producer'
PARENT=SOURCE/'source-chain/2904/aggregate.hepta'
EXPECTED_SOURCE=dict(bytes=9621655,sha256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(p):
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
allowed=sorted(os.sched_getaffinity(0));need(allowed,'available CPU');os.sched_setaffinity(0,{allowed[-1]})
save(ROOT/'affinity.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
expected={
 'build.py':'7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a',
 'compose.py':'cd343623b284d92a866165923cdc4e3702f493a64a443e61a30d39caece06a77',
 'kernels.hepta':'d215d9ccbcadbb23adc6b9d45312716d9a2225349247ea360daae5b4297cf868',
 'generate.py':'b1fb48d52d82136f4998a3fbc224b785f10ec352f1aec50f66e8581340d50c6b',
 'basis-hia-emitter.py':'0ba54b24711ac50a53566671246279a2cffd1480d1951bafe56c5c2c1275c2fd',
 'basis-source-checker.py':'9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'}
before={n:pin(PRODUCER/n)for n in expected}
need(all(before[n]['sha256']==h for n,h in expected.items()),'every exact generated producer byte')
need(pin(PARENT)==dict(bytes=9536677,sha256='07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6'),'entire frozen2904 parent')
need(pin(SOURCE/'candidate2912/aggregate.hepta')==EXPECTED_SOURCE,'entire source-only emitted2912')
original_admission=json.loads((SOURCE/'candidate2912/source-admission.json').read_bytes())
need(original_admission['status']=='PASS_COMPLETE_ACTUAL2904_AND2895_SOURCE_INVERSES_ONLY','complete hosted source proof')
save(ROOT/'exact-producers-before.json',before)
spec=importlib.util.spec_from_file_location('first2912_complete_original_build_capture',PRODUCER/'build.py')
builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
try:
 terminal=builder.run([sys.executable,'-I','-S','-B',str(PRODUCER/'build.py'),'--parent',str(PARENT),
  '--compiler',str(SOURCE/'restored/toolchain/stack-module-compiler'),
  '--linker-image16',str(SOURCE/'restored/toolchain/stack-linker-session'),
  '--repo-root',str(SOURCE/'repository'),'--output',str(ROOT/'cold')],ROOT/'cold-process',2400)
 top=json.loads((ROOT/'cold/build.json').read_bytes())
 need(top['status']=='PASS_COMPLETE_NATIVE_BUILD_ONLY'and top['functions']==2912,'all actual native builder predicates')
 need(pin(ROOT/'cold/aggregate.hepta')==EXPECTED_SOURCE,'entire actual compiled source equals hosted source-only result')
 need(json.loads((ROOT/'cold/source-admission.json').read_bytes())==original_admission,'every original hosted admission field identical')
 need(before=={n:pin(PRODUCER/n)for n in expected},'entire exact producers unchanged')
 save(ROOT/'exact-producers-after.json',before)
 report=dict(status='PASS_FIRST_ACTUAL2912_COLD_FULL_BINDER_PENDING',source=EXPECTED_SOURCE,native=pin(ROOT/'cold/native/heptatorch'),
  units=top['units'],native_processes=top['native_processes'],complete_terminal=terminal,
  maxrss_children_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
  all_builder_native_and_outer_predicates_passed=True,independent_complete_artifact_reader_executed=False,
  application_cases_executed=0,Torch_cases_executed=0,old_UNKNOWN_or876_restarted=False)
 save(ROOT/'cold-observation.json',report)
 print(json.dumps(report),flush=True)
except BaseException:
 save(ROOT/'failure.json',dict(status='FAIL_FIRST_ACTUAL2912_COLD',traceback=traceback.format_exc(),application_cases_executed=0))
 raise
