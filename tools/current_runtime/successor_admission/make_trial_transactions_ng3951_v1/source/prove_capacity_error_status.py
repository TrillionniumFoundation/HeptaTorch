import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial_common as C
import capacity_error_status as P
def main():
 root,out,paths,before=C.begin();raw=C.read(root/'inputs/basis/runtime.hepta');bodies=C.parse(raw);result=P.prove(bodies);names=set(result['whole_readonly_helper_closure']['functions'])|{'terror','storage_capacity'};proof=dict(schema='heptatorch.storage-capacity-complete-error-status.v1',current_runtime=C.pin(raw),complete_functions={n:dict(source=bodies[n].decode(),**C.pin(bodies[n]))for n in sorted(names)},proof=result);b=C.enc(proof);C.put(out/'proof.json',b);C.finish(out,paths,before,dict(status=result['status'],proof=C.pin(b),whole_functions=len(names),normal_return_paths=len(result['normal_returns']),loop_cutpoint_paths=len(result['loop_cutpoints']),zero_input_status_and_zero_return_implies_post_status_3=True,caller_zero_status_premise_proved=False,all_retry_capacities_admitted=False,source33_admitted=False))
if __name__=='__main__':main()
