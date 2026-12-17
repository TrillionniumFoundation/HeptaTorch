"""Retain and consume every original public observer I/O, with original arithmetic untouched."""
import json
from pathlib import Path
import types
from derive import need

def install(native, view_native, inputs, replay=False):
    original=native.Native
    from half_logical.native import Live, Replay
    class Recording(Live):
        scope_owner_replay=True
        @property
        def frames(self):return self.s.frames
        def run(self,commands):return self.s.run(commands)
        def poll(self):return self.s.poll()
        def applied_limit_value(self):
            need(self.limit is not None and self.resource_record is not None,'actual bounded resource state')
            return self.resource_record['applied_limit'][0]
    class Reading(Replay):
        scope_owner_replay=True
        @property
        def frames(self):return self.at
        def run(self,commands):
            status,records=self.wire.parse(self.exchange(self.wire.packet(commands)))
            need(status==0,'original single command succeeds')
            return records
        def poll(self):return None
        def applied_limit_value(self):
            need(self.limit is not None,'complete recorded bounded resource state')
            return self.limit['applied_limit'][0]
    class Native(original):
        def __init__(self,args,wire,folder):
            self.wire,self.folder=wire,folder
            self.s=(Reading if replay else Recording)(args.binary,wire,folder,inputs.bind)
            self.checks,self.journal=0,[]
        def finish(self):
            if not replay:return original.finish(self)
            self.s.finish()
            actual=dict(checks=self.checks,frames=self.s.frames,journal=self.journal,
                        exit_code=0,stdout_EOF=True,stderr_EOF=True)
            need(json.loads(inputs.bind(self.folder/'observations.json'))==actual,
                 'all original checks and journals exactly reproduced from physical frames/Owners')
    for name in ('check','one','create','view','setup','tensor','command','issue'):
        need(getattr(Native,name).__code__ is getattr(original,name).__code__,'complete original Native method: '+name)
    native.Native=Native
    if replay:
        def dump(path,value):
            need(json.loads(inputs.bind(path))==value,'original complete native case report reproduced: '+str(path))
        native.dump=dump
    return dict(original_native_methods=['check','one','create','view','setup','tensor','command','issue'],
                raw_owner_bytes_recorded_or_replayed=True,resource_reader='original half_logical.native.Live/Replay')
