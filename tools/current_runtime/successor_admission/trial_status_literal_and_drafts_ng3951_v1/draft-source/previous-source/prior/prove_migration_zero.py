"""Fresh exact source/interval replay of the conditional migration theorem."""
import sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'basis'))
import migration_common as D
import owner_flow as O
import clone_flow as K
import migration_zero_tail as T
def main():
 root,out,paths,before,b,old,deps=D.begin()
 try:
  baseline=D.C.prove(b,old);assert D.enc(baseline)==D.read(root/'inputs/dependencies/caller-source.json');D.put(out/'caller-baseline.json',D.enc(baseline))
  owner=D.C.L.payload(O.prove(b['make_trial']));clone=D.C.L.payload(K.prove(b));flow=dict(schema='heptatorch.make-trial-clone-flow.v1',status='PASS_COMPLETE_TYPED_OWNER_AND_CLONE_SOURCE',make_trial=owner,clone_state=clone,caller_baseline=D.pin(D.enc(baseline)),all_current_previous_functions_identical=True,successful_allocation_length_freshness_is_explicit_contract=True,zero_tail_exclusion_proved=False,global_owner_induction_proved=False,source33_admitted=False);D.put(out/'owner-clone-proof.json',D.enc(flow))
  proof=T.prove(baseline,owner,clone,deps['release-source.json'],deps['caller-composition.json'],deps['zero-contract.json']);D.put(out/'proof.json',D.enc(proof));D.finish(out,paths,before,dict(status=proof['status'],proof=D.pin(D.enc(proof)),owner_clone_proof=D.pin(D.enc(flow)),migration_write_records=proof['complete_migration_write_closure']['write_records'],universal_integer_certificates=len(proof['integer_certificates']['certificates']),all_added_family_tails_zero_conditionally=True,global_owner_induction_proved=False,source33_admitted=False))
 except BaseException as e:D.put(out/'failure.json',D.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
