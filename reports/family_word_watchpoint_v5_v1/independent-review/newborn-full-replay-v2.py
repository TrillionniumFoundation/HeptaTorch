"""Synthetic full-reader birth-order diagnostic; performs no real process launch."""
import copy
import hashlib
import json
from pathlib import Path
import signal
import sys
import types

ROOT=Path(__file__).resolve().parent
SOURCE=Path('/tmp/root-runtime-recovery-c10d-v3/monitor-v5-source')
OUT=ROOT/'full-newborn-diagnostic-v2';OUT.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,o):p.write_bytes((json.dumps(o,sort_keys=True,indent=2)+'\n').encode())
def need(x,s):
    if not x:raise ValueError(s)
raw=(SOURCE/'family_observation.py').read_bytes()
need(sha(raw)=='f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6','fixed entire consumer')
m=types.ModuleType('independent_full_newborn_consumer');m.__file__=str(SOURCE/'family_observation.py');sys.modules[m.__name__]=m
exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__)
observer=(SOURCE/'family_watchpoint.py').read_bytes()
need(sha(observer)=='74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c','fixed entire producer')
def status(event=0,sig=signal.SIGTRAP):return 0x7f|(int(sig)<<8)|(event<<16)
birth={50:dict(pid=50,start_ticks=5007,parent_pid=1),100:dict(pid=100,start_ticks=10007,parent_pid=50),101:dict(pid=101,start_ticks=10107,parent_pid=100)}
profile=dict(native_sha256='1'*64,native_bytes=4096,entry_address=0x400000,
             debug_register_offset=848,debug_word_bytes=8,family_offset=4088,entry_prefix_hex='00'*16)
load=dict(address=0x400000,file_offset=0,bytes=4096,sha256='2'*64,flags=5)
profile_sha=sha(json.dumps(profile,sort_keys=True).encode());wire=b'fake-wire';wire_sha=sha(wire)
args=[4096,len(wire),8192,32,16384,4096,32768,32]
frame=dict(pid=101,process_start_ticks=10107,frame=1,args=args,packed_arguments_address=36864,
           return_values_address=36880,stack_pointer=40960,return_address=0x400100,initial_family=0,
           wire_sha256=wire_sha,wire_bytes=len(wire),wire_path='wire/'+wire_sha+'.bin',image_sha256='1'*64,
           owner_before_sha256='3'*64,writes=[],violations=[])
write=dict(instruction_after=0x400040,value=0,unchanged=True)
final=copy.deepcopy(frame);final['writes']=[write]
final.update(final_family=0,owner_after_sha256='3'*64,reply_capacity_sha256=sha(bytes(32)),reply_header_hex='00'*32,
             reply_header_status=0,return_packet_hex='00'*8,return_packet_word=0,returned=True,source_domain_family_preserved=True)
expected=[dict(pid=101,start_ticks=10107,image_sha256='1'*64,exit_code=0,minimum_entry_calls=1,wire_sha256_counts={wire_sha:1})]
matched=dict(kind='matched-image',registers=[0x400000,0,0,0,1],entry=0x400000,image_sha256='1'*64,image_bytes=4096,
             executable_loads=[load],profile_sha256=profile_sha,executable_loads_verified_at_exec=True,start_ticks=10107,parent_pid=100)
groups=[
 (100,status(128),[dict(kind='root-created',identity=birth[100],argv=['synthetic-only'],cwd=None)]),
 (100,status(1),[dict(kind='fork',event=1,child=101,child_identity=birth[101])]),
 (101,status(128,signal.SIGSTOP),[dict(kind='inherited-stop',signal=int(signal.SIGSTOP))]),
 (101,status(4),[dict(kind='exec',image_sha256='1'*64,image_bytes=4096,image_path='/synthetic-not-real-image'),matched]),
 (101,status(),[dict(kind='frame-enter',registers=[0x400000,args[4]+4088,0x400100,0,m.ENTER_CONTROL],**{k:v for k,v in frame.items() if k!='pid'})]),
 (101,status(),[dict(kind='family-write',frame=1,**write)]),
 (101,status(),[dict(kind='frame-return',registers=[0x400000,0,0,0,1],**{k:v for k,v in final.items() if k!='pid'})]),
 (101,status(6),[dict(kind='exit-stop',matched=True,executable_loads_verified_at_exit=True)]),
 (101,0,[dict(kind='exit',exit_code=0)]),
 (100,status(6),[dict(kind='exit-stop',matched=False,executable_loads_verified_at_exit=False)]),
 (100,0,[dict(kind='exit',exit_code=0)]),
]
results=[]
for omitted in (False,True):
    target=OUT/('omitted-newborn-stop' if omitted else 'complete-synthetic-baseline');target.mkdir();(target/'wire').mkdir()
    selected=copy.deepcopy(groups)
    if omitted:del selected[2]
    waits=[];events=[]
    for i,(pid,word,segment) in enumerate(selected,1):
        waits.append(dict(sequence=i,pid=pid,status=word,selected_pid=pid,identity=birth[pid],next_event_sequence=len(events)+1))
        for e in segment:events.append(dict(sequence=len(events)+1,pid=pid,**e))
    eraw=b''.join((json.dumps(e,sort_keys=True)+'\n').encode() for e in events)
    wraw=b''.join((json.dumps(w,sort_keys=True)+'\n').encode() for w in waits)
    child=dict(birth[101],matched=True,active=None,image_sha256='1'*64,image_bytes=4096,entry=0x400000,
               frame_count=1,write_count=1,profile_sha256=profile_sha,executable_loads=[load],
               executable_loads_verified_at_exec=True,executable_loads_verified_at_exit=True,exit_code=0)
    if omitted:child['newborn']=True
    parent=dict(birth[100],matched=False,active=None,exit_code=0)
    report=dict(schema='heptatorch.original-family-word.complete-hardware-observation.v2',
        status='PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN',profile=profile,argv=['synthetic-only'],cwd=None,
        root_exit_code=0,root_identity=birth[100],observer_source_sha256=sha(observer),observer_source_bytes=len(observer),
        observer_source_unchanged=True,observer_source_path=str(SOURCE/'family_watchpoint.py'),
        source_domain_family_preserved=True,complete_frames=1,complete_hardware_write_events=1,
        processes=[child,parent],frames=[final],failures=[],event_stream_sha256=sha(eraw),complete_event_count=len(events),
        observer_identity=birth[50],wait_collection='registered-pids-fair-wnohang-v1',kernel_wait_count=len(waits),
        kernel_terminal_drain='ECHILD',kernel_wait_stream_sha256=sha(wraw),executable_or_data_bytes_modified=False,
        original_signal_and_exit_status_forwarding=True,universal_source_noninterference_proved=False,
        full_pytorch_rewrite_complete=False,EXPLICIT_SYNTHETIC_CONTROL_NOT_NATIVE_EVIDENCE=True)
    save(target/'report.json',report);save(target/'profile.json',profile)
    (target/'producer.py').write_bytes(observer);(target/'events.jsonl').write_bytes(eraw);(target/'kernel-waits.jsonl').write_bytes(wraw)
    (target/'wire'/f'{wire_sha}.bin').write_bytes(wire)
    try:
        result=m.verify_trace(target,profile_path=target/'profile.json',observer_source_path=SOURCE/'family_watchpoint.py',
                              expected_root_argv=['synthetic-only'],expected_root_cwd=None,expected_native_processes=expected)
        save(target/'consumer-result.json',result)
        results.append(dict(case=target.name,accepted=True,status=result['status'],complete_frames=result['complete_frames'],kernel_wait_count=result['kernel_wait_count']))
    except Exception as error:
        results.append(dict(case=target.name,accepted=False,error_type=type(error).__name__,error=str(error)))
need(results[0]['accepted'],'complete explicit synthetic baseline must be accepted before adversarial conclusion')
need(results[1]['accepted'] is False,'full source-pinned consumer now rejects omitted newborn stop')
out=dict(schema='heptatorch.family-v5.complete-newborn-stop-diagnostic.v1',results=results,
         source_sha256=sha(raw),producer_sha256=sha(observer),all_data_explicitly_synthetic=True,
         actual_ptrace_or_native_or_Torch_executed=False,old_unknown_pid_root_cause_proved=False)
save(OUT/'report.json',out);print(json.dumps(out,sort_keys=True))
