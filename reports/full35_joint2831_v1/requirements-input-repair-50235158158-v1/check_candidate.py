#!/usr/bin/env python3
"""Source and physical-input controls only; no Torch/native process is invoked."""
from pathlib import Path
import ast, hashlib, json, os, stat, sys, types
ROOT=Path(__file__).resolve().parent
REL='compatibility/pytorch-reference-requirements.txt'
CONTROLLER='tools/ci/full35_joint2831_v1/run.py'
LOCK='tools/ci/full35_joint2831_v1/inputs.json'
sha=lambda r:hashlib.sha256(r).hexdigest()
enc=lambda v:(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def load(path):
 m=types.ModuleType('exact_candidate');m.__file__=str(path)
 exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
 return m
def methods(raw):
 return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def order(raw):
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='run')
 calls=[n for n in ast.walk(fn)if isinstance(n,ast.Call)]
 added=[n for n in calls if isinstance(n.func,ast.Name)and n.func.id=='materialize_candidate_reference_requirements']
 assert len(added)==1
 n=added[0];assert ast.unparse(n)=='materialize_candidate_reference_requirements(repository, candidate, output, lock, inputs)'
 stages=[c for c in calls if isinstance(c.func,ast.Name)and c.func.id=='stage']
 gate=next(c for c in stages if any(isinstance(a,ast.Constant)and a.value=='02-all-original33-after-observation'for a in c.args))
 prep=next(c for c in stages if any(isinstance(a,ast.BinOp)and isinstance(a.left,ast.Constant)and a.left.value=='01-prepare-'for a in c.args))
 config=next(c for c in ast.walk(fn)if isinstance(c,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='final_config_raw'for t in c.targets))
 assert prep.lineno<n.lineno<config.lineno<gate.lineno
 return dict(preparer=prep.lineno,new_input=n.lineno,config_freeze=config.lineno,original33=gate.lineno)
def main():
 basis=ROOT/'basis-driver';candidate=ROOT/'candidate-driver';out=ROOT/'controls-v1';out.mkdir()
 old=(basis/CONTROLLER).read_bytes();actual=(candidate/CONTROLLER).read_bytes()
 proof=json.loads((ROOT/'source-derivation.json').read_bytes());inverse=actual.decode()
 for r in reversed(proof['edits']):
  assert inverse.count(r['after'])==1;inverse=inverse.replace(r['after'],r['before'])
 assert inverse.encode()==old
 a,b=methods(old),methods(actual)
 assert set(b)-set(a)=={'materialize_candidate_reference_requirements'}
 assert all(a[n]==b[n]for n in a if n!='run')
 ordering=order(actual);lock=json.loads((candidate/LOCK).read_bytes());oldlock=json.loads((basis/LOCK).read_bytes())
 assert len(lock['files'])==len(oldlock['files'])==71
 assert {k:v for k,v in lock['files'].items()if k!=CONTROLLER}=={k:v for k,v in oldlock['files'].items()if k!=CONTROLLER}
 restored=json.loads(enc(lock));restored['files'][CONTROLLER]=oldlock['files'][CONTROLLER]
 assert enc(restored)==(basis/LOCK).read_bytes()
 workflow='.github/workflows/hia-full35-joint2831.yml'
 assert (candidate/workflow).read_bytes()==(basis/workflow).read_bytes()
 m=load(candidate/CONTROLLER);raw=(basis/REL).read_bytes()
 assert len(raw)==447 and sha(raw)=='cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89'
 source=(ROOT/'source-audit-basis/tests/numeric_predicates/reference.py').read_bytes()
 assert sha(source)=='3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd'
 identity=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='identity')
 env=dict(Path=Path,stat=stat,sha=sha)
 exec(compile(ast.Module(body=[identity],type_ignores=[]),'<whole-original-pure-identity>','exec'),env)
 rows=[]
 def case(name):
  base=out/('%02d-'%len(list(out.iterdir()))+name);base.mkdir()
  repo,tree,evidence=(base/n for n in ('driver','candidate','evidence'))
  for p in (repo,tree,evidence):p.mkdir()
  (repo/REL).parent.mkdir(parents=True);(repo/REL).write_bytes(raw);(repo/REL).chmod(0o644)
  (tree/'unchanged-original-source.py').write_bytes(b'original immutable source\n')
  return dict(base=base,repo=repo,tree=tree,evidence=evidence,lock=json.loads(enc(lock)),inputs=m.Inputs())
 def invoke(s):return m.materialize_candidate_reference_requirements(s['repo'],s['tree'],s['evidence'],s['lock'],s['inputs'])
 def reject(name,mutate,run=invoke):
  s=case(name);mutate(s)
  try:run(s)
  except (AssertionError,OSError,ValueError,KeyError)as e:rows.append(dict(name=name,rejected=True,error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError('accepted invalid case: '+name)
 s=case('exact-original-copy')
 try:env['identity'](s['tree']/REL)
 except FileNotFoundError as e:old_error=str(e)
 else:raise AssertionError('original missing-input failure not reproduced')
 sentinel=(s['tree']/'unchanged-original-source.py').read_bytes();result=invoke(s)
 assert result['status']=='PASS_COMPLETE_ORIGINAL_CANDIDATE_REFERENCE_REQUIREMENTS_ONLY'
 observed=env['identity'](s['tree']/REL)
 assert observed==dict(path=str(s['tree']/REL),bytes=447,mode=0o644,sha256=sha(raw))
 assert (s['tree']/'unchanged-original-source.py').read_bytes()==sentinel
 assert {p.relative_to(s['tree']).as_posix()for p in s['tree'].rglob('*')if p.is_file()}=={'unchanged-original-source.py',REL}
 s['inputs'].recheck();assert json.loads((s['evidence']/'candidate-reference-requirements.json').read_bytes())==result
 rows.append(dict(name='exact-original-copy',positive=True,original_missing_failure=old_error,original_identity_after=observed,result=result,end_physical_recheck=True))
 reject('wrong-source-bytes',lambda s:(s['repo']/REL).write_bytes(raw[:-1]+b'!'))
 reject('wrong-source-mode',lambda s:(s['repo']/REL).chmod(0o600))
 reject('source-hardlink',lambda s:os.link(s['repo']/REL,s['base']/'extra-link'))
 def source_symlink(s):
  p=s['repo']/REL;q=s['base']/'real-source';p.rename(q);p.symlink_to(q)
 reject('source-symlink',source_symlink)
 def existing(s,data):
  p=s['tree']/REL;p.parent.mkdir(parents=True);p.write_bytes(data)
 reject('existing-identical-target',lambda s:existing(s,raw))
 reject('existing-different-target',lambda s:existing(s,b'other'))
 def broken_target(s):
  p=s['tree']/REL;p.parent.mkdir(parents=True);p.symlink_to(s['base']/'missing')
 reject('broken-target-symlink',broken_target)
 def parent_symlink(s):
  p=s['base']/'elsewhere';p.mkdir();(s['tree']/'compatibility').symlink_to(p,target_is_directory=True)
 reject('target-parent-symlink',parent_symlink)
 def nested(s):s['tree']=s['repo']/'nested';s['tree'].mkdir()
 reject('candidate-inside-driver',nested)
 def root_symlink(s):
  p=s['base']/'candidate-link';p.symlink_to(s['tree'],target_is_directory=True);s['tree']=p
 reject('candidate-root-symlink',root_symlink)
 reject('changed-fixed-sha',lambda s:s['lock']['files'][REL].update(sha256='0'*64))
 reject('changed-fixed-mode',lambda s:s['lock']['files'][REL].update(mode=0o600))
 reject('changed-fixed-size',lambda s:s['lock']['files'][REL].update(bytes=448))
 def drift(s,origin):invoke(s);(s[origin]/REL).write_bytes(raw[:-1]+b'!');s['inputs'].recheck()
 reject('candidate-drift-after-copy',lambda s:None,lambda s:drift(s,'tree'))
 reject('driver-drift-after-copy',lambda s:None,lambda s:drift(s,'repo'))
 call='            report["candidate_reference_requirements"] = materialize_candidate_reference_requirements(\n                repository, candidate, output, lock, inputs)\n'
 for name,mutant in [('omitted-input-call',actual.decode().replace(call,'')),('after-source33',actual.decode().replace(call,'').replace('            gate_path = source_gate / "report.json"\n',call+'            gate_path = source_gate / "report.json"\n'))]:
  try:order(mutant.encode())
  except AssertionError:rows.append(dict(name=name,rejected=True,source_order_mutation=True))
  else:raise AssertionError('accepted source order mutation '+name)
 assert not any(n=='torch'or n.startswith('torch.')for n in sys.modules)
 result=dict(status='PASS_SOURCE_AND_PHYSICAL_REFERENCE_INPUT_CONTROLS_ONLY',positive_controls=1,
  rejected_controls=sum(r.get('rejected',False)for r in rows),rows=rows,complete_controller_inverse=True,
  original_functions_unchanged_except_exact_run_insertion=True,original_run_inverse=True,
  original_71_inputs_retained=True,unchanged_lock_rows=70,workflow_and_all_budgets_unchanged=True,
  source_call_order=ordering,exact_original_identity_function_executed=True,
  controls_are_source_and_synthetic_filesystem_only=True,native_executed=False,Torch_executed=False,
  original33_executed=False,F64_qualified=False,
  source_inputs=dict(controller=sha(actual),lock=sha((candidate/LOCK).read_bytes()),original_requirement=sha(raw),original_identity_source=sha(source)))
 (ROOT/'source-controls-report.json').write_bytes(enc(result))
 print(json.dumps({k:result[k]for k in ('status','positive_controls','rejected_controls','native_executed','Torch_executed')}))
if __name__=='__main__':main()
