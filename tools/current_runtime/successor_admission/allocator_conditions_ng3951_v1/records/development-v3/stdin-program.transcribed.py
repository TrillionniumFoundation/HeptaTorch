from pathlib import Path
import sys,json,hashlib,traceback
q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1');sys.path.insert(0,str(q/'source'))
import allocator_conditions as A
import allocator_integer_induction as I
try:
 r=I.prove(A);raw=(json.dumps(r,indent=2,sort_keys=True)+'\n').encode();p=Path('/run/heptatorch-ng3951-allocator-conditions-v1/development-v3');p.mkdir(exist_ok=True);(p/'integers.json').write_bytes(raw)
 print(json.dumps({'status':'INTEGER_IDENTITIES_CHECKED','certificates':len(r['certificates']),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}))
except BaseException:
 s=traceback.format_exc();(q/'development-integers-v3.error.txt').write_text(s);print(s);raise
