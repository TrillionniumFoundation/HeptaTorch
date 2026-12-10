#!/usr/bin/env python3
"""Complete producer and reader byte inverse; the numerical gate has a separate whole original inverse."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(overrides=None):
 overrides={} if overrides is None else overrides
 def raw(n):return overrides.get(n,(HERE/n).read_bytes())
 proof=json.loads(raw("qualification-derivation.json"))
 need(proof["schema"]=="heptatorch.cross4014.complete-qualification-derivation.v1"
  and set(proof["members"])=={"qualify.py","readback/read_record.py"},"all complete producer and reader derivatives")
 for name,row in proof["members"].items():
  current=raw(name);need(sha(current)==row["derived_sha256"],"whole derived qualification source")
  restored=current.decode()
  for e in reversed(row["changes"]):
   i=e["offset"];need(restored[i:i+len(e["after"])]==e["after"],"complete inverse slice")
   restored=restored[:i]+e["before"]+restored[i+len(e["after"]):]
  old=(ROOT/row["original_path"]).read_bytes()
  need(sha(old)==row["original_sha256"] and restored.encode()==old==row["original_utf8"].encode(),"all original qualification bytes recovered")
 need(sha(raw("read_record.py"))=="e4b3300cc3d759ed871e33fa57ac5e0711c5a3acd644f0a7208ae0db57c8cb7f","original reader preserved for complete reverse chain")
 p=json.loads(raw("readback/read_record.derivation.json"))
 need(p["original_sha256"]==sha(raw("read_record.py")) and p["derived_sha256"]==sha(raw("readback/read_record.py")),"entire reader history identity")
 text=raw("readback/read_record.py").decode()
 for e in reversed(p["changes"]):
  i=e["offset"];need(text[i:i+len(e["after"])]==e["after"],"complete historical inverse slice")
  text=text[:i]+e["before"]+text[i+len(e["after"]):]
 need(text.encode()==raw("read_record.py")==p["original_utf8"].encode(),"complete reader source history recovered")
 return dict(status="PASS_COMPLETE_CROSS4014_QUALIFICATION_SOURCE_INVERSES_ONLY",members=2,native_executed=False,Torch_executed=False)
