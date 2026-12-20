import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial_common as C
import semantic_error_selection as S
import whole_units as U
import object_address_conditions as O

def main():
 root,out,paths,before=C.begin();runtime=C.read(root/'inputs/basis/runtime.hepta');bodies=C.parse(runtime);result=S.prove(bodies);names=set(O.FUNCTIONS)|{'getr','native_targeted_grad_error_single_request','native_targeted_grad_commit_error','native_targeted_grad_error_eligible','native_targeted_grad_error_clear_reply','native_softmin_protocol_reply'};manifest=json.loads(C.read(root/'inputs/basis/manifest.json'));bindings={}
 for row in manifest['units']:
  raw=C.read(root/'inputs/basis'/row['path']);assert C.pin(raw)['sha256']==row['sha256'];u=U.unit(raw,row['name'])
  for name in set(u['exports'])&names:
   assert name not in bindings and u['definitions'][name]['raw']==bodies[name];bindings[name]=dict(unit=row['name'],unit_sha256=row['sha256'],function=C.pin(bodies[name]))
 assert set(bindings)==names
 proof=dict(schema='heptatorch.native-semantic-error-selection-source.v1',current_projected_runtime=C.pin(runtime),compiled_unit_bindings=bindings,complete_functions={n:dict(source=bodies[n].decode(),**C.pin(bodies[n]))for n in sorted(names)},proof=result);b=C.enc(proof);C.put(out/'proof.json',b);C.finish(out,paths,before,dict(status=result['status'],proof=C.pin(b),whole_functions=len(names),selection_codes=result['selection_codes'],capacity_error_code_3_not_selected=True,stale_descriptor_absence_proved=False,source33_admitted=False))
if __name__=='__main__':main()
