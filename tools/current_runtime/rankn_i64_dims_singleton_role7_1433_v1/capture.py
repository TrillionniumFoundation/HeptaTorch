"""Explicit 512MiB own-child Owner capture; every original frame/EOF predicate retained."""
from pathlib import Path
import hashlib,json
CLIENT_SHA="71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p):return Path(p).read_bytes()
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def capture_session_class(wire):
    class Capture(wire.Session):
        def __init__(self,executable,directory,owners):
            super().__init__(executable,directory=directory)
            self.owners=owners
            self.events=[]
            self.phase="initialization"
            self.event_file=(directory/"owner-events.jsonl").open("x")
            self.finished=False
        def exchange(self,body):
            before=self.owner()
            response=super().exchange(body)
            after=self.owner()
            row=dict(frame=self.frames,pid=self.pid,phase=self.phase,
                request_bytes=len(body),request_sha256=sha(body),
                response_bytes=len(response),response_sha256=sha(response),
                before=self.owners.save(before),after=self.owners.save(after))
            self.events.append(row)
            self.event_file.write(json.dumps(row,sort_keys=True)+"\n")
            self.event_file.flush()
            return response
        def finish(self):
            if self.finished:return
            super().finish()
            self.event_file.close()
            need(self.input is self.output is self.stderr is None and self.exit_code==0,
                 "actual native transport closed after both EOF assertions")
            raw=read(self.directory/"owner-events.jsonl")
            dump(self.directory/"native-terminal.json",dict(
                pid=self.pid,exit_code=self.exit_code,frames=self.frames,
                stdin_closed=True,stdout_EOF_observed_by_frozen_finish=True,
                stderr_EOF_observed_by_frozen_finish=True,
                frozen_finish_source_sha256=CLIENT_SHA,
                executable_sha256=self.binary_sha256,
                owner_events_bytes=len(raw),owner_events_sha256=sha(raw)))
            self.finished=True
    return Capture

