#!/usr/bin/env python3
"""Verify complete rank-factory derivations against the retained actual source proof."""
from pathlib import Path
import ast,copy,hashlib,json,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11677464,"sha256":"5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),'ordinary input')
 b=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')) and len(b)==s.st_size,'stable complete input');return b
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==1,'isolated source verification')
 lock=json.loads(read(HERE/'source-lock.json'));raw={str(p.relative_to(HERE)):read(p) for p in sorted(HERE.rglob('*')) if p.is_file()}
 need(set(raw)==set(lock['files'])|{'source-lock.json'},'whole source census')
 for name,want in lock['files'].items():
  need(pin(raw[name])==want,'complete input '+name)
  if name.endswith('.py'):ast.parse(raw[name],filename=name)
 records=json.loads(raw['whole-factory-inverses.json'])['records'];need(len(records)==3,'three original factories')
 for r in records:
  before=raw[r['basis']];after=raw[r['target']];need(pin(before)==r['original'] and pin(after)==r['derived'],'entire factory pins')
  forward=before.decode();reverse=after.decode()
  for e in r['changes']:
   need(forward.count(e['before'])==e['count'],'exact forward count');forward=forward.replace(e['before'],e['after'])
  for e in reversed(r['changes']):
   need(reverse.count(e['after'])==e['count'],'exact reverse count');reverse=reverse.replace(e['after'],e['before'])
  need(forward.encode()==after and reverse.encode()==before,'complete whole-factory inverse')
 ns={};exec(compile(raw['rank-admission.py'],'rank-admission.py','exec'),ns)
 proofraw=raw['actual-source-proof.json'];need(pin(proofraw)=={"bytes":117308,"sha256":"bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b"},'complete original actual rank proof')
 proof=json.loads(proofraw);need(ns['admit_rank'](proof,SOURCE)==proof['complete_v4_source_proof'],'entire prior proof preserved')
 controls=[]
 for name,edit in [
  ('false_whole_source_inverse',lambda p:p['all_five_whole_source_inverses'][0].update(complete_byte_inverse=False)),
  ('missing_whole_source_inverse',lambda p:p['all_five_whole_source_inverses'].pop()),
  ('wrong_rank_branch',lambda p:p['rank_guard'].update(branch_predicate='mh32')),
  ('wrong_parent_rank_ABI',lambda p:p['rank_guard'].update(parent_rank_read='getw(count_s)')),
  ('wrong_prior_source',lambda p:p['previous_source'].update(bytes=0)),
  ('missing_original_control_group',lambda p:p['original_source_control_groups'].pop()),
  ('accepted_original_negative_control',lambda p:p['negative_controls'][0].update(status='PASS')),
  ('incorrect_function_count',lambda p:p.update(functions=3618))]:
  q=copy.deepcopy(proof);edit(q)
  try:ns['admit_rank'](q,SOURCE)
  except (ValueError,KeyError,TypeError):controls.append(dict(name=name,status='REJECTED'))
  else:raise ValueError('negative control accepted '+name)
 tree=ast.parse(raw['templates/native-factory.py']);assignment=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='newproof' for t in n.targets))
 first=assignment.value
 while isinstance(first,ast.BinOp):first=first.left
 need(isinstance(first,ast.Constant) and isinstance(first.value,str),'entire generated source-proof prefix')
 env={'need':need};exec(compile('def check(proof,SOURCE):\n'+first.value+'    return proof\n','generated-native-prefix','exec'),env)
 need(env['check'](copy.deepcopy(proof),SOURCE)==proof['complete_v4_source_proof'],'generated native retains entire old proof')
 need(pin(raw['basis/basis-compare.py'])==dict(bytes=14817,sha256='e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d'),'complete unchanged original comparer')
 print(json.dumps(dict(status='PASS_COMPLETE_RANK_FACTORY_SOURCE_ONLY',files=len(raw),whole_factory_inverses=3,rank_predicates=46,negative_controls=controls,complete_actual_source_proof=pin(proofraw),all_previous_proof_predicates_retained=True,source=SOURCE,image_bound=False,native_executed=False,Torch_executed=False,numerical_qualification=False),sort_keys=True))
if __name__=='__main__':main()
