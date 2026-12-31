"""Run exact child projection/release AST with real fork and weak lifetime witnesses."""
from pathlib import Path
import ast,copy,gc,hashlib,json,os,weakref
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raw=(W.parent/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();tree=ast.parse(raw)
main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
core=next(n for n in ast.walk(main)if isinstance(n,ast.FunctionDef)and n.name=='core_work')
assert isinstance(core.body[0],ast.Nonlocal)and core.body[0].names==['prepared','physical_context']
assert isinstance(core.body[1],ast.Assign)and isinstance(core.body[1].value,ast.DictComp)
assert isinstance(core.body[2],ast.Assign)and isinstance(core.body[2].value,ast.Constant)and core.body[2].value.value is None
keys=ast.literal_eval(core.body[1].value.generators[0].iter);assert len(keys)==len(set(keys))==11
release_index=next(i for i,n in enumerate(core.body)if isinstance(n,ast.Delete)and any(isinstance(x,ast.Name)and x.id=='construction'for x in n.targets))
release=core.body[release_index:release_index+3];assert isinstance(release[1],ast.Assign)and release[1].targets[0].id=='prepared'and release[1].value.value is None
audit=json.loads((W/'COMPLETE_PREPARED_FIELD_DEPENDENCY_AUDIT.json').read_bytes());assert set(keys)==set(audit['fields'])
class Witness:pass
events=[]
template=ast.parse('''
def build_case(omit):
 prepared={name:{'witness':Witness()}for name in KEYS if name!=omit}
 kept_ids={name:id(value)for name,value in prepared.items()}
 kept_refs=[weakref.ref(value['witness'])for value in prepared.values()]
 discarded=Witness();discard_ref=weakref.ref(discarded)
 physical_context={'unused_context':discarded}
 prepared['parsed']={'unused_parse':discarded};prepared['physical_context']=physical_context
 del discarded
 original_id=id(prepared);physical_id=id(physical_context);original_keys=set(prepared)
 def project():
  pass
 def release(construction):
  pass
 def state():
  return prepared,physical_context
 return project,release,state,discard_ref,kept_refs,kept_ids,original_id,physical_id,original_keys
''')
builder=template.body[0];project=next(n for n in builder.body if isinstance(n,ast.FunctionDef)and n.name=='project');project.body=copy.deepcopy(core.body[:3])
rel=next(n for n in builder.body if isinstance(n,ast.FunctionDef)and n.name=='release');rel.body=[ast.Nonlocal(names=['prepared'])]+copy.deepcopy(release)
ast.fix_missing_locations(template);ns=dict(KEYS=keys,Witness=Witness,weakref=weakref,memory_mark=lambda phase:events.append(phase));exec(compile(template,'<exact-production-fork-lifetime-statements>','exec'),ns)
results=[]
for omit in(None,)+keys:
 project,release,state,discard_ref,kept_refs,kept_ids,original_id,physical_id,original_keys=ns['build_case'](omit)
 rd,wr=os.pipe();pid=os.fork()
 if pid==0:
  os.close(rd)
  try:
   if omit is None:
    project();gc.collect();projected,physical=state()
    assert physical is None and set(projected)==set(keys)and id(projected)!=original_id
    assert {name:id(value)for name,value in projected.items()}==kept_ids
    assert discard_ref()is None and all(ref()is not None for ref in kept_refs)
    del projected,physical;release(object());gc.collect()
    assert state()==(None,None)and all(ref()is None for ref in kept_refs)
    assert events==['core_current_construction_released']
   else:
    try:project()
    except KeyError as e:assert e.args==(omit,)
    else:raise AssertionError('missing required field was accepted')
    current,physical=state();assert id(current)==original_id and set(current)==original_keys and id(physical)==physical_id and discard_ref()is not None
    assert all(ref()is not None for ref in kept_refs)and not events
   os.write(wr,b'PASS');os._exit(0)
  except BaseException as e:
   os.write(wr,(type(e).__name__+':'+str(e)).encode());os._exit(1)
 os.close(wr);observed=os.read(rd,4096);os.close(rd);child,status=os.waitpid(pid,0)
 assert child==pid and status==0 and observed==b'PASS',(omit,status,observed)
 parent,physical=state();assert id(parent)==original_id and set(parent)==original_keys and id(physical)==physical_id
 assert {name:id(parent[name])for name in kept_ids}==kept_ids and discard_ref()is not None and all(ref()is not None for ref in kept_refs)
 assert not events
 results.append(dict(name='success_complete_child_release_parent_unchanged'if omit is None else'missing_required_'+omit,pass_=True,actual_fork=True,actual_child_reaped=True,parent_full_object_and_physical_context_unchanged=True))
out=dict(schema='heptatorch.source147.actual-fork-child-prepared-lifetime-fixtures.v1',status='PASS_EXACT_CHILD_PROJECTION_RELEASE_AND_PARENT_ISOLATION',source=pin(raw),field_count=len(keys),checks=results,check_count=len(results),source_AST_statements_used_unchanged=True,complete_nested_field_objects_preserved_by_identity=True,weak_references_confirm_actual_child_unused_root_release=True,actual_model_or_SOURCE_executed=False,full_SOURCE_admission=None,original32_admission=None)
(W/'CHILD_PREPARED_LIFETIME_CHECKS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
