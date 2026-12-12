"""Exact actual Linux pressure records and a no-OS pure replay of those same records."""
from pathlib import Path
import json
NAMES={"before_limits":"resource-limits-before.txt","restricted_limits":"resource-limits-restricted.txt","after_limits":"resource-limits-after.txt","before_status":"resource-status-before.txt","before_auxv":"resource-auxv-before.bin"}
def need(v,m):
 if not v:raise AssertionError(m)
def write(path,raw):
 with Path(path).open("xb")as f:f.write(raw)
def dump(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
class Live:
 def __init__(self,capacity,directory):
  self.capacity=capacity;self.directory=Path(directory)/"resource-window";self.started=False;self.finished=False;self.restored=False
 def begin(self,native):
  import resource
  need(not self.started and not self.finished,"one fixed original pressure window")
  self.native=native;self.original=resource.prlimit(native.pid,resource.RLIMIT_AS);self.owner=native.owner();self.directory.mkdir()
  before_limits=Path("/proc/%d/limits"%native.pid).read_bytes();before_status=Path("/proc/%d/status"%native.pid).read_bytes()
  write(self.directory/NAMES["before_limits"],before_limits);write(self.directory/NAMES["before_status"],before_status)
  budget=self.capacity.capture(native,self.directory,"resource",before_limits,before_status,self.original)
  need(native.owner()==self.owner,"full Owner unchanged by actual capacity observation")
  self.budget=budget;self.started=True
  try:
   resource.prlimit(native.pid,resource.RLIMIT_AS,(budget["native_limit_bytes"],self.original[1]))
   restricted=Path("/proc/%d/limits"%native.pid).read_bytes();write(self.directory/NAMES["restricted_limits"],restricted)
   need(resource.prlimit(native.pid,resource.RLIMIT_AS)==(budget["native_limit_bytes"],self.original[1])
    and self.capacity.parse_limits(restricted)==(budget["native_limit_bytes"],self.original[1]),"actual kernel soft limit is exactly the original capacity formula")
   self.context=dict(pid=native.pid,before_frame=native.frames,begin_phase=native.phase)
   dump(self.directory/"context.json",self.context)
   return budget
  except BaseException:
   resource.prlimit(native.pid,resource.RLIMIT_AS,self.original);self.restored=True;raise
 def end(self):
  import resource
  need(self.started and not self.finished,"one real resource restoration")
  resource.prlimit(self.native.pid,resource.RLIMIT_AS,self.original);self.restored=True
  after=Path("/proc/%d/limits"%self.native.pid).read_bytes();write(self.directory/NAMES["after_limits"],after)
  need(resource.prlimit(self.native.pid,resource.RLIMIT_AS)==self.original,"actual original soft/hard pair restored")
  evidence={k:(self.directory/name).read_bytes()for k,name in NAMES.items()}
  self.capacity.verify_record(self.owner,self.native.pid,self.budget,evidence);self.finished=True
  return dict(context=self.context,budget=self.budget,evidence_sha256={k:self.capacity.sha(v)for k,v in evidence.items()})
 def abort(self):
  if self.started and not self.restored:
   import resource
   resource.prlimit(self.native.pid,resource.RLIMIT_AS,self.original);self.restored=True
class Replay:
 def __init__(self,capacity,directory,read):
  self.capacity=capacity;self.directory=Path(directory)/"resource-window";self.read=read;self.started=False;self.finished=False
 def begin(self,native):
  need(not self.started and not self.finished,"one replayed original fixed pressure window")
  expected={"resource-capacity.json","context.json",*NAMES.values()}
  need({p.name for p in self.directory.iterdir()}==expected,"all and only complete original resource observations")
  self.budget=json.loads(self.read(self.directory/"resource-capacity.json"))
  self.evidence={k:self.read(self.directory/name)for k,name in NAMES.items()}
  self.context=json.loads(self.read(self.directory/"context.json"))
  need(self.context==dict(pid=native.pid,before_frame=native.frames,begin_phase=native.phase),"actual original PID/frame/phase of applying resource limit")
  self.owner=native.owner();self.capacity.verify_record(self.owner,native.pid,self.budget,self.evidence)
  self.started=True;return self.budget
 def end(self):
  need(self.started and not self.finished,"one pure original restoration observation");self.finished=True
  return dict(context=self.context,budget=self.budget,evidence_sha256={k:self.capacity.sha(v)for k,v in self.evidence.items()})
 def abort(self):pass
