"""Select the existing exact original basis lock inside the closed38 source package."""
from pathlib import Path
import ast,hashlib,json
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def apply(before,rows):
 value=before.decode()
 for e in rows:assert value.count(e['before'])==e['count'];value=value.replace(e['before'],e['after'])
 after=value.encode()
 for e in reversed(rows):assert value.count(e['after'])==e['count'];value=value.replace(e['after'],e['before'])
 assert value.encode()==before
 return after,dict(original=pin(before),derived=pin(after),changes=rows,whole_forward=True,whole_reverse=True)
pkg=R/'package-v4';names=['basis3837/basis-lock.json','basis3837/basis-original/basis-lock.json','basis3837/basis-original/basis-admission-v4/basis-lock.json'];locks=[(pkg/n).read_bytes()for n in names]
assert locks[0]==locks[1]==locks[2]and pin(locks[0])==dict(bytes=18272,sha256='4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65')and not(pkg/'basis-lock.json').exists()
draft=R/'draft-v5';draft.mkdir(exist_ok=False)
for p in (R/'draft-v4').rglob('*'):
 if p.is_file():save(draft/p.relative_to(R/'draft-v4'),p.read_bytes())
helper='''def local_source_inputs(raw,data,expected_basis):
 paths=[n.right.value for n in ast.walk(ast.parse(raw))if isinstance(n,ast.BinOp)and isinstance(n.op,ast.Div)and isinstance(n.left,ast.Name)and n.left.id=="HERE"and isinstance(n.right,ast.Constant)and isinstance(n.right.value,str)]
 expected={"source_check.py","source_evidence.py","basis3837/admission.py","basis3837/basis-lock.json"}
 need(len(paths)==4 and set(paths)==expected and all(n in data for n in paths),"all four exact local J source inputs physically belong to closed package")
 lock=data["basis3837/basis-lock.json"];need(pin(lock)==expected_basis and lock==data["basis3837/basis-original/basis-lock.json"]==data["basis3837/basis-original/basis-admission-v4/basis-lock.json"],"entire same fixed original basis lock in all three ancestors")
 return dict(paths={n:pin(data[n])for n in sorted(paths)},original_basis_lock=pin(lock),all_four_local_inputs_in_closed_package=True,all_three_original_basis_locks_whole_equal=True)
'''
marker='def source_request_controls(E):\n'
old_call=' need(data["run_admission.py"]==data["basis3837/run_admission.py"],"entire original standalone CLI and audit ownership")\n'
extra=''' need(newJ.BASIS_LOCK==oldJ.BASIS_LOCK,"exact same complete original basis lock identity")
 local_inputs=local_source_inputs(new,data,newJ.BASIS_LOCK);local_controls=[]
 local_cases=[("missing-root-basis-lock",new.replace('HERE/"basis3837/basis-lock.json"','HERE/"basis-lock.json"'),data),("modified-original-basis-lock",new,dict(data,**{"basis3837/basis-lock.json":data["basis3837/basis-lock.json"]+b" "}))]
 for label,body,values in local_cases:
  try:local_source_inputs(body,values,newJ.BASIS_LOCK)
  except ValueError:local_controls.append(dict(name=label,rejected=True))
  else:raise ValueError("invalid local source input accepted "+label)
 need(len(local_controls)==2,"both local source closure refusals")
'''
before=(draft/'source_check.py').read_bytes();rows=[dict(before=marker,after=helper+marker,count=1),dict(before=old_call,after=old_call+extra,count=1),dict(before='native_census_negative_controls=native_controls,original14_limits_unchanged',after='native_census_negative_controls=native_controls,current_local_source_inputs=local_inputs,local_source_negative_controls=local_controls,original14_limits_unchanged',count=1)]
after,check_inverse=apply(before,rows);(draft/'source_check.py').write_bytes(after);ast.parse(after)
before=(R/'prepare_v4.py').read_bytes();marker="change('summary[\"complete_core_bodies_matched\"]==3633','summary[\"complete_core_bodies_matched\"]==3634')\n";new="change('basis_record=json.loads(R(HERE/\"basis-lock.json\",BASIS_LOCK))','basis_record=json.loads(R(HERE/\"basis3837/basis-lock.json\",BASIS_LOCK))')\n"
rows=[dict(before='DRAFT=ROOT/"draft-v4"',after='DRAFT=ROOT/"draft-v5"',count=1),dict(before='OUT=ROOT/"package-v4"',after='OUT=ROOT/"package-v5"',count=1),dict(before=marker,after=marker+new,count=1)]
after,prepare_inverse=apply(before,rows);save(R/'prepare_v5.py',after);ast.parse(after)
save(R/'local-basis-v5-inverses.json',enc(dict(schema='heptatorch.joint3838.exact-local-basis-lock-path.v1',generator=prepare_inverse,source_checker=check_inverse,existing_complete_original_locks={n:pin(b)for n,b in zip(names,locks,strict=True)},basis_lock_bytes_unchanged=True,all_original88_basis_rows_unchanged=True,original3837_parent_J_unchanged=True,current_full_J_not_started=True)))
save(R/'v4-local-basis-source-defect.json',enc(dict(status='PRE_EXECUTION_REVIEW_FOUND_MISSING_LOCAL_BASIS_PATH',affected=dict(path='package-v4/admission.py',**pin((pkg/'admission.py').read_bytes())),old_path='basis-lock.json',selected_existing_path=names[0],all_existing_complete_locks={n:pin(b)for n,b in zip(names,locks,strict=True)},original3837_parent_9084_unchanged=True,current_full_J_not_executed=True,old_source_gates_retained=True)))
print(json.dumps(dict(status='PREPARED_EXACT_EXISTING_BASIS_PATH_ONLY',generator=pin(after),source_checker=pin((draft/'source_check.py').read_bytes()),original_basis_lock=pin(locks[0])),sort_keys=True))
