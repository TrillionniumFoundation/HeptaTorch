import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;PREVIOUS=HERE/'previous-source'
sys.path.insert(0,str(PREVIOUS))
import trial_common as BASE
from prove_callers import read,put,pin,enc,snap,audit,parse
def begin():
 root,out,paths,before=BASE.begin();own=sorted(p for p in HERE.glob('*.py')if p.is_file());own_before=snap(own);put(out/'new-sources-before.json',enc(own_before))
 for p in own:put(out/'executed-new-source'/p.name,read(p))
 return root,out,paths,before,own,own_before
def finish(out,paths,before,own,own_before,report):
 own_after=snap(own);put(out/'new-sources-after.json',enc(own_after));assert own_after==own_before;BASE.finish(out,paths,before,report)
