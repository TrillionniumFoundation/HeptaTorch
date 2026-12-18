"""Finite original-reference admission and partial-execution evidence controls."""
import ast,hashlib,json,os,sys,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'optimized-bind-package-v2'
OUT=ROOT/'optimized-reference-controls-v2'
assert not OUT.exists();OUT.mkdir(mode=0o755)
raw=(PACKAGE/'optimized_bind.py').read_bytes()
E=types.ModuleType('finite_reference_admission');E.__file__=str(PACKAGE/'optimized_bind.py')
exec(compile(raw,E.__file__,'exec',dont_inherit=True,optimize=0),E.__dict__)
body=bytes(range(256))*9;digest=hashlib.sha256(body).hexdigest();results=[]
def files(label):
 root=OUT/label;root.mkdir(mode=0o755);p=root/'original.json';p.write_bytes(body);p.chmod(0o644)
 return p,root/'new.json'
def refused(label,call):
 try:call()
 except (AssertionError,FileNotFoundError) as error:results.append(dict(case=label,accepted=False,exception_type=type(error).__name__,message=str(error)))
 else:raise AssertionError('invalid reference accepted: '+label)
original,result=files('complete-positive')
before=E.reference_role(result,original,digest);result.write_bytes(body);result.chmod(0o644)
comparison=E.compare_reference(result,original,before);assert comparison['all_bytes_equal'] and comparison['bytes']==len(body)
results.append(dict(case='complete-preexisting-independent-reference',accepted=True,comparison=comparison))
assert E.reference_role(OUT/'none.json',None,None) is None
results.append(dict(case='explicit-no-reference',accepted=True))
for label,call in [
 ('same-path',lambda:E.reference_role(original,original,digest)),
 ('wrong-digest',lambda:E.reference_role(OUT/'fresh-wrong.json',original,'0'*64)),
 ('unused-digest',lambda:E.reference_role(OUT/'unused.json',None,digest)),
 ('missing-digest',lambda:E.reference_role(OUT/'missing.json',original,None)),
 ('self-comparison',lambda:E.compare_reference(original,original,before)),
 ('missing-reference',lambda:E.reference_role(OUT/'fresh-missing.json',OUT/'not-existing.json',digest))]:refused(label,call)
original,result=files('wrong-mode');original.chmod(0o600)
refused('wrong-reference-mode',lambda:E.reference_role(result,original,digest))
original,result=files('changed-reference');before=E.reference_role(result,original,digest)
original.write_bytes(body+b'x');original.chmod(0o644);result.write_bytes(body);result.chmod(0o644)
refused('changed-original-after-admission',lambda:E.compare_reference(result,original,before))
original,result=files('changed-output');before=E.reference_role(result,original,digest)
result.write_bytes(body[:-1]+b'x');result.chmod(0o644)
refused('changed-result-bytes',lambda:E.compare_reference(result,original,before))
original,result=files('hardlink-output');before=E.reference_role(result,original,digest);os.link(original,result)
refused('shared-original-result-inode',lambda:E.compare_reference(result,original,before))
original,result=files('changed-reference-role');before=E.reference_role(result,original,digest)
result.write_bytes(body);result.chmod(0o644);before=dict(before,path=str(result))
refused('changed-original-reference-role',lambda:E.compare_reference(result,original,before))

tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
branch=next(n for n in main.body if isinstance(n,ast.Try))
call_index=next(i for i,n in enumerate(branch.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
                and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name)
                and n.value.func.value.id=='subject' and n.value.func.attr=='main')
nodes=branch.body[call_index-1:call_index+2]
assert len(nodes)==3 and isinstance(nodes[0],ast.Assign) and isinstance(nodes[2],ast.Assign)
observed=compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'exact-declared-main-attempt-and-return-statements','exec')
for fails in [False,True]:
 evidence=dict(derived_reader_main_attempted=False,derived_reader_main_returned_normally=False)
 def subject_main():
  if fails:raise RuntimeError('finite partial execution')
 subject=types.SimpleNamespace(main=subject_main)
 try:exec(observed,dict(subject=subject,evidence=evidence))
 except RuntimeError as error:assert fails and str(error)=='finite partial execution'
 assert evidence==dict(derived_reader_main_attempted=True,derived_reader_main_returned_normally=not fails)
 results.append(dict(case='partial-main' if fails else 'returned-main',accepted=True,evidence=evidence))
report=dict(schema='heptatorch.noalias3485.original-reference-and-attempt-controls.v1',
 status='PASS_FINITE_EXISTING_REFERENCE_AND_PARTIAL_EXECUTION_CONTROLS',
 producer=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),cases=results,
 accepted=sum(r['accepted'] for r in results),rejected=sum(not r['accepted'] for r in results),
 full_binding_executed=False,pair_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
(OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n');(OUT/'report.json').chmod(0o644)
print(json.dumps({k:report[k] for k in ('status','accepted','rejected')},sort_keys=True),flush=True)
