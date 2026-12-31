"""Exercise the exact new wait with real children, EOF and cancellation."""
from pathlib import Path
import ast,hashlib,json,os,signal,tempfile,time,types
W=Path(__file__).resolve().parent
raw=(W.parent/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();source=raw.decode()
inv=json.loads((W/'WHOLE_OWNED_READY_WAIT_INVERSE.json').read_bytes())
main=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='main')
body=next(n for n in main.body if isinstance(n,ast.Try)).body
first=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and isinstance(n.value,ast.Constant)and n.value.value=='owned Core preparation before parent physical gate')
selected=body[first:first+3]
assert isinstance(selected[0],ast.Assign)and isinstance(selected[1],ast.Expr)and isinstance(selected[2],ast.While)
lines=source.splitlines(keepends=True);selected_raw=''.join(lines[selected[0].lineno-1:selected[-1].end_lineno])
assert selected_raw==inv['exact_added_block']
program=compile(ast.Module(body=selected,type_ignores=[]),'<exact production owned-Core readiness wait>','exec')
core=types.ModuleType('_unchanged_Core_pipe_for_readiness_fixture')
core_raw=(W.parent/'derived-values/stage/CORE_GROUP_TASK_CURRENT.py').read_bytes()
exec(compile(core_raw,'CORE_GROUP_TASK_CURRENT.py','exec'),core.__dict__)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
class FixtureCancellation(BaseException):pass
def cancelled(signum,frame):raise FixtureCancellation('fixture parent cancellation delivered while waiting')
checks=[]
for kind in ['success_no_gate_authority','child_exits_before_READY','nonregular_READY','parent_cancelled_while_waiting',
             'wrong_parent_identity','already_collected','already_authorized','closed_gate_writer']:
 with tempfile.TemporaryDirectory(prefix='ready-wait-fixture-')as directory:
  root=Path(directory);ready=root/'READY.json';rd,wr=os.pipe();sr,sw=os.pipe();pid=os.fork()
  if pid==0:
   os.close(wr);os.close(sr)
   try:
    os.setpgid(0,0)
    if kind=='child_exits_before_READY':os.write(sw,b'FAILED');os._exit(7)
    if kind=='nonregular_READY':ready.mkdir();os.write(sw,b'FAILED');os._exit(7)
    if kind=='success_no_gate_authority':
     transient=bytearray(262144);del transient
     time.sleep(0.025)
     with ready.open('xb')as f:f.write(b'{"fixture_readiness_only":true}\n');f.flush();os.fsync(f.fileno())
     os.write(sw,b'READY')
    else:os.write(sw,b'WAITING')
    try:descriptor=core.read_pipe(rd)
    except AssertionError:
     os.write(sw,b'EOF_REJECTED');os._exit(0)
    assert kind=='success_no_gate_authority'and descriptor==b'fixture explicit later grant'
    os.write(sw,b'GRANT_AFTER_WAIT');os._exit(0)
   except BaseException as error:
    os.write(sw,(type(error).__name__+':'+str(error)).encode());os._exit(1)
  os.close(rd);os.close(sw);os.setpgid(pid,pid)
  task=types.SimpleNamespace(root=root,pid=pid,parent_pid=os.getpid(),collected=False,authorized=False,closed_write=False)
  if kind=='wrong_parent_identity':task.parent_pid+=1
  if kind=='already_collected':task.collected=True
  if kind=='already_authorized':task.authorized=True
  if kind=='closed_gate_writer':task.closed_write=True
  held_handler=signal.getsignal(signal.SIGALRM);error=None;started=time.monotonic();observed=[]
  try:
   if kind=='parent_cancelled_while_waiting':
    assert os.read(sr,7)==b'WAITING';observed.append('child_waiting_without_READY')
    signal.signal(signal.SIGALRM,cancelled);signal.setitimer(signal.ITIMER_REAL,0.025)
   try:exec(program,dict(core_task=task,os=os,time=time,need=need))
   except BaseException as e:error=e
   finally:
    if kind=='parent_cancelled_while_waiting':signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,held_handler)
   if kind=='success_no_gate_authority':
    assert error is None and os.read(sr,5)==b'READY'and os.waitid(os.P_PID,pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)is None
    assert not task.authorized and not task.collected and not task.closed_write
    observed+=['readiness_returned_without_reaping','child_still_blocked_without_gate_authority']
    os.write(wr,b'fixture explicit later grant')
   elif kind in('child_exits_before_READY','nonregular_READY'):
    assert isinstance(error,AssertionError)and 'owned Core exited before preparation readiness'in str(error)
    terminal=os.waitid(os.P_PID,pid,os.WEXITED|os.WNOWAIT)
    assert terminal.si_pid==pid and terminal.si_status==7
    observed+=['original_child_failure_visible','failed_child_unreaped_until_cleanup']
   elif kind=='parent_cancelled_while_waiting':
    assert isinstance(error,FixtureCancellation);observed.append('parent_cancellation_propagated_without_new_handler_or_retry')
   else:
    assert isinstance(error,AssertionError)and 'same owned uncollected unauthorized Core child'in str(error)
    observed.append('invalid_task_state_rejected_before_wait')
  finally:
   os.close(wr)
   data=b''
   while True:
    chunk=os.read(sr,4096)
    if not chunk:break
    data+=chunk
   os.close(sr);got,status,usage=os.wait4(pid,0)
   assert got==pid and os.waitstatus_to_exitcode(status)==(7 if kind in('child_exits_before_READY','nonregular_READY')else 0),(kind,error,data,status)
  if kind=='success_no_gate_authority':assert data==b'GRANT_AFTER_WAIT'
  elif kind in('child_exits_before_READY','nonregular_READY'):assert data==b'FAILED'
  elif kind=='parent_cancelled_while_waiting':assert data==b'EOF_REJECTED'
  else:assert data==b'WAITINGEOF_REJECTED'
  try:os.waitpid(pid,os.WNOHANG)
  except ChildProcessError:pass
  else:raise AssertionError('child not fully reaped')
  checks.append(dict(name=kind,pass_=True,actual_fork=True,all_streams_EOF=True,actual_wait4_reaped=True,
   elapsed_seconds=time.monotonic()-started,events=observed,remaining_bytes=data.decode(),
   failure=None if error is None else dict(type=type(error).__name__,message=str(error))))
result=dict(schema='heptatorch.source147.exact-owned-readiness-wait-fixtures.v1',
 status='PASS_REAL_CHILD_WAIT_FAILURE_EOF_CANCELLATION_AND_REAPING_BOUNDARIES',source=pin(raw),
 complete_wait_AST_used_unchanged=True,original_pipe_reader=pin(core_raw),checks=checks,check_count=len(checks),
 scheduling_hint_not_gate_authority=True,actual_model_or_SOURCE_executed=False,
 original_unit_timeout_not_replaced_or_masked=True,actual_original_180_second_SOURCE_not_qualified_by_fixture=True,
 full_SOURCE_admission=None,original32_admission=None)
(W/'OWNED_READY_WAIT_CHECKS.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(result,sort_keys=True))
