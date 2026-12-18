import ast,hashlib,json
from pathlib import Path
R=Path('/dev/shm/heptatorch-root-v26');OUT=R/'typed-overlap108';OUT.mkdir(exist_ok=False)
basis=(R/'f16-physical36/executed.py').read_text();source=basis;edits=[]
def change(old,new,count=1):
 global source
 assert source.count(old)==count,(old,source.count(old),count)
 at=source.index(old);source=source.replace(old,new);edits.append(dict(offset=at,old=old,new=new,count=count))
change('Fixed Half first as-strided backward and the complete physical count-division domain.','Fixed actual Half/BF16 overlapping leaf, identity clone and direct-view observations.')
change('/tmp/heptatorch-f16-physical-div36-c10d-v1','/tmp/heptatorch-typed-overlap108-reference-c10d-v1')
change('heptatorch.reference-only.f16-physical-count-division36.v1','heptatorch.reference-only.typed-overlap108.v1')
change('need(t.dtype==torch.float16,"F16 output")','need(t.dtype in (torch.float16,torch.bfloat16),"fixed typed output")')
change('torch.empty(0,dtype=torch.float16).set_','torch.empty(0,dtype=tensor.dtype).set_')
a=source.index('  layouts=[dict(');b=source.index('  need(verify_core()==records,',a)
body=(R/'typed-overlap108-body.txt').read_text();change(source[a:b],body if body.endswith('\n')else body+'\n')
change('len(report["cases"])==36','len(report["cases"])==108')
a=source.index('  report["equalities"]=dict(');b=source.index('  report.update(status=',a)
change(source[a:b],'''  report["equalities"]=dict(all_actual_seed_leaf_and_clone_storage_unchanged=all(r["inputs_unchanged"]for r in report["cases"]),all_three_backwards_captured=all(len(r["steps"])==len(r["actual_incoming"])==3 for r in report["cases"]))
  need(all(report["equalities"].values()),"complete actual observations and input immutability")
''')
change('PASS_FIXED_TORCH_F16_PHYSICAL_DIVISION36_OBSERVATIONS_ONLY','PASS_FIXED_TORCH_TYPED_OVERLAP108_OBSERVATIONS_ONLY')
change('cases_count=36,casts_count=0','cases_count=108,backward_calls=324,casts_count=0')
ast.parse(source);inverse=source
for row in reversed(edits):
 at=row['offset'];assert inverse[at:at+len(row['new'])]==row['new'];inverse=inverse[:at]+row['old']+inverse[at+len(row['new']):]
assert inverse==basis
def pin(s):
 raw=s.encode();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
names=('need','sha','enc','identity','save','verify_core','canonical','maybe_overlapping','equal_values','signed')
def nodes(s):return {n.name:ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(s))if isinstance(n,ast.FunctionDef)and n.name in names}
assert nodes(source)==nodes(basis)and len(nodes(source))==len(names)
(OUT/'executed.py').write_text(source);(OUT/'basis-f16-physical36.py').write_text(basis)
(OUT/'source-inverse.json').write_text(json.dumps(dict(status='PASS_COMPLETE_REFERENCE_SOURCE_INVERSE_ONLY',basis=pin(basis),source=pin(source),complete_inverse_equal=True,unchanged_function_ASTs=list(names),edits=edits,actual_Torch_executed=False),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PASS_COMPLETE_REFERENCE_SOURCE_INVERSE_ONLY',source=pin(source),edits=len(edits),planned_cases=108,planned_backwards=324),sort_keys=True))
