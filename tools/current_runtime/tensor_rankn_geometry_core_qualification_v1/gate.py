"""Execute unchanged original rankN predicates and count exact declared roles."""
from pathlib import Path
import hashlib,importlib.util,sys
P=Path(__file__).with_name("original_gate.py");raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"
sp=importlib.util.spec_from_file_location("rankn_original24_complete_gate_v3",P)
original=importlib.util.module_from_spec(sp);sys.modules[sp.name]=original
exec(compile(raw,str(P),"exec",dont_inherit=True,optimize=0),original.__dict__)
def counters():
 return dict(cases=0,success=0,reference_queries=0,reference_copies=0,snapshots=0,Owner_audits=0,stale_refusals=0,released_tensors=0)
def execute(state,native,row,count):
 r=original.execute(state,native,row);count["cases"]+=1;count["success"]+=1
 count["reference_queries"]+=len(r["observations"]);count["reference_copies"]+=len(r["copies"])
 count["snapshots"]+=1+len(r["observations"])+3*len(r["copies"])
 count["Owner_audits"]+=2+2*len(r["copies"])
 count["stale_refusals"]+=1+len(r["copies"]);count["released_tensors"]+=1+len(r["copies"])
 return r
def audit(state,native,count,label):
 original.audit(native);count["Owner_audits"]+=1
