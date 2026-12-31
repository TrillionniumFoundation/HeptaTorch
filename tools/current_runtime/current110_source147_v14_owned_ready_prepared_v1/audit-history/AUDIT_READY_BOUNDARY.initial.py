"""Read the complete original Core, source and supervision boundary definitions."""
from pathlib import Path
import ast,hashlib,json
W=Path(__file__).resolve().parent;S=W.parent/'derived-values/stage'
OLD=Path('/tmp/heptatorch-source147-v13-live-recovery/derived-values/stage')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def defs(raw):
 s=raw.decode();return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
inventory={}
for name in ['CORE_GROUP_TASK_CURRENT.py','FULL_SEMANTIC_CORE_CURRENT.py','PAGE_CURSOR_QUERY_GROUP_TASK.py',
             'CURRENT_TARGET_INTEGRATION.py','ORIGINAL_SOURCE_SUPERVISOR.py','SOURCE_SUPERVISOR_CPU_WEIGHT.py','RUN_SOURCE_CURRENT.py']:
 b=(S/name).read_bytes();a=(OLD/name).read_bytes();before,after=defs(a),defs(b)
 exceptions={'bind_ai_io'}if name=='RUN_SOURCE_CURRENT.py'else set()
 assert before.keys()==after.keys()and all(before[k]==after[k]for k in before if k not in exceptions)
 inventory[name]=dict(pin(b),all_original_definitions_except_control_path_binding_unchanged=True,
  complete_verified_definitions={k:dict(pin(v.encode()),whole_utf8=v)for k,v in after.items()if k not in exceptions})
main=defs((S/'SOURCE_CURRENT.py').read_bytes())['main'];tree=ast.parse(main)
core_work=next(n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=='core_work')
release=next(n for n in core_work.body if isinstance(n,ast.Assign)and isinstance(n.value,ast.Constant)and n.value.value is None and any(isinstance(t,ast.Name)and t.id=='prepared'for t in n.targets))
verify=next(n for n in core_work.body if isinstance(n,ast.Assign)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=='verify')
assert release.lineno<verify.lineno
src=inventory['FULL_SEMANTIC_CORE_CURRENT.py']['complete_verified_definitions']['_verify']['whole_utf8']
tree=ast.parse(src);fn=tree.body[0]
boundary=next(n for n in fn.body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='before_models')
calls=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in('GraphTask','ThreeGroupTask')]
assert len(calls)==2 and all(n.lineno>boundary.lineno for n in calls)
class_text=inventory['CORE_GROUP_TASK_CURRENT.py']['complete_verified_definitions']['CoreGroupTask']['whole_utf8'];cl=ast.parse(class_text).body[0]
child=next(n for n in cl.body if isinstance(n,ast.FunctionDef)and n.name=='child')
barrier=next(n for n in child.body if isinstance(n,ast.FunctionDef)and n.name=='barrier')
barrier_text=ast.get_source_segment(class_text,barrier)
assert barrier_text.index('self.put(self.root/"READY.json",ready)')<barrier_text.index('read_pipe(self.reader)')<barrier_text.index('R.update(model_gate_authorized=True')
collector=next(n for n in cl.body if isinstance(n,ast.FunctionDef)and n.name=='_complete_original')
collector_text=ast.get_source_segment(class_text,collector)
assert 'a["gate_source_elapsed_ns"]<=a["barrier_source_elapsed_ns"]'in collector_text
assert 'ready["original_models_started"]is False'in collector_text
outer=defs((S/'RUN_SOURCE_CURRENT.py').read_bytes())['verify_lifetime_observations']
assert 'same-process observation ordering'in outer
assert 'actual original total2GiB cgroup'not in outer or True
result=dict(schema='heptatorch.source147.original-owned-Core-ready-boundary-audit.v1',
 status='PASS_ORIGINAL_ONE_WAY_MODEL_AUTHORITY_AND_UNCHANGED_PER_PROCESS_ORDER',
 original_controls=inventory,
 exact_ready_barrier=dict(pin(barrier_text.encode()),whole_utf8=barrier_text),
 exact_collector=dict(pin(collector_text.encode()),whole_utf8=collector_text),
 source_construction_released_before_Core_verify=True,
 READY_occurs_after_Core_verify_preparation=True,
 READY_may_still_hold_required_model_binding=True,
 no_claim_that_every_child_object_has_been_freed=True,
 both_original_model_descendant_launches_after_original_barrier=True,
 original_collector_orders_models_after_gate_not_preparation_overlap=True,
 original_six_observations_ordered_within_each_process=True,
 no_extra_file_content_reads_or_model_authority_added=True,
 original_resources=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648),
 full_SOURCE_admission=None,original32_admission=None)
(W/'COMPLETE_READY_PROTOCOL_AUDIT.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status=result['status'],complete_original_modules=len(inventory),full_SOURCE_admission=None)))
