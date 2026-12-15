"""Apply and restore an observed soft address-space bound on our own native child."""
import hashlib
import json
from pathlib import Path
import resource


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def vm_size(raw):
    values=[line.split()[1:] for line in raw.decode().splitlines() if line.startswith('VmSize:')]
    if len(values)!=1 or len(values[0])!=2 or values[0][1]!='kB':
        raise ValueError('actual Linux VmSize observation')
    return int(values[0][0])*1024


def make_runner(native):
    class Runner(native.Runner):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,**kwargs)
            self.limit_events=[]
            self.active_limits=None

        def capture_process(self,label):
            native.s.need(self.session.poll() is None,'our own native child remains live')
            rows={}
            for name in ('status','maps','limits','stat'):
                raw=(Path('/proc')/str(self.session.pid)/name).read_bytes()
                relative='process-limits/'+label+'.'+name+'.txt'
                path=self.output/relative;path.parent.mkdir(exist_ok=True)
                with path.open('xb') as stream:stream.write(raw)
                rows[name]=dict(path=relative,**identity(raw))
            return rows

        def limit_address_space(self,label):
            native.s.need(self.active_limits is None,'one explicit soft resource boundary at a time')
            state=self.session.owner()
            files_before=self.capture_process(label+'-before')
            current=vm_size((self.output/files_before['status']['path']).read_bytes())
            page=4096
            owner_mapping=(state['length']+page-1)//page*page
            requested=current+owner_mapping+2*page
            old=resource.prlimit(self.session.pid,resource.RLIMIT_AS)
            native.s.need(old[0]==resource.RLIM_INFINITY or old[0]>=requested,'original soft limit permits selected control')
            native.s.need(old[1]==resource.RLIM_INFINITY or old[1]>=requested,'retain original hard address-space limit')
            previous=resource.prlimit(self.session.pid,resource.RLIMIT_AS,(requested,old[1]))
            actual=resource.prlimit(self.session.pid,resource.RLIMIT_AS)
            native.s.need(previous==old and actual==(requested,old[1]),'actual kernel soft limit applied to original child')
            self.active_limits=old
            files_after=self.capture_process(label+'-applied')
            event=dict(kind='apply',label=label,pid=self.session.pid,original_limits=list(old),
                applied_limits=list(actual),observed_vm_size=current,observed_owner_bytes=state['length'],
                owner_mapping_bytes=owner_mapping,additional_mapping_allowance=2*page,
                complete_process_files_before=files_before,complete_process_files_after=files_after,
                hard_limit_unchanged=True,actual_prlimit_call=True)
            self.limit_events.append(event)
            return event

        def restore_address_space(self,label):
            native.s.need(self.active_limits is not None,'restore the original child soft limit')
            original=self.active_limits
            previous=resource.prlimit(self.session.pid,resource.RLIMIT_AS,original)
            actual=resource.prlimit(self.session.pid,resource.RLIMIT_AS)
            native.s.need(actual==original,'original actual kernel address-space limits restored')
            self.active_limits=None
            files=self.capture_process(label+'-restored')
            event=dict(kind='restore',label=label,pid=self.session.pid,previous_limits=list(previous),
                restored_limits=list(actual),complete_process_files=files,actual_prlimit_call=True)
            self.limit_events.append(event)
            return event

        def finish(self):
            try:
                if self.active_limits is not None:self.restore_address_space('failure-cleanup')
            finally:
                with (self.output/'process-limits.json').open('x') as stream:
                    json.dump(self.limit_events,stream,sort_keys=True,indent=2);stream.write('\n')
                super().finish()
    return Runner
