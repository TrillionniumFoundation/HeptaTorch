"""Exercise exact parent/child production projections in both real-fork interleavings."""
from pathlib import Path
import ast,copy,gc,hashlib,json,os,weakref
W=Path(__file__).resolve().parent
raw=(W.parent/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main');body=next(n for n in main.body if isinstance(n,ast.Try)).body
fork_index=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='core_task'for t in n.targets));parent_statement=body[fork_index+1]
gate_index=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=='run_physical_gate')
assert fork_index+1<gate_index
core=next(n for n in ast.walk(main)if isinstance(n,ast.FunctionDef)and n.name=='core_work');child_prefix=core.body[:3];keys=ast.literal_eval(child_prefix[1].value.generators[0].iter)
class Witness:pass
template=ast.parse('''
def build():
 prepared={key:{'marker':Witness()}for key in KEYS}
 physical_context={'actual_gate_marker':Witness(),'all_original_context_fields':['unchanged']}
 prepared['physical_context']=physical_context
 prepared['fixed']={'e09_index':b'fixture-e09-entire-bytes','semantic_reference':b'fixture-semantic'}
 prepared['parsed']={'unused_marker':Witness()}
 original_id=id(prepared)
 child_ids={key:id(prepared[key])for key in KEYS}
 parent_ids={key:id(prepared[key])for key in ['endpoint','legacy','physical_context','q']}
 e09_id=id(prepared['fixed']['e09_index'])
 child_only_ref=weakref.ref(prepared['prior47']['marker']);physical_ref=weakref.ref(physical_context['actual_gate_marker']);discard_ref=weakref.ref(prepared['parsed']['unused_marker'])
 def parent_project():
  nonlocal prepared
  pass
 def child_project():
  pass
 def state():return prepared,physical_context
 return parent_project,child_project,state,original_id,child_ids,parent_ids,e09_id,child_only_ref,physical_ref,discard_ref
''')
builder=template.body[0];p=next(n for n in builder.body if isinstance(n,ast.FunctionDef)and n.name=='parent_project');p.body=p.body[:1]+[copy.deepcopy(parent_statement)]
c=next(n for n in builder.body if isinstance(n,ast.FunctionDef)and n.name=='child_project');c.body=copy.deepcopy(child_prefix);ast.fix_missing_locations(template)
ns=dict(KEYS=keys,Witness=Witness,weakref=weakref);exec(compile(template,'<exact parent and child production projection AST>','exec'),ns)
checks=[]
for ordering in ['parent_first','child_first']:
 pp,cp,state,original_id,child_ids,parent_ids,e09_id,child_ref,physical_ref,discard_ref=ns['build']()
 pr,pw=os.pipe();cr,cw=os.pipe();pid=os.fork()
 if pid==0:
  os.close(pw);os.close(cr)
  try:
   if ordering=='parent_first':assert os.read(pr,1)==b'1'
   assert id(state()[0])==original_id
   cp();gc.collect();current,physical=state();assert set(current)==set(keys)and physical is None
   assert {key:id(current[key])for key in keys}==child_ids and child_ref()is not None and physical_ref()is None and discard_ref()is None
   os.write(cw,b'C');assert os.read(pr,1)==b'D'
   assert {key:id(state()[0][key])for key in keys}==child_ids and child_ref()is not None
   os.write(cw,b'PASS');os._exit(0)
  except BaseException as e:os.write(cw,(type(e).__name__+':'+str(e)).encode());os._exit(1)
 os.close(pr);os.close(cw)
 if ordering=='child_first':assert os.read(cr,1)==b'C'
 pp();gc.collect();parent,physical=state();assert id(parent)!=original_id and set(parent)=={'endpoint','legacy','physical_context','q','fixed'}
 assert {key:id(parent[key])for key in parent_ids}==parent_ids and parent['physical_context']is physical
 assert set(parent['fixed'])=={'e09_index'}and id(parent['fixed']['e09_index'])==e09_id
 assert child_ref()is None and discard_ref()is None and physical_ref()is not None
 if ordering=='parent_first':os.write(pw,b'1');assert os.read(cr,1)==b'C'
 os.write(pw,b'D');result=os.read(cr,4096);os.close(pw);os.close(cr);child,status=os.waitpid(pid,0)
 assert child==pid and status==0 and result==b'PASS',(ordering,status,result)
 checks.append(dict(name=ordering,pass_=True,actual_fork=True,actual_child_reaped=True,all_parent_gate_objects_identical=True,all_child_construction_objects_identical=True,weak_references_confirm_distinct_process_root_lifetimes=True))
out=dict(schema='heptatorch.source147.actual-fork-parent-and-child-field-lifetime.v1',status='PASS_BOTH_ACTUAL_FORK_INTERLEAVINGS_AND_OBJECT_IDENTITIES',check_count=len(checks),checks=checks,source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),production_AST_used_unchanged=True,original_parent_physical_context_complete=True,instantaneous_COW_memory_peak_not_qualified_by_fixture=True,full_SOURCE_admission=None,original32_admission=None)
(W/'PARENT_PREPARED_LIFETIME_CHECKS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
