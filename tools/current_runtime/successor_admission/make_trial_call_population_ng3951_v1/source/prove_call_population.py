import sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'prior'));sys.path.insert(0,str(HERE/'prior/basis'))
import trial_common as D
import whole_units as U
def main():
 root,out,paths,before=D.begin()
 try:
  proof,units=U.prove(root/'inputs/basis');D.put(out/'proof.json',D.enc(proof));D.finish(out,paths,before,dict(status=proof['status'],proof=D.pin(D.enc(proof)),units=len(units),definitions=proof['definitions'],calls=proof['calls'],instructions=proof['instructions'],actual_make_trial_calls=len(proof['complete_target_calls']),exported_roots=proof['exported_roots'],capacity_admission_proved=False,source33_admitted=False))
 except BaseException as e:D.put(out/'failure.json',D.enc(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),qualification=False)));raise
if __name__=='__main__':main()
