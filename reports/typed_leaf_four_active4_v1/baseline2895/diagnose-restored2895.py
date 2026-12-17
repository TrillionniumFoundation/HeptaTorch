#!/usr/bin/env python3
"""Capture a new diagnostic against the exact archived2895 ELF, without new cold qualification."""
from pathlib import Path
import gzip,hashlib,importlib.util,json,os,sys,traceback
ROOT=Path('/dev/shm/heptatorch-positive-leaf-frontier2895-c10d-v1')
REPO=Path('/dev/shm/heptatorch-hole2895-original56-ci-v1/repository-v2')
BUILDER=REPO/'tools/current_runtime/typed_leaf_hole2894_v1/build.py'
FIXTURE=ROOT/'fixture/four-active4.py'
NATIVE=ROOT/'restored-native2895'
REF=ROOT/'reference-v1/actual/report.json'
SOURCE=ROOT/'aggregate2895.hepta'
HELPERS={'protocol.py':'7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9','owner_client.py':'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b','owner_memory.py':'59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547','reference_identity.py':'cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4'}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 p=Path(p);a=p.stat()
 with p.open('rb')as h:r=dict(bytes=a.st_size,sha256=hashlib.file_digest(h,'sha256').hexdigest())
 b=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode),'stable complete input');return r
def save(p,x):
 with p.open('x')as h:json.dump(x,h,indent=2,sort_keys=True,allow_nan=False);h.write('\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
need(pin(FIXTURE)==dict(bytes=25522,sha256='ee14634515e3babe11fd423342ca01d167d36153fbdda81da061b453053bc6cf'),'complete new source')
need(pin(NATIVE)==dict(bytes=10891264,sha256='c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc'),'complete restored hosted ELF')
need(pin(SOURCE)==dict(bytes=9470918,sha256='c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556'),'complete restored hosted HIA')
need(pin(BUILDER)['sha256']=='00a6d76c48c26e0340a68fe7f7eb9ed632b360d0209e8dcb77d986ecc696c1dd','fixed original complete child capture')
for name,sha in HELPERS.items():need(pin(FIXTURE.parent/'source'/name)['sha256']==sha,'complete original observer helper')
qualification=json.loads((ROOT/'reference-v1/qualification.json').read_bytes())
need(qualification['status']=='PASS_FRESH_FOUR_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE' and qualification['cases']==4 and qualification['backward_calls']==12 and qualification['actual_Torch_executed'],'complete actual fresh original reference')
need(pin(REF)==qualification['reference'],'entire actual reference')
spec=importlib.util.spec_from_file_location('four_active_original_complete_capture',BUILDER);builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
paths=[Path(__file__).resolve(),BUILDER,FIXTURE,NATIVE,REF,SOURCE,ROOT/'source-admission.json',ROOT/'reference-source-inverse.json',ROOT/'source-extraction.json',ROOT/'native-extraction.json',ROOT/'reference-v1/qualification.json',*[FIXTURE.parent/'source'/name for name in HELPERS]]
inputs={str(p):pin(p)for p in paths};out=ROOT/'native-diagnostic-v1';out.mkdir(exist_ok=False);save(out/'inputs-before.json',inputs)
allowed=sorted(os.sched_getaffinity(0));need(allowed,'CPU');os.sched_setaffinity(0,{allowed[-1]});save(out/'cpu-affinity.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0))))
failure=None
try:
 builder.run([sys.executable,'-I','-S','-B',str(FIXTURE),'--mode','native','--binary',str(NATIVE),'--reference',str(REF),'--output',str(out/'actual')],out/'process',900)
except BaseException:
 failure=traceback.format_exc();save(out/'captured-native-process-failure.json',dict(status='ORIGINAL_NATIVE_FAILURE_RETAINED',traceback=failure))
finally:
 after={str(p):pin(p)for p in paths};save(out/'inputs-after.json',after);need(inputs==after,'all source/reference/native bytes unchanged')
terminal=json.loads((out/'process/terminal.json').read_bytes())
need(terminal['stdout_EOF']and terminal['stderr_EOF']and not terminal['timed_out'],'original child complete termination')
need(pin(out/'process/stdout')==terminal['stdout']and pin(out/'process/stderr')==terminal['stderr'],'entire child streams')
report=json.loads((out/'actual/report.json').read_bytes())
rows=json.loads((out/'actual/owner-snapshots.json').read_bytes());expected={}
for row in rows:
 old=expected.setdefault(row['sha256'],row['bytes']);need(old==row['bytes'],'one length per complete Owner digest')
cas=out/'actual/owners';need({p.name for p in cas.glob('*.bin.gz')}=={k+'.bin.gz'for k in expected},'complete exact Owner set')
read=0
for digest,size in expected.items():
 h=hashlib.sha256();n=0
 with gzip.open(cas/(digest+'.bin.gz'),'rb')as f:
  while chunk:=f.read(1<<20):h.update(chunk);n+=len(chunk)
 need(n==size and h.hexdigest()==digest,'all Owner bytes / CRC / EOF');read+=n
need(len(rows)==report['owner_snapshots']and sum(x['bytes']for x in rows)==report['owner_logical_bytes'],'complete logical Owner accounting')
summary=dict(status='CAPTURED_ACTUAL2895_FOUR_ACTIVE_NATIVE_COUNTEREXAMPLE' if report['failures'] else 'PASS_ACTUAL2895_FOUR_ACTIVE_DIAGNOSTIC_ONLY',
 fresh_reference_cases=4,fresh_reference_backwards=12,planned_native_cases=4,completed_native_cases=report['cases'],
 original_native_status=report['status'],original_native_exit_code=terminal['exit_code'],original_failures=report['failures'],frames=report['frames'],
 complete_Owner_observations=len(rows),unique_Owners=len(expected),all_unique_Owner_bytes_read=read,Owner_logical_bytes=report['owner_logical_bytes'],
 all_original_Owner_SHA_length_CRC_EOF_read=True,all_original_fixture_predicates_unchanged=True,whole_inputs_before_after_identical=True,
 restored_native=pin(NATIVE),restored_HIA=pin(SOURCE),reference=pin(REF),new_native_executed=True,
 new_cold_build_qualification=False,old_build_qualification_transferred=False,full_private17467_claimed=False,full_PyTorch_rewrite_claimed=False)
save(out/'diagnosis.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)

