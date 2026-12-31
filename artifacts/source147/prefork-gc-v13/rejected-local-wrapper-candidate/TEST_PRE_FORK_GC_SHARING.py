"""Exercise production GC statements with real fork and original cleanup ordering."""
from pathlib import Path
import ast,gc,hashlib,json,os,resource,signal,weakref
W=Path(__file__).resolve().parent
source=(W.parent/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();tree=ast.parse(source)
main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
wrapper=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='run_explicit_ai_source')
body=next(n for n in main.body if isinstance(n,ast.Try)).body
freezes=[n for n in body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and isinstance(n.value.func.value,ast.Name)and n.value.func.value.id=='gc']
assert len(freezes)==2 and all(ast.get_source_segment(source.decode(),n)=='gc.freeze()'for n in freezes)
freeze_code=[compile(ast.Module(body=[n],type_ignores=[]),'<exact-source-freeze>','exec')for n in freezes]
wrapper_code=compile(ast.Module(body=[wrapper],type_ignores=[]),'<exact-source-wrapper>','exec')
checks=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enter(main_stub):
 original=object();ns=dict(gc=gc,need=need,read=original,main=main_stub);exec(wrapper_code,ns);return ns,original
class Cycle:pass
def young_cycle_collects():
 young=Cycle();young.loop=young;ref=weakref.ref(young);del young
 gc.collect();assert ref()is None
def success():
 assert gc.isenabled() and gc.get_freeze_count()==0
 old=Cycle();old.loop=old;graph=dict(root=old,nested=[{'x':1},[2,3]])
 ids=(id(graph),id(graph['root']),id(graph['nested']),id(graph['nested'][0]),id(graph['nested'][1]))
 child_report=[];events=[]
 def run():
  ns['read']=object();exec(freeze_code[0],ns);assert gc.isenabled()and gc.get_freeze_count()>0
  events.append('first_production_freeze');young_cycle_collects()
  reader,writer=os.pipe();pid=os.fork()
  if pid==0:
   os.close(reader)
   try:
    assert gc.isenabled()and gc.get_freeze_count()>0
    assert ids==(id(graph),id(graph['root']),id(graph['nested']),id(graph['nested'][0]),id(graph['nested'][1]))
    assert graph['root'].loop is graph['root'];young_cycle_collects();graph['nested'][1].append(4)
    report=dict(pass_=True,actual_fork=True,all_inherited_object_identities_preserved=True,new_cycles_collected_with_automatic_gc_enabled=True,old_frozen_objects_remain_mutable=True)
    os.write(writer,(json.dumps(report)+'\n').encode());os.close(writer);os._exit(0)
   except BaseException:
    os.close(writer);os._exit(1)
  os.close(writer);chunks=[]
  try:
   while True:
    b=os.read(reader,65536)
    if not b:break
    chunks.append(b)
  finally:os.close(reader)
  waited,status=os.waitpid(pid,0);assert waited==pid and os.waitstatus_to_exitcode(status)==0
  child_report.append(json.loads(b''.join(chunks)));events.append('real_child_reaped')
  assert graph['nested'][1]==[2,3]and ids==(id(graph),id(graph['root']),id(graph['nested']),id(graph['nested'][0]),id(graph['nested'][1]))
  exec(freeze_code[1],ns);assert gc.isenabled()and gc.get_freeze_count()>0;events.append('second_production_freeze')
  young_cycle_collects();events.append('original_main_cleanup_returned');return 17
 ns,original=enter(run);assert ns['run_explicit_ai_source']()==17 and ns['read']is original and gc.get_freeze_count()==0 and gc.isenabled()
 assert events==['first_production_freeze','real_child_reaped','second_production_freeze','original_main_cleanup_returned']
 checks.append(dict(name='success_actual_fork_and_both_production_freezes',pass_=True,child=child_report[0],actual_child_reaped=True,parent_graph_and_read_restored=True,permanent_generation_empty_after_original_cleanup=True,events=events))
def failure():
 events=[]
 def run():
  ns['read']=object()
  try:exec(freeze_code[0],ns);events.append('production_freeze');raise ValueError('intentional fixture failure')
  finally:events.append('original_main_failure_cleanup_completed')
 ns,original=enter(run)
 try:ns['run_explicit_ai_source']();raise AssertionError('failure must propagate')
 except ValueError as e:assert str(e)=='intentional fixture failure'
 assert ns['read']is original and gc.isenabled()and gc.get_freeze_count()==0
 assert events==['production_freeze','original_main_failure_cleanup_completed']
 checks.append(dict(name='failure_original_exception_propagates_after_full_restore',pass_=True,events=events,read_identity_restored=True,permanent_generation_empty=True))
def existing_state_rejected():
 called=[]
 def run():called.append(True)
 ns,original=enter(run);gc.freeze();before=gc.get_freeze_count();assert before>0
 try:
  try:ns['run_explicit_ai_source']();raise AssertionError('external frozen state must reject')
  except AssertionError as e:assert str(e)=='isolated SOURCE owns its previously empty GC permanent generation'
  assert not called and ns['read']is original and gc.get_freeze_count()>0 and gc.isenabled()
 finally:gc.unfreeze()
 checks.append(dict(name='preexisting_external_permanent_generation_rejected_without_mutation',pass_=True,main_not_called=True))
def frozen_cycles_restore_collection():
 gc.collect();holder={}
 def run():
  old=Cycle();old.loop=old;holder['weak']=weakref.ref(old);exec(freeze_code[0],ns);del old
  gc.collect();assert holder['weak']()is not None
  return 0
 ns,original=enter(run);assert ns['run_explicit_ai_source']()==0;gc.collect();assert holder['weak']()is None and ns['read']is original and gc.isenabled()and gc.get_freeze_count()==0
 checks.append(dict(name='original_cycles_rejoin_collection_after_wrapper_restore',pass_=True))
resource.setrlimit(resource.RLIMIT_CPU,(10,10));signal.alarm(30)
assert gc.isenabled()and gc.get_freeze_count()==0
success();failure();existing_state_rejected();frozen_cycles_restore_collection()
report=dict(schema='heptatorch.source147.pre-fork-gc-production-statement-fixtures.v1',status='PASS_REAL_FORK_IDENTITIES_NEW_CYCLES_AND_BOTH_CLEANUP_OUTCOMES',source=pin(source),check_count=len(checks),checks=checks,source_AST_statements_used_unchanged=True,original_models_or_SOURCE_not_executed=True,original_2GiB_peak_not_qualified_by_fixture=True,full_SOURCE_admission=None,original32_admission=None)
b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();p=W/'PRE_FORK_GC_SHARING_CHECKS.json'
if p.exists():assert p.read_bytes()==b
else:p.write_bytes(b)
signal.alarm(0);print(b.decode(),end='')
