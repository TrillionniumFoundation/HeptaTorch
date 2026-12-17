#!/usr/bin/env python3
"""A new physical cold capture after the observed 60224 build's raw files were lost."""
import hashlib,importlib.util,json,os,resource,sys,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
PRODUCER=R/'repo/tools/current_runtime/typed_leaf_general2912_v1'
PARENT=R/'restored2912/cold-root/cold/aggregate.hepta'
TOOLS=R/'restored2912/cold-root/cold/native/toolchain'
EXPECTED_SOURCE=dict(bytes=9657236,sha256='9f9cdc6de97a79bb2a21fe39bea8eca2b719080346826ca79c9c619c8440ef06')
EXPECTED_NATIVE=dict(bytes=11067392,sha256='1f271b6f1e19c2f084739e2601dd0a0386b59d295ee94aac17f18d254f5a9d7f')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with p.open('rb') as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
allowed=sorted(os.sched_getaffinity(0));need(bool(allowed),'CPU');os.sched_setaffinity(0,{allowed[-1]})
mem=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:')))
need(mem>=1200000,'memory floor before independent cold')
save(R/'cold-affinity.json',dict(allowed=allowed,selected=sorted(os.sched_getaffinity(0)),MemAvailable_KiB=mem))
paths=[p for p in sorted((R/'repo').rglob('*')) if p.is_file()]+[PARENT,TOOLS/'stack-module-compiler',TOOLS/'stack-linker-session',Path(__file__),R/'check-binding.py',R/'pack-cold.py']
before={str(p):pin(p) for p in paths};save(R/'cold-inputs-before.json',before)
need(pin(PRODUCER/'build.py')['sha256']=='1284785c2286fb1bba857174de6e3e4e0902db8cda3e131c37de923e16b7344d','exact fixed builder')
need(pin(PARENT)==dict(bytes=9621655,sha256='d902d868cd0676d6877b9cdfd6f791c38a3934be195bda9b932505112562e033'),'whole parent')
s=importlib.util.spec_from_file_location('actual2925_original_outer_capture',PRODUCER/'build.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
try:
 terminal=m.run([sys.executable,'-I','-S','-B',str(PRODUCER/'build.py'),'--parent',str(PARENT),'--compiler',str(TOOLS/'stack-module-compiler'),'--linker-image16',str(TOOLS/'stack-linker-session'),'--repo-root',str(R/'repo'),'--output',str(R/'cold-v2')],R/'cold-process',2400)
 top=json.loads((R/'cold-v2/build.json').read_bytes())
 need(top['status']=='PASS_COMPLETE_NATIVE_BUILD_ONLY' and top['functions']==2925,'actual native result')
 need(pin(R/'cold-v2/aggregate.hepta')==EXPECTED_SOURCE and pin(R/'cold-v2/native/heptatorch')==EXPECTED_NATIVE,'exact source and actual native recurrence')
 binding_terminal=m.run([sys.executable,'-I','-S','-B',str(R/'check-binding.py')],R/'binding-process',1200)
 after={str(p):pin(p) for p in paths};need(after==before,'every external input unchanged');save(R/'cold-inputs-after.json',after)
 binding=json.loads((R/'binding.json').read_bytes())
 need(binding['status']=='PASS_COMPLETE_TYPED_LEAF_GENERAL2925_BUILD_BINDING','full artifact reader')
 report=dict(status='PASS_NEW_PHYSICAL2925_COLD_AND_COMPLETE_BINDER',source=EXPECTED_SOURCE,native=EXPECTED_NATIVE,units=top['units'],native_processes=top['native_processes'],outer_inputs=len(json.loads((R/'cold-v2/inputs-before.json').read_bytes())),outer_processes=len(top['processes']),cold_terminal=terminal,binding_terminal=binding_terminal,max_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,previous60224_terminal_known_exit_zero=True,previous60224_full_raw_lost=True,new_process_identity=True,all_external_inputs_unchanged=True,application_cases_executed=0,Torch_cases_executed=0,numerical_qualification_transferred=False)
 save(R/'cold-observation.json',report)
 print(json.dumps({k:report[k] for k in ('status','source','native','units','native_processes','outer_inputs','max_child_RSS_KiB')}),flush=True)
 pack_terminal=m.run([sys.executable,'-I','-S','-B',str(R/'pack-cold.py')],R/'archive-process',1200)
 save(R/'archive-process-observation.json',pack_terminal)
 print(json.dumps(dict(status='PASS_NEW2925_COLD_RAW_ARCHIVE_READY',archive_ready=json.loads((R/'archives/archive-ready.json').read_bytes()))),flush=True)
except BaseException:
 save(R/'recapture-failure.json',dict(status='FAIL_NEW_PHYSICAL2925_CAPTURE',traceback=traceback.format_exc(),application_cases_executed=0))
 raise
