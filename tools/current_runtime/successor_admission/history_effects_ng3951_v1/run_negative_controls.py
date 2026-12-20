from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'source'))
import history_effects_ng as M
from ssa_paths import ASSIGN,linked,need,pin
p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
defs,res,exports,units,calls=linked({f.name:f.read_bytes()for f in(a.basis/'units').glob('*.hepta')},(a.basis/'manifest.json').read_bytes())
dead='block forbidden_dead(s2:mutbuf,p2:u64,v2:u64)\n  dirty:u64 = call(s2,p2,v2) {"function":"putw"}\n  ret(dirty)\nend\n'
specs=[
 ('private-getter-delegates-to-writer','private_tensor','"function":"owned_rankn_adam_previous_private_tensor"','"function":"putw"'),
 ('private-unreachable-writer','private_tensor','end\n',dead),
 ('target-unreachable-writer','history_accumulator_target','end\n',dead),
 ('node-reference-write-over-kind','node_retain','  v25:u64 = const() {"value":208}','  v25:u64 = const() {"value":40}'),
 ('accumulator-identity-write-over-kind','history_accumulator_retain','  v76:u64 = const() {"value":608}','  v76:u64 = const() {"value":40}'),
 ('accumulator-count-partial-kind-write','history_accumulator_retain','  v70:u64 = const() {"value":600}','  v70:u64 = const() {"value":41}'),
 ('error-writer-outside-status-header','terror','  v9:u64 = const() {"value":0}','  v9:u64 = const() {"value":40}'),
 ('private-valid-u8-wrap-not-u64','private_tensor','block start(s:mutbuf,node:u64,inc:u64)\n','block start(s:mutbuf,node:u64,inc:u64)\n  narrow_a:u8 = const() {"value":250}\n  narrow_b:u8 = const() {"value":10}\n  narrow_sum:u8 = int.add.wrap(narrow_a,narrow_b)\n')]
rows=[]
for i,(label,name,old,new)in enumerate(specs):
 key=exports[name];original=defs[key];need(original.count(old.encode())==1,'unique complete semantic mutation');changed=original.replace(old.encode(),new.encode());altered=dict(defs);altered[key]=changed;resolved=dict(res)
 for line in changed.decode().splitlines(keepends=True):
  match=ASSIGN.fullmatch(line)
  if match and match[2]=='call':
   callee=json.loads(match[4])['function'];target=(key[0],callee)if(key[0],callee)in altered else exports[callee];resolved[(key,callee)]=target
 dest=a.output/('%02d-%s'%(i,label));dest.mkdir();(dest/'old.hepta').write_bytes(original);(dest/'new.hepta').write_bytes(changed);rejection=None
 try:M.effects(altered,resolved,exports)
 except ValueError as e:rejection=str(e)
 need(rejection is not None,'effectful mutation incorrectly admitted '+label)
 row=dict(label=label,function=name,unit=key[0],old=pin(original),new=pin(changed),old_fragment=old,new_fragment=new,identity_lock_bypassed=True,semantic_rejection=rejection,status='REJECTED');(dest/'report.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n');rows.append(row)
report=dict(status='PASS_ALL_HISTORY_EFFECT_SEMANTIC_NEGATIVE_CONTROLS',controls=rows,count=len(rows),all_identity_locks_bypassed=True,native_executed=False,source33_admitted=False);raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(a.output/'report.json').write_bytes(raw);print(json.dumps({'status':report['status'],'count':len(rows),'report':pin(raw)}),flush=True)
