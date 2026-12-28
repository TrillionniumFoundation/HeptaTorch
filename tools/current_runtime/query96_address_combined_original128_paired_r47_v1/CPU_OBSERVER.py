"""External timing observer for one unchanged original 128-case batch.
This module never supplies numerical results, native requests, or Owner state.
All underlying transport, graph synchronization and Owner methods execute once,
with their original arguments, return values and exception propagation.
"""
import hashlib,json,os,struct,time
from pathlib import Path

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def stat_sample(pid):
 raw=Path("/proc/%d/stat"%pid).read_bytes()
 end=raw.rfind(b")");assert end>0 and int(raw[:raw.find(b"(")].strip())==pid
 fields=raw[end+2:].split()
 assert len(fields)>=20
 return dict(pid=pid,ppid=int(fields[1]),utime=int(fields[11]),stime=int(fields[12]),starttime=int(fields[19]))
def command_group(body):
 if not isinstance(body,(bytes,bytearray,memoryview)):return "other",[],None
 body=bytes(body)
 if len(body)<32:return "other",[],None
 count=struct.unpack_from("<Q",body,8)[0]
 if count>256 or 32+64*count>len(body):return "other",[],body[:8].hex()
 commands=[struct.unpack_from("<8Q",body,32+64*i)for i in range(count)]
 group="96/7/2"if len(commands)==1 and commands[0][0]==96 and commands[0][2:4]==(7,2)else"other"
 return group,[[x[0],x[2],x[3]]if x[0]==96 else[x[0]]for x in commands],body[:8].decode("ascii",errors="backslashreplace")

class Observer:
 def __init__(self,L,OWNER,directory):
  self.L=L;self.OWNER=OWNER;self.directory=Path(directory)
  self.directory.mkdir(parents=True,exist_ok=False)
  self.path=self.directory/"EVENTS.jsonl";self.stream=self.path.open("xb",buffering=262144)
  self.clock_ticks=os.sysconf("SC_CLK_TCK");assert self.clock_ticks==100
  self.started_wall=time.monotonic_ns();self.started_cpu=time.process_time_ns()
  self.errors=[];self.rows=0;self.frames={};self.owner_events=[];self.sync_groups={}
  self.pid_identity={};self.high_water={};self.phase={};self.sync_context={};self.capture_word8={}
  self.logging_wall_ns=0;self.logging_cpu_ns=0
  self.original_exchange=L.NativeSession.exchange
  self.original_capture=OWNER.Collector.capture
  self.original_replay_type=OWNER.replay_type
  self.original_sync=L.TensorSession._sync_native_graph_owners
  self.replay_wrappers=[]
  observer=self
  def exchange(native,body,*,expected_opcodes=None):
   return observer.exchange(native,body,expected_opcodes=expected_opcodes)
  def capture(collector,label):
   return observer.capture(collector,label)
  def replay_type(native_type):
   result=observer.original_replay_type(native_type)
   original=result.exchange
   def owner_exchange(native,*args,**kwargs):
    return observer.owner_replay_exchange(original,native,*args,**kwargs)
   observer.replay_wrappers.append((result,original,owner_exchange))
   result.exchange=owner_exchange
   return result
  def sync(session):
   return observer.sync(session)
  self.wrapped_exchange=exchange;self.wrapped_capture=capture
  self.wrapped_replay_type=replay_type;self.wrapped_sync=sync
  L.NativeSession.exchange=exchange;OWNER.Collector.capture=capture
  OWNER.replay_type=replay_type;L.TensorSession._sync_native_graph_owners=sync
  self.emit(dict(event="header",schema="r47.original128.external-cpu-observer-events.v1",
                 clock_ticks=self.clock_ticks,parent_pid=os.getpid(),
                 native_and_numerical_methods_original=True,
                 per_frame_zero_ticks_do_not_imply_zero_cost=True,
                 diagnostic_only=True))

 def error(self,where,exc):
  self.errors.append(dict(where=where,type=type(exc).__name__,text=str(exc)))

 def emit(self,row):
  w=time.monotonic_ns();c=time.process_time_ns()
  self.stream.write(encode(row));self.rows+=1
  if self.rows%1024==0:self.stream.flush()
  self.logging_wall_ns+=time.monotonic_ns()-w
  self.logging_cpu_ns+=time.process_time_ns()-c

 def session_key(self,native):
  side=Path(native._trace).name
  assert side in("native","replay")
  return side+":"+str(native.pid)

 def sample(self,native,where):
  try:
   value=stat_sample(native.pid)
   assert value["ppid"]==os.getpid()
   old=self.pid_identity.setdefault(native.pid,dict(ppid=value["ppid"],starttime=value["starttime"]))
   assert old==dict(ppid=value["ppid"],starttime=value["starttime"])
   return value
  except BaseException as exc:
   self.error(where,exc);return None

 def exchange(self,native,body,*,expected_opcodes=None):
  pre_start=time.monotonic_ns();pre_cpu=time.process_time_ns()
  key=None;before=None;group="other";commands=[];magic=None
  frame_before=native._attempted;completed_before=native._completed
  try:
   key=self.session_key(native);group,commands,magic=command_group(body)
   before=self.sample(native,"exchange-pre")
  except BaseException as exc:self.error("exchange-pre-metadata",exc)
  pre_wall=time.monotonic_ns()-pre_start;pre_parent_cpu=time.process_time_ns()-pre_cpu
  call_wall=time.monotonic_ns();call_cpu=time.process_time_ns();exception=None
  try:
   return self.original_exchange(native,body,expected_opcodes=expected_opcodes)
  except BaseException as exc:
   exception=dict(type=type(exc).__name__,status=getattr(exc,"status",None),text=str(exc))
   raise
  finally:
   end_cpu=time.process_time_ns();end_wall=time.monotonic_ns()
   post_start=end_wall;post_cpu=end_cpu
   try:
    after=self.sample(native,"exchange-post")
    du=ds=None
    if before is not None and after is not None:
     assert before["starttime"]==after["starttime"]
     du=after["utime"]-before["utime"];ds=after["stime"]-before["stime"];assert du>=0 and ds>=0
    native_frame=native._attempted
    row=dict(event="base_exchange",session=key,pid=native.pid,frame=native_frame,
             frame_before=frame_before,completed_before=completed_before,completed_after=native._completed,
             group=group,commands=commands,magic=magic,phase=self.phase.get(native.pid),
             preceding_owner_word8=self.high_water.get(native.pid),
             graph_sync=self.sync_context.get(native.pid),
             before_ticks=before,after_ticks=after,user_ticks=du,system_ticks=ds,
             underlying_wall_ns=end_wall-call_wall,underlying_parent_cpu_ns=end_cpu-call_cpu,
             pre_observer_wall_ns=pre_wall,pre_observer_parent_cpu_ns=pre_parent_cpu,
             original_exception=exception)
    row["post_observer_before_emit_wall_ns"]=time.monotonic_ns()-post_start
    row["post_observer_before_emit_parent_cpu_ns"]=time.process_time_ns()-post_cpu
    bucket=self.frames.setdefault((key,group),dict(frames=0,user_ticks=0,system_ticks=0,measured_frames=0,
          underlying_wall_ns=0,underlying_parent_cpu_ns=0,pre_observer_wall_ns=0,pre_observer_parent_cpu_ns=0,
          post_observer_before_emit_wall_ns=0,post_observer_before_emit_parent_cpu_ns=0))
    bucket["frames"]+=1
    if du is not None:
     bucket["measured_frames"]+=1;bucket["user_ticks"]+=du;bucket["system_ticks"]+=ds
    for name in("underlying_wall_ns","underlying_parent_cpu_ns","pre_observer_wall_ns","pre_observer_parent_cpu_ns",
                "post_observer_before_emit_wall_ns","post_observer_before_emit_parent_cpu_ns"):bucket[name]+=row[name]
    self.emit(row)
   except BaseException as exc:self.error("exchange-final-observer",exc)

 def capture(self,collector,label):
  begin=time.monotonic_ns();cpu=time.process_time_ns();result=None;exception=None
  try:
   result=self.original_capture(collector,label)
   return result
  except BaseException as exc:
   exception=dict(type=type(exc).__name__,text=str(exc));raise
  finally:
   end=time.monotonic_ns();endcpu=time.process_time_ns()
   try:
    pid=collector.native.pid
    row=dict(event="owner_capture",session=self.session_key(collector.native),pid=pid,label=label,
             frame=collector.native._completed,underlying_wall_ns=end-begin,
             underlying_parent_cpu_ns=endcpu-cpu,original_exception=exception)
    if result is not None:
     row.update(word8=result["memory"].q(8),owner_record=result["record"],raw_bytes=len(result["raw"]))
     self.high_water[pid]=row["word8"]
     self.capture_word8[(row["frame"],label)]=row["word8"]
    self.phase[pid]=label
    self.owner_events.append({k:v for k,v in row.items()if k!="owner_record"})
    self.emit(row)
   except BaseException as exc:self.error("capture-final-observer",exc)

 def owner_replay_exchange(self,original,native,*args,**kwargs):
  start=time.monotonic_ns();cpu=time.process_time_ns();at=native._owner_at
  before_frames=sum(x["frames"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
  begin_exchange_wall=sum(x["underlying_wall_ns"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
  begin_exchange_cpu=sum(x["underlying_parent_cpu_ns"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
  exception=None
  try:return original(native,*args,**kwargs)
  except BaseException as exc:
   exception=dict(type=type(exc).__name__,text=str(exc));raise
  finally:
   end=time.monotonic_ns();endcpu=time.process_time_ns()
   try:
    end_exchange_wall=sum(x["underlying_wall_ns"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
    end_exchange_cpu=sum(x["underlying_parent_cpu_ns"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
    after_frames=sum(x["frames"]for(k,g),x in self.frames.items()if k=="replay:"+str(native.pid))
    rows=native._owner_rows[at:native._owner_at]
    if rows:
     prior=rows[-1];self.phase[native.pid]=prior["label"]
     # Word 8 comes from this run\'s original capture return, whose full payload
     # the unchanged replay method has just compared byte for byte.
     self.high_water[native.pid]=self.capture_word8[(prior["frame"],prior["label"])]
    self.emit(dict(event="owner_replay_exchange",session=self.session_key(native),pid=native.pid,
                   frame=native._completed,owner_at_before=at,owner_at_after=native._owner_at,
                   owners_verified=len(rows),owner_word8=self.high_water.get(native.pid),
                   phase=self.phase.get(native.pid),base_frames=after_frames-before_frames,
                   whole_wall_ns=end-start,whole_parent_cpu_ns=endcpu-cpu,
                   nested_base_underlying_wall_ns=end_exchange_wall-begin_exchange_wall,
                   nested_base_underlying_parent_cpu_ns=end_exchange_cpu-begin_exchange_cpu,
                   additional_observer_census_read=False,original_exception=exception))
   except BaseException as exc:self.error("replay-final-observer",exc)

 def sync(self,session):
  pid=session.native.pid
  previous=self.sync_context.get(pid)
  before=len(session._grad_nodes)
  frames_before=sum(x["frames"]for(k,g),x in self.frames.items()if k=="native:"+str(pid))
  query_before=self.frames.get(("native:"+str(pid),"96/7/2"),{}).get("frames",0)
  start=time.monotonic_ns();cpu=time.process_time_ns()
  self.sync_context[pid]=dict(live_wrapper_entries_before=before,parent_context=previous is not None)
  exception=None
  try:return self.original_sync(session)
  except BaseException as exc:
   exception=dict(type=type(exc).__name__,text=str(exc));raise
  finally:
   end=time.monotonic_ns();endcpu=time.process_time_ns()
   try:
    after=len(session._grad_nodes)
    frames_after=sum(x["frames"]for(k,g),x in self.frames.items()if k=="native:"+str(pid))
    query_after=self.frames.get(("native:"+str(pid),"96/7/2"),{}).get("frames",0)
    row=dict(event="graph_sync",pid=pid,live_wrapper_entries_before=before,live_wrapper_entries_after=after,
             underlying_wall_ns=end-start,underlying_parent_cpu_ns=endcpu-cpu,
             nested_base_frames=frames_after-frames_before,nested_query_frames=query_after-query_before,
             preceding_owner_word8=self.high_water.get(pid),original_exception=exception,
             reentrant_entry=previous is not None)
    bucket=self.sync_groups.setdefault(str(pid),dict(calls=0,wall_ns=0,parent_cpu_ns=0,
                                                   nested_base_frames=0,nested_query_frames=0))
    bucket["calls"]+=1;bucket["wall_ns"]+=end-start;bucket["parent_cpu_ns"]+=endcpu-cpu
    bucket["nested_base_frames"]+=frames_after-frames_before;bucket["nested_query_frames"]+=query_after-query_before
    self.emit(row)
   except BaseException as exc:self.error("sync-final-observer",exc)
   finally:
    if previous is None:self.sync_context.pop(pid,None)
    else:self.sync_context[pid]=previous

 def finish(self):
  assert self.L.NativeSession.exchange is self.wrapped_exchange
  assert self.OWNER.Collector.capture is self.wrapped_capture
  assert self.OWNER.replay_type is self.wrapped_replay_type
  assert self.L.TensorSession._sync_native_graph_owners is self.wrapped_sync
  self.L.NativeSession.exchange=self.original_exchange
  self.OWNER.Collector.capture=self.original_capture
  self.OWNER.replay_type=self.original_replay_type
  self.L.TensorSession._sync_native_graph_owners=self.original_sync
  for cls,original,wrapper in self.replay_wrappers:
   assert cls.exchange is wrapper;cls.exchange=original
  result=dict(schema="r47.original128.external-cpu-observer-summary.v1",
              status="PASS_DIAGNOSTIC_MEASUREMENT_COLLECTION_ONLY"if not self.errors else"FAIL_DIAGNOSTIC_MEASUREMENT_COLLECTION",
              clock_ticks=self.clock_ticks,errors=self.errors,rows=self.rows,
              frames={key+"/"+group:value for(key,group),value in self.frames.items()},
              owner_events=self.owner_events,graph_sync=self.sync_groups,pid_identity=self.pid_identity,
              wall_ns=time.monotonic_ns()-self.started_wall,parent_cpu_ns=time.process_time_ns()-self.started_cpu,
              logging_wall_ns=self.logging_wall_ns,logging_parent_cpu_ns=self.logging_cpu_ns,
              coarse_tick_resolution_seconds=1/self.clock_ticks,
              original_methods_restored=True,native_commands_added=0,
              underlying_owner_replay_and_graph_methods_unchanged=True,
              diagnostic_instrumentation_overhead_included_in_total_wall=True,
              nested_timings_must_not_be_added_together=True,full3043_qualification=False)
  self.emit(dict(event="measurement_end",errors=len(self.errors),rows_before_footer=self.rows))
  self.stream.flush();os.fsync(self.stream.fileno());self.stream.close()
  raw=self.path.read_bytes();result["events"]=dict(path=str(self.path),**pin(raw))
  return result
