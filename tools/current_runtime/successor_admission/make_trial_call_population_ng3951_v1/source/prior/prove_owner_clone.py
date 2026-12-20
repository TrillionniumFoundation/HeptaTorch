"""New actual replay of the complete source-level allocation and clone flow."""
import sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'basis'))
import migration_common as D
import owner_flow as O
import clone_flow as K
def main():
 root,out,paths,before,b,old,deps=D.begin()
 try:
  baseline=D.C.prove(b,old);assert D.enc(baseline)==D.read(root/'inputs/dependencies/caller-source.json');D.put(out/'caller-baseline.json',D.enc(baseline))
  owner=O.prove(b['make_trial']);clone=K.prove(b);proof=dict(schema='heptatorch.make-trial-clone-flow.v1',status='PASS_COMPLETE_TYPED_OWNER_AND_CLONE_SOURCE',make_trial=D.C.L.payload(owner),clone_state=D.C.L.payload(clone),caller_baseline=D.pin(D.enc(baseline)),all_current_previous_functions_identical=True,successful_allocation_length_freshness_is_explicit_contract=True,zero_tail_exclusion_proved=False,global_owner_induction_proved=False,source33_admitted=False)
  D.put(out/'proof.json',D.enc(proof));D.finish(out,paths,before,dict(status=proof['status'],proof=D.pin(D.enc(proof)),owner_paths=len(owner['source']['paths']),clone_paths=len(clone['source']['paths']),source33_admitted=False))
 except BaseException as e:D.put(out/'failure.json',D.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
