#!/usr/bin/env python3
"""Check the entire inherited builder chain and the two MSE derivations."""
import ast,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=HERE/'source-package/basis-mse3608/verify_build.py';s=importlib.util.spec_from_file_location('original_l1_build_verifier',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.main()
 records=json.loads((HERE/'build-controller-derivations.json').read_bytes())['records'];need(len(records)==2,'both new full controller records')
 result=[]
 for row in records:
  old=(HERE/row['basis']).read_bytes();new=(HERE/row['target']).read_bytes();need(pin(old)==row['original'] and pin(new)==row['derived'],'entire original and derived controller')
  text=old.decode()
  for edit in row['changes']:
   need(text.count(edit['before'])==edit['count'],'whole forward replacement count');text=text.replace(edit['before'],edit['after'])
  need(text.encode()==new,'whole forward derivation')
  for edit in reversed(row['changes']):
   need(text.count(edit['after'])==edit['count'],'whole inverse replacement count');text=text.replace(edit['after'],edit['before'])
  need(text.encode()==old,'complete original byte inverse')
  for name in ['BAD','LIMITS','RESOURCE','SUPERVISOR']:
   def constants(raw):return [ast.dump(n.value,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
   need(constants(old)==constants(new),'unchanged original '+name)
  result.append(dict(target=row['target'],original=row['original'],derived=row['derived'],complete_original_inverse=True))
 print(json.dumps(dict(status='PASS_COMPLETE_MSE_AND_INHERITED_BUILD_INVERSES',new_records=result,inherited_records=7,original_limits_and_failure_predicates_unchanged=True),sort_keys=True))
if __name__=='__main__':main()
