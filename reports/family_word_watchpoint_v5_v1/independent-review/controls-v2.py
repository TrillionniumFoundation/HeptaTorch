"""Independent source and mocked wait-state checks. No fork, ptrace, HIA or Torch."""
import ast
import copy
import errno
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import signal
import sys
import types

ROOT = Path(__file__).resolve().parent
SOURCE = Path('/tmp/root-runtime-recovery-c10d-v3/monitor-v5-source')
PINS = {
 'family_watchpoint.py':'74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c',
 'family_observation.py':'f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6',
}
OUT = ROOT/'actual-controls-v2'
OUT.mkdir(parents=True,exist_ok=False)

def need(ok,message):
    if not ok: raise ValueError('independent mock control: '+message)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(o): return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def save(path,o): path.write_bytes((json.dumps(o,sort_keys=True,indent=2)+'\n').encode())

def load(name):
    path=SOURCE/name;raw=path.read_bytes();need(sha(raw)==PINS[name],name+' full fixed source')
    module=types.ModuleType('independent_'+name.replace('.','_'));module.__file__=str(path)
    sys.modules[module.__name__]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module

watch=load('family_watchpoint.py');reader=load('family_observation.py')
before={name:(SOURCE/name).read_bytes() for name in PINS}
source_derivation=json.loads((SOURCE/'source-derivation.json').read_bytes())
inverse=[]
for item in source_derivation['rows']:
    raw=before[item['name']];text=raw.decode()
    need(len(raw)==item['bytes'] and sha(raw)==item['sha256'],'whole derived source pin')
    for step in reversed(item['replacements']):
        need(text.count(step['after'])==1,'one entire derived replacement')
        text=text.replace(step['after'],step['before'],1)
    base=(SOURCE.parent/'monitor-support'/item['name']).read_bytes()
    need(text.encode()==base and len(base)==item['original_bytes'] and sha(base)==item['original_sha256'],
         'complete v4 inverse matches independently read entire file')
    inverse.append(dict(name=item['name'],bytes=len(raw),sha256=sha(raw),original_bytes=len(base),
                        original_sha256=sha(base),complete_file_inverse=True))

def method_map(raw):
    text=raw.decode();tree=ast.parse(text);result={}
    for item in tree.body:
        if isinstance(item,ast.ClassDef):
            for fn in item.body:
                if isinstance(fn,ast.FunctionDef): result[item.name+'.'+fn.name]=ast.get_source_segment(text,fn).encode()
    return result
old=method_map((SOURCE.parent/'monitor-support/family_watchpoint.py').read_bytes());new=method_map(before['family_watchpoint.py'])
changed={name for name in old if old[name]!=new[name]}
need(changed=={'Trace.__init__','Trace.run'},'only constructor and run change among all old methods')
unchanged={name:sha(raw) for name,raw in old.items() if name not in changed}

positives=[];negatives=[];diagnostics=[]
def positive(name,details): positives.append(dict(name=name,details=details,status='PASS_MOCK_OR_SOURCE_ONLY'))
def reject(name,fn):
    try: fn()
    except (ValueError,KeyError,TypeError,IndexError,ChildProcessError,OSError) as e:
        negatives.append(dict(name=name,error_type=type(e).__name__,error=str(e),status='REJECTED'))
        return
    raise ValueError('mutation unexpectedly accepted: '+name)

def stop(event=0,sig=signal.SIGTRAP): return 0x7f|(int(sig)<<8)|(event<<16)
def ident(pid,parent):return dict(pid=pid,start_ticks=pid*100+7,parent_pid=parent)
births={50:ident(50,1),100:ident(100,50),101:ident(101,100),102:ident(102,100)}

def bare(name,live=None):
    t=object.__new__(watch.Trace);t.output=OUT/name;t.output.mkdir()
    t.profile={};t.profiles={};t.live={} if live is None else copy.deepcopy(live)
    t.records=[];t.frames=[];t.failures=[];t.sequence=0;t.wait_sequence=0;t.wait_cursor=0
    t.events=(t.output/'events.jsonl').open('x');t.waits=(t.output/'kernel-waits.jsonl').open('x')
    t.observer_identity=births[50];t.producer_path=SOURCE/'family_watchpoint.py';t.producer_bytes=before['family_watchpoint.py']
    t.process_identity=lambda pid:dict(births[pid]);return t

real_os=watch.os;real_time=watch.time
def mock_system(waitpid,trace=None):
    calls=[];sleeps=[]
    def waited(pid,options):
        calls.append(dict(pid=pid,options=options,registered=sorted(trace.live) if trace is not None else None))
        return waitpid(pid,options)
    attrs=dict(vars(os));attrs.update(waitpid=waited,fork=lambda:100,pipe2=lambda flags:(20,21),
        close=lambda fd:None,write=lambda fd,raw:len(raw),getpid=lambda:50)
    watch.os=types.SimpleNamespace(**attrs)
    watch.time=types.SimpleNamespace(sleep=lambda value:sleeps.append(value))
    return calls,sleeps
def restore():watch.os=real_os;watch.time=real_time

# Child 101's initial stop is available first globally, but the exact run method
# must wait for parent's authenticated GETEVENTMSG before collecting it.
t=bare('full-mocked-parent-child');requests=[]
queues={100:[stop(128),stop(1),stop(6),0],101:[stop(128,signal.SIGSTOP),stop(6),0]}
def queued(pid,flags):
    if pid==-1:
        need(not any(queues.values()),'all pending statuses consumed before drain')
        raise ChildProcessError(errno.ECHILD,'synthetic no children')
    if pid==101: need(101 in t.live,'pending child never selected before authenticated registration')
    return (pid,queues[pid].pop(0)) if queues.get(pid) else (0,0)
calls,sleeps=mock_system(queued,t)
def request(code,pid,address=0,value=0):
    requests.append(dict(code=code,pid=pid,registered=sorted(t.live)))
    if code==watch.GETEVENTMSG:value._obj.value=101
    return 0
t.request=request
configured=[]
t.configure=lambda pid,entry,address=0,returned=0:configured.append((pid,entry,address,returned)) or [entry,address,returned,0,0]
try:
    result=t.run(['mock-root-only'],None)
finally:restore()
need(result['status']=='OPEN_OR_OBSERVED_FAMILY_VIOLATION' and result['complete_frames']==0,
     'mock run never grants actual family/numerical qualification')
need(all(c['pid'] in c['registered'] for c in calls if c['pid']!=-1),'every named wait only registered PID')
need(calls[-1]['pid']==-1 and all(c['pid']!=-1 for c in calls[:-1]),'only terminal drain uses wildcard wait')
need(configured==[(101,0,0,0)],'one newborn inherited hardware clear and no invented native image')
child_result=[r for r in result['processes'] if r['pid']==101][0]
need('newborn' not in child_result and child_result['start_ticks']==births[101]['start_ticks'],
     'newborn registration and clearing preserve exact birth identity')
files=reader.WholeFiles()
kernel=reader.verify_kernel_waits(files,t.output,result,(t.output/'events.jsonl').read_bytes())
save(t.output/'mock-system-calls.json',dict(waitpid=calls,requests=requests,configured=configured))
positive('full original run control flow with globally early child status',dict(kernel=kernel,
    source_methods_executed_unmodified=['run','record_wait','wait_registered','verify_kernel_drained'],
    operating_system_boundaries_fully_mocked=True,native_frames=0,wait_calls=len(calls)))

# Stable population fairness: a permanently hot first process cannot starve others.
t2=bare('fairness',{p:births[p] for p in (100,101,102)})
calls,_=mock_system(lambda pid,flags:(pid,stop()),t2)
try: order=[t2.wait_registered()[0] for _ in range(30)]
finally:restore();t2.events.close();t2.waits.close()
need(order==[100,101,102]*10,'exact bounded round robin across all continuously ready registered PIDs')
positive('thirty ready waits are fair',dict(order=order,count_by_pid={p:order.count(p) for p in (100,101,102)}))

t3=bare('idle-polls',{p:births[p] for p in (100,101,102)})
n=[0]
def idle(pid,flags):
    n[0]+=1
    return (pid,stop()) if n[0]==8 else (0,0)
calls,sleeps=mock_system(idle,t3)
try:got=t3.wait_registered()
finally:restore();t3.events.close();t3.waits.close()
need([c['pid'] for c in calls]==[100,101,102,100,101,102,100,101] and len(sleeps)==2 and t3.wait_sequence==1,
     'every idle round scans all live PIDs and records only successful status')
positive('idle polling covers every registered PID',dict(calls=calls,sleeps=sleeps,returned=got))

t4=bare('population-changes',{p:births[p] for p in (100,101)})
calls,_=mock_system(lambda pid,flags:(pid,stop()),t4)
try:
    first=t4.wait_registered()[0];t4.live[102]=births[102]
    second=t4.wait_registered()[0];del t4.live[101]
    remainder=[t4.wait_registered()[0] for _ in range(8)]
finally:restore();t4.events.close();t4.waits.close()
need(first==100 and second==101 and remainder.count(100)==remainder.count(102)==4,
     'finite birth/removal population remains fully visited')
positive('birth and exit do not lose a finite registered process',dict(first=first,second=second,remainder=remainder))

def bad_named():
    tr=bare('invalid-named-wait',{100:births[100]});mock_system(lambda p,f:(999,stop()),tr)
    try:tr.wait_registered()
    finally:restore();tr.events.close();tr.waits.close()
reject('kernel returns a PID other than the named live PID',bad_named)
tr=bare('empty-live');reject('cannot collect an empty registered set',tr.wait_registered);tr.events.close();tr.waits.close()

for label,outcome in [('zero child still alive',(0,0)),('unregistered pending terminal',(999,0)),('wrong child error','error')]:
    def drain(outcome=outcome,label=label):
        tr=bare('drain-'+label.replace(' ','-'))
        def mocked(p,f):
            if outcome=='error':raise ChildProcessError(errno.EINVAL,'wrong synthetic errno')
            return outcome
        mock_system(mocked,tr)
        try:tr.verify_kernel_drained()
        finally:restore();tr.events.close();tr.waits.close()
    reject('terminal drain refuses '+label,drain)

# A complete explicit kernel/semantic transcript exercises all admitted wait
# classes. Minimal semantic fields here test the new kernel join only; the full
# unchanged verify_trace remains a separate required gate on real evidence.
groups=[
 (100,stop(128),[dict(kind='root-created',identity=births[100])]),
 (100,stop(1),[dict(kind='fork',event=1,child=101,child_identity=births[101])]),
 (101,stop(128,signal.SIGSTOP),[dict(kind='inherited-stop',signal=int(signal.SIGSTOP))]),
 (101,stop(4),[dict(kind='exec'),dict(kind='matched-image')]),
 (101,stop(),[dict(kind='frame-enter'),dict(kind='family-write'),dict(kind='frame-return')]),
 (100,stop(0,signal.SIGCHLD),[dict(kind='forward-signal',signal=int(signal.SIGCHLD))]),
 (101,stop(128,signal.SIGSTOP),[dict(kind='group-stop',signal=int(signal.SIGSTOP))]),
 (101,stop(128),[dict(kind='inherited-or-interrupt-stop',signal=int(signal.SIGTRAP))]),
 (101,stop(6),[dict(kind='exit-stop')]),
 (101,0,[dict(kind='exit',exit_code=0)]),
 (100,stop(6),[dict(kind='exit-stop')]),
 (100,0,[dict(kind='exit',exit_code=0)]),
]
def transcript(groups):
    events=[];waits=[]
    for i,(pid,status,segment) in enumerate(groups,1):
        waits.append(dict(sequence=i,pid=pid,status=status,selected_pid=pid,identity=births[pid],next_event_sequence=len(events)+1))
        for e in segment:events.append(dict(sequence=len(events)+1,pid=pid,**copy.deepcopy(e)))
    report=dict(observer_identity=births[50],root_identity=births[100],wait_collection='registered-pids-fair-wnohang-v1',
                kernel_terminal_drain='ECHILD',kernel_wait_count=len(waits))
    return report,waits,events
report,waits,events=transcript(groups)
class FakeFiles:
    def __init__(self,raw):self.raw=raw;self.reads=[]
    def read(self,path):self.reads.append(str(path));return self.raw
def check(report,waits,events,raw_override=None):
    report=copy.deepcopy(report);raw=b''.join(encode(w) for w in waits) if raw_override is None else raw_override
    report['kernel_wait_stream_sha256']=sha(raw)
    return reader.verify_kernel_waits(FakeFiles(raw),Path('/explicit-synthetic-only'),report,b''.join(encode(e) for e in events))
positive('complete synthetic kernel/semantic classes',check(report,waits,events))
save(OUT/'kernel-transcript.json',dict(report=report,waits=waits,events=events))

def mutate(name,change):
    rr,ww,ee=copy.deepcopy((report,waits,events));change(rr,ww,ee)
    reject('kernel replay: '+name,lambda:check(rr,ww,ee))
mutate('selected PID differs',lambda r,w,e:w[2].update(selected_pid=100))
mutate('unregistered PID',lambda r,w,e:w[2].update(pid=102,selected_pid=102,identity=births[102]))
mutate('birth tick changed',lambda r,w,e:w[2]['identity'].update(start_ticks=1))
mutate('parent identity changed',lambda r,w,e:w[2]['identity'].update(parent_pid=50))
mutate('sequence gap',lambda r,w,e:w[4].update(sequence=10))
mutate('event interval gap',lambda r,w,e:w[4].update(next_event_sequence=7))
mutate('wrong wait count',lambda r,w,e:r.update(kernel_wait_count=len(w)-1))
mutate('first stop has wrong signal',lambda r,w,e:w[0].update(status=stop(128,signal.SIGSTOP)))
mutate('fork raw event differs',lambda r,w,e:w[1].update(status=stop(2)))
mutate('inherited stop signal differs',lambda r,w,e:w[2].update(status=stop(128)))
mutate('terminal exit code differs',lambda r,w,e:w[9].update(status=7<<8))
mutate('non-stopped status',lambda r,w,e:w[2].update(status=0xffff))
mutate('missing ECHILD confirmation',lambda r,w,e:r.update(kernel_terminal_drain='UNKNOWN'))
mutate('wrong observer birth relationship',lambda r,w,e:r['observer_identity'].update(pid=9))
mutate('raw status out of range',lambda r,w,e:w[2].update(status=1<<32))
mutate('extra kernel record key',lambda r,w,e:w[2].update(hidden=True))
mutate('hardware event order changed',lambda r,w,e:e[6].update(kind='frame-return'))
mutate('fork child reuses original root PID',lambda r,w,e:e[1].update(child=100,child_identity=births[100]))
raw=b''.join(encode(w) for w in waits)
reject('kernel replay: missing terminal newline',lambda:check(report,waits,events,raw[:-1]))
first=encode(waits[0]);duplicate=first[:-2]+b',"pid":100}\n'+b''.join(encode(w) for w in waits[1:])
reject('kernel replay: duplicate JSON key',lambda:check(report,waits,events,duplicate))

early=copy.deepcopy(groups);early[1],early[2]=early[2],early[1]
r,w,e=transcript(early)
reject('kernel replay: child collected before parent registers birth',lambda:check(r,w,e))
missing=copy.deepcopy(groups);del missing[9]
r,w,e=transcript(missing)
reject('kernel replay: one child has no terminal state',lambda:check(r,w,e))

# Explicitly explore a limitation without pretending the layer is the full
# semantic reader: does it itself require the first child stop before exec?
omitted=copy.deepcopy(groups);del omitted[2]
r,w,e=transcript(omitted)
try:
    accepted=check(r,w,e)
    diagnostics.append(dict(name='kernel layer alone permits registered child exec without newborn-stop record',
                            accepted=True,details=accepted,full_semantic_reader_not_executed=True))
except Exception as exc:
    diagnostics.append(dict(name='newborn-stop omission diagnostic',accepted=False,error=str(exc)))

need(all(d.get('accepted') is False for d in diagnostics),'newborn omission now rejected')
need(all((SOURCE/name).read_bytes()==raw for name,raw in before.items()),'all full reviewed sources unchanged')
result=dict(schema='heptatorch.family-watchpoint-v5.independent-source-and-mock-controls.v1',
    status='PASS_COMPLETE_V4_INVERSE_AND_BOUNDED_MOCK_WAIT_CONTROLS',
    source_inverse=inverse,all_unchanged_original_methods=unchanged,
    changed_original_methods=sorted(changed),positive_controls=positives,negative_controls=negatives,
    diagnostics=diagnostics,positive_count=len(positives),negative_count=len(negatives),
    actual_ptrace_performed=False,actual_fork_performed=False,actual_native_or_Torch_executed=False,
    old_unknown_pid_root_cause_proved=False,hardware_observation_qualified=False,
    full_original35_qualified=False,full_pytorch_rewrite_complete=False,
    control_source=dict(bytes=Path(__file__).stat().st_size,sha256=sha(Path(__file__).read_bytes())))
save(OUT/'report.json',result)
print(json.dumps({k:result[k] for k in ('status','positive_count','negative_count','diagnostics')},sort_keys=True))
