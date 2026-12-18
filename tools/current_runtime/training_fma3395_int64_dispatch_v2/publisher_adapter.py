import hashlib,json,sys,types
from pathlib import Path
H=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def prove(actual,old,basis):
 before={}
 for name in ("publisher_domain.py","publisher_domain_I64.py","publisher-I64-inverse.json"):
  path=H/name
  assert path.resolve()==path and path.stat().st_nlink==1
  before[name]=path.read_bytes()
 original=before["publisher_domain.py"];derived=before["publisher_domain_I64.py"]
 journal=json.loads(before["publisher-I64-inverse.json"])
 assert pin(original)==journal["original"] and pin(derived)==journal["derived"]
 restored=derived.decode()
 for edit in reversed(journal["edits"]):
  assert restored.count(edit["after"])==edit["count"]
  restored=restored.replace(edit["after"],edit["before"])
 assert restored.encode()==original
 replay=original.decode()
 for edit in journal["edits"]:
  assert replay.count(edit["before"])==edit["count"]
  replay=replay.replace(edit["before"],edit["after"])
 assert replay.encode()==derived
 module=types.ModuleType("_actual3395_complete_original_publication")
 module.__file__=str(H/"publisher_domain_I64.py");sys.modules[module.__name__]=module
 exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 result=module.retained_bodies(actual,old,basis)
 assert all((H/name).read_bytes()==raw for name,raw in before.items())
 result["complete_original_publisher_inverse"]=journal
 result["actual_source_function_count"]=len(actual)
 return result
