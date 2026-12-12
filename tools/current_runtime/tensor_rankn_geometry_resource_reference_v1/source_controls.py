"""Only source/complete inverse checks; no Torch or native result is inferred."""
from pathlib import Path
import hashlib,importlib.util,json,copy
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def check(Q,expected):
 Q=Path(Q);craw=(Q/"reference-contract.json").read_bytes();need(sha(craw)==expected,"external complete reference contract")
 c=json.loads(craw);need(c["schema"]=="heptatorch.rankn.resource-reference.contract.v1"and c["cases"]==3 and c["native_executed"]is False and c["old1998_reference_unchanged"]is True,"explicit new independent reference domain")
 for name,pin in c["local_inputs"].items():
  raw=(Q/name).read_bytes();need(sha(raw)==pin,"whole source "+name)
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 d=json.loads((Q/"reference-derivation.json").read_bytes());before=Path(d["original"]["path"]).read_bytes();after=(Q/"reference.py").read_bytes()
 need(before==d["original"]["text"].encode()and len(before)==d["original"]["bytes"]and sha(before)==d["original"]["sha256"]and sha(after)==d["derived_sha256"],"full original observer")
 work=after
 for e in reversed(d["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(work.count(a)==e["count"],"unique full observer inverse");work=work.replace(a,b,e["count"])
 need(work==before,"entire original1998 observer recovered")
 spec=importlib.util.spec_from_file_location("rankn_resource3_frozen_cases",Q/"cases.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);rows=m.rows()
 need(len(rows)==3 and m.digest(rows)==c["cases_sha256"],"complete frozen independent cases")
 def exact(values):
  need(len(values)==3 and m.digest(values)==c["cases_sha256"],"unchanged source case corpus")
 mutations=[]
 for idx,key,val in((0,"shape",[16385,1,1,1,1]),(0,"strides",[2,1,1,1,1]),(0,"dtype",4),(0,"physical_hex","0000803f"),(1,"shape",[65535]),(1,"requires_grad",True),(2,"shape",[64,262143,1,1,1]),(2,"strides",[1,0,0,0,0]),(2,"offset",1),(2,"physical_hex","00000000"),(2,"rank",4)):
  x=copy.deepcopy(rows);x[idx][key]=val
  try:exact(x)
  except AssertionError:mutations.append([idx,key])
  else:raise AssertionError("changed independent case accepted")
 need(len(mutations)==11,"all meaningful reference source mutations rejected")
 return dict(status="PASS_RESOURCE3_REFERENCE_SOURCE_ONLY",cases=3,cases_sha256=c["cases_sha256"],source_files=c["local_inputs"],full_module_inverse=True,case_source_refusals=mutations,native_executed=False,Torch_executed=False)
