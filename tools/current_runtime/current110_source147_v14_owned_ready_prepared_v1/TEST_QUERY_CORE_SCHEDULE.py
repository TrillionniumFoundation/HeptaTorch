"""Run exact production scheduling statements with real reaped child fixtures; no SOURCE qualification."""
import ast,hashlib,json,os,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=(ROOT.parent/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main');body=next(n for n in fn.body if isinstance(n,ast.Try)).body
first=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='query_result'for t in n.targets))
last=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Attribute)and t.attr=='ci147_query_context'for t in n.targets)and isinstance(n.value,ast.Constant)and n.value.value is None)
core=next(n for n in body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='core_task'for t in n.targets))
assert first<last<body.index(core)
selected=body[first:last+1]+[core];program=compile(ast.Module(body=selected,type_ignores=[]),'<exact production complete Query statements then original Core constructor>','exec')
def need(v,m):
 if not v:raise AssertionError(m)
cases=[]
for kind in ['success','query_result_rejected','query_verifier_rejected']:
 events=[];held=object()
 class Query:
  def __init__(self):
   self.pid=os.fork()
   if self.pid==0:os._exit(0)
   self.collected=False;self.receipt={'fixture':True}
  def complete(self):
   p,s=os.waitpid(self.pid,0);assert p==self.pid and s==0;self.collected=True;events.append('actual_Query_child_reaped')
   return dict(schema='r54.c8fd.complete-query-layers.v1',status='REJECTED_FIXTURE'if kind=='query_result_rejected'else'PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA',original_query=dict(status='PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS'))
 class IO:
  ci147_query_context=held
  def verify_query_record(self,*args):
   assert query.collected and self.ci147_query_context is held;events.append('original_Query_verifier_call')
   if kind=='query_verifier_rejected':raise AssertionError('intentional fixture verifier rejection')
 query=Query();io=IO()
 def start_core(*args):
  assert query.collected and io.ci147_query_context is None
  try:os.waitpid(query.pid,os.WNOHANG)
  except ChildProcessError:pass
  else:raise AssertionError('Query child was not reaped before Core construction')
  events.append('Core_constructor_called_after_Query_reaping_and_verification')
  return object()
 ns=dict(query_task=query,need=need,put=lambda p,v:dict(fixture=True),out=Path('/fixture/no-files-written'),read=lambda p:b'{"request":{}}',parse=json.loads,AIIO=io,CTASK=types.SimpleNamespace(CoreGroupTask=start_core),feature_context={},current_counts={},context={'M':object()},semantic=b'',actual_groups={'source82':{'runtime':b''}},C=types.SimpleNamespace(RP='runtime'),after_rows={},core_fixed={},core_root=Path('/fixture/no-core'),mark=lambda x:None,monotonic_start=0,current_core_program=b'',self_raw=b'')
 ns['core_work']=lambda child_mark,barrier:None
 rejected=False
 try:exec(program,ns)
 except AssertionError:rejected=True
 assert query.collected
 if kind=='success':
  assert not rejected and events==['actual_Query_child_reaped','original_Query_verifier_call','Core_constructor_called_after_Query_reaping_and_verification']and io.ci147_query_context is None
 else:
  assert rejected and not any(x.startswith('Core_constructor')for x in events)and io.ci147_query_context is held
 cases.append(dict(name=kind,pass_=True,actual_fork=True,actual_child_reaped=True,events=events))
out=dict(schema='heptatorch.source147.exact-complete-query-before-core-fixtures.v1',status='PASS_EXACT_PRODUCTION_SCHEDULE_AND_FAILURE_BOUNDARIES',checks=cases,check_count=len(cases),source=pin(raw),actual_model_or_SOURCE_executed=False,full_SOURCE_admission=None,original32_admission=None)
(ROOT/'QUERY_CORE_SCHEDULE_CHECKS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
