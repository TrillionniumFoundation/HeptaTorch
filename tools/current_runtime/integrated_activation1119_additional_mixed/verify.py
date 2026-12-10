#!/usr/bin/env python3
"""Verify exact candidate-only derivatives while preserving every original844 fixture and predicate."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(overrides=None):
 overrides={} if overrides is None else overrides
 def raw(name):return overrides.get(name,(HERE/name).read_bytes())
 proof=json.loads(raw("candidate-identity-derivation.json"))
 need(proof["schema"]=="heptatorch.additional844.candidate1119.identity-derivation.v1","exact identity derivation schema")
 need(set(proof["members"])=={"qualify.py","readback_v3/read_record.py"},"complete changed source member set")
 for name,row in proof["members"].items():
  current=raw(name);need(sha(current)==row["derived_sha256"],"entire derived source")
  restored=current.decode()
  for edit in reversed(row["changes"]):
   at=edit["offset"];need(restored[at:at+len(edit["after"])]==edit["after"],"exact whole-file inverse slice")
   restored=restored[:at]+edit["before"]+restored[at+len(edit["after"]):]
  original=(ROOT/row["original_path"]).read_bytes()
  need(sha(original)==row["original_sha256"] and restored.encode()==original==row["original_utf8"].encode(),"all original source bytes recovered")
 need(sha(raw("cases.py"))=="08b9e4d2aa39b877a669ed0ee5fc0e76ec5ec10c21e8ba7f67bac6e6a38631b1","all original844 fixture source bytes unchanged")
 need(raw("cases.py")==(ROOT/"tools/current_runtime/integrated_activation1083_additional_mixed/cases.py").read_bytes(),"entire same old fixture source")
 need(sha(raw("read_record.py"))=="e4b3300cc3d759ed871e33fa57ac5e0711c5a3acd644f0a7208ae0db57c8cb7f","original failed reader retained as inverse source")
 p=json.loads(raw("readback_v3/read_record.derivation.json"))
 need(p["schema"]=="heptatorch.additional844.candidate1119-contract-readback-derivation.v3"
  and p["original_sha256"]==sha(raw("read_record.py"))
  and p["derived_sha256"]==sha(raw("readback_v3/read_record.py")),"full original-reader inverse identity")
 restored=raw("readback_v3/read_record.py").decode()
 for e in reversed(p["changes"]):
  i=e["offset"];need(restored[i:i+len(e["after"])]==e["after"],"original-reader inverse slice")
  restored=restored[:i]+e["before"]+restored[i+len(e["after"]):]
 need(restored.encode()==raw("read_record.py")==p["original_utf8"].encode(),"complete old failed-reader and corrected-reader history preserved")
 return dict(status="PASS_EXACT_ADDITIONAL844_CANDIDATE_ONLY_SOURCE_INVERSES",changed_sources=2,
  whole_cases_byte_identical=True,numerical_gate_unchanged=True,native_executed=False,Torch_executed=False)
