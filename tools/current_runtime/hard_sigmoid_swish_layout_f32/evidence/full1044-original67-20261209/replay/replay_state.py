"""Replay exact native frames/Owners and resource observations without syscalls."""
import importlib
from pathlib import Path
import resource
import sys
from types import MethodType

from capture_common import Blobs, need, parse
from replay_tensor import ReplayTorch

ROLES=('native','resource-0-0','resource-0-1','resource-1-0','resource-1-1','predecessor-refusal')
HALF='9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f'


def address_limit(raw):
    lines=[line for line in raw.decode().splitlines() if line.startswith('Max address space')]
    need(len(lines)==1,'one complete original address-space row')
    fields=lines[0][len('Max address space'):].split()
    need(len(fields)==3 and fields[2]=='bytes','original address-space units')
    return tuple(-1 if value=='unlimited' else int(value) for value in fields[:2])


class Resource:
    RLIMIT_AS=resource.RLIMIT_AS
    RLIM_INFINITY=resource.RLIM_INFINITY
    def __init__(self,state): self.state=state
    def prlimit(self,pid,kind,limits=None):
        session=self.state.by_pid(pid)
        need(kind==self.RLIMIT_AS and session.name in ROLES[1:5],'original resource session and kind')
        row=self.state.event('prlimit',session)
        requested=None if limits is None else list(limits)
        need(row['resource']==kind and row['limits']==requested,'exact original resource syscall arguments')
        before,after=self.state.blobs.get(row['before']),self.state.blobs.get(row['after'])
        result=tuple(row['result'])
        need(result==address_limit(before) and address_limit(after)==(result if limits is None else tuple(limits)),
             'complete actual before/after process limits')
        return result


class Session:
    def __init__(self,state,wire,core,row):
        self.state,self.core,self.row=state,core,row
        self.pid,self.name,self.finished=core.pid,row['name'],False
        self.run=MethodType(wire.Session.run,self)
        self.error=MethodType(wire.Session.error,self)
        self.read_constant=MethodType(wire.Session.read_constant,self)
    @property
    def frame(self): return self.core.at
    def exchange(self,request):
        need(not self.finished,'original session still open')
        return self.core.exchange(request)
    def owner(self):
        need(not self.finished,'original Owner read before close')
        return self.core.owner()
    def poll(self):
        if self.finished: return 0
        return self.state.event('poll',self)['result']
    def close_input(self):
        need(not self.finished,'original close before exact finish')
    def finish(self):
        need(not self.finished,'one original session finish')
        result=self.core.finish()
        need(result==self.row['finish'],'complete original raw frames, EOFs and Owner consumption')
        self.finished=True
        return result


class ReplayState:
    def __init__(self,args,qualifier,recorded,inputs):
        self.repository,self.output=Path(args.repository),Path(args.output)
        self.recorded,self.inputs=Path(recorded),inputs
        self.capture=self.recorded/'capture'
        self.context=parse(inputs.bind(self.capture/'context.json'))
        self.manifest=parse(inputs.bind(self.capture/'manifest.json'))
        need(self.context['paths']['script']==str(Path(qualifier).resolve())
             and self.manifest['status']=='COMPLETE_CAPTURE','actual frozen qualifier and full successful capture')
        self.report=parse(inputs.bind(self.recorded/'report.json'))
        self.blobs=Blobs(self.capture,inputs)
        calls=parse(inputs.bind(self.capture/'torch-calls.json'))
        need(calls['all_original_arithmetic_calls_intercepted'] is True
             and calls['arithmetic_counts']==dict(add_inplace=4,add=1),'complete explicit five arithmetic recordings')
        self.torch=ReplayTorch(self,calls['calls'],self.blobs,self.report['oracle'])
        self.recorded_sessions=parse(inputs.bind(self.capture/'sessions.json'))
        need([row['name'] for row in self.recorded_sessions['sessions']]==list(ROLES),'exact original six session roles')
        self.session_rows=self.recorded_sessions['sessions']
        self.events=self.recorded_sessions['events']
        self.event_at=0
        self.sessions=[]
        self.resource=Resource(self)
        self.provenance_checked=False
        self.torch_requested=False
        self.finished=False
        self.inputs.bind(self.repository/'tests/half_logical/native.py',HALF)
        sys.path.insert(0,str(self.repository/'tests'))
        self.half=importlib.import_module('half_logical.native')
        need(Path(self.half.__file__).resolve()==self.repository/'tests/half_logical/native.py','unchanged original pure Replay implementation')

    def current_case(self):
        path=self.output/'current-case.json'
        return parse(path.read_bytes()) if path.is_file() else None

    def replay_provenance(self):
        need(not self.provenance_checked,'one original provenance observation role')
        return [],self.context['original_observe_checks']

    def check_provenance(self,checks):
        need(not self.provenance_checked and checks==self.context['original_observe_checks']==self.report['oracle_checks']
             and len(checks)==11 and all(type(value) is bool and value for value in checks.values()),
             'all eleven original predicates previously recomputed from complete physical custody')
        self.provenance_checked=True

    def replay_torch(self):
        need(self.provenance_checked and not self.torch_requested,'one original real-reference role after custody')
        self.torch_requested=True
        return self.torch

    def backward(self,*args,**kwargs): return self.torch.backward(*args,**kwargs)
    def add_(self,*args,**kwargs): return self.torch.add_(*args,**kwargs)
    def add(self,*args,**kwargs): return self.torch.add(*args,**kwargs)

    def session(self,wire,image,*,directory):
        number=len(self.sessions)
        need(number<6 and Path(directory)==self.output/ROLES[number],'same original native session construction order')
        row=self.session_rows[number]
        path=Path(image).absolute()
        self.inputs.bind(path,row['image']['sha256'])
        need(self.inputs.files[str(path)]==row['image'],'exact original actual native image entity')
        original=self.recorded/row['name']
        need(row['directory']==str(original),'same original recorded session role')
        core=self.half.Replay(path,wire,original,self.inputs.bind)
        need(core.pid==row['pid'],'actual native PID and raw transport record')
        target=Path(directory)
        target.mkdir(exist_ok=False)
        (target/'raw').mkdir()
        raw=self.inputs.bind(original/'raw/transport.json')
        with (target/'raw/transport.json').open('xb') as stream: stream.write(raw)
        adapter=Session(self,wire,core,row)
        self.sessions.append(adapter)
        return adapter

    def by_pid(self,pid):
        found=[session for session in self.sessions if session.pid==pid and not session.finished]
        need(len(found)==1,'one exact recorded open session PID')
        return found[0]

    def event(self,kind,session):
        need(self.event_at<len(self.events),'one complete actual resource event remains')
        row=self.events[self.event_at]
        need(row['index']==self.event_at and row['kind']==kind and row['session']==session.name
             and row['pid']==session.pid and row['frame']==session.frame,'same original resource/proc/poll event and native frame boundary')
        need(row==parse(self.inputs.bind(self.capture/'io-events'/('event-%04d.json'%self.event_at))),
             'whole original physical per-event record')
        self.event_at+=1
        return row

    def status(self,pid):
        session=self.by_pid(pid)
        row=self.event('status',session)
        raw=self.blobs.get(row['data'])
        values=dict(line.split(':',1) for line in raw.decode().splitlines() if ':' in line)
        need(int(values['Pid'].strip())==int(values['Tgid'].strip())==pid,'same full actual native process-status record')
        return raw.decode()

    def finish(self):
        need(not self.finished and len(self.sessions)==6 and all(s.finished for s in self.sessions),
             'all six original frame/Owner streams fully replayed')
        need(self.event_at==len(self.events)==20,'all twenty original resource events consumed')
        for name in ROLES[1:5]:
            need([row['kind'] for row in self.events if row['session']==name]==['prlimit','status','prlimit','poll','prlimit'],
                 'unchanged four complete resource-event sequences')
        self.tensor_result=self.torch.finish()
        self.finished=True

    def finish_failure(self,*args):
        raise ValueError('pure predicate replay failed; no successful result or new historical capture is fabricated')
