"""Four bounded pending calls to the original stable full-byte reader. No read/result cache."""
import concurrent.futures,copy,hashlib,time
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete original returned bytes")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def key(args):
 need(type(args)is tuple and len(args)in(1,2),"original logical read call arity")
 path=Path(args[0]);need(path.is_absolute(),"absolute original logical read path")
 expected=None
 if len(args)==2:
  need(type(args[1])is dict and type(args[1].get("bytes"))is int and args[1]["bytes"]>=0 and type(args[1].get("sha256"))is str,"complete original expected byte identity")
  expected=copy.deepcopy(args[1])
 return dict(path=str(path),arity=len(args),expected=expected)
class OrderedFinalReads:
 def __init__(self,original_read,jobs):
  need(callable(original_read)and type(jobs)is list and len(jobs)==587,"the original reader and all587 logical calls")
  self.original_read=original_read;self.jobs=tuple(tuple(x)for x in jobs)
  self.keys=tuple(key(x)for x in self.jobs);self.cursor=0;self.rows=[]
  self.pending={};self.pool=None;self.closed=False;self.completed=False;self.maximum_pending=0
  self.started_ns=time.monotonic_ns();self.started_cpu_ns=time.process_time_ns()
 def _work(self,i):
  args=self.jobs[i];need(key(args)==self.keys[i],"unchanged complete scheduled arguments")
  wall=time.monotonic_ns();cpu=time.thread_time_ns()
  value=self.original_read(*args)
  row=dict(index=i,call=self.keys[i],result=pin(value),wall_ns=time.monotonic_ns()-wall,thread_cpu_ns=time.thread_time_ns()-cpu)
  return value,row
 def _submit(self,i):
  need(self.pool is not None and not self.closed and i not in self.pending,"one live scheduled logical read")
  self.pending[i]=self.pool.submit(self._work,i)
  self.maximum_pending=max(self.maximum_pending,len(self.pending))
  need(self.maximum_pending<=4,"at most four pending reads or results")
 def __enter__(self):
  need(self.pool is None and not self.closed,"one four-worker reader scope")
  self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=4)
  try:
   for i in range(4):self._submit(i)
  except BaseException:
   self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True;raise
  return self
 def read(self,*args):
  i=self.cursor
  need(self.pool is not None and not self.closed and i<len(self.jobs),"read only within the complete ordered scope")
  need(key(args)==self.keys[i],"same original call order, arity and complete expected argument")
  value,row=self.pending.pop(i).result()
  need(row["index"]==i and row["call"]==self.keys[i],"complete original result belongs to this logical read")
  self.rows.append(row);self.cursor+=1
  if i+4<len(self.jobs):self._submit(i+4)
  return value
 def __exit__(self,kind,error,tb):
  try:
   if kind is None:
    need(self.cursor==len(self.jobs)and len(self.rows)==len(self.jobs)and not self.pending,"all587 original reads and returned results consumed")
    self.completed=True
  finally:
   need(self.pool is not None,"reader pool existed")
   self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True
  return False
 def report(self):
  need(self.closed and self.completed and self.cursor==587 and len(self.rows)==587,"all original reads and workers completed before proof")
  need([r["index"]for r in self.rows]==list(range(587))and[self.keys[i]for i in range(587)]==[r["call"]for r in self.rows],"complete original logical sequence retained")
  return dict(schema="r47.e09.ordered-final-stable-readback.v3",status="PASS_ALL587_ORIGINAL_STABLE_READS",logical_reads=587,max_workers=4,maximum_pending=self.maximum_pending,all_workers_joined=True,original_reader_unchanged=True,no_input_or_result_cache=True,all_logical_roles_retained=True,total_read_bytes=sum(r["result"]["bytes"]for r in self.rows),elapsed_ns=time.monotonic_ns()-self.started_ns,cpu_ns=time.process_time_ns()-self.started_cpu_ns,rows=self.rows)
