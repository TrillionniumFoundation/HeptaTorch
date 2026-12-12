"""Concrete identity and complete-HIA corruption controls; no native execution."""
from pathlib import Path
import copy,json,re
def check(s,c,gate):
 path=Path(s.__file__).with_name("source-contract.json")
 s.need(s.contract(s.sha(s.read(path)))==c,"complete original contract")
 bads=[]
 for key,value in(("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),("reference_sha256","0"*64),("functions",1346),("native_launch_enabled",False),("qualification_transferred",True),("schema","unbound")):
  x=copy.deepcopy(c);x[key]=value;b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
  def bind(p,pin=None):
   if Path(p)==path:
    s.need(pin is None or pin==s.sha(b),"changed contract bytes")
    return b
   return s.read(p,pin)
  try:s.contract(s.sha(b),bind)
  except(AssertionError,KeyError,ValueError):bads.append(key)
  else:raise AssertionError("accepted contract corruption "+key)
 project=s.load(s.S/"project.py","rankn_controls_actual_project",s.PROJECT_SHA)
 candidate=s.read(s.S/"aggregate.hepta",s.SOURCE_SHA);positive=project.verify_source(candidate);mutated=[]
 for name in positive["changed_previous_functions"]+positive["added_previous_functions"]:
  matches=list(re.finditer(rb"(?ms)^fn "+name.encode()+rb"\(.*?^end\n",candidate))
  s.need(len(matches)==1,"one complete actual function")
  m=matches[0];body=m.group();hit=re.search(rb'const\(\) \{"value":([0-9]+)\}',body)
  s.need(hit is not None,"actual literal corruption");new=str(int(hit.group(1))^1).encode()
  changed=body[:hit.start(1)]+new+body[hit.end(1):]
  raw=candidate[:m.start()]+changed+candidate[m.end():]
  s.need(raw!=candidate and len(re.findall(rb"(?m)^fn ",raw))==1347,"same complete function count")
  try:project.verify_source(raw)
  except(AssertionError,KeyError,ValueError):mutated.append(name)
  else:raise AssertionError("accepted HIA corruption "+name)
 s.need(len(bads)==8 and len(mutated)==39,"all source corruption controls")
 return dict(status="PASS_SOURCE_IDENTITIES_AND_COMPLETE_HIA_CORRUPTIONS",contract_refusals=bads,whole_HIA_refusals=mutated,contract_refusals_count=8,HIA_refusals_count=39,native_executed=False,mathematical_semantic_equivalence_claimed=False)
