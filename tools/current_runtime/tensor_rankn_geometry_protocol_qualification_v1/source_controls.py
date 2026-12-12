"""Explicit local contract and all115 immutable malformed-packet construction controls."""
from pathlib import Path
import copy,json
def check(s,c,gate):
 path=Path(s.__file__).with_name("source-contract.json");s.need(s.contract(s.sha(s.read(path)))==c,"whole actual protocol contract")
 s.verify_framework(c);bad=[]
 for key,value in(("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),
  ("reference_sha256","0"*64),("negative_plan_sha256","0"*64),("original_core_contract_sha256","0"*64),
  ("original_core_support_sha256","0"*64),("functions",1346),("cases",114),("native_launch_enabled",False),
  ("qualification_transferred",True),("schema","unbound")):
  x=copy.deepcopy(c);x[key]=value;b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
  def bind(p,pin=None):
   if Path(p)==path:
    s.need(pin is None or pin==s.sha(b),"complete mutated contract");return b
   return s.read(p,pin)
  try:s.contract(s.sha(b),bind)
  except(AssertionError,KeyError,ValueError):bad.append(key)
  else:raise AssertionError("accepted protocol contract corruption "+key)
 old=s.CORE.contract(s.CORE_CONTRACT_SHA)
 oldgate=s.load(s.CORE_DIR/"gate.py","rankn_protocol_original_core_gate",old["local_inputs"]["gate.py"])
 oldcontrols=s.load(s.CORE_DIR/"source_controls.py","rankn_protocol_original_core_controls",old["local_inputs"]["source_controls.py"])
 inherited=oldcontrols.check(s.CORE,old,oldgate)
 _,rows,_=s.admit(s.sha(s.read(path)));state=s.helpers();w=state["ctx"]["wire"]
 handles={"valid":4311744513,"zero":0,"freed-generation":4311744514,"valid-slot-wrong-generation":8606711809,
  "raw-internal-node":1,"wrong-public-kind":4328521729,"internal-geometry-hold":4395630593}
 constructed=[]
 for row in rows:
  body=gate.changed_request(w,row["template"],row["baseline"]["spec"],handles);status=gate.expected_status(row["template"])
  s.need(status in(1,2,7)and len(body)>=96,"declared bounded refusal and complete packet")
  constructed.append(dict(label=row["template"]["label"],request_sha256=s.sha(body),bytes=len(body),expected_status=status))
 s.need(len(bad)==12 and len(constructed)==115 and len({x["label"]for x in constructed})==115,"entire independent source control census")
 return dict(status="PASS_PROTOCOL_SOURCE_BINDING_AND_ALL115_CONSTRUCTIONS_ONLY",contract_refusals=bad,
  inherited_original_core_controls=inherited,constructed_packets=constructed,native_executed=False,semantic_rejection_executed=False)
